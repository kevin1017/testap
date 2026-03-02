from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.deps import get_current_user, get_db
from app.models.models import User
from app.schemas.schemas import (
    MachineCreate,
    MachineOut,
    MachineStatusUpdate,
    MachineTagsUpdate,
    MachineUpdate,
    MetricCreate,
    MetricOut,
    PaginatedData,
    ResponseModel,
)
from app.services import machine_service as svc

router = APIRouter(prefix="/api/v1/machines", tags=["machines"])


@router.get("")
def list_machines(
    page: int = 1, page_size: int = 20,
    status: str | None = None, name: str | None = None,
    db: Session = Depends(get_db), _u: User = Depends(get_current_user),
):
    items, total = svc.list_machines(db, page, page_size, status, name)
    return ResponseModel(
        data=PaginatedData(
            items=[MachineOut.model_validate(i).model_dump() for i in items],
            total=total, page=page, page_size=page_size,
        ).model_dump()
    )


@router.post("")
def create_machine(
    body: MachineCreate, db: Session = Depends(get_db),
    _u: User = Depends(get_current_user),
):
    m = svc.create_machine(db, **body.model_dump())
    return ResponseModel(data=MachineOut.model_validate(m).model_dump())


@router.get("/{machine_id}")
def get_machine(machine_id: int, db: Session = Depends(get_db), _u: User = Depends(get_current_user)):
    m = svc.get_machine(db, machine_id)
    if not m:
        raise HTTPException(status_code=404, detail="Machine not found")
    return ResponseModel(data=MachineOut.model_validate(m).model_dump())


@router.put("/{machine_id}")
def update_machine(
    machine_id: int, body: MachineUpdate, db: Session = Depends(get_db),
    _u: User = Depends(get_current_user),
):
    m = svc.get_machine(db, machine_id)
    if not m:
        raise HTTPException(status_code=404, detail="Machine not found")
    m = svc.update_machine(db, m, **body.model_dump(exclude_unset=True))
    return ResponseModel(data=MachineOut.model_validate(m).model_dump())


@router.delete("/{machine_id}")
def delete_machine(machine_id: int, db: Session = Depends(get_db), _u: User = Depends(get_current_user)):
    m = svc.get_machine(db, machine_id)
    if not m:
        raise HTTPException(status_code=404, detail="Machine not found")
    svc.delete_machine(db, m)
    return ResponseModel(message="Deleted")


@router.put("/{machine_id}/status")
def update_status(
    machine_id: int, body: MachineStatusUpdate,
    db: Session = Depends(get_db), _u: User = Depends(get_current_user),
):
    m = svc.get_machine(db, machine_id)
    if not m:
        raise HTTPException(status_code=404, detail="Machine not found")
    m = svc.update_status(db, m, body.status)
    return ResponseModel(data=MachineOut.model_validate(m).model_dump())


@router.get("/{machine_id}/metrics")
def get_metrics(
    machine_id: int, duration: str = "1h",
    db: Session = Depends(get_db), _u: User = Depends(get_current_user),
):
    m = svc.get_machine(db, machine_id)
    if not m:
        raise HTTPException(status_code=404, detail="Machine not found")
    metrics = svc.get_metrics(db, machine_id, duration)
    return ResponseModel(data=[MetricOut.model_validate(mt).model_dump() for mt in metrics])


@router.post("/{machine_id}/metrics")
def report_metric(
    machine_id: int, body: MetricCreate,
    db: Session = Depends(get_db), _u: User = Depends(get_current_user),
):
    m = svc.get_machine(db, machine_id)
    if not m:
        raise HTTPException(status_code=404, detail="Machine not found")
    metric = svc.report_metric(db, machine_id, **body.model_dump())
    return ResponseModel(data=MetricOut.model_validate(metric).model_dump())


@router.put("/{machine_id}/tags")
def update_tags(
    machine_id: int, body: MachineTagsUpdate,
    db: Session = Depends(get_db), _u: User = Depends(get_current_user),
):
    m = svc.get_machine(db, machine_id)
    if not m:
        raise HTTPException(status_code=404, detail="Machine not found")
    m = svc.update_tags(db, m, body.tags)
    return ResponseModel(data=MachineOut.model_validate(m).model_dump())
