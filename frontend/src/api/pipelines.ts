import client from './client';
import type { Pipeline, PipelineCreateRequest, PaginatedResponse } from '../types';

export const pipelinesApi = {
  list(params?: { page?: number; page_size?: number; status?: string }): Promise<PaginatedResponse<Pipeline>> {
    return client.get('/pipelines', { params });
  },
  get(id: number): Promise<Pipeline> {
    return client.get(`/pipelines/${id}`);
  },
  create(data: PipelineCreateRequest): Promise<Pipeline> {
    return client.post('/pipelines', data);
  },
  update(id: number, data: Partial<PipelineCreateRequest>): Promise<Pipeline> {
    return client.put(`/pipelines/${id}`, data);
  },
  delete(id: number): Promise<void> {
    return client.delete(`/pipelines/${id}`);
  },
  run(id: number, machineId: number): Promise<{ task_id: number }> {
    return client.post(`/pipelines/${id}/run`, { machine_id: machineId });
  },
};
