# API 接口规范文档

## 一、全局约定

### 1.1 基础路径

```
Base URL: http://{host}/api/v1
```

### 1.2 认证方式

所有接口（除登录/注册外）需在Header中携带JWT Token：

```
Authorization: Bearer <token>
```

### 1.3 统一响应格式

**成功响应：**
```json
{
  "code": 0,
  "message": "success",
  "data": { ... }
}
```

**分页响应：**
```json
{
  "code": 0,
  "message": "success",
  "data": {
    "items": [ ... ],
    "total": 100,
    "page": 1,
    "page_size": 20
  }
}
```

**错误响应：**
```json
{
  "code": 40001,
  "message": "参数错误: name字段不能为空",
  "data": null
}
```

### 1.4 全局错误码

| 错误码 | HTTP状态码 | 说明 |
|--------|-----------|------|
| 0 | 200 | 成功 |
| 40001 | 400 | 参数校验错误 |
| 40101 | 401 | 未认证（Token缺失或过期） |
| 40301 | 403 | 权限不足 |
| 40401 | 404 | 资源不存在 |
| 40901 | 409 | 资源冲突（重复） |
| 50001 | 500 | 服务器内部错误 |

### 1.5 通用查询参数

| 参数 | 类型 | 默认值 | 说明 |
|------|------|--------|------|
| page | int | 1 | 页码 |
| page_size | int | 20 | 每页数量（最大100） |
| sort_by | string | created_at | 排序字段 |
| sort_order | string | desc | 排序方向：asc / desc |

---

## 二、认证模块

### POST /api/v1/auth/login

**描述：** 用户登录，获取JWT Token

**请求体：**
```json
{
  "username": "admin",
  "password": "password123"
}
```

**响应：**
```json
{
  "code": 0,
  "message": "success",
  "data": {
    "access_token": "eyJhbGciOiJIUzI1NiIs...",
    "token_type": "bearer",
    "expires_in": 86400,
    "user": {
      "id": 1,
      "username": "admin",
      "role": "admin"
    }
  }
}
```

**错误码：** 40001(参数错误), 40101(用户名或密码错误)

---

### POST /api/v1/auth/register

**描述：** 用户注册（仅管理员可调用）

**请求体：**
```json
{
  "username": "newuser",
  "password": "password123",
  "role": "user"
}
```

**响应：**
```json
{
  "code": 0,
  "message": "success",
  "data": {
    "id": 2,
    "username": "newuser",
    "role": "user",
    "created_at": "2026-03-02T10:00:00Z"
  }
}
```

**错误码：** 40001(参数错误), 40301(权限不足), 40901(用户名已存在)

---

### GET /api/v1/auth/me

**描述：** 获取当前用户信息

**响应：**
```json
{
  "code": 0,
  "message": "success",
  "data": {
    "id": 1,
    "username": "admin",
    "role": "admin",
    "created_at": "2026-01-01T00:00:00Z"
  }
}
```

---

## 三、数据集模块

### GET /api/v1/datasets

**描述：** 获取数据集列表

**查询参数：**

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| keyword | string | 否 | 按名称模糊搜索 |
| type | string | 否 | 类型筛选：text / image / audio |
| page | int | 否 | 页码，默认1 |
| page_size | int | 否 | 每页数量，默认20 |

**响应：**
```json
{
  "code": 0,
  "message": "success",
  "data": {
    "items": [
      {
        "id": 1,
        "name": "训练集A",
        "type": "text",
        "size": 2468421632,
        "latest_version": "v3",
        "created_at": "2026-02-10T08:00:00Z",
        "updated_at": "2026-03-01T10:30:00Z",
        "created_by": "admin"
      }
    ],
    "total": 15,
    "page": 1,
    "page_size": 20
  }
}
```

---

### POST /api/v1/datasets

**描述：** 创建数据集（上传文件）

**请求：** `Content-Type: multipart/form-data`

