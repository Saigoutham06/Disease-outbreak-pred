import { request } from './client';
import type { DatasetContext } from '../types/api';

export async function getDatasetContext(): Promise<DatasetContext> {
  return request<DatasetContext>('/api/context');
}
