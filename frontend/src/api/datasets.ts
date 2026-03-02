import client from './client';
import type { Dataset, DatasetVersion, PaginatedResponse } from '../types';

export const datasetsApi = {
  list(params?: { page?: number; page_size?: number; name?: string; type?: string }): Promise<PaginatedResponse<Dataset>> {
    return client.get('/datasets', { params });
  },
  get(id: number): Promise<Dataset> {
    return client.get(`/datasets/${id}`);
  },
  create(data: FormData): Promise<Dataset> {
    return client.post('/datasets', data, {
      headers: { 'Content-Type': 'multipart/form-data' },
    });
  },
  update(id: number, data: Partial<Dataset>): Promise<Dataset> {
    return client.put(`/datasets/${id}`, data);
  },
  delete(id: number): Promise<void> {
    return client.delete(`/datasets/${id}`);
  },
  getVersions(id: number): Promise<DatasetVersion[]> {
    return client.get(`/datasets/${id}/versions`);
  },
  rollback(id: number, version: number): Promise<Dataset> {
    return client.post(`/datasets/${id}/versions/${version}/rollback`);
  },
  preview(id: number): Promise<string> {
    return client.get(`/datasets/${id}/preview`);
  },
};