| 字段 | 类型 | 必填 | 说明 |
|------|------|------|------|
| name | string | 是 | 数据集名称 |
| type | string | 是 | 类型：text / image / audio |
| file | File | 是 | 上传文件（.zip / .tar.gz） |
| change_log | string | 否 | 变更说明，默认"首次上传" |

**响应：**
```json
{
  "code": 0,
  "message": "success",
  "data": {
    "id": 1,
    "name": "训练集A",
    "type": "text",
    "size": 2468421632,
    "latest_version": "v1",
    "created_at": "2026-03-02T10:00:00Z",
    "updated_at": "2026-03-02T10:00:00Z",
    "created_by": "admin"
  }
}
```

**错误码：** 40001(参数错误), 40901(名称重复), 50001(服务器错误)

---

### GET /api/v1/datasets/{id}

**描述：** 获取数据集详情

**响应：**
```json
{
  "code": 0,
  "message": "success",
  "data": {
    "id": 1,
    "name": "训练集A",
    "type": "text",
    "size": 2468421632,
    "latest_version": "v3",
    "created_at": "2026-02-10T08:00:00Z",
    "updated_at": "2026-03-01T10:30:00Z",
    "created_by": "admin",
    "versions": [
      {"version": "v3", "created_at": "2026-03-01T10:30:00Z", "change_log": "修复标注错误"},
      {"version": "v2", "created_at": "2026-02-20T08:00:00Z", "change_log": "新增数据清洗"},
      {"version": "v1", "created_at": "2026-02-10T08:00:00Z", "change_log": "首次上传"}
    ]
  }
}
```

**错误码：** 40401(数据集不存在)

---

### PUT /api/v1/datasets/{id}

**描述：** 更新数据集信息（名称、类型）

**请求体：**
```json
{
  "name": "训练集A-v2",
  "type": "text"
}
```

**响应：**
```json
{
  "code": 0,
  "message": "success",
  "data": {
    "id": 1,
    "name": "训练集A-v2",
    "type": "text",
    "size": 2468421632,
    "updated_at": "2026-03-02T12:00:00Z"
  }
}
```

**错误码：** 40001(参数错误), 40301(权限不足), 40401(不存在), 40901(名称重复)

---

### DELETE /api/v1/datasets/{id}

**描述：** 删除数据集（包括所有版本文件）

**响应：**
```json
{
  "code": 0,
  "message": "success",
  "data": null
}
```

**错误码：** 40301(权限不足), 40401(不存在)

---

### POST /api/v1/datasets/{id}/versions

**描述：** 上传新版本

**请求：** `Content-Type: multipart/form-data`

| 字段 | 类型 | 必填 | 说明 |
|------|------|------|------|
| file | File | 是 | 新版本文件 |
| change_log | string | 否 | 变更说明 |

**响应：**
```json
{
  "code": 0,
  "message": "success",
  "data": {
    "id": 4,
    "dataset_id": 1,
    "version": "v4",
    "content_path": "storage/datasets/1/v4",
    "created_at": "2026-03-02T12:00:00Z",
    "change_log": "新增1000条数据"
  }
}
```

**错误码：** 40001(参数错误), 40401(数据集不存在)

---

### GET /api/v1/datasets/{id}/versions

**描述：** 获取数据集版本列表

**响应：**
```json
{
  "code": 0,
  "message": "success",
  "data": [
    {
      "id": 3,
      "dataset_id": 1,
      "version": "v3",
      "content_path": "storage/datasets/1/v3",
      "created_at": "2026-03-01T10:30:00Z",
      "change_log": "修复标注错误"
    },
    {
      "id": 2,
      "dataset_id": 1,
      "version": "v2",
      "content_path": "storage/datasets/1/v2",
      "created_at": "2026-02-20T08:00:00Z",
      "change_log": "新增数据清洗"
    }
  ]
}
```

---

