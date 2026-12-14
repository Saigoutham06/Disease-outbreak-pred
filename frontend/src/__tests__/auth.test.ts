import { describe, it, expect, vi, beforeEach } from 'vitest';
import * as authApi from '../api/auth';

const storage: Record<string, string> = {};
globalThis.localStorage = {
  getItem: (key: string) => storage[key] ?? null,
  setItem: (key: string, value: string) => { storage[key] = value; },
  removeItem: (key: string) => { delete storage[key]; },
  clear: () => { Object.keys(storage).forEach((k) => delete storage[k]); },
  key: (index: number) => Object.keys(storage)[index] ?? null,
  length: 0,
} as Storage;

describe('V4 Auth and Workspaces Frontend API Unit Tests', () => {
  beforeEach(() => {
    vi.restoreAllMocks();
    localStorage.clear();
  });

  it('calls POST /api/auth/register with valid payload', async () => {
    const mockToken = {
      access_token: 'jwt_abc_123',
      token_type: 'bearer',
      user: {
        id: 1,
        email: 'scientist@nih.gov',
        full_name: 'Dr. Jane',
        created_at: '2026-09-29T10:00:00Z',
      },
    };

    globalThis.fetch = vi.fn().mockResolvedValue({
      ok: true,
      json: async () => mockToken,
    });

    const res = await authApi.register({
      email: 'scientist@nih.gov',
      password: 'password123',
      full_name: 'Dr. Jane',
    });

    expect(res.access_token).toBe('jwt_abc_123');
    expect(res.user.email).toBe('scientist@nih.gov');
    expect(fetch).toHaveBeenCalledWith(
      '/api/auth/register',
      expect.objectContaining({
        method: 'POST',
        headers: expect.objectContaining({ 'Content-Type': 'application/json' }),
        body: JSON.stringify({
          email: 'scientist@nih.gov',
          password: 'password123',
          full_name: 'Dr. Jane',
        }),
      })
    );
  });

  it('calls POST /api/auth/login and receives access token', async () => {
    const mockToken = {
      access_token: 'jwt_login_token',
      token_type: 'bearer',
      user: {
        id: 2,
        email: 'user@who.int',
        full_name: null,
        created_at: '2026-09-29T10:00:00Z',
      },
    };

    globalThis.fetch = vi.fn().mockResolvedValue({
      ok: true,
      json: async () => mockToken,
    });

    const res = await authApi.login({
      email: 'user@who.int',
      password: 'secretpassword',
    });

    expect(res.access_token).toBe('jwt_login_token');
    expect(fetch).toHaveBeenCalledWith(
      '/api/auth/login',
      expect.objectContaining({
        method: 'POST',
        body: JSON.stringify({ email: 'user@who.int', password: 'secretpassword' }),
      })
    );
  });

  it('attaches Bearer token in request headers when stored in localStorage', async () => {
    localStorage.setItem('smop_token', 'test_bearer_token_xyz');

    globalThis.fetch = vi.fn().mockResolvedValue({
      ok: true,
      json: async () => ({
        id: 1,
        email: 'user@test.org',
        full_name: 'User',
        created_at: '2026-09-29T10:00:00Z',
      }),
    });

    await authApi.getMe();

    expect(fetch).toHaveBeenCalledWith(
      '/api/auth/me',
      expect.objectContaining({
        headers: expect.objectContaining({
          Authorization: 'Bearer test_bearer_token_xyz',
        }),
      })
    );
  });

  it('fetches user datasets via GET /api/datasets', async () => {
    const mockDatasets = {
      datasets: [
        {
          id: 'ds_1',
          filename: 'kothagudem_outbreak.csv',
          file_type: 'csv',
          file_size: 1024,
          status: 'ready',
          is_active: true,
          uploaded_at: '2026-09-29T10:00:00Z',
          row_count: 50,
          column_count: 6,
        },
      ],
      active_dataset_id: 'ds_1',
    };

    globalThis.fetch = vi.fn().mockResolvedValue({
      ok: true,
      json: async () => mockDatasets,
    });

    const res = await authApi.getDatasets();
    expect(res.datasets.length).toBe(1);
    expect(res.datasets[0].filename).toBe('kothagudem_outbreak.csv');
    expect(fetch).toHaveBeenCalledWith('/api/datasets', expect.anything());
  });

  it('deletes user dataset via DELETE /api/datasets/{id}', async () => {
    globalThis.fetch = vi.fn().mockResolvedValue({
      ok: true,
      json: async () => ({ message: 'Dataset successfully deleted from workspace.' }),
    });

    const res = await authApi.deleteDataset('ds_123');
    expect(res.message).toContain('deleted');
    expect(fetch).toHaveBeenCalledWith(
      '/api/datasets/ds_123',
      expect.objectContaining({ method: 'DELETE' })
    );
  });

  it('retrieves user prediction history via GET /api/predictions/history', async () => {
    const mockHistory = {
      predictions: [
        {
          id: 1,
          location: 'Sector 5',
          temperature: 30.0,
          rainfall: 20.0,
          humidity: 70.0,
          previous_cases: 15.0,
          predicted_cases: 42.0,
          risk_category: 'MODERATE',
          model_id: 'rf_model',
          created_at: '2026-09-29T10:00:00Z',
        },
      ],
      total_count: 1,
    };

    globalThis.fetch = vi.fn().mockResolvedValue({
      ok: true,
      json: async () => mockHistory,
    });

    const res = await authApi.getPredictionHistory();
    expect(res.total_count).toBe(1);
    expect(res.predictions[0].location).toBe('Sector 5');
    expect(fetch).toHaveBeenCalledWith('/api/predictions/history', expect.anything());
  });
});
