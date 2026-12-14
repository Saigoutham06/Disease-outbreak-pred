/**
 * Authentication and User Workspace API methods.
 */

import { request } from './client';
import type {
  User,
  TokenResponse,
  DatasetListResponse,
  PredictionHistoryResponse,
  DatasetContext,
} from '../types/api';

export interface RegisterPayload {
  email: string;
  password: string;
  full_name?: string;
}

export interface LoginPayload {
  email: string;
  password: string;
}

export async function register(payload: RegisterPayload): Promise<TokenResponse> {
  return request<TokenResponse>('/api/auth/register', {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
    },
    body: JSON.stringify(payload),
  });
}

export async function login(payload: LoginPayload): Promise<TokenResponse> {
  return request<TokenResponse>('/api/auth/login', {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
    },
    body: JSON.stringify(payload),
  });
}

export async function getMe(): Promise<User> {
  return request<User>('/api/auth/me', {
    method: 'GET',
  });
}

export async function logout(): Promise<{ message: string }> {
  return request<{ message: string }>('/api/auth/logout', {
    method: 'POST',
  });
}

export async function getDatasets(): Promise<DatasetListResponse> {
  return request<DatasetListResponse>('/api/datasets', {
    method: 'GET',
  });
}

export async function deleteDataset(datasetId: string): Promise<{ message: string }> {
  return request<{ message: string }>(`/api/datasets/${datasetId}`, {
    method: 'DELETE',
  });
}

export async function getPredictionHistory(): Promise<PredictionHistoryResponse> {
  return request<PredictionHistoryResponse>('/api/predictions/history', {
    method: 'GET',
  });
}

export async function activateDataset(datasetId: string): Promise<DatasetContext> {
  return request<DatasetContext>(`/api/datasets/${datasetId}/activate`, {
    method: 'POST',
  });
}
