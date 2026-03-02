# 系统架构设计文档

## 一、整体架构图

```mermaid
graph TB
    subgraph 用户层
        Browser[浏览器<br/>React + TypeScript + Ant Design]
    end

    subgraph 接入层
        Nginx[Nginx 反向代理]
    end

    subgraph 后端服务层
        API[FastAPI 应用服务器]
        WS[WebSocket 服务<br/>实时日志/监控]
        Scheduler[APScheduler<br/>定时任务调度]
        TaskRunner[任务执行引擎]
    end

    subgraph 数据层
        SQLite[(SQLite<br/>业务数据)]
        FileStore[文件存储<br/>数据集/报告/日志]
    end

    subgraph 执行节点
        Worker1[Worker Agent 1<br/>192.168.1.101]
        Worker2[Worker Agent 2<br/>192.168.1.102]
        WorkerN[Worker Agent N<br/>...]
    end

    Browser --> Nginx
    Nginx --> API
    Nginx --> WS
    API --> SQLite
    API --> FileStore
    API --> Scheduler
    API --> TaskRunner
    TaskRunner --> Worker1
    TaskRunner --> Worker2
    TaskRunner --> WorkerN
    WS --> TaskRunner
    Scheduler --> TaskRunner
    Worker1 -.->|指标上报| API
    Worker2 -.->|指标上报| API
    WorkerN -.->|指标上报| API
```

## 二、技术栈选型

### 2.1 后端技术栈

| 技术 | 版本 | 用途 | 选型理由 |
|------|------|------|---------|
| Python | 3.11+ | 运行时 | AI/ML生态友好，async/await原生支持 |
| FastAPI | 0.100+ | Web框架 | 高性能异步框架，自动生成OpenAPI文档，原生支持类型校验 |
| SQLAlchemy | 2.0+ | ORM | Python最成熟的ORM，支持SQLite，迁移工具完善（Alembic） |
| SQLite | 3.40+ | 数据库 | 零配置轻量部署，单文件存储，中小团队完全够用 |
| APScheduler | 3.10+ | 定时调度 | 轻量级Python调度库，支持Cron表达式，无外部依赖 |
| Pydantic | 2.0+ | 数据校验 | FastAPI原生集成，强类型校验，自动序列化 |
| python-jose | - | JWT认证 | JWT Token生成与验证 |
| uvicorn | - | ASGI服务器 | 高性能异步服务器，支持WebSocket |
| aiofiles | - | 异步文件IO | 数据集上传/下载的异步文件操作 |

### 2.2 前端技术栈

| 技术 | 版本 | 用途 | 选型理由 |
|------|------|------|---------|
| React | 18+ | UI框架 | 组件化开发，生态成熟，Hooks API简洁 |
| TypeScript | 5.0+ | 开发语言 | 类型安全，IDE友好，减少运行时错误 |
| Ant Design | 5+ | UI组件库 | 企业级组件库，表格/表单/图表组件丰富 |
| Vite | 5+ | 构建工具 | 极速HMR，ESM原生支持，构建速度快 |
| React Flow | 11+ | 流程图 | 流水线可视化编排，拖拽连线，自定义节点 |
| Monaco Editor | - | 代码编辑器 | VSCode同款编辑器，语法高亮，代码补全 |
| React Router | 6+ | 路由 | SPA路由管理 |
| Axios | - | HTTP客户端 | 请求拦截器、Token自动注入 |
| @ant-design/charts | - | 图表 | 基于AntV的React图表组件 |

### 2.3 部署技术栈

| 技术 | 用途 | 选型理由 |
|------|------|---------|
| Docker | 容器化 | 环境一致性，隔离依赖 |
| Docker Compose | 编排 | 单机多容器编排，一键启停 |
| Nginx | 反向代理 | 静态资源服务，API代理，WebSocket代理 |

## 三、模块划分

### 3.1 后端模块结构

```
backend/
├── app/
│   ├── main.py                 # FastAPI 应用入口
│   ├── config.py               # 配置管理
│   ├── database.py             # 数据库连接与Session管理
│   │
│   ├── models/                 # SQLAlchemy ORM 模型
│   │   ├── dataset.py          # 数据集 & 版本
│   │   ├── machine.py          # 机器 & 指标
│   │   ├── pipeline.py         # 流水线 & 节点 & 边
│   │   ├── task.py             # 任务
│   │   ├── report.py           # 报告
│   │   └── user.py             # 用户
│   │
│   ├── schemas/                # Pydantic 请求/响应模型
│   │   ├── dataset.py
│   │   ├── machine.py
│   │   ├── pipeline.py
│   │   ├── task.py
│   │   ├── report.py
│   │   └── user.py
│   │
│   ├── routers/                # API 路由
│   │   ├── dataset.py
│   │   ├── machine.py
│   │   ├── pipeline.py
│   │   ├── task.py
│   │   ├── report.py
│   │   ├── auth.py             # 登录/注册
│   │   └── ws.py               # WebSocket 路由
│   │
│   ├── services/               # 业务逻辑层
│   │   ├── dataset_service.py
│   │   ├── machine_service.py
│   │   ├── pipeline_service.py
│   │   ├── task_service.py
│   │   ├── report_service.py
│   │   └── scheduler_service.py
│   │
│   ├── core/                   # 核心组件
│   │   ├── auth.py             # JWT 认证
│   │   ├── deps.py             # 依赖注入
│   │   ├── exceptions.py       # 自定义异常
│   │   └── response.py         # 统一响应格式
│   │
│   └── utils/                  # 工具函数
│       ├── file.py             # 文件操作
│       └── logger.py           # 日志配置
│
├── alembic/                    # 数据库迁移
├── storage/                    # 文件存储目录
│   ├── datasets/               # 数据集文件
│   ├── reports/                # 报告文件
│   └── logs/                   # 任务日志
│
├── requirements.txt
├── Dockerfile
└── alembic.ini
```

