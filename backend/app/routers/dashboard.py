from fastapi import APIRouter, Depends
from sqlalchemy import func
from sqlalchemy.orm import Session

from app.core.deps import get_current_user, get_db
from app.models.models import Dataset, Machine, Pipeline, Report, Task, User
from app.schemas.schemas import ResponseModel

router = APIRouter(prefix="/api/v1/dashboard", tags=["dashboard"])


@router.get("/stats")
def get_dashboard_stats(
    db: Session = Depends(get_db),
    _u: User = Depends(get_current_user),
):
    total_datasets = db.query(func.count(Dataset.id)).scalar() or 0
    total_machines = db.query(func.count(Machine.id)).scalar() or 0
    online_machines = db.query(func.count(Machine.id)).filter(Machine.status == "online").scalar() or 0
    total_pipelines = db.query(func.count(Pipeline.id)).scalar() or 0
    active_pipelines = db.query(func.count(Pipeline.id)).filter(Pipeline.status == "active").scalar() or 0
    running_tasks = db.query(func.count(Task.id)).filter(Task.status == "running").scalar() or 0

    # Recent pass rate from last 10 reports
    recent_reports = db.query(Report).order_by(Report.created_at.desc()).limit(10).all()
    if recent_reports:
        total = sum(r.total_cases for r in recent_reports)
        passed = sum(r.passed_cases for r in recent_reports)
        recent_pass_rate = (passed / total) if total > 0 else 0.0
    else:
        recent_pass_rate = 0.0

    return ResponseModel(data={
        "total_datasets": total_datasets,
        "total_machines": total_machines,
        "online_machines": online_machines,
        "total_pipelines": total_pipelines,
        "active_pipelines": active_pipelines,
        "running_tasks": running_tasks,
        "recent_pass_rate": recent_pass_rate,
    })
