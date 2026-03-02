import logging
import os
import subprocess
import threading
from datetime import datetime, timezone

from sqlalchemy.orm import Session

from app.core.config import settings
from app.database import SessionLocal
from app.models.models import Pipeline, PipelineNode, Task

logger = logging.getLogger(__name__)

# In-memory store for running processes
task_processes: dict[int, subprocess.Popen] = {}

# Maximum time (seconds) a single node subprocess can run before being killed
NODE_EXECUTION_TIMEOUT = 3600  # 1 hour


def list_tasks(
    db: Session, page: int = 1, page_size: int = 20,
    pipeline_id: int | None = None, machine_id: int | None = None,
    status: str | None = None, date_from: str | None = None, date_to: str | None = None,
) -> tuple[list[Task], int]:
    q = db.query(Task)
    if pipeline_id:
        q = q.filter(Task.pipeline_id == pipeline_id)
    if machine_id:
        q = q.filter(Task.machine_id == machine_id)
    if status:
        q = q.filter(Task.status == status)
    if date_from:
        q = q.filter(Task.started_at >= date_from)
    if date_to:
        q = q.filter(Task.started_at <= date_to)
    total = q.count()
    items = q.order_by(Task.id.desc()).offset((page - 1) * page_size).limit(page_size).all()
    return items, total


def get_task(db: Session, task_id: int) -> Task | None:
    return db.query(Task).filter(Task.id == task_id).first()


def create_task(db: Session, pipeline_id: int, machine_id: int | None = None) -> Task:
    log_dir = os.path.join(settings.STORAGE_DIR, "logs")
    os.makedirs(log_dir, exist_ok=True)
    task = Task(pipeline_id=pipeline_id, machine_id=machine_id, status="pending")
    db.add(task)
    db.commit()
    db.refresh(task)
    task.log_path = os.path.join(log_dir, f"{task.id}.log")
    db.commit()
    db.refresh(task)
    return task


def run_task_async(task_id: int) -> None:
    thread = threading.Thread(target=_execute_task, args=(task_id,), daemon=True)
    thread.start()


def _execute_task(task_id: int) -> None:
    db = SessionLocal()
    try:
        task = db.query(Task).filter(Task.id == task_id).first()
        if not task:
            return

        task.status = "running"
        task.started_at = datetime.now(timezone.utc)
        db.commit()

        pipeline = db.query(Pipeline).filter(Pipeline.id == task.pipeline_id).first()
        if not pipeline:
            task.status = "failed"
            task.error_message = "Pipeline not found"
            task.finished_at = datetime.now(timezone.utc)
            db.commit()
            return

        nodes = (
            db.query(PipelineNode)
            .filter(PipelineNode.pipeline_id == pipeline.id)
            .order_by(PipelineNode.order_index)
            .all()
        )

        log_path = task.log_path or os.path.join(settings.STORAGE_DIR, "logs", f"{task.id}.log")
        os.makedirs(os.path.dirname(log_path), exist_ok=True)

        success = True
        error_msg = ""

        with open(log_path, "w") as log_file:
            log_file.write(f"[{datetime.now(timezone.utc).isoformat()}] Task {task_id} started\n")
            log_file.flush()

            if not nodes:
                log_file.write(f"[{datetime.now(timezone.utc).isoformat()}] No nodes to execute, task completed.\n")
                log_file.flush()
            else:
                for node in nodes:
                    if task_id not in task_processes and task.status == "stopped":
                        log_file.write(f"[{datetime.now(timezone.utc).isoformat()}] Task stopped by user\n")
                        success = False
                        error_msg = "Stopped by user"
                        break

                    script = node.script.strip()
                    if not script:
                        log_file.write(
                            f"[{datetime.now(timezone.utc).isoformat()}] Node '{node.name}': no script, skipping\n"
                        )
                        log_file.flush()
                        continue

                    log_file.write(
                        f"[{datetime.now(timezone.utc).isoformat()}] Executing node '{node.name}'\n"
                    )
                    log_file.flush()

                    try:
                        proc = subprocess.Popen(
                            ["bash", "-c", script],
                            stdout=subprocess.PIPE,
                            stderr=subprocess.STDOUT,
                            text=True,
                        )
                        task_processes[task_id] = proc

                        for line in proc.stdout:
                            log_file.write(line)
                            log_file.flush()

                        try:
                            proc.wait(timeout=NODE_EXECUTION_TIMEOUT)
                        except subprocess.TimeoutExpired:
                            proc.kill()
                            proc.wait()
                            error_msg = f"Node '{node.name}' timed out after {NODE_EXECUTION_TIMEOUT}s"
                            log_file.write(
                                f"[{datetime.now(timezone.utc).isoformat()}] {error_msg}\n"
                            )
                            logger.warning("Task %d node '%s' killed due to timeout", task_id, node.name)
                            success = False
                            break
                        finally:
                            task_processes.pop(task_id, None)

                        if proc.returncode != 0:
                            error_msg = f"Node '{node.name}' exited with code {proc.returncode}"
                            log_file.write(
                                f"[{datetime.now(timezone.utc).isoformat()}] {error_msg}\n"
                            )
                            success = False
                            break
                        else:
                            log_file.write(
                                f"[{datetime.now(timezone.utc).isoformat()}] Node '{node.name}' completed successfully\n"
                            )
                            log_file.flush()
                    except Exception as e:
                        error_msg = f"Node '{node.name}' error: {str(e)}"
                        log_file.write(
                            f"[{datetime.now(timezone.utc).isoformat()}] {error_msg}\n"
                        )
                        logger.exception("Task %d node '%s' raised an exception", task_id, node.name)
                        success = False
                        break

            log_file.write(
                f"[{datetime.now(timezone.utc).isoformat()}] Task {task_id} finished: {'success' if success else 'failed'}\n"
            )

        # Reload task to check if it was stopped
        db.refresh(task)
        if task.status != "stopped":
            task.status = "success" if success else "failed"
        task.error_message = error_msg
        task.finished_at = datetime.now(timezone.utc)
        db.commit()

        # Generate report
        from app.services.report_service import generate_report
        generate_report(db, task)
    finally:
        db.close()


def stop_task(db: Session, task: Task) -> Task:
    proc = task_processes.pop(task.id, None)
    if proc:
        proc.kill()
        try:
            proc.wait(timeout=10)
        except subprocess.TimeoutExpired:
            logger.warning("Task %d process did not terminate after kill, forcing", task.id)
    task.status = "stopped"
    task.finished_at = datetime.now(timezone.utc)
    db.commit()
    db.refresh(task)
    return task


def get_task_logs(task: Task, page: int = 1, page_size: int = 50) -> tuple[list[str], int]:
    if not task.log_path or not os.path.exists(task.log_path):
        return [], 0
    with open(task.log_path, "r") as f:
        all_lines = f.readlines()
    total = len(all_lines)
    start = (page - 1) * page_size
    end = start + page_size
    return all_lines[start:end], total
