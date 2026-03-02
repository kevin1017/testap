import React from 'react';
import { Row, Col, Card, Statistic, Spin } from 'antd';
import {
  DatabaseOutlined,
  DesktopOutlined,
  NodeIndexOutlined,
  PlayCircleOutlined,
  CheckCircleOutlined,
} from '@ant-design/icons';
import { useQuery } from '@tanstack/react-query';
import { reportsApi } from '../../api/reports';

const Dashboard: React.FC = () => {
  const { data: stats, isLoading } = useQuery({
    queryKey: ['dashboard-stats'],
    queryFn: () => reportsApi.getDashboardStats(),
    refetchInterval: 30000,
  });

  if (isLoading) {
    return <Spin size="large" style={{ display: 'block', margin: '100px auto' }} />;
  }

  const items = [
    { title: '数据集总数', value: stats?.total_datasets ?? 0, icon: <DatabaseOutlined />, color: '#1890ff' },
    { title: '在线机器', value: `${stats?.online_machines ?? 0} / ${stats?.total_machines ?? 0}`, icon: <DesktopOutlined />, color: '#52c41a' },
    { title: '活跃流水线', value: `${stats?.active_pipelines ?? 0} / ${stats?.total_pipelines ?? 0}`, icon: <NodeIndexOutlined />, color: '#722ed1' },
    { title: '运行中任务', value: stats?.running_tasks ?? 0, icon: <PlayCircleOutlined />, color: '#fa8c16' },
    { title: '近期通过率', value: `${((stats?.recent_pass_rate ?? 0) * 100).toFixed(1)}%`, icon: <CheckCircleOutlined />, color: '#13c2c2' },
  ];

  return (
    <div>
      <h2 style={{ marginBottom: 24 }}>概览</h2>
      <Row gutter={[16, 16]}>
        {items.map((item) => (
          <Col xs={24} sm={12} md={8} lg={6} xl={4} key={item.title}>
            <Card>
              <Statistic
                title={item.title}
                value={item.value}
                prefix={React.cloneElement(item.icon as React.ReactElement, { style: { color: item.color } })}
              />
            </Card>
          </Col>
        ))}
      </Row>
    </div>
  );
};

export default Dashboard;
