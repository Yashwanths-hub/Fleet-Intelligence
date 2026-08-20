"""
Executive Reporting & PDF Export Endpoints — CAT SRIP
"""
from fastapi import APIRouter, Depends, HTTPException, Query, Response
from sqlalchemy.orm import Session

from app.core.auth import get_current_user
from app.core.database import get_db
from app.models.user import User
from app.services.report_service import generate_executive_report_summary, generate_pdf_report_bytes

router = APIRouter(prefix="/reports", tags=["Executive Reporting"])


@router.get("/summary")
def get_report_summary(
    report_type: str = Query("UTILIZATION"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Retrieve structured summary data for executive reports."""
    return generate_executive_report_summary(db, report_type)


@router.get("/pdf")
def download_pdf_report(
    report_type: str = Query("UTILIZATION"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Download executive PDF report file."""
    report_data = generate_executive_report_summary(db, report_type)
    pdf_bytes = generate_pdf_report_bytes(report_data)

    filename = f"CAT_SRIP_{report_type}_Report_{current_user.id}.pdf"
    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={"Content-Disposition": f"attachment; filename={filename}"},
    )
