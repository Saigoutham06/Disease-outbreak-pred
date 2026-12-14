import { describe, it, expect, vi, beforeEach } from 'vitest';
import { ApiError } from '../api/client';
import { checkHealth } from '../api/health';
import { getDatasetContext } from '../api/context';
import { getAnalysis } from '../api/analysis';
import { predictCases } from '../api/prediction';
import { clearDataset } from '../api/upload';

describe('Frontend API Client Unit Tests', () => {
  beforeEach(() => {
    vi.restoreAllMocks();
  });

  it('handles successful API response properly', async () => {
    const mockData = { status: 'ok', service: 'smop-api-gateway' };
    globalThis.fetch = vi.fn().mockResolvedValue({
      ok: true,
      json: async () => mockData,
    });

    const res = await checkHealth();
    expect(res).toEqual(mockData);
    expect(fetch).toHaveBeenCalledWith('/api/health', expect.anything());
  });

  it('raises ApiError on 422 unprocessable entity with diagnostic details', async () => {
    globalThis.fetch = vi.fn().mockResolvedValue({
      ok: false,
      status: 422,
      json: async () => ({ detail: 'Target feature missing: disease_cases' }),
    });

    await expect(getDatasetContext()).rejects.toThrow(ApiError);
    await expect(getDatasetContext()).rejects.toMatchObject({
      status: 422,
      detail: 'Target feature missing: disease_cases',
    });
  });

  it('raises ApiError on network connection failure', async () => {
    globalThis.fetch = vi.fn().mockRejectedValue(new Error('Network offline'));

    await expect(getAnalysis()).rejects.toThrow(ApiError);
  });

  it('submits prediction request with correct payload and headers', async () => {
    const mockPredResponse = {
      predicted_cases: 42.5,
      risk_category: 'MODERATE',
      model_name: 'RandomForestRegressor',
      model_id: 'test_model_1',
      trained_at: '2026-09-23 12:00:00',
      source_type: 'user_upload',
      fallback_used: false,
      evaluation_metrics: { rmse: 3.12, r2: 0.88 },
      risk_thresholds: { moderate: 20, high: 50 },
      disclaimer: 'Academic prototype',
    };

    globalThis.fetch = vi.fn().mockResolvedValue({
      ok: true,
      json: async () => mockPredResponse,
    });

    const req = {
      location: 'Central District',
      temperature: 28.5,
      rainfall: 120.0,
      humidity: 75.0,
      previous_cases: 30.0,
      date: '2026-09-24',
    };

    const res = await predictCases(req);
    expect(res.predicted_cases).toBe(42.5);
    expect(res.risk_category).toBe('MODERATE');
    expect(fetch).toHaveBeenCalledWith(
      '/api/predict',
      expect.objectContaining({
        method: 'POST',
        headers: expect.objectContaining({ 'Content-Type': 'application/json' }),
        body: JSON.stringify(req),
      })
    );
  });

  it('clears dynamic dataset via POST /api/clear', async () => {
    globalThis.fetch = vi.fn().mockResolvedValue({
      ok: true,
      json: async () => ({ message: 'Dynamic dataset cleared.' }),
    });

    const res = await clearDataset();
    expect(res.message).toContain('cleared');
    expect(fetch).toHaveBeenCalledWith('/api/clear', expect.objectContaining({ method: 'POST' }));
  });
});
