import React, { useState } from 'react';
import {
  Table, Button, Space, Tag, Badge, Modal, Form, Input, InputNumber, Select, Popconfirm, message,
} from 'antd';
import { PlusOutlined, DeleteOutlined } from '@ant-design/icons';
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { useNavigate } from 'react-router-dom';
import { machinesApi } from '../../api/machines';
import type { Machine } from '../../types';
import dayjs from 'dayjs';

const MachineList: React.FC = () => {
  const [page, setPage] = useState(1);
  const [modalOpen, setModalOpen] = useState(false);
  const [form] = Form.useForm();
  const navigate = useNavigate();
  const queryClient = useQueryClient();

  const { data, isLoading } = useQuery({
    queryKey: ['machines', page],
    queryFn: () => machinesApi.list({ page, page_size: 20 }),
  });

  const createMutation = useMutation({
    mutationFn: (values: Partial<Machine>) => machinesApi.create(values),
    onSuccess: () => {
      message.success('创建成功');
      setModalOpen(false);
      form.resetFields();
      queryClient.invalidateQueries({ queryKey: ['machines'] });
    },
  });

  const deleteMutation = useMutation({
    mutationFn: (id: number) => machinesApi.delete(id),
    onSuccess: () => {
      message.success('删除成功');
      queryClient.invalidateQueries({ queryKey: ['machines'] });
    },
  });

  const toggleMutation = useMutation({
    mutationFn: ({ id, status }: { id: number; status: 'online' | 'offline' }) => machinesApi.toggleStatus(id, status),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['machines'] });
    },
  });

  const handleCreate = async () => {
    const values = await form.validateFields();
    if (typeof values.tags === 'string') {
      values.tags = values.tags.split(',').map((t: string) => t.trim()).filter(Boolean);
    }
    createMutation.mutate(values);
  };

  const columns = [
    { title: '机器名', dataIndex: 'name', key: 'name', render: (name: string, r: Machine) => <a onClick={() => navigate(`/machines/${r.id}`)}>{name}</a> },
    { title: 'IP', dataIndex: 'host', key: 'host' },
    {
      title: '状态', dataIndex: 'status', key: 'status',
      render: (s: string) => <Badge status={s === 'online' ? 'success' : 'default'} text={s === 'online' ? '在线' : '离线'} />,
    },
    { title: 'CPU核数', dataIndex: 'cpu_cores', key: 'cpu_cores' },
    { title: '内存(GB)', dataIndex: 'memory_gb', key: 'memory_gb' },
    { title: 'GPU', dataIndex: 'gpu_count', key: 'gpu_count', render: (c: number, r: Machine) => c > 0 ? `${c}x ${r.gpu_model}` : '-' },
    {
      title: '标签', dataIndex: 'tags', key: 'tags',
      render: (tags: string[]) => tags?.map((t) => <Tag key={t}>{t}</Tag>) || '-',
    },
    { title: '创建时间', dataIndex: 'created_at', key: 'created_at', render: (t: string) => dayjs(t).format('YYYY-MM-DD HH:mm') },
    {
      title: '操作', key: 'action', width: 220, render: (_: unknown, record: Machine) => (
        <Space>
          <Button type="link" onClick={() => navigate(`/machines/${record.id}`)}>监控</Button>
          <Button
            type="link"
            onClick={() => toggleMutation.mutate({ id: record.id, status: record.status === 'online' ? 'offline' : 'online' })}
          >
            {record.status === 'online' ? '下线' : '上线'}
          </Button>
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
        <Button type="primary" icon={<PlusOutlined />} onClick={() => setModalOpen(true)}>注册机器</Button>
      </Space>
      <Table
        rowKey="id"
        columns={columns}
        dataSource={data?.items}
        loading={isLoading}
        pagination={{ current: page, total: data?.total, pageSize: 20, onChange: setPage }}
      />

      <Modal title="注册机器" open={modalOpen} onOk={handleCreate} onCancel={() => setModalOpen(false)} confirmLoading={createMutation.isPending}>
        <Form form={form} layout="vertical">
          <Form.Item name="name" label="机器名" rules={[{ required: true }]}>
            <Input />
          </Form.Item>
          <Form.Item name="host" label="IP地址" rules={[{ required: true }]}>
            <Input />
          </Form.Item>
          <Form.Item name="port" label="端口" initialValue={22}>
            <InputNumber min={1} max={65535} style={{ width: '100%' }} />
          </Form.Item>
          <Form.Item name="cpu_cores" label="CPU核数">
            <InputNumber min={1} style={{ width: '100%' }} />
          </Form.Item>
          <Form.Item name="memory_gb" label="内存(GB)">
            <InputNumber min={1} style={{ width: '100%' }} />
          </Form.Item>
          <Form.Item name="gpu_count" label="GPU数量" initialValue={0}>
            <InputNumber min={0} style={{ width: '100%' }} />
          </Form.Item>
          <Form.Item name="gpu_model" label="GPU型号">
            <Input />
          </Form.Item>
          <Form.Item name="tags" label="标签(逗号分隔)">
            <Select mode="tags" tokenSeparators={[',']} />
          </Form.Item>
          <Form.Item name="description" label="描述">
            <Input.TextArea rows={2} />
          </Form.Item>
        </Form>
      </Modal>
    </div>
  );
};

export default MachineList;
