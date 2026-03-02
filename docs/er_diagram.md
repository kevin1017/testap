# 数据库ER图设计

## 一、ER关系图

```mermaid
erDiagram
    users ||--o{ datasets : creates
    users ||--o{ pipelines : creates
    datasets ||--o{ dataset_versions : has
    machines ||--o{ machine_metrics : reports
    machines ||--o{ tasks : executes
    pipelines ||--o{ pipeline_nodes : contains
    pipelines ||--o{ node_edges : contains
    pipelines ||--o{ tasks : triggers
    tasks ||--o| reports : generates

    users {
        int id PK
        string username UK
        string password_hash
        string role
        datetime created_at
    }

    datasets {
        int id PK
        string name
        string type
        bigint size
        datetime created_at
        datetime updated_at
        int created_by FK
    }

    dataset_versions {
        int id PK
        int dataset_id FK
        string version
        string content_path
        datetime created_at
        text change_log
    }

    machines {
        int id PK
        string name UK
        string ip
        int port
        string status
        json tags
        int cpu_cores
        float memory_gb
        string gpu_model
        string mount_path
        json env_vars
        datetime created_at
    }

    machine_metrics {
        int id PK
        int machine_id FK
        float cpu_usage
        float memory_usage
        float gpu_usage
        float io_read
        float io_write
        float net_in
        float net_out
        datetime recorded_at
    }

    pipelines {
        int id PK
        string name
        text description
        string cron_expr
        int retry_count
        string status
        datetime created_at
        datetime updated_at
        int created_by FK
    }

    pipeline_nodes {
        int id PK
        int pipeline_id FK
        string node_type
        string name
        json config
        text script
        float position_x
        float position_y
        int order_index
    }

    node_edges {
        int id PK
        int pipeline_id FK
        int source_node_id FK
        int target_node_id FK
        string condition
    }

    tasks {
        int id PK
        int pipeline_id FK
        int machine_id FK
        string status
        datetime started_at
        datetime finished_at
        string log_path
        text error_message
    }

    reports {
        int id PK
        int task_id FK
        int pipeline_id FK
        int total_cases
        int passed_cases
        int failed_cases
        float duration_seconds
        string html_path
        string pdf_path
        datetime created_at
    }
```

## 二、表详细设计

### 2.1 users（用户表）

| 字段 | 类型 | 约束 | 说明 |
|------|------|------|------|
| id | INTEGER | PK, AUTOINCREMENT | 用户ID |
| username | VARCHAR(50) | UNIQUE, NOT NULL | 用户名 |
| password_hash | VARCHAR(128) | NOT NULL | 密码哈希值（bcrypt） |
| role | VARCHAR(20) | NOT NULL, DEFAULT 'user' | 角色：admin / user / readonly |
| created_at | DATETIME | NOT NULL, DEFAULT NOW | 创建时间 |

**索引建议：**
- `idx_users_username` UNIQUE ON (username) — 登录查询
- `idx_users_role` ON (role) — 按角色筛选

---

### 2.2 datasets（数据集表）

| 字段 | 类型 | 约束 | 说明 |
|------|------|------|------|
| id | INTEGER | PK, AUTOINCREMENT | 数据集ID |
| name | VARCHAR(200) | NOT NULL | 数据集名称 |
| type | VARCHAR(20) | NOT NULL | 类型：text / image / audio |
| size | BIGINT | NOT NULL, DEFAULT 0 | 总大小（字节） |
| created_at | DATETIME | NOT NULL, DEFAULT NOW | 创建时间 |
| updated_at | DATETIME | NOT NULL, DEFAULT NOW | 最后更新时间 |
| created_by | INTEGER | FK → users.id | 创建人ID |

**索引建议：**
- `idx_datasets_name` ON (name) — 名称搜索
- `idx_datasets_type` ON (type) — 类型筛选
- `idx_datasets_created_by` ON (created_by) — 按创建人查询
- `idx_datasets_created_at` ON (created_at DESC) — 按时间排序

---

### 2.3 dataset_versions（数据集版本表）

| 字段 | 类型 | 约束 | 说明 |
|------|------|------|------|
| id | INTEGER | PK, AUTOINCREMENT | 版本ID |
| dataset_id | INTEGER | FK → datasets.id, NOT NULL | 所属数据集ID |
| version | VARCHAR(20) | NOT NULL | 版本号（如 v1, v2） |
| content_path | VARCHAR(500) | NOT NULL | 文件存储路径 |
| created_at | DATETIME | NOT NULL, DEFAULT NOW | 创建时间 |
| change_log | TEXT | | 变更说明 |

**索引建议：**
- `idx_dv_dataset_id` ON (dataset_id) — 关联查询
- `idx_dv_dataset_version` UNIQUE ON (dataset_id, version) — 版本唯一

