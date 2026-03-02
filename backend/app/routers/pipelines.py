from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.deps import get_current_user, get_db
from app.models.models import User
from app.schemas.schemas import (
    CronUpdate,
    PaginatedData,
    PipelineCreate,
    PipelineListOut,
    PipelineNodesUpdate,
    PipelineOut,
    PipelineRunRequest,
    PipelineUpdate,
    ResponseModel,
    TaskOut,
)
from app.services import pipeline_service as svc
from app.services import task_service

router = APIRouter(prefix="/api/v1/pipelines", tags=["pipelines"])


@router.get("")
def list_pipelines(
    page: int = 1, page_size: int = 20,
    status: str | None = None, name: str | None = None,
    db: Session = Depends(get_db), _u: User = Depends(get_current_user),
):
    items, total = svc.list_pipelines(db, page, page_size, status, name)
    return ResponseModel(
        data=PaginatedData(
            items=[PipelineListOut.model_validate(i).model_dump() for i in items],
            total=total, page=page, page_size=page_size,
        ).model_dump()
    )


@router.post("")
def create_pipeline(
    body: PipelineCreate, db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    p = svc.create_pipeline(db, current_user.id, **body.model_dump())
    return ResponseModel(data=PipelineOut.model_validate(p).model_dump())


@router.get("/{pipeline_id}")
def get_pipeline(pipeline_id: int, db: Session = Depends(get_db), _u: User = Depends(get_current_user)):
    p = svc.get_pipeline(db, pipeline_id)
    if not p:
        raise HTTPException(status_code=404, detail="Pipeline not found")
    return ResponseModel(data=PipelineOut.model_validate(p).model_dump())


@router.put("/{pipeline_id}")
def update_pipeline(
    pipeline_id: int, body: PipelineUpdate,
    db: Session = Depends(get_db), _u: User = Depends(get_current_user),
):
    p = svc.get_pipeline(db, pipeline_id)
    if not p:
        raise HTTPException(status_code=404, detail="Pipeline not found")
    p = svc.update_pipeline(db, p, **body.model_dump(exclude_unset=True))
    return ResponseModel(data=PipelineOut.model_validate(p).model_dump())


@router.delete("/{pipeline_id}")
def delete_pipeline(pipeline_id: int, db: Session = Depends(get_db), _u: User = Depends(get_current_user)):
    p = svc.get_pipeline(db, pipeline_id)
    if not p:
        raise HTTPException(status_code=404, detail="Pipeline not found")
    svc.delete_pipeline(db, p)
    return ResponseModel(message="Deleted")


@router.put("/{pipeline_id}/nodes")
def update_nodes(
    pipeline_id: int, body: PipelineNodesUpdate,
    db: Session = Depends(get_db), _u: User = Depends(get_current_user),
):
    p = svc.get_pipeline(db, pipeline_id)
    if not p:
        raise HTTPException(status_code=404, detail="Pipeline not found")
    nodes_data = [n.model_dump() for n in body.nodes]
    edges_data = [e.model_dump() for e in body.edges]
    p = svc.update_nodes(db, p, nodes_data, edges_data)
    return ResponseModel(data=PipelineOut.model_validate(p).model_dump())


@router.post("/{pipeline_id}/run")
def run_pipeline(
    pipeline_id: int, body: PipelineRunRequest | None = None,
    db: Session = Depends(get_db), _u: User = Depends(get_current_user),
):
    p = svc.get_pipeline(db, pipeline_id)
    if not p:
        raise HTTPException(status_code=404, detail="Pipeline not found")
    machine_id = body.machine_id if body else None
    task = task_service.create_task(db, pipeline_id, machine_id)
    task_service.run_task_async(task.id)
    return ResponseModel(data=TaskOut.model_validate(task).model_dump())


@router.put("/{pipeline_id}/cron")
def update_cron(
    pipeline_id: int, body: CronUpdate,
    db: Session = Depends(get_db), _u: User = Depends(get_current_user),
):
    p = svc.get_pipeline(db, pipeline_id)
    if not p:
        raise HTTPException(status_code=404, detail="Pipeline not found")
    p = svc.update_cron(db, p, body.cron_expr, body.status)

    # Update scheduler
    from app.core.scheduler import scheduler
    job_id = f"pipeline_{pipeline_id}"
    if scheduler.get_job(job_id):
        scheduler.remove_job(job_id)
    if p.cron_expr and p.status == "active":
        _schedule_pipeline(pipeline_id, p.cron_expr)

    return ResponseModel(data=PipelineOut.model_validate(p).model_dump())


def _schedule_pipeline(pipeline_id: int, cron_expr: str) -> None:
    from apscheduler.triggers.cron import CronTrigger
    from app.core.scheduler import scheduler
    from app.database import SessionLocal

    def _run():
        db = SessionLocal()
        try:
            task = task_service.create_task(db, pipeline_id)
            task_service.run_task_async(task.id)
        finally:
            db.close()

    parts = cron_expr.split()
    if len(parts) == 5:
        trigger = CronTrigger(
            minute=parts[0], hour=parts[1], day=parts[2],
            month=parts[3], day_of_week=parts[4],
        )
        scheduler.add_job(_run, trigger, id=f"pipeline_{pipeline_id}", replace_existing=True)
