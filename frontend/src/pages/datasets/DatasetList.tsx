import React, { useState } from 'react';
import {
  Table, Button, Input, Select, Space, Card, Row, Col, Tag, Modal,
  Form, Upload, Popconfirm, message, Segmented,
} from 'antd';
import {
  PlusOutlined, SearchOutlined, AppstoreOutlined,
  UnorderedListOutlined, UploadOutlined, DeleteOutlined, EyeOutlined,
} from '@ant-design/icons';
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { useNavigate } from 'react-router-dom';
import { datasetsApi } from '../../api/datasets';
import type { Dataset } from '../../types';
import dayjs from 'dayjs';

function formatSize(bytes: number): string {
  if (bytes < 1024) return bytes + ' B';
  if (bytes < 1024 * 1024) return (bytes / 1024).toFixed(1) + ' KB';
  if (bytes < 1024 * 1024 * 1024) return (bytes / (1024 * 1024)).toFixed(1) + ' MB';
  return (bytes / (1024 * 1024 * 1024)).toFixed(2) + ' GB';
}

const DatasetList: React.FC = () => {
  const [viewMode, setViewMode] = useState<string>('list');
  const [search, setSearch] = useState('');
  const [typeFilter, setTypeFilter] = useState<string | undefined>();
  const [page, setPage] = useState(1);
  const [modalOpen, setModalOpen] = useState(false);
  const [form] = Form.useForm();
  const navigate = useNavigate();
  const queryClient = useQueryClient();

  const { data, isLoading } = useQuery({
    queryKey: ['datasets', page, search, typeFilter],
    queryFn: () => datasetsApi.list({ page, page_size: 12, name: search || undefined, type: typeFilter }),
  });

  const createMutation = useMutation({
    mutationFn: (formData: FormData) => datasetsApi.create(formData),
    onSuccess: () => {
      message.success('创建成功');
      setModalOpen(false);
      form.resetFields();
      queryClient.invalidateQueries({ queryKey: ['datasets'] });
    },
  });

  const deleteMutation = useMutation({
    mutationFn: (id: number) => datasetsApi.delete(id),
    onSuccess: () => {
      message.success('删除成功');
      queryClient.invalidateQueries({ queryKey: ['datasets'] });
    },
  });

  const handleCreate = async () => {
    const values = await form.validateFields();
    const formData = new FormData();
    formData.append('name', values.name);
    formData.append('type', values.type);
    if (values.description) formData.append('description', values.description);
    if (values.file?.fileList?.[0]?.originFileObj) {
      formData.append('file', values.file.fileList[0].originFileObj);
    }
    createMutation.mutate(formData);
  };

  const columns = [
    { title: '名称', dataIndex: 'name', key: 'name', render: (name: string, r: Dataset) => <a onClick={() => navigate(`/datasets/${r.id}`)}>{name}</a> },
    { title: '类型', dataIndex: 'type', key: 'type', render: (t: string) => <Tag color="blue">{t}</Tag> },
    { title: '大小', dataIndex: 'file_size', key: 'file_size', render: (s: number) => formatSize(s) },
    { title: '版本', dataIndex: 'version', key: 'version', render: (v: number) => `v${v}` },
    { title: '创建时间', dataIndex: 'created_at', key: 'created_at', render: (t: string) => dayjs(t).format('YYYY-MM-DD HH:mm') },
    {
      title: '操作', key: 'action', render: (_: unknown, record: Dataset) => (
        <Space>
          <Button type="link" icon={<EyeOutlined />} onClick={() => navigate(`/datasets/${record.id}`)}>查看</Button>
          <Popconfirm title="确定删除？" onConfirm={() => deleteMutation.mutate(record.id)}>
            <Button type="link" danger icon={<DeleteOutlined />}>删除</Button>
          </Popconfirm>
        </Space>
      ),
    },
  ];

  return (
    <div>
      <Space style={{ marginBottom: 16, width: '100%', justifyContent: 'space-between' }} align="center">
        <Space>
          <Input placeholder="搜索名称" prefix={<SearchOutlined />} allowClear onChange={(e) => { setSearch(e.target.value); setPage(1); }} style={{ width: 200 }} />
          <Select placeholder="类型筛选" allowClear style={{ width: 140 }} onChange={(v) => { setTypeFilter(v); setPage(1); }}
            options={[
              { label: '文本', value: 'text' },
              { label: '图片', value: 'image' },
              { label: '音频', value: 'audio' },
              { label: 'JSON', value: 'json' },
              { label: 'CSV', value: 'csv' },
            ]}
          />
        </Space>
        <Space>
          <Segmented
            value={viewMode}
            onChange={(v) => setViewMode(v as string)}
            options={[
              { value: 'list', icon: <UnorderedListOutlined /> },
              { value: 'card', icon: <AppstoreOutlined /> },
            ]}
          />
          <Button type="primary" icon={<PlusOutlined />} onClick={() => setModalOpen(true)}>新建数据集</Button>
        </Space>
      </Space>

      {viewMode === 'list' ? (
        <Table
          rowKey="id"
          columns={columns}
          dataSource={data?.items}
          loading={isLoading}
          pagination={{ current: page, total: data?.total, pageSize: 12, onChange: setPage }}
        />
      ) : (
        <Row gutter={[16, 16]}>
          {data?.items?.map((item) => (
            <Col xs={24} sm={12} md={8} lg={6} key={item.id}>
              <Card hoverable onClick={() => navigate(`/datasets/${item.id}`)}>
                <Card.Meta
                  title={item.name}
                  description={
                    <Space direction="vertical" size={4}>
                      <Tag color="blue">{item.type}</Tag>
                      <span>{formatSize(item.file_size)}</span>
                      <span>v{item.version}</span>
                    </Space>
                  }
                />
              </Card>
            </Col>
          ))}
        </Row>
      )}

      <Modal
        title="新建数据集"
        open={modalOpen}
        onOk={handleCreate}
        onCancel={() => setModalOpen(false)}
        confirmLoading={createMutation.isPending}
      >
        <Form form={form} layout="vertical">
          <Form.Item name="name" label="名称" rules={[{ required: true, message: '请输入名称' }]}>
            <Input />
          </Form.Item>
          <Form.Item name="type" label="类型" rules={[{ required: true, message: '请选择类型' }]}>
            <Select options={[
              { label: '文本', value: 'text' },
              { label: '图片', value: 'image' },
              { label: '音频', value: 'audio' },
              { label: 'JSON', value: 'json' },
              { label: 'CSV', value: 'csv' },
            ]} />
          </Form.Item>
          <Form.Item name="description" label="描述">
            <Input.TextArea rows={3} />
          </Form.Item>
          <Form.Item name="file" label="文件">
            <Upload beforeUpload={() => false} maxCount={1}>
              <Button icon={<UploadOutlined />}>选择文件</Button>
            </Upload>
          </Form.Item>
        </Form>
      </Modal>
    </div>
  );
};

export default DatasetList;
