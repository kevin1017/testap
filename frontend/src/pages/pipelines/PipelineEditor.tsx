import React, { useState, useCallback, useRef, useMemo } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { Button, Space, Input, Modal, Form, message, Spin, Card, Select } from 'antd';
import { SaveOutlined, ArrowLeftOutlined, ClockCircleOutlined } from '@ant-design/icons';
import ReactFlow, {
  Background,
  Controls,
  MiniMap,
  addEdge,
  useNodesState,
  useEdgesState,
  type Connection,
  type Edge,
  type Node,
  type NodeTypes,
  Handle,
  Position,
  type NodeProps,
} from 'reactflow';
import 'reactflow/dist/style.css';
import Editor from '@monaco-editor/react';
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { pipelinesApi } from '../../api/pipelines';
import { datasetsApi } from '../../api/datasets';
import type { PipelineNodeConfig, PipelineNode, NodeType } from '../../types';

// ---- Custom Node Component ----
const nodeColorMap: Record<string, string> = {
  datasource: '#1890ff',
  script: '#52c41a',
  assertion: '#fa8c16',
  notification: '#722ed1',
  report: '#13c2c2',
};

const nodeLabelMap: Record<string, string> = {
  datasource: '数据源',
  script: '脚本',
  assertion: '断言',
  notification: '通知',
  report: '报告',
};

function CustomNode({ data, selected }: NodeProps<PipelineNodeConfig>) {
  const color = nodeColorMap[data.type] || '#999';
  return (
    <div style={{
      padding: '8px 16px',
      border: `2px solid ${selected ? '#000' : color}`,
      borderRadius: 8,
      background: '#fff',
      minWidth: 120,
      textAlign: 'center',
    }}>
      <Handle type="target" position={Position.Top} />
      <div style={{ fontSize: 10, color, fontWeight: 'bold', marginBottom: 2 }}>
        {nodeLabelMap[data.type] || data.type}
      </div>
      <div style={{ fontSize: 13 }}>{data.name || '未命名'}</div>
      <Handle type="source" position={Position.Bottom} />
    </div>
  );
}

const nodeTypes: NodeTypes = { custom: CustomNode };

// ---- Drag Panel ----
const nodeTemplates: { type: NodeType; label: string }[] = [
  { type: 'datasource', label: '数据源' },
  { type: 'script', label: '脚本' },
  { type: 'assertion', label: '断言' },
  { type: 'notification', label: '通知' },
  { type: 'report', label: '报告' },
];

