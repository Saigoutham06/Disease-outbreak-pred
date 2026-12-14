import { request } from './client';
import type { PredictionRequest, PredictionResponse } from '../types/api';

export async function predictCases(payload: PredictionRequest): Promise<PredictionResponse> {
  return request<PredictionResponse>('/api/predict', {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
    },
    body: JSON.stringify(payload),
  });
}
