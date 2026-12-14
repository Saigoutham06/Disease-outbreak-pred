/**
 * Pathogen Surveillance and Intelligence API methods.
 */

import { request } from './client';
import type { PathogenIntelligenceResponse, PathogenRegistryEntry } from '../types/api';

export async function getPathogenIntelligence(pathogenId?: string): Promise<PathogenIntelligenceResponse> {
  const query = pathogenId ? `?pathogen_id=${encodeURIComponent(pathogenId)}` : '';
  return request<PathogenIntelligenceResponse>(`/api/pathogen/intelligence${query}`, {
    method: 'GET',
  });
}

export async function getPathogenRegistry(): Promise<PathogenRegistryEntry[]> {
  return request<PathogenRegistryEntry[]>('/api/pathogen/registry', {
    method: 'GET',
  });
}
