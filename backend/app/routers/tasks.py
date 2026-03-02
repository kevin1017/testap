import asyncio
import os

from fastapi import APIRouter, Depends, HTTPException, WebSocket, WebSocketDisconnect
from sqlalchemy.orm import Session

from app.core.deps import get_current_user, get_db
from app.database import SessionLocal
from app.models.models import User
from app.schemas.schemas import PaginatedData, ResponseModel, TaskOut
from app.services import task_service as svc

router = APIRouter(prefix="/api/v1/tasks", tags=["tasks"])


@router.get("")
def list_tasks(
    page: int = 1, page_size: int = 20,
    pipeline_id: int | None = None, machine_id: int | None = None,
    status: str | None = None,
    date_from: str | None = None, date_to: str | None = None,
    db: Session = Depends(get_db), _u: User = Depends(get_current_user),
):
    items, total = svc.list_tasks(db, page, page_size, pipeline_id, machine_id, status, date_from, date_to)
    return ResponseModel(
        data=PaginatedData(
            items=[TaskOut.model_validate(i).model_dump() for i in items],
            total=total, page=page, page_size=page_size,
        ).model_dump()
    )


@router.get("/{task_id}")
def get_task(task_id: int, db: Session = Depends(get_db), _u: User = Depends(get_current_user)):
    task = svc.get_task(db, task_id)
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    return ResponseModel(data=TaskOut.model_validate(task).model_dump())


@router.post("/{task_id}/stop")
def stop_task(task_id: int, db: Session = Depends(get_db), _u: User = Depends(get_current_user)):
    task = svc.get_task(db, task_id)
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    if task.status not in ("pending", "running"):
        raise HTTPException(status_code=400, detail="Task is not running")
    task = svc.stop_task(db, task)
    return ResponseModel(data=TaskOut.model_validate(task).model_dump())


@router.get("/{task_id}/logs")
def get_logs(
    task_id: int, page: int = 1, page_size: int = 50,
    db: Session = Depends(get_db), _u: User = Depends(get_current_user),
):
    task = svc.get_task(db, task_id)
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    lines, total = svc.get_task_logs(task, page, page_size)
    return ResponseModel(
        data=PaginatedData(
            items=lines, total=total, page=page, page_size=page_size,
        ).model_dump()
    )


# WebSocket endpoint is registered separately in main.py
ws_router = APIRouter()


@ws_router.websocket("/ws/tasks/{task_id}/logs")
async def task_logs_ws(websocket: WebSocket, task_id: int):
    await websocket.accept()
    db = SessionLocal()
    try:
        task = svc.get_task(db, task_id)
        if not task:
            await websocket.send_json({"type": "error", "message": "Task not found"})
            await websocket.close()
            return

        log_path = task.log_path
        if not log_path:
            await websocket.send_json({"type": "error", "message": "No log file"})
            await websocket.close()
            return

        # Send history
        if os.path.exists(log_path):
            with open(log_path, "r") as f:
                history = f.read()
            if history:
                await websocket.send_json({"type": "history", "data": history})

        # Tail mode
        last_pos = os.path.getsize(log_path) if os.path.exists(log_path) else 0
        while True:
            await asyncio.sleep(0.5)
            db.refresh(task)

            if os.path.exists(log_path):
                current_size = os.path.getsize(log_path)
                if current_size > last_pos:
                    with open(log_path, "r") as f:
                        f.seek(last_pos)
                        new_data = f.read()
                    if new_data:
                        await websocket.send_json({"type": "log", "data": new_data})
                    last_pos = current_size

            if task.status in ("success", "failed", "stopped"):
                await websocket.send_json({"type": "status_change", "status": task.status})
                break

    except WebSocketDisconnect:
        pass
    finally:
        db.close()
