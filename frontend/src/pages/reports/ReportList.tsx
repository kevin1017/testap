import React, { useState } from 'react';
import { Table, Select, DatePicker, Space, Progress, Button } from 'antd';
import { EyeOutlined } from '@ant-design/icons';
import { useQuery } from '@tanstack/react-query';
import { useNavigate } from 'react-router-dom';
import { reportsApi } from '../../api/reports';
import { pipelinesApi } from '../../api/pipelines';
import type { Report } from '../../types';
import dayjs from 'dayjs';

const { RangePicker } = DatePicker;

const ReportList: React.FC = () => {
  const [page, setPage] = useState(1);
  const [pipelineFilter, setPipelineFilter] = useState<number | undefined>();
  const [dateRange, setDateRange] = useState<[string, string] | undefined>();
  const navigate = useNavigate();

  const { data, isLoading } = useQuery({
    queryKey: ['reports', page, pipelineFilter, dateRange],
    queryFn: () => reportsApi.list({
      page,
      page_size: 20,
      pipeline_id: pipelineFilter,
      start_date: dateRange?.[0],
      end_date: dateRange?.[1],
    }),
  });

  const { data: pipelinesData } = useQuery({
    queryKey: ['pipelines-for-report-filter'],
    queryFn: () => pipelinesApi.list({ page: 1, page_size: 100 }),
  });

  const columns = [
    { title: 'ID', dataIndex: 'id', key: 'id', width: 80 },
    { title: '流水线', dataIndex: 'pipeline_name', key: 'pipeline_name' },
    { title: '任务ID', dataIndex: 'task_id', key: 'task_id', width: 80 },
    {
      title: '通过率', dataIndex: 'pass_rate', key: 'pass_rate', width: 160,
      render: (rate: number) => (
        <Progress
          percent={Number((rate * 100).toFixed(1))}
          size="small"
          status={rate >= 0.9 ? 'success' : rate >= 0.6 ? 'normal' : 'exception'}
        />
      ),
    },
    { title: '总用例', dataIndex: 'total_cases', key: 'total_cases', width: 80 },
    {
      title: '通过/失败', key: 'pass_fail', width: 100,
      render: (_: unknown, r: Report) => (
        <span>
          <span style={{ color: '#52c41a' }}>{r.passed_cases}</span>
          {' / '}
          <span style={{ color: '#ff4d4f' }}>{r.failed_cases}</span>
        </span>
      ),
    },
    {
      title: '耗时', dataIndex: 'duration', key: 'duration', width: 100,
      render: (d: number) => d < 60 ? `${d}s` : `${Math.floor(d / 60)}m ${d % 60}s`,
    },
    { title: '创建时间', dataIndex: 'created_at', key: 'created_at', render: (t: string) => dayjs(t).format('MM-DD HH:mm') },
    {
      title: '操作', key: 'action', width: 100,
      render: (_: unknown, record: Report) => (
        <Button type="link" icon={<EyeOutlined />} onClick={() => navigate(`/reports/${record.id}`)}>详情</Button>
      ),
    },
  ];

  return (
    <div>
      <Space style={{ marginBottom: 16 }} wrap>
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

export default ReportList;
