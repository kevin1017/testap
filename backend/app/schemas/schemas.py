from datetime import datetime
from typing import Any

from pydantic import BaseModel, ConfigDict


# ── Generic response ──────────────────────────────────────────────


class ResponseModel(BaseModel):
    code: int = 0
    message: str = "success"
    data: Any = None


class PaginatedData(BaseModel):
    items: list[Any] = []
    total: int = 0
    page: int = 1
    page_size: int = 20


# ── Auth ──────────────────────────────────────────────────────────


class LoginRequest(BaseModel):
    username: str
    password: str


class RegisterRequest(BaseModel):
    username: str
    password: str
    role: str = "user"


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"


class UserOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    username: str
    role: str
    created_at: datetime | None = None


# ── Dataset ───────────────────────────────────────────────────────


class DatasetCreate(BaseModel):
    name: str
    type: str = "text"


class DatasetUpdate(BaseModel):
    name: str | None = None
    type: str | None = None


class DatasetOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    name: str
    type: str
    size: int
    created_at: datetime | None = None
    updated_at: datetime | None = None
    created_by: int | None = None


class DatasetVersionCreate(BaseModel):
    change_log: str = ""


class DatasetVersionOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    dataset_id: int
    version: int
    content_path: str
    created_at: datetime | None = None
    change_log: str


# ── Machine ───────────────────────────────────────────────────────


class MachineCreate(BaseModel):
    name: str
    ip: str
    port: int = 22
    tags: list[str] = []
    cpu_cores: int = 0
    memory_gb: float = 0
    gpu_model: str = ""
    mount_path: str = ""
    env_vars: dict[str, str] = {}


class MachineUpdate(BaseModel):
    name: str | None = None
    ip: str | None = None
    port: int | None = None
    cpu_cores: int | None = None
    memory_gb: float | None = None
    gpu_model: str | None = None
    mount_path: str | None = None
    env_vars: dict[str, str] | None = None


class MachineOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    name: str
    ip: str
    port: int
    status: str
    tags: list[str] | None = []
    cpu_cores: int
    memory_gb: float
    gpu_model: str
    mount_path: str
    env_vars: dict | None = {}
    created_at: datetime | None = None


class MachineStatusUpdate(BaseModel):
    status: str  # online / offline


class MachineTagsUpdate(BaseModel):
    tags: list[str]


class MetricCreate(BaseModel):
    cpu_usage: float = 0
    memory_usage: float = 0
    gpu_usage: float = 0
    io_read: float = 0
    io_write: float = 0
    net_in: float = 0
    net_out: float = 0


class MetricOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    machine_id: int
    cpu_usage: float
    memory_usage: float
    gpu_usage: float
    io_read: float
    io_write: float
    net_in: float
    net_out: float
    recorded_at: datetime | None = None


# ── Pipeline ──────────────────────────────────────────────────────


class PipelineCreate(BaseModel):
    name: str
    description: str = ""
    cron_expr: str = ""
    retry_count: int = 0


class PipelineUpdate(BaseModel):
    name: str | None = None
    description: str | None = None
    status: str | None = None
    retry_count: int | None = None


class NodeSchema(BaseModel):
    id: int | None = None
    node_type: str
    name: str
    config: dict = {}
    script: str = ""
    position_x: float = 0
    position_y: float = 0
    order_index: int = 0


class EdgeSchema(BaseModel):
    source_node_id: int
    target_node_id: int
    condition: str = ""


class PipelineNodesUpdate(BaseModel):
    nodes: list[NodeSchema] = []
    edges: list[EdgeSchema] = []


class CronUpdate(BaseModel):
    cron_expr: str
    status: str | None = None


class PipelineNodeOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    pipeline_id: int
    node_type: str
    name: str
    config: dict | None = {}
    script: str
    position_x: float
    position_y: float
    order_index: int


class NodeEdgeOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    pipeline_id: int
    source_node_id: int
    target_node_id: int
    condition: str


class PipelineOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    name: str
    description: str
    cron_expr: str
    retry_count: int
    status: str
    created_at: datetime | None = None
    updated_at: datetime | None = None
    created_by: int | None = None
    nodes: list[PipelineNodeOut] = []
    edges: list[NodeEdgeOut] = []


class PipelineListOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    name: str
    description: str
    cron_expr: str
    retry_count: int
    status: str
    created_at: datetime | None = None
    updated_at: datetime | None = None
    created_by: int | None = None


class PipelineRunRequest(BaseModel):
    machine_id: int | None = None


# ── Task ──────────────────────────────────────────────────────────


class TaskOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    pipeline_id: int
    machine_id: int | None = None
    status: str
    started_at: datetime | None = None
    finished_at: datetime | None = None
    log_path: str
    error_message: str


# ── Report ────────────────────────────────────────────────────────


class ReportOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    task_id: int
    pipeline_id: int
    total_cases: int
    passed_cases: int
    failed_cases: int
    duration_seconds: float
    html_path: str
    pdf_path: str
    created_at: datetime | None = None


class ReportStatItem(BaseModel):
    date: str
    total: int
    passed: int
    failed: int
    pass_rate: float