### POST /api/v1/datasets/{id}/versions/{version}/rollback

**描述：** 回滚到指定版本（将该版本设为当前最新）

**响应：**
```json
{
  "code": 0,
  "message": "success",
  "data": {
    "id": 5,
    "dataset_id": 1,
    "version": "v5",
    "content_path": "storage/datasets/1/v5",
    "created_at": "2026-03-02T14:00:00Z",
    "change_log": "回滚到v2版本"
  }
}
```

**错误码：** 40301(权限不足), 40401(数据集或版本不存在)

---

### GET /api/v1/datasets/{id}/preview

**描述：** 预览数据集内容（返回前N条数据）

**查询参数：**

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| version | string | 否 | 版本号，默认最新版 |
| limit | int | 否 | 返回条数，默认50 |

**响应：**
```json
{
  "code": 0,
  "message": "success",
  "data": {
    "version": "v3",
    "files": [
      {"name": "train.json", "size": 1288490188},
      {"name": "valid.json", "size": 858993459},
      {"name": "test.json", "size": 322122547}
    ],
    "preview": [
      {"id": 1, "text": "这是第一条数据..."},
      {"id": 2, "text": "这是第二条数据..."}
    ]
  }
}
```

---

## 四、机器管理模块

### GET /api/v1/machines

**描述：** 获取机器列表

**查询参数：**

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| status | string | 否 | 状态筛选：online / offline |
| tag | string | 否 | 标签筛选 |
| page | int | 否 | 页码 |
| page_size | int | 否 | 每页数量 |

**响应：**
```json
{
  "code": 0,
  "message": "success",
  "data": {
    "items": [
      {
        "id": 1,
        "name": "worker-01",
        "ip": "192.168.1.101",
        "port": 22,
        "status": "online",
        "tags": ["GPU", "Linux"],
        "cpu_cores": 8,
        "memory_gb": 32.0,
        "gpu_model": "NVIDIA A100",
        "created_at": "2026-01-15T08:00:00Z"
      }
    ],
    "total": 7,
    "page": 1,
    "page_size": 20
  }
}
```

---

### POST /api/v1/machines

**描述：** 注册新机器（仅管理员）

**请求体：**
```json
{
  "name": "worker-03",
  "ip": "192.168.1.103",
  "port": 22,
  "cpu_cores": 4,
  "memory_gb": 16.0,
  "gpu_model": null,
  "mount_path": "/data",
  "env_vars": {"CUDA_VISIBLE_DEVICES": "0"},
  "tags": ["Linux"]
}
```

**响应：**
```json
{
  "code": 0,
  "message": "success",
  "data": {
    "id": 3,
    "name": "worker-03",
    "ip": "192.168.1.103",
    "port": 22,
    "status": "offline",
    "tags": ["Linux"],
    "cpu_cores": 4,
    "memory_gb": 16.0,
    "gpu_model": null,
    "mount_path": "/data",
    "env_vars": {"CUDA_VISIBLE_DEVICES": "0"},
    "created_at": "2026-03-02T10:00:00Z"
  }
}
```

**错误码：** 40001(参数错误), 40301(权限不足), 40901(机器名重复)

---

### GET /api/v1/machines/{id}

**描述：** 获取机器详情

**响应：** 同注册响应中的data对象

**错误码：** 40401(不存在)

---

### PUT /api/v1/machines/{id}

**描述：** 更新机器信息（仅管理员）

**请求体：** 同注册请求，所有字段可选

**错误码：** 40001(参数错误), 40301(权限不足), 40401(不存在)

---

### DELETE /api/v1/machines/{id}

**描述：** 删除机器（仅管理员）

**响应：**
```json
{
  "code": 0,
  "message": "success",
  "data": null
}
```

**错误码：** 40301(权限不足), 40401(不存在)

---

### PUT /api/v1/machines/{id}/status

**描述：** 上线/下线机器（仅管理员）