---

### 2.4 machines（机器表）

| 字段 | 类型 | 约束 | 说明 |
|------|------|------|------|
| id | INTEGER | PK, AUTOINCREMENT | 机器ID |
| name | VARCHAR(100) | UNIQUE, NOT NULL | 机器名称 |
| ip | VARCHAR(45) | NOT NULL | IP地址（支持IPv6） |
| port | INTEGER | NOT NULL, DEFAULT 22 | SSH端口 |
| status | VARCHAR(20) | NOT NULL, DEFAULT 'offline' | 状态：online / offline |
| tags | JSON | DEFAULT '[]' | 标签列表 |
| cpu_cores | INTEGER | | CPU核心数 |
| memory_gb | FLOAT | | 内存大小（GB） |
| gpu_model | VARCHAR(100) | | GPU型号（可选） |
| mount_path | VARCHAR(500) | | 挂载路径 |
| env_vars | JSON | DEFAULT '{}' | 环境变量 |
| created_at | DATETIME | NOT NULL, DEFAULT NOW | 注册时间 |

**索引建议：**
- `idx_machines_name` UNIQUE ON (name) — 机器名唯一
- `idx_machines_status` ON (status) — 按状态筛选
- `idx_machines_ip_port` ON (ip, port) — IP+端口查询

---

### 2.5 machine_metrics（机器指标表）

| 字段 | 类型 | 约束 | 说明 |
|------|------|------|------|
| id | INTEGER | PK, AUTOINCREMENT | 指标ID |
| machine_id | INTEGER | FK → machines.id, NOT NULL | 所属机器ID |
| cpu_usage | FLOAT | | CPU使用率（0-100） |
| memory_usage | FLOAT | | 内存使用率（0-100） |
| gpu_usage | FLOAT | | GPU使用率（0-100） |
| io_read | FLOAT | | IO读取速率（MB/s） |
| io_write | FLOAT | | IO写入速率（MB/s） |
| net_in | FLOAT | | 网络入流量（MB/s） |
| net_out | FLOAT | | 网络出流量（MB/s） |
| recorded_at | DATETIME | NOT NULL, DEFAULT NOW | 记录时间 |

**索引建议：**
- `idx_mm_machine_id` ON (machine_id) — 关联查询
- `idx_mm_recorded_at` ON (recorded_at DESC) — 时间范围查询
- `idx_mm_machine_recorded` ON (machine_id, recorded_at DESC) — 指定机器的时间序列查询

**数据保留策略：** 建议保留最近30天的指标数据，定期清理过期数据以控制数据库大小。

---

### 2.6 pipelines（流水线表）

| 字段 | 类型 | 约束 | 说明 |
|------|------|------|------|
| id | INTEGER | PK, AUTOINCREMENT | 流水线ID |
| name | VARCHAR(200) | NOT NULL | 流水线名称 |
| description | TEXT | | 描述信息 |
| cron_expr | VARCHAR(100) | | Cron表达式（空为手动触发） |
| retry_count | INTEGER | NOT NULL, DEFAULT 0 | 失败重试次数 |
| status | VARCHAR(20) | NOT NULL, DEFAULT 'active' | 状态：active / inactive |
| created_at | DATETIME | NOT NULL, DEFAULT NOW | 创建时间 |
| updated_at | DATETIME | NOT NULL, DEFAULT NOW | 更新时间 |
| created_by | INTEGER | FK → users.id | 创建人ID |

**索引建议：**
- `idx_pipelines_name` ON (name) — 名称搜索
- `idx_pipelines_status` ON (status) — 状态筛选
- `idx_pipelines_created_by` ON (created_by) — 按创建人查询

---

### 2.7 pipeline_nodes（流水线节点表）

| 字段 | 类型 | 约束 | 说明 |
|------|------|------|------|
| id | INTEGER | PK, AUTOINCREMENT | 节点ID |
| pipeline_id | INTEGER | FK → pipelines.id, NOT NULL | 所属流水线ID |
| node_type | VARCHAR(50) | NOT NULL | 节点类型：datasource / script / assertion / notification / report |
| name | VARCHAR(200) | NOT NULL | 节点名称 |
| config | JSON | DEFAULT '{}' | 节点配置参数 |
| script | TEXT | | 脚本内容（script类型节点） |
| position_x | FLOAT | NOT NULL, DEFAULT 0 | 画布X坐标 |
| position_y | FLOAT | NOT NULL, DEFAULT 0 | 画布Y坐标 |
| order_index | INTEGER | NOT NULL, DEFAULT 0 | 执行顺序 |

**索引建议：**
- `idx_pn_pipeline_id` ON (pipeline_id) — 关联查询
- `idx_pn_pipeline_order` ON (pipeline_id, order_index) — 按顺序获取节点