### 3.2 前端模块结构

```
frontend/
├── src/
│   ├── main.tsx                # 应用入口
│   ├── App.tsx                 # 根组件 + 路由配置
│   ├── vite-env.d.ts
│   │
│   ├── api/                    # API 请求封装
│   │   ├── client.ts           # Axios 实例 + 拦截器
│   │   ├── dataset.ts
│   │   ├── machine.ts
│   │   ├── pipeline.ts
│   │   ├── task.ts
│   │   ├── report.ts
│   │   └── auth.ts
│   │
│   ├── pages/                  # 页面组件
│   │   ├── Dashboard/
│   │   ├── Dataset/
│   │   │   ├── DatasetList.tsx
│   │   │   ├── DatasetCreate.tsx
│   │   │   ├── DatasetDetail.tsx
│   │   │   └── DatasetVersions.tsx
│   │   ├── Machine/
│   │   │   ├── MachineList.tsx
│   │   │   ├── MachineRegister.tsx
│   │   │   └── MachineMonitor.tsx
│   │   ├── Pipeline/
│   │   │   ├── PipelineList.tsx
│   │   │   └── PipelineEditor.tsx
│   │   ├── Task/
│   │   │   ├── TaskList.tsx
│   │   │   └── TaskDetail.tsx
│   │   ├── Report/
│   │   │   ├── ReportList.tsx
│   │   │   └── ReportDetail.tsx
│   │   └── Login/
│   │       └── Login.tsx
│   │
│   ├── components/             # 通用组件
│   │   ├── Layout/             # 布局组件 (侧边栏/顶栏)
│   │   ├── FlowEditor/         # React Flow 封装
│   │   ├── CodeEditor/         # Monaco Editor 封装
│   │   ├── LogViewer/          # WebSocket 日志查看器
│   │   └── FileUploader/       # 文件上传组件
│   │
│   ├── hooks/                  # 自定义 Hooks
│   │   ├── useAuth.ts
│   │   ├── useWebSocket.ts
│   │   └── usePermission.ts
│   │
│   ├── store/                  # 状态管理 (React Context)
│   │   └── authContext.tsx
│   │
│   ├── types/                  # TypeScript 类型定义
│   │   └── index.ts
│   │
│   └── utils/                  # 工具函数
│       ├── request.ts
│       └── format.ts
│
├── index.html
├── package.json
├── tsconfig.json
├── vite.config.ts
└── Dockerfile
```

## 四、数据流图

### 4.1 流水线执行数据流

```mermaid
sequenceDiagram
    participant U as 用户浏览器
    participant API as FastAPI
    participant DB as SQLite
    participant SCH as APScheduler
    participant TR as TaskRunner
    participant W as Worker Agent
    participant FS as FileStore

    Note over U,FS: 场景1: 手动触发流水线
    U->>API: POST /api/v1/pipelines/{id}/run
    API->>DB: 创建Task记录 (status=pending)
    API->>TR: 提交任务
    API-->>U: 返回 task_id

    TR->>DB: 更新Task (status=running)
    TR->>W: SSH执行脚本
    W-->>TR: 实时输出日志
    TR->>FS: 写入日志文件
    TR-->>U: WebSocket推送日志

    alt 执行成功
        W-->>TR: 返回执行结果
        TR->>DB: 更新Task (status=success)
        TR->>DB: 创建Report记录
        TR->>FS: 生成HTML/PDF报告
        TR-->>U: WebSocket推送完成通知
    else 执行失败
        W-->>TR: 返回错误信息
        TR->>DB: 更新Task (status=failed, error_message)
        TR-->>U: WebSocket推送失败通知
    end

    Note over U,FS: 场景2: 定时触发
    SCH->>API: 触发Cron任务
    API->>TR: 提交任务 (同上)
```

### 4.2 机器资源监控数据流

```mermaid
sequenceDiagram
    participant U as 用户浏览器
    participant API as FastAPI
    participant DB as SQLite
    participant W as Worker Agent

    loop 每30秒
        W->>API: POST /api/v1/machines/{id}/metrics
        API->>DB: 存储 machine_metrics 记录
    end

    U->>API: WebSocket /ws/machines/{id}/metrics
    loop 实时推送
        API->>DB: 查询最新 metrics
        API-->>U: 推送 CPU/Memory/GPU 数据
    end
```

