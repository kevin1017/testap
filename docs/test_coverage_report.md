# 测试覆盖率报告摘要

> 完整HTML覆盖率报告位于: `backend/htmlcov/index.html`

## 总体覆盖率: 82%

| 模块 | 覆盖率 |
|------|--------|
| app/core/config.py | 100% |
| app/core/deps.py | 79% |
| app/core/security.py | 100% |
| app/database.py | 69% |
| app/main.py | 68% |
| app/models/models.py | 100% |
| app/routers/auth.py | 100% |
| app/routers/datasets.py | 83% |
| app/routers/machines.py | 90% |
| app/routers/pipelines.py | 86% |
| app/routers/reports.py | 80% |
| app/routers/tasks.py | 48% |
| app/schemas/schemas.py | 100% |
| app/services/auth_service.py | 100% |
| app/services/dataset_service.py | 75% |
| app/services/machine_service.py | 98% |
| app/services/pipeline_service.py | 98% |
| app/services/report_service.py | 88% |
| app/services/task_service.py | 41% |
| **TOTAL** | **82%** |

## 核心路由/服务覆盖率

| 模块 | Router覆盖率 | Service覆盖率 |
|------|-------------|--------------|
| 认证 (auth) | 100% | 100% |
| 数据集 (datasets) | 83% | 75% |
| 机器 (machines) | 90% | 98% |
| 流水线 (pipelines) | 86% | 98% |
| 任务 (tasks) | 48% | 41% |
| 报告 (reports) | 80% | 88% |

> 注：tasks模块覆盖率较低，主要由于WebSocket端点和subprocess任务执行线程需要更复杂的异步/集成测试环境。
