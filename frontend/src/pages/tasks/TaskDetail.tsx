import React, { useEffect, useRef } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { Card, Descriptions, Tag, Button, Timeline, Spin, Popconfirm, message } from 'antd';
import { ArrowLeftOutlined, StopOutlined } from '@ant-design/icons';
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { tasksApi } from '../../api/tasks';
import { useWebSocket } from '../../hooks/useWebSocket';
import type { TaskStatus } from '../../types';
import dayjs from 'dayjs';

const statusColorMap: Record<string, string> = {
  pending: 'orange',
  running: 'blue',
  success: 'green',
  failed: 'red',
  cancelled: 'default',
};

const statusLabelMap: Record<string, string> = {
  pending: '等待中',
  running: '运行中',
  success: '成功',
  failed: '失败',
  cancelled: '已取消',
};

const TaskDetail: React.FC = () => {
  const { id } = useParams<{ id: string }>();
  const navigate = useNavigate();
  const queryClient = useQueryClient();
  const taskId = Number(id);
  const logContainerRef = useRef<HTMLDivElement>(null);

  const { data: task, isLoading } = useQuery({
    queryKey: ['task', taskId],
    queryFn: () => tasksApi.get(taskId),
    enabled: !!taskId,
    refetchInterval: (query) => {
      const status = query.state.data?.status;
      return status === 'running' || status === 'pending' ? 5000 : false;
    },
  });

  const isRunning = task?.status === 'running' || task?.status === 'pending';
  const { logs, status: wsStatus } = useWebSocket(isRunning ? taskId : null);

  const cancelMutation = useMutation({
    mutationFn: () => tasksApi.cancel(taskId),
    onSuccess: () => {
      message.success('已停止任务');
      queryClient.invalidateQueries({ queryKey: ['task', taskId] });
    },
  });

  useEffect(() => {
    if (logContainerRef.current) {
      logContainerRef.current.scrollTop = logContainerRef.current.scrollHeight;
    }
  }, [logs]);

  if (isLoading) return <Spin size="large" style={{ display: 'block', margin: '100px auto' }} />;
  if (!task) return null;

  const formatDuration = (seconds: number | null) => {
    if (!seconds) return '-';
    if (seconds < 60) return `${seconds}s`;
    if (seconds < 3600) return `${Math.floor(seconds / 60)}m ${seconds % 60}s`;
    return `${Math.floor(seconds / 3600)}h ${Math.floor((seconds % 3600) / 60)}m`;
  };

  const timelineColor = (status: string) => {
    if (status === 'success') return 'green';
    if (status === 'failed') return 'red';
    if (status === 'running') return 'blue';
    return 'gray';
  };

  return (
    <div>
      <Button icon={<ArrowLeftOutlined />} onClick={() => navigate('/tasks')} style={{ marginBottom: 16 }}>
        返回列表
      </Button>

      <Card style={{ marginBottom: 16 }}>
        <Descriptions title={`任务 #${task.id}`} bordered column={2} extra={
          isRunning && (
            <Popconfirm title="确定停止任务？" onConfirm={() => cancelMutation.mutate()}>
              <Button type="primary" danger icon={<StopOutlined />} loading={cancelMutation.isPending}>
                停止任务
              </Button>
            </Popconfirm>
          )
        }>
          <Descriptions.Item label="流水线">{task.pipeline_name}</Descriptions.Item>
          <Descriptions.Item label="执行机器">{task.machine_name}</Descriptions.Item>
          <Descriptions.Item label="状态">
            <Tag color={statusColorMap[task.status]}>{statusLabelMap[task.status] || task.status}</Tag>
          </Descriptions.Item>
          <Descriptions.Item label="耗时">{formatDuration(task.duration)}</Descriptions.Item>
          <Descriptions.Item label="开始时间">{task.started_at ? dayjs(task.started_at).format('YYYY-MM-DD HH:mm:ss') : '-'}</Descriptions.Item>
          <Descriptions.Item label="结束时间">{task.finished_at ? dayjs(task.finished_at).format('YYYY-MM-DD HH:mm:ss') : '-'}</Descriptions.Item>
          {task.error_message && (
            <Descriptions.Item label="错误信息" span={2}>
              <span style={{ color: '#ff4d4f' }}>{task.error_message}</span>
            </Descriptions.Item>
          )}
        </Descriptions>
      </Card>

      {/* Node execution timeline */}
      {task.node_executions?.length > 0 && (
        <Card title="节点执行状态" style={{ marginBottom: 16 }}>
          <Timeline
            items={task.node_executions.map((ne) => ({
              color: timelineColor(ne.status),
              children: (
                <div>
                  <span style={{ fontWeight: 500 }}>{ne.node_name}</span>
                  <Tag color={statusColorMap[ne.status] || 'default'} style={{ marginLeft: 8 }}>
                    {statusLabelMap[ne.status] || ne.status}
                  </Tag>
                  {ne.started_at && <span style={{ color: '#999', marginLeft: 8 }}>{dayjs(ne.started_at).format('HH:mm:ss')}</span>}
                  {ne.error && <div style={{ color: '#ff4d4f', marginTop: 4, fontSize: 12 }}>{ne.error}</div>}
                </div>
              ),
            }))}
          />
        </Card>
      )}

      {/* Real-time logs */}
      <Card
        title={
          <span>
            实时日志
            {isRunning && wsStatus === 'connected' && <Tag color="green" style={{ marginLeft: 8 }}>已连接</Tag>}
            {isRunning && wsStatus === 'connecting' && <Tag color="orange" style={{ marginLeft: 8 }}>连接中...</Tag>}
          </span>
        }
      >
        <div
          ref={logContainerRef}
          style={{
            background: '#1e1e1e',
            color: '#d4d4d4',
            fontFamily: "'Courier New', Courier, monospace",
            fontSize: 13,
            lineHeight: 1.6,
            padding: 16,
            borderRadius: 8,
            height: 400,
            overflow: 'auto',
            whiteSpace: 'pre-wrap',
            wordBreak: 'break-all',
          }}
        >
          {logs.length > 0 ? (
            logs.map((line, i) => <div key={i}>{line}</div>)
          ) : (
            <div style={{ color: '#666' }}>{isRunning ? '等待日志输出...' : '暂无日志'}</div>
          )}
        </div>
      </Card>
    </div>
  );
};

export default TaskDetail;
