import os
import shutil

from fastapi import UploadFile
from sqlalchemy.orm import Session

from app.core.config import settings
from app.models.models import Dataset, DatasetVersion


def list_datasets(
    db: Session, page: int = 1, page_size: int = 20, name: str | None = None, type_: str | None = None
) -> tuple[list[Dataset], int]:
    q = db.query(Dataset)
    if name:
        q = q.filter(Dataset.name.ilike(f"%{name}%"))
    if type_:
        q = q.filter(Dataset.type == type_)
    total = q.count()
    items = q.order_by(Dataset.id.desc()).offset((page - 1) * page_size).limit(page_size).all()
    return items, total


def get_dataset(db: Session, dataset_id: int) -> Dataset | None:
    return db.query(Dataset).filter(Dataset.id == dataset_id).first()


def create_dataset(db: Session, name: str, type_: str, user_id: int) -> Dataset:
    ds = Dataset(name=name, type=type_, created_by=user_id)
    db.add(ds)
    db.commit()
    db.refresh(ds)
    return ds


def update_dataset(db: Session, dataset: Dataset, name: str | None, type_: str | None) -> Dataset:
    if name is not None:
        dataset.name = name
    if type_ is not None:
        dataset.type = type_
    db.commit()
    db.refresh(dataset)
    return dataset


def delete_dataset(db: Session, dataset: Dataset) -> None:
    storage_dir = os.path.join(settings.STORAGE_DIR, "datasets", str(dataset.id))
    if os.path.exists(storage_dir):
        shutil.rmtree(storage_dir)
    db.delete(dataset)
    db.commit()


def create_version(
    db: Session, dataset: Dataset, file: UploadFile, change_log: str
) -> DatasetVersion:
    latest = (
        db.query(DatasetVersion)
        .filter(DatasetVersion.dataset_id == dataset.id)
        .order_by(DatasetVersion.version.desc())
        .first()
    )
    next_version = (latest.version + 1) if latest else 1
    version_dir = os.path.join(
        settings.STORAGE_DIR, "datasets", str(dataset.id), f"v{next_version}"
    )
    os.makedirs(version_dir, exist_ok=True)
    # Sanitize filename to prevent path traversal attacks
    safe_filename = os.path.basename(file.filename or "data").lstrip(".")
    if not safe_filename:
        safe_filename = "data"
    file_path = os.path.join(version_dir, safe_filename)
    with open(file_path, "wb") as f:
        content = file.file.read()
        f.write(content)

    dataset.size = len(content)
    dv = DatasetVersion(
        dataset_id=dataset.id,
        version=next_version,
        content_path=file_path,
        change_log=change_log,
    )
    db.add(dv)
    db.commit()
    db.refresh(dv)
    return dv


def list_versions(db: Session, dataset_id: int) -> list[DatasetVersion]:
    return (
        db.query(DatasetVersion)
        .filter(DatasetVersion.dataset_id == dataset_id)
        .order_by(DatasetVersion.version.desc())
        .all()
    )


def rollback_version(db: Session, dataset: Dataset, target_version: int) -> DatasetVersion | None:
    version = (
        db.query(DatasetVersion)
        .filter(DatasetVersion.dataset_id == dataset.id, DatasetVersion.version == target_version)
        .first()
    )
    if not version:
        return None
    # Create a new version pointing to the same content
    return create_version_from_path(db, dataset, version.content_path, f"Rollback to v{target_version}")


def create_version_from_path(
    db: Session, dataset: Dataset, source_path: str, change_log: str
) -> DatasetVersion:
    latest = (
        db.query(DatasetVersion)
        .filter(DatasetVersion.dataset_id == dataset.id)
        .order_by(DatasetVersion.version.desc())
        .first()
    )
    next_version = (latest.version + 1) if latest else 1
    version_dir = os.path.join(
        settings.STORAGE_DIR, "datasets", str(dataset.id), f"v{next_version}"
    )
    os.makedirs(version_dir, exist_ok=True)
    dest_path = os.path.join(version_dir, os.path.basename(source_path))
    if os.path.exists(source_path):
        shutil.copy2(source_path, dest_path)

    dv = DatasetVersion(
        dataset_id=dataset.id,
        version=next_version,
        content_path=dest_path,
        change_log=change_log,
    )
    db.add(dv)
    db.commit()
    db.refresh(dv)
    return dv


def preview_dataset(db: Session, dataset_id: int, lines: int = 20) -> str:
    latest = (
        db.query(DatasetVersion)
        .filter(DatasetVersion.dataset_id == dataset_id)
        .order_by(DatasetVersion.version.desc())
        .first()
    )
    if not latest or not os.path.exists(latest.content_path):
        return ""
    try:
        with open(latest.content_path, "r", errors="replace") as f:
            return "".join(f.readlines()[:lines])
    except Exception:
        return "(binary file)"
