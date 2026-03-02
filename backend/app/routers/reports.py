import os

from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session

from app.core.deps import get_current_user, get_db
from app.models.models import User
from app.schemas.schemas import PaginatedData, ReportOut, ReportStatItem, ResponseModel
from app.services import report_service as svc

router = APIRouter(prefix="/api/v1/reports", tags=["reports"])


@router.get("/statistics")
def get_statistics(
    pipeline_id: int | None = None, days: int = 30,
    db: Session = Depends(get_db), _u: User = Depends(get_current_user),
):
    stats = svc.get_statistics(db, pipeline_id, days)
    return ResponseModel(
        data=[ReportStatItem(**s).model_dump() for s in stats]
    )


@router.get("")
def list_reports(
    page: int = 1, page_size: int = 20,
    pipeline_id: int | None = None,
    date_from: str | None = None, date_to: str | None = None,
    db: Session = Depends(get_db), _u: User = Depends(get_current_user),
):
    items, total = svc.list_reports(db, page, page_size, pipeline_id, date_from, date_to)
    return ResponseModel(
        data=PaginatedData(
            items=[ReportOut.model_validate(i).model_dump() for i in items],
            total=total, page=page, page_size=page_size,
        ).model_dump()
    )


@router.get("/{report_id}")
def get_report(report_id: int, db: Session = Depends(get_db), _u: User = Depends(get_current_user)):
    report = svc.get_report(db, report_id)
    if not report:
        raise HTTPException(status_code=404, detail="Report not found")
    return ResponseModel(data=ReportOut.model_validate(report).model_dump())


@router.get("/{report_id}/export/html")
def export_html(report_id: int, db: Session = Depends(get_db), _u: User = Depends(get_current_user)):
    report = svc.get_report(db, report_id)
    if not report:
        raise HTTPException(status_code=404, detail="Report not found")
    if not report.html_path or not os.path.exists(report.html_path):
        raise HTTPException(status_code=404, detail="Report file not found")
    return FileResponse(report.html_path, media_type="text/html", filename=f"report_{report.task_id}.html")


@router.get("/{report_id}/export/pdf")
def export_pdf(report_id: int, db: Session = Depends(get_db), _u: User = Depends(get_current_user)):
    report = svc.get_report(db, report_id)
    if not report:
        raise HTTPException(status_code=404, detail="Report not found")
    html_path = report.pdf_path or report.html_path
    if not html_path or not os.path.exists(html_path):
        raise HTTPException(status_code=404, detail="Report file not found")
    return FileResponse(html_path, media_type="text/html", filename=f"report_{report.task_id}.pdf.html")
