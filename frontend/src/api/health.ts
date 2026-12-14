import { request } from './client';
import type { HealthResponse } from '../types/api';

export async function checkHealth(): Promise<HealthResponse> {
  return request<HealthResponse>('/api/health');
}