**请求体：**
```json
{
  "status": "online"
}
```

**响应：**
```json
{
  "code": 0,
  "message": "success",
  "data": {
    "id": 1,
    "name": "worker-01",
    "status": "online"
  }
}
```

**错误码：** 40001(status只能是online/offline), 40301(权限不足), 40401(不存在)

---

### GET /api/v1/machines/{id}/metrics

**描述：** 获取机器资源监控数据

**查询参数：**

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| duration | string | 否 | 时间范围：1h / 6h / 24h / 7d，默认1h |

**响应：**
```json
{
  "code": 0,
  "message": "success",
  "data": {
    "current": {
      "cpu_usage": 65.2,
      "memory_usage": 78.5,
      "gpu_usage": 45.0,
      "io_read": 125.0,
      "io_write": 80.0,
      "net_in": 50.0,
      "net_out": 30.0
    },
    "history": [
      {
        "recorded_at": "2026-03-02T09:00:00Z",
        "cpu_usage": 60.1,
        "memory_usage": 75.3,
        "gpu_usage": 42.0
      }
    ]
  }
}
```

---

### POST /api/v1/machines/{id}/metrics

**描述：** 上报机器指标（Worker Agent调用）

**请求体：**
```json
{
  "cpu_usage": 65.2,
  "memory_usage": 78.5,
  "gpu_usage": 45.0,
  "io_read": 125.0,
  "io_write": 80.0,
  "net_in": 50.0,
  "net_out": 30.0
}
```

**响应：**
```json
{
  "code": 0,
  "message": "success",
  "data": null
}
```

---

### PUT /api/v1/machines/{id}/tags

**描述：** 更新机器标签（仅管理员）

**请求体：**
```json
{
  "tags": ["GPU", "Linux", "Production"]
}
```

**响应：**
```json
{
  "code": 0,
  "message": "success",
  "data": {
    "id": 1,
    "name": "worker-01",
    "tags": ["GPU", "Linux", "Production"]
  }
}
```

**错误码：** 40301(权限不足), 40401(不存在)

---

## 五、流水线管理模块

### GET /api/v1/pipelines

**描述：** 获取流水线列表

**查询参数：**

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| keyword | string | 否 | 名称模糊搜索 |
| status | string | 否 | 状态筛选：active / inactive |
| page | int | 否 | 页码 |
| page_size | int | 否 | 每页数量 |

**响应：**
```json
{
  "code": 0,
  "message": "success",
  "data": {
    "items": [
      {
        "id": 1,
        "name": "回归测试流水线",
        "description": "每日凌晨自动运行回归测试",
        "cron_expr": "0 2 * * *",
        "retry_count": 3,
        "status": "active",
        "created_at": "2026-02-01T08:00:00Z",
        "updated_at": "2026-03-01T10:00:00Z",
        "created_by": "admin",
        "last_run_at": "2026-03-02T02:00:00Z",
        "last_run_status": "success"
      }
    ],
    "total": 5,
    "page": 1,
    "page_size": 20
  }
}
```

---

### POST /api/v1/pipelines

**描述：** 创建流水线

**请求体：**
```json
{
  "name": "性能基准测试",
  "description": "对核心服务进行性能基准测试",
  "cron_expr": null,
  "retry_count": 2
}
```

**响应：**
```json
{
  "code": 0,
  "message": "success",
  "data": {
    "id": 2,
    "name": "性能基准测试",
    "description": "对核心服务进行性能基准测试",
    "cron_expr": null,
    "retry_count": 2,
    "status": "active",
    "created_at": "2026-03-02T10:00:00Z",
    "updated_at": "2026-03-02T10:00:00Z",
    "created_by": "admin"
  }
}
```

**错误码：** 40001(参数错误), 40901(名称重复)

---

### GET /api/v1/pipelines/{id}

**描述：** 获取流水线详情（含节点和连线）

