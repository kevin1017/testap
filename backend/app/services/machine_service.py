import random
from datetime import datetime, timedelta, timezone

from sqlalchemy.orm import Session

from app.models.models import Machine, MachineMetric


def list_machines(
    db: Session, page: int = 1, page_size: int = 20,
    status: str | None = None, name: str | None = None,
) -> tuple[list[Machine], int]:
    q = db.query(Machine)
    if status:
        q = q.filter(Machine.status == status)
    if name:
        q = q.filter(Machine.name.ilike(f"%{name}%"))
    total = q.count()
    items = q.order_by(Machine.id.desc()).offset((page - 1) * page_size).limit(page_size).all()
    return items, total


def get_machine(db: Session, machine_id: int) -> Machine | None:
    return db.query(Machine).filter(Machine.id == machine_id).first()


def create_machine(db: Session, **kwargs) -> Machine:
    m = Machine(**kwargs)
    db.add(m)
    db.commit()
    db.refresh(m)
    return m


def update_machine(db: Session, machine: Machine, **kwargs) -> Machine:
    for k, v in kwargs.items():
        if v is not None:
            setattr(machine, k, v)
    db.commit()
    db.refresh(machine)
    return machine


def delete_machine(db: Session, machine: Machine) -> None:
    db.delete(machine)
    db.commit()


def update_status(db: Session, machine: Machine, status: str) -> Machine:
    machine.status = status
    db.commit()
    db.refresh(machine)
    return machine


def update_tags(db: Session, machine: Machine, tags: list[str]) -> Machine:
    machine.tags = tags
    db.commit()
    db.refresh(machine)
    return machine


def report_metric(db: Session, machine_id: int, **kwargs) -> MachineMetric:
    metric = MachineMetric(machine_id=machine_id, **kwargs)
    db.add(metric)
    db.commit()
    db.refresh(metric)
    return metric


def get_metrics(
    db: Session, machine_id: int, duration: str = "1h"
) -> list[MachineMetric]:
    duration_map = {"1h": 1, "6h": 6, "24h": 24, "7d": 168}
    hours = duration_map.get(duration, 1)
    since = datetime.now(timezone.utc) - timedelta(hours=hours)
    metrics = (
        db.query(MachineMetric)
        .filter(MachineMetric.machine_id == machine_id, MachineMetric.recorded_at >= since)
        .order_by(MachineMetric.recorded_at.asc())
        .all()
    )
    if not metrics:
        metrics = _generate_mock_metrics(machine_id, hours)
    return metrics


def _generate_mock_metrics(machine_id: int, hours: int) -> list[MachineMetric]:
    now = datetime.now(timezone.utc)
    points = min(hours * 6, 100)  # ~10min intervals, cap at 100
    result = []
    for i in range(points):
        t = now - timedelta(hours=hours) + timedelta(hours=hours * i / points)
        result.append(
            MachineMetric(
                id=-(i + 1),
                machine_id=machine_id,
                cpu_usage=round(random.uniform(10, 90), 1),
                memory_usage=round(random.uniform(20, 80), 1),
                gpu_usage=round(random.uniform(0, 95), 1),
                io_read=round(random.uniform(0, 500), 1),
                io_write=round(random.uniform(0, 300), 1),
                net_in=round(random.uniform(0, 1000), 1),
                net_out=round(random.uniform(0, 800), 1),
                recorded_at=t,
            )
        )
    return result