### 4.3 数据集上传数据流

```mermaid
sequenceDiagram
    participant U as 用户浏览器
    participant API as FastAPI
    participant DB as SQLite
    participant FS as FileStore

    U->>API: POST /api/v1/datasets (multipart/form-data)
    API->>API: 校验文件类型和大小
    API->>FS: 保存文件到 storage/datasets/{id}/v1/
    API->>DB: 创建 datasets 记录
    API->>DB: 创建 dataset_versions 记录 (version=1)
    API-->>U: 返回 Dataset 对象

    Note over U,FS: 上传新版本
    U->>API: POST /api/v1/datasets/{id}/versions
    API->>FS: 保存到 storage/datasets/{id}/v{n}/
    API->>DB: 创建 dataset_versions 记录
    API-->>U: 返回 Version 对象
```

## 五、部署架构

### 5.1 Docker Compose 编排

```mermaid
graph LR
    subgraph Docker Compose
        Nginx[Nginx<br/>:80/:443]
        Backend[Backend<br/>:8000]
        Frontend[Frontend<br/>静态文件]
    end

    subgraph Volumes
        DB[(SQLite<br/>./data/db)]
        Storage[(文件存储<br/>./data/storage)]
    end

    Client[客户端] --> Nginx
    Nginx -->|/api/*| Backend
    Nginx -->|/ws/*| Backend
    Nginx -->|/*| Frontend
    Backend --> DB
    Backend --> Storage
```

### 5.2 容器服务说明

| 服务 | 镜像 | 端口 | 说明 |
|------|------|------|------|
| nginx | nginx:alpine | 80, 443 | 反向代理 + 静态资源 |
| backend | 自定义 Python | 8000 | FastAPI 应用 |
| frontend | 构建阶段产物 | - | Nginx 直接服务静态文件 |

### 5.3 docker-compose.yml 概要

```yaml
version: "3.8"

services:
  nginx:
    image: nginx:alpine
    ports:
      - "80:80"
    volumes:
      - ./nginx.conf:/etc/nginx/conf.d/default.conf
      - frontend_build:/usr/share/nginx/html
    depends_on:
      - backend

  backend:
    build: ./backend
    expose:
      - "8000"
    volumes:
      - ./data/db:/app/data/db
      - ./data/storage:/app/storage
    environment:
      - DATABASE_URL=sqlite:///./data/db/app.db
      - SECRET_KEY=${SECRET_KEY}

  frontend:
    build: ./frontend
    volumes:
      - frontend_build:/app/dist

volumes:
  frontend_build:
```

## 六、关键设计决策

### 6.1 为什么选择 SQLite 而非 PostgreSQL/MySQL

| 考量 | SQLite | PostgreSQL |
|------|--------|-----------|
| 部署复杂度 | 零配置，单文件 | 需独立服务，配置连接 |
| 维护成本 | 无需DBA | 需要监控、备份、调优 |
| 并发能力 | WAL模式支持中等读并发 | 高并发 |
| 适用规模 | 10人以下团队完全够用 | 大团队必须 |
| 迁移成本 | 可后续通过SQLAlchemy无缝切换 | - |

**结论**：面向中小团队的测试平台，SQLite的轻量优势远大于其并发限制。通过SQLAlchemy抽象层，未来可无缝迁移到PostgreSQL。

### 6.2 为什么选择 APScheduler 而非 Celery

| 考量 | APScheduler | Celery |
|------|-------------|--------|
| 依赖 | 无外部依赖 | 需要Redis/RabbitMQ |
| 部署 | 嵌入应用进程 | 独立Worker进程 |
| 功能 | Cron调度+简单任务 | 完整分布式任务队列 |
| 复杂度 | 低 | 高 |

**结论**：当前规模只需定时触发流水线，APScheduler完全满足需求。实际任务执行通过SSH在远程Worker上完成，无需分布式任务队列。

### 6.3 实时通信方案

使用WebSocket实现两个实时场景：
1. **任务日志实时推送**：`/ws/tasks/{task_id}/logs` - 任务执行过程中实时推送日志到浏览器
2. **机器资源监控**：`/ws/machines/{machine_id}/metrics` - 实时推送CPU/内存/GPU使用率

FastAPI原生支持WebSocket，无需额外中间件。

### 6.4 文件存储策略

```
storage/
├── datasets/
│   ├── {dataset_id}/
│   │   ├── v1/             # 版本1的文件
│   │   ├── v2/             # 版本2的文件
│   │   └── ...
├── reports/
│   ├── {report_id}/
│   │   ├── report.html
│   │   └── report.pdf
└── logs/
    ├── {task_id}.log       # 任务执行日志
    └── ...
```

- 数据集按ID和版本号分目录存储
- 报告按ID存储HTML和PDF
- 日志按Task ID存储为单文件
- 所有文件存储通过Docker Volume持久化
