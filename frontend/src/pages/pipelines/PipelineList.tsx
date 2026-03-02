import React, { useState } from 'react';
import { Table, Button, Space, Tag, Modal, Select, Popconfirm, message } from 'antd';
import { PlusOutlined, PlayCircleOutlined, EditOutlined, DeleteOutlined } from '@ant-design/icons';
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { useNavigate } from 'react-router-dom';
import { pipelinesApi } from '../../api/pipelines';
import { machinesApi } from '../../api/machines';
import type { Pipeline } from '../../types';
import dayjs from 'dayjs';

const statusColorMap: Record<string, string> = {
  active: 'green',
  inactive: 'default',
  running: 'blue',
};

const runStatusColorMap: Record<string, string> = {
  success: 'green',
  failed: 'red',
  running: 'blue',
  pending: 'orange',
  cancelled: 'default',
};

const PipelineList: React.FC = () => {
  const [page, setPage] = useState(1);
  const [runModalOpen, setRunModalOpen] = useState(false);
  const [selectedPipelineId, setSelectedPipelineId] = useState<number | null>(null);
  const [selectedMachineId, setSelectedMachineId] = useState<number | null>(null);
  const navigate = useNavigate();
  const queryClient = useQueryClient();

  const { data, isLoading } = useQuery({
    queryKey: ['pipelines', page],
    queryFn: () => pipelinesApi.list({ page, page_size: 20 }),
  });

  const { data: machinesData } = useQuery({
    queryKey: ['machines-for-run'],
    queryFn: () => machinesApi.list({ page: 1, page_size: 100, status: 'online' }),
    enabled: runModalOpen,
  });

  const deleteMutation = useMutation({
    mutationFn: (id: number) => pipelinesApi.delete(id),
    onSuccess: () => {
      message.success('删除成功');
      queryClient.invalidateQueries({ queryKey: ['pipelines'] });
    },
  });

  const runMutation = useMutation({
    mutationFn: ({ pipelineId, machineId }: { pipelineId: number; machineId: number }) =>
      pipelinesApi.run(pipelineId, machineId),
    onSuccess: (res) => {
      message.success('已触发运行');
      setRunModalOpen(false);
      queryClient.invalidateQueries({ queryKey: ['pipelines'] });
      navigate(`/tasks/${res.task_id}`);
    },
  });

  const handleRun = () => {
    if (!selectedPipelineId || !selectedMachineId) {
      message.warning('请选择机器');
      return;
    }
    runMutation.mutate({ pipelineId: selectedPipelineId, machineId: selectedMachineId });
  };

  const columns = [
    { title: '名称', dataIndex: 'name', key: 'name', render: (name: string, r: Pipeline) => <a onClick={() => navigate(`/pipelines/${r.id}/edit`)}>{name}</a> },
    {
      title: '状态', dataIndex: 'status', key: 'status',
      render: (s: string) => <Tag color={statusColorMap[s] || 'default'}>{s}</Tag>,
    },
    { title: 'Cron', dataIndex: 'cron_expression', key: 'cron', render: (c: string) => c || '-' },
    { title: '重试次数', dataIndex: 'retry_count', key: 'retry_count' },
    {
      title: '最后运行', key: 'last_run', render: (_: unknown, r: Pipeline) => (
        <Space>
          {r.last_run_at ? dayjs(r.last_run_at).format('MM-DD HH:mm') : '-'}
          {r.last_run_status && <Tag color={runStatusColorMap[r.last_run_status]}>{r.last_run_status}</Tag>}
        </Space>
      ),
    },
    {
      title: '操作', key: 'action', width: 260, render: (_: unknown, record: Pipeline) => (
        <Space>
          <Button type="link" icon={<EditOutlined />} onClick={() => navigate(`/pipelines/${record.id}/edit`)}>编辑</Button>
          <Button type="link" icon={<PlayCircleOutlined />} onClick={() => { setSelectedPipelineId(record.id); setRunModalOpen(true); }}>运行</Button>
          <Popconfirm title="确定删除？" onConfirm={() => deleteMutation.mutate(record.id)}>
            <Button type="link" danger icon={<DeleteOutlined />}>删除</Button>
          </Popconfirm>
        </Space>
      ),
    },
  ];

  return (
    <div>
      <Space style={{ marginBottom: 16, justifyContent: 'flex-end', width: '100%' }}>
        <Button type="primary" icon={<PlusOutlined />} onClick={() => navigate('/pipelines/new/edit')}>新建流水线</Button>
      </Space>
      <Table
        rowKey="id"
        columns={columns}
        dataSource={data?.items}
        loading={isLoading}
        pagination={{ current: page, total: data?.total, pageSize: 20, onChange: setPage }}
      />

      <Modal
        title="选择运行机器"
        open={runModalOpen}
        onOk={handleRun}
        onCancel={() => setRunModalOpen(false)}
        confirmLoading={runMutation.isPending}
      >
        <Select
          style={{ width: '100%' }}
          placeholder="选择在线机器"
          value={selectedMachineId}
          onChange={setSelectedMachineId}
          options={machinesData?.items?.map((m) => ({ label: `${m.name} (${m.host})`, value: m.id })) || []}
        />
      </Modal>
    </div>
  );
};

export default PipelineList;