**响应：**
```json
{
  "code": 0,
  "message": "success",
  "data": {
    "id": 1,
    "name": "回归测试流水线",
    "description": "每日凌晨自动运行回归测试",
    "cron_expr": "0 2 * * *",
    "retry_count": 3,
    "status": "active",
    "created_at": "2026-02-01T08:00:00Z",
    "updated_at": "2026-03-01T10:00:00Z",
    "created_by": "admin",
    "nodes": [
      {
        "id": 1,
        "node_type": "datasource",
        "name": "加载训练集A",
        "config": {"dataset_id": 1, "version": "latest"},
        "script": null,
        "position_x": 100,
        "position_y": 200,
        "order_index": 0
      },
      {
        "id": 2,
        "node_type": "script",
        "name": "执行测试脚本",
        "config": {"timeout": 300},
        "script": "import pytest\npytest.main(['-v', 'tests/'])",
        "position_x": 350,
        "position_y": 200,
        "order_index": 1
      }
    ],
    "edges": [
      {
        "id": 1,
        "source_node_id": 1,
        "target_node_id": 2,
        "condition": null
      }
    ]
  }
}
```

**错误码：** 40401(不存在)

---

### PUT /api/v1/pipelines/{id}

**描述：** 更新流水线基本信息

**请求体：**
```json
{
  "name": "回归测试流水线-v2",
  "description": "更新后的描述",
  "retry_count": 5
}
```

**错误码：** 40001(参数错误), 40301(权限不足), 40401(不存在), 40901(名称重复)

---

### DELETE /api/v1/pipelines/{id}

**描述：** 删除流水线（级联删除节点和连线）

**错误码：** 40301(权限不足), 40401(不存在)

---

### PUT /api/v1/pipelines/{id}/nodes

**描述：** 更新流水线节点和连线配置（全量替换）

**请求体：**
```json
{
  "nodes": [
    {
      "id": 1,
      "node_type": "datasource",
      "name": "加载数据集",
      "config": {"dataset_id": 1, "version": "latest"},
      "script": null,
      "position_x": 100,
      "position_y": 200,
      "order_index": 0
    },
    {
      "id": null,
      "node_type": "script",
      "name": "新增测试节点",
      "config": {"timeout": 600},
      "script": "print('hello')",
      "position_x": 350,
      "position_y": 200,
      "order_index": 1
    }
  ],
  "edges": [
    {
      "source_node_id": 1,
      "target_node_id": 2,
      "condition": null
    }
  ]
}
```

**响应：** 返回完整的nodes和edges列表

**错误码：** 40001(参数错误), 40301(权限不足), 40401(流水线不存在)

---

### POST /api/v1/pipelines/{id}/run

**描述：** 手动触发流水线运行

**请求体：**
```json
{
  "machine_id": 1
}
```

**响应：**
```json
{
  "code": 0,
  "message": "success",
  "data": {
    "task_id": 42,
    "pipeline_id": 1,
    "machine_id": 1,
    "status": "pending",
    "started_at": null
  }
}
```

**错误码：** 40001(参数错误), 40401(流水线或机器不存在)

---

### PUT /api/v1/pipelines/{id}/cron

**描述：** 更新Cron调度配置

**请求体：**
```json
{
  "cron_expr": "0 2 * * *",
  "enabled": true
}
```

**响应：**
```json
{
  "code": 0,
  "message": "success",
  "data": {
    "id": 1,
    "cron_expr": "0 2 * * *",
    "status": "active",
    "next_run_at": "2026-03-03T02:00:00Z"
  }
}
```

**错误码：** 40001(无效Cron表达式), 40301(权限不足), 40401(不存在)

---

## 六、任务管理模块

### GET /api/v1/tasks

**描述：** 获取任务列表

