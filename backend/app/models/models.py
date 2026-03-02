from datetime import datetime, timezone

from sqlalchemy import (
    JSON,
    Column,
    DateTime,
    Float,
    ForeignKey,
    Integer,
    String,
    Text,
    UniqueConstraint,
)
from sqlalchemy.orm import relationship

from app.database import Base


def utcnow():
    return datetime.now(timezone.utc)


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(64), unique=True, nullable=False, index=True)
    password_hash = Column(String(128), nullable=False)
    role = Column(String(16), nullable=False, default="user")  # admin/user/readonly
    created_at = Column(DateTime, default=utcnow)

    datasets = relationship("Dataset", back_populates="creator")
    pipelines = relationship("Pipeline", back_populates="creator")


class Dataset(Base):
    __tablename__ = "datasets"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(128), nullable=False)
    type = Column(String(16), nullable=False)  # text/image/audio
    size = Column(Integer, default=0)
    created_at = Column(DateTime, default=utcnow)
    updated_at = Column(DateTime, default=utcnow, onupdate=utcnow)
    created_by = Column(Integer, ForeignKey("users.id"))

    creator = relationship("User", back_populates="datasets")
    versions = relationship(
        "DatasetVersion", back_populates="dataset", cascade="all, delete-orphan"
    )


class DatasetVersion(Base):
    __tablename__ = "dataset_versions"

    id = Column(Integer, primary_key=True, index=True)
    dataset_id = Column(Integer, ForeignKey("datasets.id", ondelete="CASCADE"), nullable=False)
    version = Column(Integer, nullable=False)
    content_path = Column(String(256), nullable=False)
    created_at = Column(DateTime, default=utcnow)
    change_log = Column(Text, default="")

    dataset = relationship("Dataset", back_populates="versions")


class Machine(Base):
    __tablename__ = "machines"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(128), unique=True, nullable=False, index=True)
    ip = Column(String(45), nullable=False)
    port = Column(Integer, default=22)
    status = Column(String(16), default="offline")  # online/offline
    tags = Column(JSON, default=list)
    cpu_cores = Column(Integer, default=0)
    memory_gb = Column(Float, default=0)
    gpu_model = Column(String(64), default="")
    mount_path = Column(String(256), default="")
    env_vars = Column(JSON, default=dict)
    created_at = Column(DateTime, default=utcnow)

    metrics = relationship(
        "MachineMetric", back_populates="machine", cascade="all, delete-orphan"
    )
    tasks = relationship("Task", back_populates="machine")


class MachineMetric(Base):
    __tablename__ = "machine_metrics"

    id = Column(Integer, primary_key=True, index=True)
    machine_id = Column(
        Integer, ForeignKey("machines.id", ondelete="CASCADE"), nullable=False
    )
    cpu_usage = Column(Float, default=0)
    memory_usage = Column(Float, default=0)
    gpu_usage = Column(Float, default=0)
    io_read = Column(Float, default=0)
    io_write = Column(Float, default=0)
    net_in = Column(Float, default=0)
    net_out = Column(Float, default=0)
    recorded_at = Column(DateTime, default=utcnow)

    machine = relationship("Machine", back_populates="metrics")


class Pipeline(Base):
    __tablename__ = "pipelines"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(128), nullable=False)
    description = Column(Text, default="")
    cron_expr = Column(String(64), default="")
    retry_count = Column(Integer, default=0)
    status = Column(String(16), default="active")  # active/inactive
    created_at = Column(DateTime, default=utcnow)
    updated_at = Column(DateTime, default=utcnow, onupdate=utcnow)
    created_by = Column(Integer, ForeignKey("users.id"))

    creator = relationship("User", back_populates="pipelines")
    nodes = relationship(
        "PipelineNode", back_populates="pipeline", cascade="all, delete-orphan"
    )
    edges = relationship(
        "NodeEdge", back_populates="pipeline", cascade="all, delete-orphan"
    )
    tasks = relationship("Task", back_populates="pipeline")
    reports = relationship("Report", back_populates="pipeline")


class PipelineNode(Base):
    __tablename__ = "pipeline_nodes"

    id = Column(Integer, primary_key=True, index=True)
    pipeline_id = Column(
        Integer, ForeignKey("pipelines.id", ondelete="CASCADE"), nullable=False
    )
    node_type = Column(String(32), nullable=False)
    name = Column(String(128), nullable=False)
    config = Column(JSON, default=dict)
    script = Column(Text, default="")
    position_x = Column(Float, default=0)
    position_y = Column(Float, default=0)
    order_index = Column(Integer, default=0)

    pipeline = relationship("Pipeline", back_populates="nodes")


class NodeEdge(Base):
    __tablename__ = "node_edges"

    id = Column(Integer, primary_key=True, index=True)
    pipeline_id = Column(
        Integer, ForeignKey("pipelines.id", ondelete="CASCADE"), nullable=False
    )
    source_node_id = Column(
        Integer, ForeignKey("pipeline_nodes.id", ondelete="CASCADE"), nullable=False
    )
    target_node_id = Column(
        Integer, ForeignKey("pipeline_nodes.id", ondelete="CASCADE"), nullable=False
    )
    condition = Column(String(256), default="")

    pipeline = relationship("Pipeline", back_populates="edges")
    source_node = relationship("PipelineNode", foreign_keys=[source_node_id])
    target_node = relationship("PipelineNode", foreign_keys=[target_node_id])


class Task(Base):
    __tablename__ = "tasks"

    id = Column(Integer, primary_key=True, index=True)
    pipeline_id = Column(Integer, ForeignKey("pipelines.id"), nullable=False)
    machine_id = Column(Integer, ForeignKey("machines.id"), nullable=True)
    status = Column(String(16), default="pending")  # pending/running/success/failed/stopped
    started_at = Column(DateTime, nullable=True)
    finished_at = Column(DateTime, nullable=True)
    log_path = Column(String(256), default="")
    error_message = Column(Text, default="")

    pipeline = relationship("Pipeline", back_populates="tasks")
    machine = relationship("Machine", back_populates="tasks")
    report = relationship("Report", back_populates="task", uselist=False)


class Report(Base):
    __tablename__ = "reports"

    id = Column(Integer, primary_key=True, index=True)
    task_id = Column(Integer, ForeignKey("tasks.id"), unique=True, nullable=False)
    pipeline_id = Column(Integer, ForeignKey("pipelines.id"), nullable=False)
    total_cases = Column(Integer, default=0)
    passed_cases = Column(Integer, default=0)
    failed_cases = Column(Integer, default=0)
    duration_seconds = Column(Float, default=0)
    html_path = Column(String(256), default="")
    pdf_path = Column(String(256), default="")
    created_at = Column(DateTime, default=utcnow)

    task = relationship("Task", back_populates="report")
    pipeline = relationship("Pipeline", back_populates="reports")
