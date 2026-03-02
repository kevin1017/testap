import client from './client';
import type { Machine, MachineMetrics, PaginatedResponse } from '../types';

export const machinesApi = {
  list(params?: { page?: number; page_size?: number; status?: string }): Promise<PaginatedResponse<Machine>> {
    return client.get('/machines', { params });
  },
  get(id: number): Promise<Machine> {
    return client.get(`/machines/${id}`);
  },
  create(data: Partial<Machine>): Promise<Machine> {
    return client.post('/machines', data);
  },
  update(id: number, data: Partial<Machine>): Promise<Machine> {
    return client.put(`/machines/${id}`, data);
  },
  delete(id: number): Promise<void> {
    return client.delete(`/machines/${id}`);
  },
  toggleStatus(id: number, status: 'online' | 'offline'): Promise<Machine> {
    return client.patch(`/machines/${id}/status`, { status });
  },
  getMetrics(id: number, params?: { range?: string }): Promise<MachineMetrics[]> {
    return client.get(`/machines/${id}/metrics`, { params });
  },
};
