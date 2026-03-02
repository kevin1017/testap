import client from './client';
import type { Task, TaskDetail, PaginatedResponse } from '../types';

export const tasksApi = {
  list(params?: {
    page?: number;
    page_size?: number;
    status?: string;
    pipeline_id?: number;
    start_date?: string;
    end_date?: string;
  }): Promise<PaginatedResponse<Task>> {
    return client.get('/tasks', { params });
  },
  get(id: number): Promise<TaskDetail> {
    return client.get(`/tasks/${id}`);
  },
  cancel(id: number): Promise<Task> {
    return client.post(`/tasks/${id}/cancel`);
  },
};
