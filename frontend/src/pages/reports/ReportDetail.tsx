import React from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { Card, Row, Col, Statistic, Table, Tag, Button, Space, Spin, Dropdown, message } from 'antd';
import { ArrowLeftOutlined, DownloadOutlined, CheckCircleOutlined, CloseCircleOutlined, ClockCircleOutlined, PercentageOutlined, UnorderedListOutlined } from '@ant-design/icons';
import { useQuery } from '@tanstack/react-query';
import { PieChart, Pie, Cell, LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer } from 'recharts';
import { reportsApi } from '../../api/reports';
import type { ReportCase } from '../../types';
import dayjs from 'dayjs';

const COLORS = ['#52c41a', '#ff4d4f', '#d9d9d9'];

const ReportDetail: React.FC = () => {
  const { id } = useParams<{ id: string }>();
  const navigate = useNavigate();
  const reportId = Number(id);

  const { data: report, isLoading } = useQuery({
    queryKey: ['report', reportId],
    queryFn: () => reportsApi.get(reportId),
    enabled: !!reportId,
  });

  const { data: statistics } = useQuery({
    queryKey: ['pipeline-statistics', report?.pipeline_id],
    queryFn: () => reportsApi.getPipelineStatistics(report!.pipeline_id, { days: 30 }),
    enabled: !!report?.pipeline_id,
  });

  const handleExport = async (format: 'html' | 'pdf') => {
    try {
      const blob = format === 'html'
        ? await reportsApi.exportHtml(reportId)
        : await reportsApi.exportPdf(reportId);
      const url = window.URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.href = url;
      a.download = `report-${reportId}.${format}`;
      a.click();
      window.URL.revokeObjectURL(url);
    } catch {
      message.error('导出失败');
    }
  };

  if (isLoading) return <Spin size="large" style={{ display: 'block', margin: '100px auto' }} />;
  if (!report) return null;

  const pieData = [
    { name: '通过', value: report.passed_cases },
    { name: '失败', value: report.failed_cases },
    { name: '跳过', value: report.total_cases - report.passed_cases - report.failed_cases },
  ].filter((d) => d.value > 0);

  const trendData = statistics?.map((s) => ({
    date: dayjs(s.date).format('MM-DD'),
    通过率: Number((s.pass_rate * 100).toFixed(1)),
    耗时: s.duration,
  })) || [];

  const caseColumns = [
    { title: '用例名称', dataIndex: 'name', key: 'name' },
    {
      title: '状态', dataIndex: 'status', key: 'status',
      render: (s: string) => (
        <Tag color={s === 'passed' ? 'green' : s === 'failed' ? 'red' : 'default'}>
          {s === 'passed' ? '通过' : s === 'failed' ? '失败' : '跳过'}
        </Tag>
      ),
    },
    {
      title: '耗时', dataIndex: 'duration', key: 'duration',
      render: (d: number) => `${d < 1 ? (d * 1000).toFixed(0) + 'ms' : d.toFixed(2) + 's'}`,
    },
    {
      title: '错误信息', dataIndex: 'error_message', key: 'error_message',
      render: (msg: string | null) => msg ? <span style={{ color: '#ff4d4f' }}>{msg}</span> : '-',
    },
  ];

  return (
    <div>
      <Space style={{ marginBottom: 16, justifyContent: 'space-between', width: '100%' }}>
        <Button icon={<ArrowLeftOutlined />} onClick={() => navigate('/reports')}>返回列表</Button>
        <Dropdown menu={{
          items: [
            { key: 'html', label: '导出 HTML', onClick: () => handleExport('html') },
            { key: 'pdf', label: '导出 PDF', onClick: () => handleExport('pdf') },
          ],
        }}>
          <Button icon={<DownloadOutlined />}>导出报告</Button>
        </Dropdown>
      </Space>

      {/* Stats cards */}
      <Row gutter={16} style={{ marginBottom: 24 }}>
        <Col span={4}><Card><Statistic title="总用例" value={report.total_cases} prefix={<UnorderedListOutlined />} /></Card></Col>
        <Col span={4}><Card><Statistic title="通过" value={report.passed_cases} valueStyle={{ color: '#52c41a' }} prefix={<CheckCircleOutlined />} /></Card></Col>
        <Col span={4}><Card><Statistic title="失败" value={report.failed_cases} valueStyle={{ color: '#ff4d4f' }} prefix={<CloseCircleOutlined />} /></Card></Col>
        <Col span={6}><Card><Statistic title="通过率" value={Number((report.pass_rate * 100).toFixed(1))} suffix="%" prefix={<PercentageOutlined />} /></Card></Col>
        <Col span={6}><Card><Statistic title="总耗时" value={report.duration < 60 ? `${report.duration}s` : `${Math.floor(report.duration / 60)}m ${report.duration % 60}s`} prefix={<ClockCircleOutlined />} /></Card></Col>
      </Row>

      {/* Charts */}
      <Row gutter={16} style={{ marginBottom: 24 }}>
        <Col span={8}>
          <Card title="通过率分布">
            <ResponsiveContainer width="100%" height={250}>
              <PieChart>
                <Pie data={pieData} cx="50%" cy="50%" innerRadius={50} outerRadius={90} dataKey="value" label={({ name, percent }) => `${name} ${(percent * 100).toFixed(0)}%`}>
                  {pieData.map((_, index) => <Cell key={index} fill={COLORS[index % COLORS.length]} />)}
                </Pie>
                <Tooltip />
              </PieChart>
            </ResponsiveContainer>
          </Card>
        </Col>
        <Col span={16}>
          <Card title="趋势(近30天)">
            <ResponsiveContainer width="100%" height={250}>
              <LineChart data={trendData}>
                <CartesianGrid strokeDasharray="3 3" />
                <XAxis dataKey="date" />
                <YAxis yAxisId="left" domain={[0, 100]} unit="%" />
                <YAxis yAxisId="right" orientation="right" unit="s" />
                <Tooltip />
                <Legend />
                <Line yAxisId="left" type="monotone" dataKey="通过率" stroke="#52c41a" strokeWidth={2} />
                <Line yAxisId="right" type="monotone" dataKey="耗时" stroke="#1890ff" strokeWidth={2} />
              </LineChart>
            </ResponsiveContainer>
          </Card>
        </Col>
      </Row>

      {/* Case details */}
      <Card title="用例详情">
        <Table
          rowKey="id"
          columns={caseColumns}
          dataSource={report.cases}
          pagination={{ pageSize: 20 }}
        />
      </Card>
    </div>
  );
};

export default ReportDetail;
