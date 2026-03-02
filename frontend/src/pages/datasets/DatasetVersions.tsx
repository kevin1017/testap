import React from 'react';
import { Table, Button, Popconfirm, message } from 'antd';
import { RollbackOutlined } from '@ant-design/icons';
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { datasetsApi } from '../../api/datasets';
import type { DatasetVersion } from '../../types';
import dayjs from 'dayjs';

function formatSize(bytes: number): string {
  if (bytes < 1024) return bytes + ' B';
  if (bytes < 1024 * 1024) return (bytes / 1024).toFixed(1) + ' KB';
  if (bytes < 1024 * 1024 * 1024) return (bytes / (1024 * 1024)).toFixed(1) + ' MB';
  return (bytes / (1024 * 1024 * 1024)).toFixed(2) + ' GB';
}

const DatasetVersions: React.FC<{ datasetId: number }> = ({ datasetId }) => {
  const queryClient = useQueryClient();

  const { data: versions, isLoading } = useQuery({
    queryKey: ['dataset-versions', datasetId],
    queryFn: () => datasetsApi.getVersions(datasetId),
    enabled: !!datasetId,
  });

  const rollbackMutation = useMutation({
    mutationFn: (version: number) => datasetsApi.rollback(datasetId, version),
    onSuccess: () => {
      message.success('回滚成功');
      queryClient.invalidateQueries({ queryKey: ['dataset', datasetId] });
      queryClient.invalidateQueries({ queryKey: ['dataset-versions', datasetId] });
    },
  });

  const columns = [
    { title: '版本号', dataIndex: 'version', key: 'version', render: (v: number) => `v${v}` },
    { title: '文件大小', dataIndex: 'file_size', key: 'file_size', render: (s: number) => formatSize(s) },
    { title: '变更说明', dataIndex: 'change_log', key: 'change_log', render: (t: string) => t || '-' },
    { title: '创建时间', dataIndex: 'created_at', key: 'created_at', render: (t: string) => dayjs(t).format('YYYY-MM-DD HH:mm:ss') },
    {
      title: '操作', key: 'action', render: (_: unknown, record: DatasetVersion) => (
        <Popconfirm title={`确定回滚到 v${record.version}？`} onConfirm={() => rollbackMutation.mutate(record.version)}>
          <Button type="link" icon={<RollbackOutlined />} loading={rollbackMutation.isPending}>回滚</Button>
        </Popconfirm>
      ),
    },
  ];

  return (
    <Table
      rowKey="id"
      columns={columns}
      dataSource={versions}
      loading={isLoading}
      pagination={false}
    />
  );
};

export default DatasetVersions;
