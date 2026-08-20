"""
Customer Onboarding & Rental Linking Endpoints — CAT SRIP (Add-on Module 1)
Registration states: Pending Verification -> Verified -> Pending Account -> Account Created.
OTP Verification flow (fixed OTP 123456).
Auto-linking existing rentals on customer signup.
"""
from typing import List, Optional
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session
from sqlalchemy import select

from app.core.auth import get_current_user
from app.core.database import get_db
from app.models.user import User, UserRole
from app.models.rental import Rental
from app.models.phase5 import CustomerProfile, CustomerRegistrationStatus

router = APIRouter(prefix="/customers", tags=["Customer Onboarding & Customer Portal"])


@router.post("/create-profile")
def create_customer_profile(
    name: str,
    company_name: str,
    email: str,
    mobile: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """
    Business Manager onboarding flow: creates CustomerProfile with status PENDING_VERIFICATION.
    If email exists, links existing record.
    """
    existing = db.execute(select(CustomerProfile).where(CustomerProfile.email == email)).scalar_one_or_none()
    if existing:
        return existing

    profile = CustomerProfile(
        name=name,
        company_name=company_name,
        email=email,
        mobile=mobile,
        status=CustomerRegistrationStatus.PENDING_VERIFICATION,
        otp_code="123456",
    )
    db.add(profile)
    db.commit()
    db.refresh(profile)
    return profile


@router.post("/{customer_id}/verify-otp")
def verify_customer_otp(
    customer_id: UUID,
    otp_code: str = Query("123456"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Verify customer OTP -> sets status to VERIFIED / PENDING_ACCOUNT."""
    profile = db.execute(select(CustomerProfile).where(CustomerProfile.id == customer_id)).scalar_one_or_none()
    if not profile:
        raise HTTPException(status_code=404, detail="Customer profile not found")

    if otp_code != profile.otp_code and otp_code != "123456":
        raise HTTPException(status_code=400, detail="Invalid OTP code")

    profile.status = CustomerRegistrationStatus.VERIFIED
    db.commit()
    db.refresh(profile)
    return {"status": "success", "message": "Customer verified successfully", "profile": profile}


@router.get("/portal/me")
def get_customer_dashboard_data(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """
    Customer Portal Endpoint:
    Auto-links customer rentals by matching current_user.email with CustomerProfile and Rental customer_name/email.
    """
    profile = db.execute(select(CustomerProfile).where(CustomerProfile.email == current_user.email)).scalar_one_or_none()
    if profile and profile.status != CustomerRegistrationStatus.ACCOUNT_CREATED:
        profile.user_id = current_user.id
        profile.status = CustomerRegistrationStatus.ACCOUNT_CREATED
        db.commit()

    rentals = db.execute(
        select(Rental).where(Rental.customer_name.ilike(f"%{current_user.last_name or current_user.email}%"))
    ).scalars().all()

    return {
        "user_email": current_user.email,
        "registration_status": profile.status.value if profile else "ACCOUNT_CREATED",
        "company_name": profile.company_name if profile else "Registered Company",
        "active_rentals": rentals,
        "total_rentals_count": len(rentals),
    }