---

### 2.8 node_edges（节点连线表）

| 字段 | 类型 | 约束 | 说明 |
|------|------|------|------|
| id | INTEGER | PK, AUTOINCREMENT | 连线ID |
| pipeline_id | INTEGER | FK → pipelines.id, NOT NULL | 所属流水线ID |
| source_node_id | INTEGER | FK → pipeline_nodes.id, NOT NULL | 起始节点ID |
| target_node_id | INTEGER | FK → pipeline_nodes.id, NOT NULL | 目标节点ID |
| condition | VARCHAR(200) | | 条件表达式（空为无条件） |

**索引建议：**
- `idx_ne_pipeline_id` ON (pipeline_id) — 查询流水线的所有连线
- `idx_ne_source` ON (source_node_id) — 查询节点的出边
- `idx_ne_target` ON (target_node_id) — 查询节点的入边

---

### 2.9 tasks（任务表）

| 字段 | 类型 | 约束 | 说明 |
|------|------|------|------|
| id | INTEGER | PK, AUTOINCREMENT | 任务ID |
| pipeline_id | INTEGER | FK → pipelines.id, NOT NULL | 所属流水线ID |
| machine_id | INTEGER | FK → machines.id | 执行机器ID |
| status | VARCHAR(20) | NOT NULL, DEFAULT 'pending' | 状态：pending / running / success / failed / stopped |
| started_at | DATETIME | | 开始执行时间 |
| finished_at | DATETIME | | 结束时间 |
| log_path | VARCHAR(500) | | 日志文件路径 |
| error_message | TEXT | | 错误信息（失败时） |

**索引建议：**
- `idx_tasks_pipeline_id` ON (pipeline_id) — 查询流水线的任务
- `idx_tasks_machine_id` ON (machine_id) — 查询机器的任务
- `idx_tasks_status` ON (status) — 按状态筛选
- `idx_tasks_started_at` ON (started_at DESC) — 按时间排序

---

### 2.10 reports（报告表）

| 字段 | 类型 | 约束 | 说明 |
|------|------|------|------|
| id | INTEGER | PK, AUTOINCREMENT | 报告ID |
| task_id | INTEGER | FK → tasks.id, NOT NULL | 关联任务ID |
| pipeline_id | INTEGER | FK → pipelines.id, NOT NULL | 关联流水线ID |
| total_cases | INTEGER | NOT NULL, DEFAULT 0 | 总用例数 |
| passed_cases | INTEGER | NOT NULL, DEFAULT 0 | 通过用例数 |
| failed_cases | INTEGER | NOT NULL, DEFAULT 0 | 失败用例数 |
| duration_seconds | FLOAT | NOT NULL, DEFAULT 0 | 总耗时（秒） |
| html_path | VARCHAR(500) | | HTML报告路径 |
| pdf_path | VARCHAR(500) | | PDF报告路径 |
| created_at | DATETIME | NOT NULL, DEFAULT NOW | 创建时间 |

**索引建议：**
- `idx_reports_task_id` UNIQUE ON (task_id) — 一对一关联任务
- `idx_reports_pipeline_id` ON (pipeline_id) — 查询流水线的报告
- `idx_reports_created_at` ON (created_at DESC) — 按时间排序

---

## 三、关系总结

| 关系 | 类型 | 说明 |
|------|------|------|
| users → datasets | 1:N | 一个用户可创建多个数据集 |
| users → pipelines | 1:N | 一个用户可创建多条流水线 |
| datasets → dataset_versions | 1:N | 一个数据集有多个版本 |
| machines → machine_metrics | 1:N | 一台机器有多条指标记录 |
| machines → tasks | 1:N | 一台机器可执行多个任务 |
| pipelines → pipeline_nodes | 1:N | 一条流水线包含多个节点 |
| pipelines → node_edges | 1:N | 一条流水线包含多条连线 |
| pipelines → tasks | 1:N | 一条流水线可触发多个任务 |
| tasks → reports | 1:0..1 | 一个任务最多生成一份报告 |
| pipeline_nodes → node_edges | N:M | 节点间通过连线关联 |

## 四、SQLite 特别注意事项

1. **外键约束**：SQLite默认不启用外键约束，需在连接时执行 `PRAGMA foreign_keys = ON;`
2. **JSON类型**：SQLite 3.38+ 原生支持JSON函数，tags和env_vars字段存储为JSON字符串
3. **并发写入**：开启WAL模式 `PRAGMA journal_mode=WAL;` 提升并发读写性能
4. **时间存储**：使用ISO 8601格式字符串存储日期时间
5. **自增ID**：使用 `INTEGER PRIMARY KEY AUTOINCREMENT` 确保ID单调递增
