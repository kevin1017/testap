import React, { useState } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { Card, Descriptions, Badge, Button, Spin, Tag, Segmented, message } from 'antd';
import { ArrowLeftOutlined } from '@ant-design/icons';
import { useQuery } from '@tanstack/react-query';
import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer } from 'recharts';
import { machinesApi } from '../../api/machines';
import dayjs from 'dayjs';

const MachineDetail: React.FC = () => {
  const { id } = useParams<{ id: string }>();
  const navigate = useNavigate();
  const machineId = Number(id);
  const [range, setRange] = useState('1h');

  const { data: machine, isLoading } = useQuery({
    queryKey: ['machine', machineId],
    queryFn: () => machinesApi.get(machineId),
    enabled: !!machineId,
  });

  const { data: metrics } = useQuery({
    queryKey: ['machine-metrics', machineId, range],
    queryFn: () => machinesApi.getMetrics(machineId, { range }),
    enabled: !!machineId,
    refetchInterval: 30000,
  });

  if (isLoading) return <Spin size="large" style={{ display: 'block', margin: '100px auto' }} />;
  if (!machine) { message.error('机器不存在'); return null; }

  const chartData = metrics?.map((m) => ({
    time: dayjs(m.timestamp).format('HH:mm'),
    CPU: Number((m.cpu_usage * 100).toFixed(1)),
    内存: Number((m.memory_usage * 100).toFixed(1)),
    GPU: Number((m.gpu_usage * 100).toFixed(1)),
  })) || [];

  return (
    <div>
      <Button icon={<ArrowLeftOutlined />} onClick={() => navigate('/machines')} style={{ marginBottom: 16 }}>
        返回列表
      </Button>

      <Card style={{ marginBottom: 24 }}>
        <Descriptions title={machine.name} bordered column={2}>
          <Descriptions.Item label="IP">{machine.host}:{machine.port}</Descriptions.Item>
          <Descriptions.Item label="状态">
            <Badge status={machine.status === 'online' ? 'success' : 'default'} text={machine.status === 'online' ? '在线' : '离线'} />
          </Descriptions.Item>
          <Descriptions.Item label="CPU">{machine.cpu_cores} 核</Descriptions.Item>
          <Descriptions.Item label="内存">{machine.memory_gb} GB</Descriptions.Item>
          <Descriptions.Item label="GPU">{machine.gpu_count > 0 ? `${machine.gpu_count}x ${machine.gpu_model}` : '无'}</Descriptions.Item>
          <Descriptions.Item label="标签">{machine.tags?.map((t) => <Tag key={t}>{t}</Tag>) || '-'}</Descriptions.Item>
        </Descriptions>
      </Card>

      <Card title="资源监控" extra={
        <Segmented
          value={range}
          onChange={(v) => setRange(v as string)}
          options={[
            { label: '1小时', value: '1h' },
            { label: '6小时', value: '6h' },
            { label: '24小时', value: '24h' },
            { label: '7天', value: '7d' },
          ]}
        />
      }>
        <ResponsiveContainer width="100%" height={400}>
          <LineChart data={chartData}>
            <CartesianGrid strokeDasharray="3 3" />
            <XAxis dataKey="time" />
            <YAxis domain={[0, 100]} unit="%" />
            <Tooltip />
            <Legend />
            <Line type="monotone" dataKey="CPU" stroke="#1890ff" strokeWidth={2} dot={false} />
            <Line type="monotone" dataKey="内存" stroke="#52c41a" strokeWidth={2} dot={false} />
            <Line type="monotone" dataKey="GPU" stroke="#722ed1" strokeWidth={2} dot={false} />
          </LineChart>
        </ResponsiveContainer>
      </Card>
    </div>
  );
};

export default MachineDetail;
