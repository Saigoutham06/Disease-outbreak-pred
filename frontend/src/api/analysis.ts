import { request } from './client';
import type { AnalysisResponse } from '../types/api';

export async function getAnalysis(): Promise<AnalysisResponse> {
  return request<AnalysisResponse>('/api/analysis');
}
