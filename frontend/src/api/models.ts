import { request } from './client';
import type { ModelInfoResponse } from '../types/api';

export async function getModelInfo(): Promise<ModelInfoResponse> {
  return request<ModelInfoResponse>('/api/model/info');
}
