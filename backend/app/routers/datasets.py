from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile
from sqlalchemy.orm import Session

from app.core.deps import get_current_user, get_db
from app.models.models import User
from app.schemas.schemas import (
    DatasetCreate,
    DatasetOut,
    DatasetUpdate,
    DatasetVersionOut,
    PaginatedData,
    ResponseModel,
)
from app.services import dataset_service as svc

router = APIRouter(prefix="/api/v1/datasets", tags=["datasets"])


@router.get("")
def list_datasets(
    page: int = 1, page_size: int = 20,
    name: str | None = None, type: str | None = None,
    db: Session = Depends(get_db), _u: User = Depends(get_current_user),
):
    items, total = svc.list_datasets(db, page, page_size, name, type)
    return ResponseModel(
        data=PaginatedData(
            items=[DatasetOut.model_validate(i).model_dump() for i in items],
            total=total, page=page, page_size=page_size,
        ).model_dump()
    )


@router.post("")
def create_dataset(
    body: DatasetCreate, db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    ds = svc.create_dataset(db, body.name, body.type, current_user.id)
    return ResponseModel(data=DatasetOut.model_validate(ds).model_dump())


@router.get("/{dataset_id}")
def get_dataset(dataset_id: int, db: Session = Depends(get_db), _u: User = Depends(get_current_user)):
    ds = svc.get_dataset(db, dataset_id)
    if not ds:
        raise HTTPException(status_code=404, detail="Dataset not found")
    return ResponseModel(data=DatasetOut.model_validate(ds).model_dump())


@router.put("/{dataset_id}")
def update_dataset(
    dataset_id: int, body: DatasetUpdate, db: Session = Depends(get_db),
    _u: User = Depends(get_current_user),
):
    ds = svc.get_dataset(db, dataset_id)
    if not ds:
        raise HTTPException(status_code=404, detail="Dataset not found")
    ds = svc.update_dataset(db, ds, body.name, body.type)
    return ResponseModel(data=DatasetOut.model_validate(ds).model_dump())


@router.delete("/{dataset_id}")
def delete_dataset(dataset_id: int, db: Session = Depends(get_db), _u: User = Depends(get_current_user)):
    ds = svc.get_dataset(db, dataset_id)
    if not ds:
        raise HTTPException(status_code=404, detail="Dataset not found")
    svc.delete_dataset(db, ds)
    return ResponseModel(message="Deleted")


@router.post("/{dataset_id}/versions")
def create_version(
    dataset_id: int,
    file: UploadFile = File(...),
    change_log: str = Form(""),
    db: Session = Depends(get_db),
    _u: User = Depends(get_current_user),
):
    ds = svc.get_dataset(db, dataset_id)
    if not ds:
        raise HTTPException(status_code=404, detail="Dataset not found")
    version = svc.create_version(db, ds, file, change_log)
    return ResponseModel(data=DatasetVersionOut.model_validate(version).model_dump())


@router.get("/{dataset_id}/versions")
def list_versions(dataset_id: int, db: Session = Depends(get_db), _u: User = Depends(get_current_user)):
    versions = svc.list_versions(db, dataset_id)
    return ResponseModel(data=[DatasetVersionOut.model_validate(v).model_dump() for v in versions])


@router.post("/{dataset_id}/versions/{version}/rollback")
def rollback_version(
    dataset_id: int, version: int,
    db: Session = Depends(get_db), _u: User = Depends(get_current_user),
):
    ds = svc.get_dataset(db, dataset_id)
    if not ds:
        raise HTTPException(status_code=404, detail="Dataset not found")
    result = svc.rollback_version(db, ds, version)
    if not result:
        raise HTTPException(status_code=404, detail="Version not found")
    return ResponseModel(data=DatasetVersionOut.model_validate(result).model_dump())


@router.get("/{dataset_id}/preview")
def preview_dataset(
    dataset_id: int, lines: int = 20,
    db: Session = Depends(get_db), _u: User = Depends(get_current_user),
):
    content = svc.preview_dataset(db, dataset_id, lines)
    return ResponseModel(data={"content": content})
