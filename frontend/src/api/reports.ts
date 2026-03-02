import client from './client';
import type { Report, ReportDetail, PaginatedResponse, PipelineStatistic, DashboardStats } from '../types';

export const reportsApi = {
  list(params?: {
    page?: number;
    page_size?: number;
    pipeline_id?: number;
    start_date?: string;
    end_date?: string;
  }): Promise<PaginatedResponse<Report>> {
    return client.get('/reports', { params });
  },
  get(id: number): Promise<ReportDetail> {
    return client.get(`/reports/${id}`);
  },
  exportHtml(id: number): Promise<Blob> {
    return client.get(`/reports/${id}/export/html`, { responseType: 'blob' });
  },
  exportPdf(id: number): Promise<Blob> {
    return client.get(`/reports/${id}/export/pdf`, { responseType: 'blob' });
  },
  getPipelineStatistics(pipelineId: number, params?: { days?: number }): Promise<PipelineStatistic[]> {
    return client.get(`/reports/pipelines/${pipelineId}/statistics`, { params });
  },
  getDashboardStats(): Promise<DashboardStats> {
    return client.get('/dashboard/stats');
  },
};
