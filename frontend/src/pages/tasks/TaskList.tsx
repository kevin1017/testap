import React, { useState } from 'react';
import { Table, Tag, Space, Select, DatePicker, Button } from 'antd';
import { EyeOutlined } from '@ant-design/icons';
import { useQuery } from '@tanstack/react-query';
import { useNavigate } from 'react-router-dom';
import { tasksApi } from '../../api/tasks';
import { pipelinesApi } from '../../api/pipelines';
import type { Task, TaskStatus } from '../../types';
import dayjs from 'dayjs';

const { RangePicker } = DatePicker;

const statusColorMap: Record<TaskStatus, string> = {
  pending: 'orange',
  running: 'blue',
  success: 'green',
  failed: 'red',
  cancelled: 'default',
};

const statusLabelMap: Record<TaskStatus, string> = {
  pending: '等待中',
  running: '运行中',
  success: '成功',
  failed: '失败',
  cancelled: '已取消',
};

const TaskList: React.FC = () => {
  const [page, setPage] = useState(1);
  const [statusFilter, setStatusFilter] = useState<string | undefined>();
  const [pipelineFilter, setPipelineFilter] = useState<number | undefined>();
  const [dateRange, setDateRange] = useState<[string, string] | undefined>();
  const navigate = useNavigate();

  const { data, isLoading } = useQuery({
    queryKey: ['tasks', page, statusFilter, pipelineFilter, dateRange],
    queryFn: () => tasksApi.list({
      page,
      page_size: 20,
      status: statusFilter,
      pipeline_id: pipelineFilter,
      start_date: dateRange?.[0],
      end_date: dateRange?.[1],
    }),
  });

  const { data: pipelinesData } = useQuery({
    queryKey: ['pipelines-for-filter'],
    queryFn: () => pipelinesApi.list({ page: 1, page_size: 100 }),
  });

  const formatDuration = (seconds: number | null) => {
    if (!seconds) return '-';
    if (seconds < 60) return `${seconds}s`;
    if (seconds < 3600) return `${Math.floor(seconds / 60)}m ${seconds % 60}s`;
    return `${Math.floor(seconds / 3600)}h ${Math.floor((seconds % 3600) / 60)}m`;
  };

  const columns = [
    { title: 'ID', dataIndex: 'id', key: 'id', width: 80 },
    { title: '流水线', dataIndex: 'pipeline_name', key: 'pipeline_name' },
    { title: '执行机器', dataIndex: 'machine_name', key: 'machine_name' },
    {
      title: '状态', dataIndex: 'status', key: 'status',
      render: (s: TaskStatus) => <Tag color={statusColorMap[s]}>{statusLabelMap[s] || s}</Tag>,
    },
    {
      title: '开始时间', dataIndex: 'started_at', key: 'started_at',
      render: (t: string | null) => t ? dayjs(t).format('MM-DD HH:mm:ss') : '-',
    },
    { title: '耗时', dataIndex: 'duration', key: 'duration', render: formatDuration },
    {
      title: '操作', key: 'action', render: (_: unknown, record: Task) => (
        <Button type="link" icon={<EyeOutlined />} onClick={() => navigate(`/tasks/${record.id}`)}>
          详情
        </Button>
      ),
    },
  ];

  return (
    <div>
      <Space style={{ marginBottom: 16 }} wrap>
        <Select
          placeholder="状态筛选" allowClear style={{ width: 140 }}
          value={statusFilter}
          onChange={(v) => { setStatusFilter(v); setPage(1); }}
          options={Object.entries(statusLabelMap).map(([k, v]) => ({ label: v, value: k }))}
        />
        <Select
          placeholder="流水线筛选" allowClear style={{ width: 200 }}
          value={pipelineFilter}
          onChange={(v) => { setPipelineFilter(v); setPage(1); }}
          options={pipelinesData?.items?.map((p) => ({ label: p.name, value: p.id })) || []}
        />
        <RangePicker
          onChange={(_, dateStrings) => {
            if (dateStrings[0] && dateStrings[1]) {
              setDateRange(dateStrings as [string, string]);
            } else {
              setDateRange(undefined);
            }
            setPage(1);
          }}
        />
      </Space>
      <Table
        rowKey="id"
        columns={columns}
        dataSource={data?.items}
        loading={isLoading}
        pagination={{ current: page, total: data?.total, pageSize: 20, onChange: setPage }}
      />
    </div>
  );
};

export default TaskList;
