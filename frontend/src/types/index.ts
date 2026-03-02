// ============================================================
// TypeScript Type Definitions for the Test Platform
// ============================================================

// --- Generic API response ---
export interface ApiResponse<T> {
  code: number;
  message: string;
  data: T;
}

export interface PaginatedResponse<T> {
  items: T[];
  total: number;
  page: number;
  page_size: number;
}

// --- Auth ---
export interface LoginRequest {
  username: string;
  password: string;
}

export interface LoginResponse {
  access_token: string;
  token_type: string;
}

export interface UserInfo {
  id: number;
  username: string;
  email: string;
  is_active: boolean;
}

// --- Datasets ---
export interface Dataset {
  id: number;
  name: string;
  type: string;
  description: string;
  file_path: string;
  file_size: number;
  version: number;
  created_at: string;
  updated_at: string;
}

export interface DatasetVersion {
  id: number;
  dataset_id: number;
  version: number;
  file_path: string;
  file_size: number;
  change_log: string;
  created_at: string;
}

// --- Machines ---
export interface Machine {
  id: number;
  name: string;
  host: string;
  port: number;
  status: 'online' | 'offline';
  cpu_cores: number;
  memory_gb: number;
  gpu_count: number;
  gpu_model: string;
  tags: string[];
  description: string;
  created_at: string;
  updated_at: string;
}

export interface MachineMetrics {
  timestamp: string;
  cpu_usage: number;
  memory_usage: number;
  gpu_usage: number;
}

// --- Pipelines ---
export type NodeType = 'datasource' | 'script' | 'assertion' | 'notification' | 'report';

export interface PipelineNodeConfig {
  name: string;
  type: NodeType;
  script_content?: string;
  script_type?: 'shell' | 'python';
  dataset_id?: number;
  assertion_type?: string;
  expected_value?: string;
  notification_channel?: string;
  notification_template?: string;
  report_format?: string;
}

export interface PipelineNode {
  id: string;
  type: string;
  position: { x: number; y: number };
  data: PipelineNodeConfig;
}

export interface PipelineEdge {
  id: string;
  source: string;
  target: string;
}

export interface Pipeline {
  id: number;
  name: string;
  description: string;
  status: 'active' | 'inactive' | 'running';
  cron_expression: string;
  retry_count: number;
  timeout: number;
  nodes: PipelineNode[];
  edges: PipelineEdge[];
  last_run_at: string | null;
  last_run_status: string | null;
  created_at: string;
  updated_at: string;
}

export interface PipelineCreateRequest {
  name: string;
  description?: string;
  cron_expression?: string;
  retry_count?: number;
  timeout?: number;
  nodes: PipelineNode[];
  edges: PipelineEdge[];
}

// --- Tasks ---
export type TaskStatus = 'pending' | 'running' | 'success' | 'failed' | 'cancelled';

export interface Task {
  id: number;
  pipeline_id: number;
  pipeline_name: string;
  machine_id: number;
  machine_name: string;
  status: TaskStatus;
  started_at: string | null;
  finished_at: string | null;
  duration: number | null;
  error_message: string | null;
  created_at: string;
}

export interface TaskNodeExecution {
  node_id: string;
  node_name: string;
  node_type: NodeType;
  status: TaskStatus;
  started_at: string | null;
  finished_at: string | null;
  output: string | null;
  error: string | null;
}

export interface TaskDetail extends Task {
  node_executions: TaskNodeExecution[];
}

// --- Reports ---
export interface Report {
  id: number;
  pipeline_id: number;
  pipeline_name: string;
  task_id: number;
  total_cases: number;
  passed_cases: number;
  failed_cases: number;
  pass_rate: number;
  duration: number;
  created_at: string;
}

export interface ReportDetail extends Report {
  cases: ReportCase[];
}

export interface ReportCase {
  id: number;
  name: string;
  status: 'passed' | 'failed' | 'skipped';
  duration: number;
  error_message: string | null;
  stack_trace: string | null;
}

export interface PipelineStatistic {
  date: string;
  pass_rate: number;
  total_cases: number;
  duration: number;
}

// --- Dashboard ---
export interface DashboardStats {
  total_datasets: number;
  total_machines: number;
  online_machines: number;
  total_pipelines: number;
  active_pipelines: number;
  running_tasks: number;
  recent_pass_rate: number;
}
