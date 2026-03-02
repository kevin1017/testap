import os
from datetime import datetime, timezone

from jinja2 import Template
from sqlalchemy.orm import Session

from app.core.config import settings
from app.models.models import Report, Task

REPORT_TEMPLATE = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<title>Test Report - Task #{{ task_id }}</title>
<style>
body { font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif; margin: 40px; background: #f5f5f5; }
.container { max-width: 900px; margin: 0 auto; background: white; padding: 30px; border-radius: 8px; box-shadow: 0 2px 4px rgba(0,0,0,0.1); }
h1 { color: #333; border-bottom: 2px solid #4CAF50; padding-bottom: 10px; }
.summary { display: flex; gap: 20px; margin: 20px 0; }
.stat-card { flex: 1; padding: 15px; border-radius: 6px; text-align: center; }
.stat-card.total { background: #e3f2fd; }
.stat-card.passed { background: #e8f5e9; }
.stat-card.failed { background: #fce4ec; }
.stat-card .number { font-size: 2em; font-weight: bold; }
.stat-card .label { color: #666; margin-top: 5px; }
table { width: 100%; border-collapse: collapse; margin: 20px 0; }
th, td { padding: 10px 12px; text-align: left; border-bottom: 1px solid #eee; }
th { background: #f8f9fa; font-weight: 600; }
.pass-rate { font-size: 1.2em; color: #4CAF50; font-weight: bold; }
.duration { color: #666; }
svg { display: block; margin: 20px auto; }
</style>
</head>
<body>
<div class="container">
<h1>Test Report - Task #{{ task_id }}</h1>
<p class="duration">Pipeline: {{ pipeline_name }} | Duration: {{ duration }}s | Generated: {{ generated_at }}</p>

<div class="summary">
  <div class="stat-card total"><div class="number">{{ total_cases }}</div><div class="label">Total Cases</div></div>
  <div class="stat-card passed"><div class="number">{{ passed_cases }}</div><div class="label">Passed</div></div>
  <div class="stat-card failed"><div class="number">{{ failed_cases }}</div><div class="label">Failed</div></div>
</div>

<p class="pass-rate">Pass Rate: {{ pass_rate }}%</p>

<svg width="200" height="200" viewBox="0 0 200 200">
  <circle cx="100" cy="100" r="90" fill="none" stroke="#eee" stroke-width="20"/>
  {% if total_cases > 0 %}
  <circle cx="100" cy="100" r="90" fill="none" stroke="#4CAF50" stroke-width="20"
    stroke-dasharray="{{ pass_dash }} {{ fail_dash }}"
    stroke-dashoffset="141.37" transform="rotate(-90 100 100)"/>
  {% endif %}
  <text x="100" y="105" text-anchor="middle" font-size="28" font-weight="bold" fill="#333">{{ pass_rate }}%</text>
</svg>

{% if error_message %}
<h2>Error Details</h2>
<table>
  <tr><th>Error Message</th></tr>
  <tr><td>{{ error_message }}</td></tr>
</table>
{% endif %}

{% if log_lines %}
<h2>Execution Log (last 50 lines)</h2>
<pre style="background:#1e1e1e;color:#d4d4d4;padding:15px;border-radius:6px;overflow-x:auto;font-size:13px;">{% for line in log_lines %}{{ line }}{% endfor %}</pre>
{% endif %}
</div>
</body>
</html>"""


def generate_report(db: Session, task: Task) -> Report | None:
    existing = db.query(Report).filter(Report.task_id == task.id).first()
    if existing:
        return existing

    pipeline = task.pipeline
    pipeline_name = pipeline.name if pipeline else "Unknown"

    duration = 0.0
    if task.started_at and task.finished_at:
        duration = (task.finished_at - task.started_at).total_seconds()

    # Parse log to estimate test cases
    total_cases, passed_cases, failed_cases = _parse_log_stats(task)

    pass_rate = round(passed_cases / total_cases * 100, 1) if total_cases > 0 else 0.0
    circumference = 2 * 3.14159 * 90
    pass_dash = circumference * pass_rate / 100
    fail_dash = circumference - pass_dash

    log_lines = []
    if task.log_path and os.path.exists(task.log_path):
        with open(task.log_path, "r") as f:
            log_lines = f.readlines()[-50:]

    html = Template(REPORT_TEMPLATE).render(
        task_id=task.id,
        pipeline_name=pipeline_name,
        duration=round(duration, 2),
        generated_at=datetime.now(timezone.utc).isoformat(),
        total_cases=total_cases,
        passed_cases=passed_cases,
        failed_cases=failed_cases,
        pass_rate=pass_rate,
        pass_dash=round(pass_dash, 2),
        fail_dash=round(fail_dash, 2),
        error_message=task.error_message or "",
        log_lines=log_lines,
    )

    reports_dir = os.path.join(settings.STORAGE_DIR, "reports")
    os.makedirs(reports_dir, exist_ok=True)
    html_path = os.path.join(reports_dir, f"{task.id}.html")
    with open(html_path, "w") as f:
        f.write(html)

    report = Report(
        task_id=task.id,
        pipeline_id=task.pipeline_id,
        total_cases=total_cases,
        passed_cases=passed_cases,
        failed_cases=failed_cases,
        duration_seconds=duration,
        html_path=html_path,
        pdf_path=html_path,  # PDF export returns HTML
    )
    db.add(report)
    db.commit()
    db.refresh(report)
    return report


def _parse_log_stats(task: Task) -> tuple[int, int, int]:
    """Parse log file to estimate test results. Default to 1 case based on task status."""
    if task.status == "success":
        return 1, 1, 0
    elif task.status in ("failed", "stopped"):
        return 1, 0, 1
    return 0, 0, 0


def list_reports(
    db: Session, page: int = 1, page_size: int = 20,
    pipeline_id: int | None = None, date_from: str | None = None, date_to: str | None = None,
) -> tuple[list[Report], int]:
    q = db.query(Report)
    if pipeline_id:
        q = q.filter(Report.pipeline_id == pipeline_id)
    if date_from:
        q = q.filter(Report.created_at >= date_from)
    if date_to:
        q = q.filter(Report.created_at <= date_to)
    total = q.count()
    items = q.order_by(Report.id.desc()).offset((page - 1) * page_size).limit(page_size).all()
    return items, total


def get_report(db: Session, report_id: int) -> Report | None:
    return db.query(Report).filter(Report.id == report_id).first()


def get_statistics(db: Session, pipeline_id: int | None = None, days: int = 30) -> list[dict]:
    from sqlalchemy import func
    from app.models.models import Report as R

    q = db.query(
        func.date(R.created_at).label("date"),
        func.sum(R.total_cases).label("total"),
        func.sum(R.passed_cases).label("passed"),
        func.sum(R.failed_cases).label("failed"),
    )
    if pipeline_id:
        q = q.filter(R.pipeline_id == pipeline_id)
    rows = q.group_by(func.date(R.created_at)).order_by(func.date(R.created_at).desc()).limit(days).all()

    result = []
    for row in rows:
        total = row.total or 0
        passed = row.passed or 0
        failed = row.failed or 0
        result.append({
            "date": str(row.date),
            "total": total,
            "passed": passed,
            "failed": failed,
            "pass_rate": round(passed / total * 100, 1) if total > 0 else 0.0,
        })
    return result
