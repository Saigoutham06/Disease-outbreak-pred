/**
 * Background Task Status API methods.
 */

import { request } from './client';
import type { TaskStatusResponse } from '../types/api';

export async function getTaskStatus(taskId: number | string): Promise<TaskStatusResponse> {
  return request<TaskStatusResponse>(`/api/tasks/${taskId}`, {
    method: 'GET',
  });
}
