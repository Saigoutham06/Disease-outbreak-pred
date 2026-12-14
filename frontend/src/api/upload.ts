import { request, API_BASE_URL, ApiError } from './client';
import type { DatasetContext } from '../types/api';

export async function uploadDatasetFile(file: File): Promise<DatasetContext> {
  const formData = new FormData();
  formData.append('file', file);

  const url = `${API_BASE_URL}/api/upload`;
  try {
    const res = await fetch(url, {
      method: 'POST',
      body: formData,
      headers: {
        Accept: 'application/json',
      },
    });

    if (!res.ok) {
      let detail = `Upload rejected (${res.status})`;
      try {
        const errJson = await res.json();
        detail = errJson.detail || detail;
      } catch {
        const text = await res.text();
        if (text) detail = text;
      }
      throw new ApiError(res.status, detail);
    }

    return (await res.json()) as DatasetContext;
  } catch (err: any) {
    if (err instanceof ApiError) throw err;
    throw new ApiError(0, err.message || 'Network error during dataset upload.');
  }
}

export async function clearDataset(): Promise<{ message: string }> {
  return request<{ message: string }>('/api/clear', {
    method: 'POST',
  });
}