**查询参数：**

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| pipeline_id | int | 否 | 按流水线筛选 |
| machine_id | int | 否 | 按机器筛选 |
| status | string | 否 | 状态筛选：pending / running / success / failed / stopped |
| start_date | string | 否 | 开始日期（ISO 8601） |
| end_date | string | 否 | 结束日期（ISO 8601） |
| page | int | 否 | 页码 |
| page_size | int | 否 | 每页数量 |

**响应：**
```json
{
  "code": 0,
  "message": "success",
  "data": {
    "items": [
      {
        "id": 42,
        "pipeline_id": 1,
        "pipeline_name": "回归测试流水线",
        "machine_id": 1,
        "machine_name": "worker-01",
        "status": "success",
        "started_at": "2026-03-01T02:00:05Z",
        "finished_at": "2026-03-01T02:15:30Z",
        "duration_seconds": 925,
        "error_message": null
      }
    ],
    "total": 42,
    "page": 1,
    "page_size": 20
  }
}
```

---

### GET /api/v1/tasks/{id}

**描述：** 获取任务详情

**响应：**
```json
{
  "code": 0,
  "message": "success",
  "data": {
    "id": 42,
    "pipeline_id": 1,
    "pipeline_name": "回归测试流水线",
    "machine_id": 1,
    "machine_name": "worker-01",
    "status": "success",
    "started_at": "2026-03-01T02:00:05Z",
    "finished_at": "2026-03-01T02:15:30Z",
    "duration_seconds": 925,
    "log_path": "storage/logs/42.log",
    "error_message": null,
    "node_statuses": [
      {"node_id": 1, "node_name": "加载数据集", "status": "success", "duration": 5.2},
      {"node_id": 2, "node_name": "执行测试脚本", "status": "success", "duration": 900.5},
      {"node_id": 3, "node_name": "生成报告", "status": "success", "duration": 19.3}
    ]
  }
}
```

**错误码：** 40401(不存在)

---

### POST /api/v1/tasks/{id}/stop

**描述：** 终止正在运行的任务

**响应：**
```json
{
  "code": 0,
  "message": "success",
  "data": {
    "id": 40,
    "status": "stopped",
    "finished_at": "2026-03-02T02:10:00Z"
  }
}
```

**错误码：** 40001(任务不在运行状态), 40301(权限不足), 40401(不存在)

---

### GET /api/v1/tasks/{id}/logs

**描述：** 获取任务日志（HTTP分页方式）

**查询参数：**

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| offset | int | 否 | 从第几行开始，默认0 |
| limit | int | 否 | 返回行数，默认100 |

**响应：**
```json
{
  "code": 0,
  "message": "success",
  "data": {
    "lines": [
      "[2026-03-01 02:00:05] INFO  开始执行流水线: 回归测试",
      "[2026-03-01 02:00:06] INFO  加载数据集: 训练集A v3",
      "[2026-03-01 02:00:10] INFO  数据集加载完成 (2.3GB)"
    ],
    "total_lines": 1520,
    "has_more": true
  }
}
```

---

### WebSocket /ws/tasks/{id}/logs

**描述：** 实时日志推送（WebSocket连接）

**连接：** `ws://{host}/ws/tasks/{id}/logs?token={jwt_token}`

**服务端推送消息：**
```json
{
  "type": "log",
  "data": "[2026-03-02 02:03:26] INFO  测试用例 2/100 通过"
}
```

```json
{
  "type": "status_change",
  "data": {
    "status": "success",
    "finished_at": "2026-03-02T02:15:30Z"
  }
}
```

---

## 七、报告管理模块

### GET /api/v1/reports

**描述：** 获取报告列表

**查询参数：**

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| pipeline_id | int | 否 | 按流水线筛选 |
| start_date | string | 否 | 开始日期 |
| end_date | string | 否 | 结束日期 |
| page | int | 否 | 页码 |
| page_size | int | 否 | 每页数量 |

