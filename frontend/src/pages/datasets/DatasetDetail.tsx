import React from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { Descriptions, Card, Tabs, Button, Spin, Tag, message } from 'antd';
import { ArrowLeftOutlined } from '@ant-design/icons';
import { useQuery } from '@tanstack/react-query';
import { datasetsApi } from '../../api/datasets';
import dayjs from 'dayjs';
import DatasetVersions from './DatasetVersions';

function formatSize(bytes: number): string {
  if (bytes < 1024) return bytes + ' B';
  if (bytes < 1024 * 1024) return (bytes / 1024).toFixed(1) + ' KB';
  if (bytes < 1024 * 1024 * 1024) return (bytes / (1024 * 1024)).toFixed(1) + ' MB';
  return (bytes / (1024 * 1024 * 1024)).toFixed(2) + ' GB';
}

const DatasetDetail: React.FC = () => {
  const { id } = useParams<{ id: string }>();
  const navigate = useNavigate();
  const datasetId = Number(id);

  const { data: dataset, isLoading } = useQuery({
    queryKey: ['dataset', datasetId],
    queryFn: () => datasetsApi.get(datasetId),
    enabled: !!datasetId,
  });

  const { data: preview } = useQuery({
    queryKey: ['dataset-preview', datasetId],
    queryFn: () => datasetsApi.preview(datasetId),
    enabled: !!datasetId,
  });

  if (isLoading) return <Spin size="large" style={{ display: 'block', margin: '100px auto' }} />;
  if (!dataset) { message.error('数据集不存在'); return null; }

  const renderPreview = () => {
    if (!preview) return <div style={{ color: '#999' }}>暂无预览</div>;
    if (dataset.type === 'image') {
      return <img src={preview} alt={dataset.name} style={{ maxWidth: '100%', maxHeight: 500 }} />;
    }
    if (dataset.type === 'audio') {
      return <audio controls src={preview} />;
    }
    return (
      <pre style={{ background: '#f5f5f5', padding: 16, borderRadius: 8, maxHeight: 500, overflow: 'auto', whiteSpace: 'pre-wrap' }}>
        {preview}
      </pre>
    );
  };

  return (
    <div>
      <Button icon={<ArrowLeftOutlined />} onClick={() => navigate('/datasets')} style={{ marginBottom: 16 }}>
        返回列表
      </Button>
      <Card>
        <Descriptions title={dataset.name} bordered column={2}>
          <Descriptions.Item label="类型"><Tag color="blue">{dataset.type}</Tag></Descriptions.Item>
          <Descriptions.Item label="大小">{formatSize(dataset.file_size)}</Descriptions.Item>
          <Descriptions.Item label="当前版本">v{dataset.version}</Descriptions.Item>
          <Descriptions.Item label="创建时间">{dayjs(dataset.created_at).format('YYYY-MM-DD HH:mm:ss')}</Descriptions.Item>
          <Descriptions.Item label="描述" span={2}>{dataset.description || '-'}</Descriptions.Item>
        </Descriptions>
      </Card>

      <Tabs
        style={{ marginTop: 24 }}
        items={[
          {
            key: 'preview',
            label: '内容预览',
            children: <Card>{renderPreview()}</Card>,
          },
          {
            key: 'versions',
            label: '版本历史',
            children: <DatasetVersions datasetId={datasetId} />,
          },
        ]}
      />
    </div>
  );
};

export default DatasetDetail;
