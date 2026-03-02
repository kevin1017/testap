# 企业级服务测试平台 — 项目上下文

## 项目概述
企业级服务测试平台，实现测试数据集管理、机器调度、流水线编排、任务执行与报告生成的全链路自动化。

## 技术栈
| 层 | 技术 |
|---|---|
| 后端 | Python 3.11 + FastAPI + SQLAlchemy + SQLite + APScheduler |
| 前端 | React 18 + TypeScript + Ant Design 5 + Vite + React Flow + Monaco Editor |
| 测试 | pytest + pytest-cov（65用例，覆盖率82%） |
| 部署 | Docker Compose（本地可用 uv + npm 直接运行） |

## 目录结构
```
testap/
├── backend/              # FastAPI后端
│   ├── app/
│   │   ├── main.py       # 入口，注册所有路由
│   │   ├── database.py   # SQLAlchemy + SQLite
│   │   ├── models/       # 10张数据库表
│   │   ├── schemas/      # Pydantic v2模型
│   │   ├── routers/      # auth, dashboard, datasets, machines, pipelines, tasks, reports
│   │   ├── services/     # 业务逻辑层
│   │   └── core/         # config, security, deps, scheduler
│   ├── tests/            # 65个pytest测试用例
│   └── pyproject.toml    # uv依赖管理
├── frontend/             # React前端
│   ├── src/
│   │   ├── api/          # axios封装，7个模块API客户端
│   │   ├── pages/        # Login, Dashboard, datasets, machines, pipelines, tasks, reports
│   │   ├── hooks/        # useWebSocket, useAuth
│   │   ├── stores/       # Zustand认证状态
│   │   └── types/        # TypeScript类型定义
│   └── package.json
├── docs/                 # 9份文档（设计/测试/审查/对比报告）
├── docker-compose.yml
├── deploy.sh             # 一键Docker部署
└── CLAUDE.md             # 本文件
```

## 快速启动（本地，无需Docker）

### 前置条件
- Node.js 18+（已验证 v24）
- uv（Python包管理器）：`curl -LsSf https://astral.sh/uv/install.sh | sh`

### 启动后端
```bash
cd backend
uv sync          # 安装依赖（自动下载Python 3.11）
uv run uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### 启动前端
```bash
cd frontend
npm install
npm run dev      # 访问 http://localhost:3000
```

### 默认账户
- 用户名：`admin`
- 密码：`admin123`
- API文档：http://localhost:8000/docs

## Docker部署（需安装Docker Desktop）
```bash
bash deploy.sh
```

## 核心API端点
- `POST /api/v1/auth/login` — JWT登录
- `GET  /api/v1/dashboard/stats` — 仪表盘统计
- `GET  /api/v1/datasets` — 数据集列表
- `GET  /api/v1/machines` — 机器列表
- `GET  /api/v1/pipelines` — 流水线列表
- `POST /api/v1/pipelines/{id}/run` — 触发流水线执行
- `GET  /api/v1/tasks` — 任务列表
- `POST /api/v1/tasks/{id}/stop` — 终止任务
- `GET  /api/v1/reports` — 报告列表
- `WS  /ws/tasks/{id}/logs` — 实时日志
- `WS  /ws/machines/{id}/metrics` — 实时资源监控

## 运行测试
```bash
cd backend
uv run pytest tests/ -v --cov=app --cov-report=term
```

## 已知问题与待改进
- tasks模块测试覆盖率偏低（WebSocket/subprocess路径未覆盖）
- SQLite不支持高并发写入，大规模部署建议升级PostgreSQL
- WebSocket当前无鉴权（token验证待实现）
- 无Git Webhook集成

## 开发历史（Agent Team）
由5人Agent Team完成（2026-03-02/03）：
- architect：竞品分析、产品原型、系统架构、ER图、API规范
- backend：FastAPI服务（38 REST + 2 WebSocket）
- frontend：React应用（5大模块）
- qa：65个测试用例，100%通过，覆盖率82%
- reviewer：代码审查（82/100），修复6个安全问题，输出业界对比报告