**响应：**
```json
{
  "code": 0,
  "message": "success",
  "data": {
    "items": [
      {
        "id": 1,
        "task_id": 42,
        "pipeline_id": 1,
        "pipeline_name": "回归测试流水线",
        "total_cases": 100,
        "passed_cases": 98,
        "failed_cases": 2,
        "pass_rate": 98.0,
        "duration_seconds": 925.0,
        "created_at": "2026-03-01T02:15:30Z"
      }
    ],
    "total": 30,
    "page": 1,
    "page_size": 20
  }
}
```

---

### GET /api/v1/reports/{id}

**描述：** 获取报告详情

**响应：**
```json
{
  "code": 0,
  "message": "success",
  "data": {
    "id": 1,
    "task_id": 42,
    "pipeline_id": 1,
    "pipeline_name": "回归测试流水线",
    "total_cases": 100,
    "passed_cases": 98,
    "failed_cases": 2,
    "pass_rate": 98.0,
    "duration_seconds": 925.0,
    "created_at": "2026-03-01T02:15:30Z",
    "cases": [
      {
        "name": "test_login",
        "status": "passed",
        "duration": 0.5,
        "error_message": null
      },
      {
        "name": "test_payment",
        "status": "failed",
        "duration": 5.0,
        "error_message": "AssertionError: expected 200 but got 500"
      }
    ]
  }
}
```

**错误码：** 40401(不存在)

---

### GET /api/v1/reports/{id}/export/html

**描述：** 导出报告为HTML文件

**响应：** 文件下载（Content-Type: text/html, Content-Disposition: attachment）

**错误码：** 40401(不存在), 50001(报告文件不存在)

---

### GET /api/v1/reports/{id}/export/pdf

**描述：** 导出报告为PDF文件

**响应：** 文件下载（Content-Type: application/pdf, Content-Disposition: attachment）

**错误码：** 40401(不存在), 50001(报告文件不存在)

---

### GET /api/v1/reports/statistics

**描述：** 获取报告统计数据（通过率趋势等）

**查询参数：**

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| pipeline_id | int | 否 | 按流水线筛选 |
| duration | string | 否 | 时间范围：7d / 30d / 90d，默认30d |

**响应：**
```json
{
  "code": 0,
  "message": "success",
  "data": {
    "summary": {
      "total_reports": 30,
      "avg_pass_rate": 95.5,
      "avg_duration": 850.0
    },
    "trend": [
      {"date": "2026-03-01", "pass_rate": 98.0, "total_cases": 100},
      {"date": "2026-02-28", "pass_rate": 85.0, "total_cases": 50},
      {"date": "2026-02-27", "pass_rate": 100.0, "total_cases": 30}
    ]
  }
}
```

---

## 八、WebSocket 接口汇总

| 路径 | 说明 | 认证方式 |
|------|------|---------|
| `/ws/tasks/{id}/logs` | 任务实时日志推送 | Query参数 `?token={jwt}` |
| `/ws/machines/{id}/metrics` | 机器资源实时监控 | Query参数 `?token={jwt}` |

### WebSocket消息协议

**客户端→服务端（控制消息）：**
```json
{
  "type": "ping"
}
```

**服务端→客户端：**
```json
{
  "type": "pong"
}
```

心跳机制：客户端每30秒发送ping，服务端回复pong。超过90秒无心跳则断开连接。

---

## 九、接口统计

| 模块 | 接口数 | 说明 |
|------|--------|------|
| 认证 | 3 | 登录、注册、当前用户信息 |
| 数据集 | 8 | CRUD + 上传版本 + 版本列表 + 回滚 + 预览 |
| 机器 | 9 | CRUD + 上下线 + 获取指标 + 上报指标 + 更新标签 |
| 流水线 | 7 | CRUD + 节点配置 + 手动运行 + Cron配置 |
| 任务 | 5 | 列表 + 详情 + 终止 + 日志 + WebSocket实时日志 |
| 报告 | 5 | 列表 + 详情 + 导出HTML + 导出PDF + 统计 |
| **合计** | **37** | |