const PipelineEditor: React.FC = () => {
  const { id } = useParams<{ id: string }>();
  const navigate = useNavigate();
  const queryClient = useQueryClient();
  const isNew = id === 'new';
  const pipelineId = isNew ? 0 : Number(id);

  const [pipelineName, setPipelineName] = useState('');
  const [cronExpression, setCronExpression] = useState('');
  const [cronModalOpen, setCronModalOpen] = useState(false);
  const [selectedNode, setSelectedNode] = useState<Node<PipelineNodeConfig> | null>(null);

  const [nodes, setNodes, onNodesChange] = useNodesState([]);
  const [edges, setEdges, onEdgesChange] = useEdgesState([]);
  const reactFlowWrapper = useRef<HTMLDivElement>(null);
  const nodeIdCounter = useRef(1);

  // Load existing pipeline
  const { data: pipelineData, isLoading } = useQuery({
    queryKey: ['pipeline', pipelineId],
    queryFn: () => pipelinesApi.get(pipelineId),
    enabled: !isNew && !!pipelineId,
    refetchOnWindowFocus: false,
  });

  // Sync pipeline data to local state
  const pipelineDataLoaded = useRef(false);
  React.useEffect(() => {
    if (pipelineData && !pipelineDataLoaded.current) {
      pipelineDataLoaded.current = true;
      setPipelineName(pipelineData.name);
      setCronExpression(pipelineData.cron_expression || '');
      if (pipelineData.nodes?.length) {
        setNodes(pipelineData.nodes.map((n: PipelineNode) => ({ ...n, type: 'custom' as const })));
        nodeIdCounter.current = Math.max(...pipelineData.nodes.map((n: PipelineNode) => parseInt(n.id.replace('node-', '')) || 0)) + 1;
      }
      if (pipelineData.edges?.length) {
        setEdges(pipelineData.edges);
      }
    }
  }, [pipelineData, setNodes, setEdges]);

  // Dataset list for datasource nodes
  const { data: datasetsData } = useQuery({
    queryKey: ['datasets-all'],
    queryFn: () => datasetsApi.list({ page: 1, page_size: 100 }),
  });

  const onConnect = useCallback((params: Connection) => {
    setEdges((eds) => addEdge({ ...params, animated: true }, eds));
  }, [setEdges]);

  const onDragOver = useCallback((event: React.DragEvent) => {
    event.preventDefault();
    event.dataTransfer.dropEffect = 'move';
  }, []);

  const onDrop = useCallback((event: React.DragEvent) => {
    event.preventDefault();
    const nodeType = event.dataTransfer.getData('application/reactflow') as NodeType;
    if (!nodeType) return;
    const bounds = reactFlowWrapper.current?.getBoundingClientRect();
    if (!bounds) return;
    const position = {
      x: event.clientX - bounds.left - 60,
      y: event.clientY - bounds.top - 20,
    };
    const newNode: Node<PipelineNodeConfig> = {
      id: `node-${nodeIdCounter.current++}`,
      type: 'custom',
      position,
      data: { name: `${nodeLabelMap[nodeType]}节点`, type: nodeType },
    };
    setNodes((nds) => [...nds, newNode]);
  }, [setNodes]);

  const onNodeClick = useCallback((_: React.MouseEvent, node: Node<PipelineNodeConfig>) => {
    setSelectedNode(node);
  }, []);

  const updateNodeData = useCallback((key: string, value: unknown) => {
    if (!selectedNode) return;
    setNodes((nds) =>
      nds.map((n) => n.id === selectedNode.id ? { ...n, data: { ...n.data, [key]: value } } : n)
    );
    setSelectedNode((prev) => prev ? { ...prev, data: { ...prev.data, [key]: value } } : null);
  }, [selectedNode, setNodes]);

  const saveMutation = useMutation({
    mutationFn: () => {
      const payload = {
        name: pipelineName,
        cron_expression: cronExpression || undefined,
        nodes: nodes.map((n) => ({ id: n.id, type: n.type!, position: n.position, data: n.data })),
        edges: edges.map((e: Edge) => ({ id: e.id, source: e.source, target: e.target })),
      };
      if (isNew) return pipelinesApi.create(payload);
      return pipelinesApi.update(pipelineId, payload);
    },
    onSuccess: () => {
      message.success('保存成功');
      queryClient.invalidateQueries({ queryKey: ['pipelines'] });
      if (isNew) navigate('/pipelines');
    },
  });

  if (!isNew && isLoading) {
    return <Spin size="large" style={{ display: 'block', margin: '100px auto' }} />;
  }

  return (
    <div style={{ display: 'flex', flexDirection: 'column', height: 'calc(100vh - 160px)' }}>
      {/* Toolbar */}
      <Space style={{ marginBottom: 12, justifyContent: 'space-between', width: '100%' }} align="center">
        <Space>
          <Button icon={<ArrowLeftOutlined />} onClick={() => navigate('/pipelines')}>返回</Button>
          <Input
            placeholder="流水线名称"
            value={pipelineName}
            onChange={(e) => setPipelineName(e.target.value)}
            style={{ width: 240 }}
          />
        </Space>
        <Space>
          <Button icon={<ClockCircleOutlined />} onClick={() => setCronModalOpen(true)}>
            Cron: {cronExpression || '未设置'}
          </Button>
          <Button type="primary" icon={<SaveOutlined />} loading={saveMutation.isPending} onClick={() => saveMutation.mutate()}>
            保存
          </Button>
        </Space>
      </Space>

      <div style={{ display: 'flex', flex: 1, gap: 12 }}>
        {/* Left: Node templates */}
        <Card size="small" title="节点类型" style={{ width: 140, flexShrink: 0 }}>
          {nodeTemplates.map((t) => (
            <div
              key={t.type}
              draggable
              onDragStart={(e) => e.dataTransfer.setData('application/reactflow', t.type)}
              style={{
                padding: '8px 12px',
                marginBottom: 8,
                border: `2px solid ${nodeColorMap[t.type]}`,
                borderRadius: 6,
                cursor: 'grab',
                textAlign: 'center',
                fontSize: 13,
                background: '#fafafa',
              }}
            >
              {t.label}
            </div>
          ))}
        </Card>

        {/* Center: React Flow Canvas */}
        <div ref={reactFlowWrapper} style={{ flex: 1, border: '1px solid #d9d9d9', borderRadius: 8 }}>
          <ReactFlow
            nodes={nodes}
            edges={edges}
            onNodesChange={onNodesChange}
            onEdgesChange={onEdgesChange}
            onConnect={onConnect}
            onDragOver={onDragOver}
            onDrop={onDrop}
            onNodeClick={onNodeClick}
            nodeTypes={nodeTypes}
            fitView
          >
            <Background />
            <Controls />
            <MiniMap />
          </ReactFlow>
        </div>

        {/* Right: Node config panel */}
        <Card size="small" title="节点配置" style={{ width: 320, flexShrink: 0, overflow: 'auto' }}>
          {selectedNode ? (
            <div>
              <div style={{ marginBottom: 12 }}>
                <label style={{ display: 'block', marginBottom: 4, fontWeight: 500 }}>节点名称</label>
                <Input
                  value={selectedNode.data.name}
                  onChange={(e) => updateNodeData('name', e.target.value)}
                />
              </div>

              {selectedNode.data.type === 'script' && (
                <>
                  <div style={{ marginBottom: 12 }}>
                    <label style={{ display: 'block', marginBottom: 4, fontWeight: 500 }}>脚本类型</label>
                    <Select
                      value={selectedNode.data.script_type || 'shell'}
                      onChange={(v) => updateNodeData('script_type', v)}
                      style={{ width: '100%' }}
                      options={[
                        { label: 'Shell', value: 'shell' },
                        { label: 'Python', value: 'python' },
                      ]}
                    />
                  </div>
                  <div style={{ marginBottom: 12 }}>
                    <label style={{ display: 'block', marginBottom: 4, fontWeight: 500 }}>脚本内容</label>
                    <div style={{ border: '1px solid #d9d9d9', borderRadius: 4 }}>
                      <Editor
                        height="300px"
                        language={selectedNode.data.script_type === 'python' ? 'python' : 'shell'}
                        value={selectedNode.data.script_content || ''}
                        onChange={(v) => updateNodeData('script_content', v || '')}
                        options={{ minimap: { enabled: false }, fontSize: 13, lineNumbers: 'on', scrollBeyondLastLine: false }}
                      />
                    </div>
                  </div>
                </>
              )}

              {selectedNode.data.type === 'datasource' && (
                <div style={{ marginBottom: 12 }}>
                  <label style={{ display: 'block', marginBottom: 4, fontWeight: 500 }}>数据集</label>
                  <Select
                    value={selectedNode.data.dataset_id}
                    onChange={(v) => updateNodeData('dataset_id', v)}
                    style={{ width: '100%' }}
                    placeholder="选择数据集"
                    options={datasetsData?.items?.map((d) => ({ label: d.name, value: d.id })) || []}
                  />
                </div>
              )}

              {selectedNode.data.type === 'assertion' && (
                <>
                  <div style={{ marginBottom: 12 }}>
                    <label style={{ display: 'block', marginBottom: 4, fontWeight: 500 }}>断言类型</label>
                    <Select
                      value={selectedNode.data.assertion_type || 'equals'}
                      onChange={(v) => updateNodeData('assertion_type', v)}
                      style={{ width: '100%' }}
                      options={[
                        { label: '等于', value: 'equals' },
                        { label: '包含', value: 'contains' },
                        { label: '正则匹配', value: 'regex' },
                        { label: '状态码', value: 'status_code' },
                      ]}
                    />
                  </div>
                  <div style={{ marginBottom: 12 }}>
                    <label style={{ display: 'block', marginBottom: 4, fontWeight: 500 }}>期望值</label>
                    <Input
                      value={selectedNode.data.expected_value}
                      onChange={(e) => updateNodeData('expected_value', e.target.value)}
                    />
                  </div>
                </>
              )}

              {selectedNode.data.type === 'notification' && (
                <>
                  <div style={{ marginBottom: 12 }}>
                    <label style={{ display: 'block', marginBottom: 4, fontWeight: 500 }}>通知渠道</label>
                    <Select
                      value={selectedNode.data.notification_channel || 'email'}
                      onChange={(v) => updateNodeData('notification_channel', v)}
                      style={{ width: '100%' }}
                      options={[
                        { label: '邮件', value: 'email' },
                        { label: 'Webhook', value: 'webhook' },
                        { label: '钉钉', value: 'dingtalk' },
                      ]}
                    />
                  </div>
                  <div style={{ marginBottom: 12 }}>
                    <label style={{ display: 'block', marginBottom: 4, fontWeight: 500 }}>模板</label>
                    <Input.TextArea
                      rows={4}
                      value={selectedNode.data.notification_template}
                      onChange={(e) => updateNodeData('notification_template', e.target.value)}
                    />
                  </div>
                </>
              )}

              {selectedNode.data.type === 'report' && (
                <div style={{ marginBottom: 12 }}>
                  <label style={{ display: 'block', marginBottom: 4, fontWeight: 500 }}>报告格式</label>
                  <Select
                    value={selectedNode.data.report_format || 'html'}
                    onChange={(v) => updateNodeData('report_format', v)}
                    style={{ width: '100%' }}
                    options={[
                      { label: 'HTML', value: 'html' },
                      { label: 'PDF', value: 'pdf' },
                      { label: 'JSON', value: 'json' },
                    ]}
                  />
                </div>
              )}
            </div>
          ) : (
            <div style={{ color: '#999', textAlign: 'center', padding: '40px 0' }}>
              点击画布中的节点进行配置
            </div>
          )}
        </Card>
      </div>

      {/* Cron Modal */}
      <Modal
        title="Cron 定时配置"
        open={cronModalOpen}
        onOk={() => setCronModalOpen(false)}
        onCancel={() => setCronModalOpen(false)}
      >
        <Form layout="vertical">
          <Form.Item label="Cron 表达式" help="例如: 0 0 * * * (每天0点执行)">
            <Input
              value={cronExpression}
              onChange={(e) => setCronExpression(e.target.value)}
              placeholder="* * * * *"
            />
          </Form.Item>
        </Form>
      </Modal>
    </div>
  );
};

export default PipelineEditor;
