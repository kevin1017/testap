import asyncio
import os
import random

from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import settings
from app.core.scheduler import scheduler
from app.database import Base, SessionLocal, engine
from app.routers import auth, dashboard, datasets, machines, pipelines, reports, tasks
from app.schemas.schemas import ResponseModel
from app.services.auth_service import ensure_default_admin

app = FastAPI(title="Enterprise Test Platform", version="0.1.0")

# CORS – In production, replace with specific allowed origins
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:5173", "http://127.0.0.1:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# REST routers
app.include_router(auth.router)
app.include_router(dashboard.router)
app.include_router(datasets.router)
app.include_router(machines.router)
app.include_router(pipelines.router)
app.include_router(tasks.router)
app.include_router(reports.router)

# WebSocket routers
app.include_router(tasks.ws_router)


@app.websocket("/ws/machines/{machine_id}/metrics")
async def machine_metrics_ws(websocket: WebSocket, machine_id: int):
    await websocket.accept()
    db = SessionLocal()
    try:
        from app.models.models import Machine
        machine = db.query(Machine).filter(Machine.id == machine_id).first()
        if not machine:
            await websocket.send_json({"type": "error", "message": "Machine not found"})
            await websocket.close()
            return

        while True:
            await asyncio.sleep(2)
            metric = {
                "type": "metric",
                "data": {
                    "cpu_usage": round(random.uniform(10, 90), 1),
                    "memory_usage": round(random.uniform(20, 80), 1),
                    "gpu_usage": round(random.uniform(0, 95), 1),
                    "io_read": round(random.uniform(0, 500), 1),
                    "io_write": round(random.uniform(0, 300), 1),
                    "net_in": round(random.uniform(0, 1000), 1),
                    "net_out": round(random.uniform(0, 800), 1),
                },
            }
            await websocket.send_json(metric)
    except WebSocketDisconnect:
        pass
    finally:
        db.close()


@app.get("/health")
def health():
    return ResponseModel(data={"status": "healthy"})


@app.on_event("startup")
def startup():
    # 1. Create database tables
    Base.metadata.create_all(bind=engine)

    # 2. Create default admin account
    db = SessionLocal()
    try:
        ensure_default_admin(db, settings.DEFAULT_ADMIN_USERNAME, settings.DEFAULT_ADMIN_PASSWORD)
    finally:
        db.close()

    # 3. Start APScheduler
    scheduler.start()

    # Register active pipelines with cron
    db = SessionLocal()
    try:
        from app.models.models import Pipeline
        from app.routers.pipelines import _schedule_pipeline

        pipelines_list = (
            db.query(Pipeline)
            .filter(Pipeline.status == "active", Pipeline.cron_expr != "")
            .all()
        )
        for p in pipelines_list:
            if p.cron_expr:
                try:
                    _schedule_pipeline(p.id, p.cron_expr)
                except Exception:
                    pass
    finally:
        db.close()

    # 4. Create storage directories
    for subdir in ["datasets", "logs", "reports"]:
        os.makedirs(os.path.join(settings.STORAGE_DIR, subdir), exist_ok=True)


@app.on_event("shutdown")
def shutdown():
    scheduler.shutdown(wait=False)
