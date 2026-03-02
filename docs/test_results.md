# 测试结果报告

## 执行摘要
- **总用例数**：65
- **通过**：65
- **失败**：0
- **跳过**：0
- **通过率**：100%
- **执行时间**：31.86秒
- **Python版本**：3.14.3
- **pytest版本**：9.0.2

## 各模块覆盖率

| 模块 | 语句数 | 未覆盖 | 覆盖率 |
|------|--------|--------|--------|
| app/core/config.py | 11 | 0 | 100% |
| app/core/deps.py | 28 | 6 | 79% |
| app/core/security.py | 18 | 0 | 100% |
| app/database.py | 13 | 4 | 69% |
| app/main.py | 66 | 21 | 68% |
| app/models/models.py | 129 | 0 | 100% |
| app/routers/auth.py | 24 | 0 | 100% |
| app/routers/datasets.py | 59 | 10 | 83% |
| app/routers/machines.py | 63 | 6 | 90% |
| app/routers/pipelines.py | 81 | 11 | 86% |
| app/routers/reports.py | 40 | 8 | 80% |
| app/routers/tasks.py | 75 | 39 | 48% |
| app/schemas/schemas.py | 121 | 0 | 100% |
| app/services/auth_service.py | 20 | 0 | 100% |
| app/services/dataset_service.py | 81 | 20 | 75% |
| app/services/machine_service.py | 63 | 1 | 98% |
| app/services/pipeline_service.py | 56 | 1 | 98% |
| app/services/report_service.py | 69 | 8 | 88% |
| app/services/task_service.py | 128 | 76 | 41% |
| **TOTAL** | **1147** | **211** | **82%** |

## 测试用例分布

| 测试文件 | 用例数 | 通过 | 失败 |
|----------|--------|------|------|
| tests/test_auth.py | 11 | 11 | 0 |
| tests/test_datasets.py | 13 | 13 | 0 |
| tests/test_machines.py | 12 | 12 | 0 |
| tests/test_pipelines.py | 10 | 10 | 0 |
| tests/test_reports.py | 9 | 9 | 0 |
| tests/test_tasks.py | 10 | 10 | 0 |

## 核心模块覆盖率分析

### 高覆盖率模块 (≥ 90%)
- `app/routers/auth.py`: 100% - 认证路由完全覆盖
- `app/services/auth_service.py`: 100% - 认证服务完全覆盖
- `app/core/security.py`: 100% - 安全模块完全覆盖
- `app/models/models.py`: 100% - 数据模型完全覆盖
- `app/schemas/schemas.py`: 100% - Schema完全覆盖
- `app/services/machine_service.py`: 98% - 机器服务几乎完全覆盖
- `app/services/pipeline_service.py`: 98% - 流水线服务几乎完全覆盖
- `app/routers/machines.py`: 90% - 机器路由高覆盖

### 中等覆盖率模块 (60-90%)
- `app/routers/datasets.py`: 83% - 部分未覆盖的rollback端点
- `app/routers/pipelines.py`: 86% - _schedule_pipeline辅助函数未完全覆盖
- `app/routers/reports.py`: 80% - PDF导出端点未覆盖
- `app/services/report_service.py`: 88% - 报告生成核心逻辑已覆盖
- `app/core/deps.py`: 79% - 部分错误处理路径未覆盖
- `app/services/dataset_service.py`: 75% - rollback/preview部分路径未覆盖

### 低覆盖率模块 (< 60%)
- `app/routers/tasks.py`: 48% - WebSocket端点未测试（需要异步WebSocket测试客户端）
- `app/services/task_service.py`: 41% - 任务执行线程（_execute_task）未覆盖，此为subprocess执行逻辑
- `app/main.py`: 68% - WebSocket端点和部分startup逻辑未覆盖

## 未覆盖代码说明

1. **WebSocket端点** (`tasks.py:71-118`, `main.py:38-68`): WebSocket实时日志推送和机器监控需要异步WebSocket测试客户端，当前测试框架中未测试WebSocket长连接。
2. **任务执行线程** (`task_service.py:59-171`): `_execute_task`函数涉及subprocess执行、文件I/O和多线程，测试中通过mock `run_task_async`跳过了实际执行。
3. **Cron调度** (`pipelines.py:126-146`): `_schedule_pipeline`中的APScheduler CronTrigger配置，已通过mock覆盖调度器调用。

## 测试框架配置

- **数据库**: SQLite in-memory (StaticPool确保连接共享)
- **调度器**: APScheduler已mock，避免测试中启动后台调度
- **任务执行**: `run_task_async`已mock，避免真实subprocess执行
- **认证**: 使用默认admin/admin123账户，JWT令牌认证

## 结论

- 总体覆盖率 **82%**，达到 ≥ 80% 的目标
- 所有65个测试用例 **100% 通过**
- 核心业务模块（认证、数据集、机器、流水线、报告）覆盖率均 ≥ 75%
- 未覆盖代码主要集中在WebSocket端点和任务执行线程，这些需要更复杂的异步测试环境
