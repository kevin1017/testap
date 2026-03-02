import { useEffect, useRef, useState, useCallback } from 'react';
import { useAuthStore } from '../stores/authStore';

interface UseWebSocketReturn {
  logs: string[];
  status: 'connecting' | 'connected' | 'disconnected';
  taskStatus: string | null;
}

export function useWebSocket(taskId: number | null): UseWebSocketReturn {
  const [logs, setLogs] = useState<string[]>([]);
  const [status, setStatus] = useState<'connecting' | 'connected' | 'disconnected'>('disconnected');
  const [taskStatus, setTaskStatus] = useState<string | null>(null);
  const wsRef = useRef<WebSocket | null>(null);
  const reconnectTimerRef = useRef<ReturnType<typeof setTimeout>>();

  const connect = useCallback(() => {
    if (!taskId) return;
    const token = useAuthStore.getState().token;
    const protocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:';
    const host = window.location.host;
    const url = `${protocol}//${host}/ws/tasks/${taskId}/logs?token=${token}`;

    setStatus('connecting');
    const ws = new WebSocket(url);
    wsRef.current = ws;

    ws.onopen = () => setStatus('connected');

    ws.onmessage = (event) => {
      try {
        const msg = JSON.parse(event.data);
        if (msg.type === 'log') {
          setLogs((prev) => [...prev, msg.data]);
        } else if (msg.type === 'status_change') {
          setTaskStatus(msg.data);
          if (msg.data === 'success' || msg.data === 'failed' || msg.data === 'cancelled') {
            ws.close();
          }
        }
      } catch {
        setLogs((prev) => [...prev, event.data]);
      }
    };

    ws.onclose = () => {
      setStatus('disconnected');
      if (taskStatus !== 'success' && taskStatus !== 'failed' && taskStatus !== 'cancelled') {
        reconnectTimerRef.current = setTimeout(connect, 3000);
      }
    };

    ws.onerror = () => ws.close();
  }, [taskId, taskStatus]);

  useEffect(() => {
    setLogs([]);
    setTaskStatus(null);
    connect();
    return () => {
      clearTimeout(reconnectTimerRef.current);
      wsRef.current?.close();
    };
  }, [taskId, connect]);

  return { logs, status, taskStatus };
}
