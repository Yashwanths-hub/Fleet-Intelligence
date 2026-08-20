"""
Rental Workflow Endpoints — CAT SRIP
Workflow:
1. Business Manager assigns equipment -> Rental created in PENDING_APPROVAL / APPROVED, Equipment status -> RESERVED
2. Dealer approves/dispatches -> Rental status -> ACTIVE, Equipment status -> RENTED
3. Return -> Rental status -> COMPLETED, Equipment status -> AVAILABLE
All status changes recorded in equipment_status_history audit log.
"""
from datetime import datetime, timezone
from typing import List, Optional
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session
from sqlalchemy import select

from app.core.auth import get_current_user, require_roles
from app.core.database import get_db
from app.models.user import User, UserRole
from app.models.equipment import Equipment, EquipmentStatus
from app.models.rental import Rental, RentalStatus, EquipmentStatusHistory
from app.schemas.rental import RentalCreate, RentalResponse, RentalUpdate

router = APIRouter(prefix="/rentals", tags=["Rentals"])


def _generate_rental_code(db: Session) -> str:
    """Generate unique rental code format RENT-YYYY-XXXX."""
    year = datetime.now(timezone.utc).year
    prefix = f"RENT-{year}-"
    # Find last code with prefix
    last_rental = db.execute(
        select(Rental)
        .where(Rental.rental_code.like(f"{prefix}%"))
        .order_by(Rental.created_at.desc())
    ).scalars().first()

    if not last_rental:
        return f"{prefix}0001"

    try:
        seq = int(last_rental.rental_code.split("-")[-1]) + 1
        return f"{prefix}{seq:04d}"
    except (ValueError, IndexError):
        import random
        return f"{prefix}{random.randint(1000, 9999)}"


@router.get("", response_model=List[RentalResponse])
def list_rentals(
    status_filter: Optional[RentalStatus] = Query(None, alias="status"),
    equipment_id: Optional[UUID] = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """List all rentals with optional filters."""
    query = select(Rental).order_by(Rental.created_at.desc())

    if status_filter:
        query = query.where(Rental.status == status_filter)
    if equipment_id:
        query = query.where(Rental.equipment_id == equipment_id)

    rentals = db.execute(query).scalars().all()
    return rentals


@router.post(
    "",
    response_model=RentalResponse,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(require_roles(UserRole.BUSINESS_MANAGER, UserRole.DEALER))],
)
def create_rental_assignment(
    data: RentalCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """
    Assign equipment to a customer/site.
    Transitions Equipment status: AVAILABLE -> RESERVED.
    Records history in equipment_status_history.
    """
    equipment = db.execute(
        select(Equipment).where(Equipment.id == data.equipment_id, Equipment.is_active == True)
    ).scalar_one_or_none()

    if not equipment:
        raise HTTPException(status_code=404, detail="Equipment not found")

    if equipment.status not in (EquipmentStatus.AVAILABLE, EquipmentStatus.IDLE):
        raise HTTPException(
            status_code=400,
            detail=f"Equipment cannot be rented. Current status is '{equipment.status}'."
        )

    rental_code = _generate_rental_code(db)
    
    rental = Rental(
        rental_code=rental_code,
        equipment_id=equipment.id,
        dealer_id=data.dealer_id,
        created_by_id=current_user.id,
        customer_name=data.customer_name,
        site_location=data.site_location,
        start_date=data.start_date,
        end_date=data.end_date,
        status=RentalStatus.PENDING_APPROVAL,
        notes=data.notes,
    )
    db.add(rental)
    db.flush()

    # Update Equipment status -> RESERVED
    prev_status = equipment.status
    equipment.status = EquipmentStatus.RESERVED
    equipment.current_rental_id = rental.id
    equipment.current_customer_name = rental.customer_name
    equipment.current_site_location = rental.site_location
    if rental.dealer_id:
        equipment.current_dealer_id = rental.dealer_id

    # Record Audit Trail
    history = EquipmentStatusHistory(
        equipment_id=equipment.id,
        previous_status=prev_status.value if hasattr(prev_status, 'value') else str(prev_status),
        new_status=EquipmentStatus.RESERVED.value,
        changed_by_id=current_user.id,
        rental_id=rental.id,
        reason=f"Rental assignment created ({rental_code}) for {rental.customer_name}",
    )
    db.add(history)

    db.commit()
    db.refresh(rental)
    return rental


@router.post(
    "/{rental_id}/approve",
    response_model=RentalResponse,
    dependencies=[Depends(require_roles(UserRole.DEALER, UserRole.BUSINESS_MANAGER))],
)
def approve_rental(
    rental_id: UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """
    Approve rental request (Dealer or Manager).
    Transitions Rental status: PENDING_APPROVAL -> APPROVED -> ACTIVE.
    Transitions Equipment status: RESERVED -> RENTED.
    """
    rental = db.execute(select(Rental).where(Rental.id == rental_id)).scalar_one_or_none()
    if not rental:
        raise HTTPException(status_code=404, detail="Rental request not found")

    if rental.status in (RentalStatus.COMPLETED, RentalStatus.CANCELLED):
        raise HTTPException(status_code=400, detail=f"Cannot approve rental in '{rental.status}' state.")

    equipment = db.execute(select(Equipment).where(Equipment.id == rental.equipment_id)).scalar_one_or_none()
    if not equipment:
        raise HTTPException(status_code=404, detail="Associated equipment not found")

    prev_status = equipment.status

    rental.status = RentalStatus.ACTIVE
    equipment.status = EquipmentStatus.RENTED

    history = EquipmentStatusHistory(
        equipment_id=equipment.id,
        previous_status=prev_status.value if hasattr(prev_status, 'value') else str(prev_status),
        new_status=EquipmentStatus.RENTED.value,
        changed_by_id=current_user.id,
        rental_id=rental.id,
        reason=f"Rental approved ({rental.rental_code}) by {current_user.email}",
    )
    db.add(history)

    db.commit()
    db.refresh(rental)
    return rental


@router.post(
    "/{rental_id}/return",
    response_model=RentalResponse,
    dependencies=[Depends(require_roles(UserRole.DEALER, UserRole.BUSINESS_MANAGER))],
)
def return_rental(
    rental_id: UUID,
    notes: Optional[str] = Query(None),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """
    Complete equipment rental return.
    Transitions Rental status -> COMPLETED.
    Transitions Equipment status -> AVAILABLE.
    Clears active customer & site linkages on Equipment Master.
    """
    rental = db.execute(select(Rental).where(Rental.id == rental_id)).scalar_one_or_none()
    if not rental:
        raise HTTPException(status_code=404, detail="Rental not found")

    equipment = db.execute(select(Equipment).where(Equipment.id == rental.equipment_id)).scalar_one_or_none()
    if not equipment:
        raise HTTPException(status_code=404, detail="Associated equipment not found")

    prev_status = equipment.status

    rental.status = RentalStatus.COMPLETED
    if notes:
        rental.notes = f"{rental.notes or ''}\nReturn Note: {notes}".strip()

    equipment.status = EquipmentStatus.AVAILABLE
    equipment.current_rental_id = None
    equipment.current_customer_name = None
    equipment.current_site_location = None

    history = EquipmentStatusHistory(
        equipment_id=equipment.id,
        previous_status=prev_status.value if hasattr(prev_status, 'value') else str(prev_status),
        new_status=EquipmentStatus.AVAILABLE.value,
        changed_by_id=current_user.id,
        rental_id=rental.id,
        reason=f"Rental returned ({rental.rental_code})",
    )
    db.add(history)

    db.commit()
    db.refresh(rental)
    return rental
