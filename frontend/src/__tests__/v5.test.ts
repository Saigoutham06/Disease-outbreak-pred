import { describe, it, expect, vi, beforeEach } from 'vitest';
import * as authApi from '../api/auth';
import * as pathogenApi from '../api/pathogen';
import * as tasksApi from '../api/tasks';

describe('V5 Frontend API and Services Unit Tests', () => {
  beforeEach(() => {
    vi.restoreAllMocks();
  });

  it('calls POST /api/datasets/{dataset_id}/activate to switch active workspace dataset', async () => {
    const mockActivation = {
      source_type: 'user_upload',
      source_label: 'monsoon_cases.csv',
      dataset_name: 'monsoon_cases.csv',
      row_count: 50,
      column_count: 6,
      location_count: 3,
      locations_list: ['North', 'South', 'East'],
      missingness_summary: {},
      data_quality_status: 'VALID',
      quality_notes: [],
      fallback_used: false,
    };

    globalThis.fetch = vi.fn().mockResolvedValue({
      ok: true,
      json: async () => mockActivation,
    });

    const res = await authApi.activateDataset('ds_uuid_999');

    expect(res.source_type).toBe('user_upload');
    expect(res.dataset_name).toBe('monsoon_cases.csv');
    expect(fetch).toHaveBeenCalledWith(
      '/api/datasets/ds_uuid_999/activate',
      expect.objectContaining({ method: 'POST' })
    );
  });

  it('calls GET /api/pathogen/intelligence with optional pathogen_id query param', async () => {
    const mockIntel = {
      pathogen: {
        id: 'nipah',
        name: 'Nipah Virus (NiV)',
        family: 'Paramyxoviridae',
        class: 'Viral (Zoonotic)',
        primary_vector: 'Pteropus fruit bats',
        transmission_mode: 'Zoonotic / Close contact droplets',
        incubation_days: { min: 4, typical: 8, max: 14 },
        serial_interval_days: 9.5,
        baseline_r0: { min: 0.4, max: 1.1 },
        secondary_attack_rate_pct: 10.0,
        case_fatality_rate_pct: 65.0,
        morphology: { shape: 'pleomorphic', envelope: true, diameter_nm: 250 },
        surveillance_indicators: ['Acute encephalitis'],
      },
      empirical_rt: 1.45,
      growth_rate_per_day: 0.047,
      doubling_time_days: 14.7,
      anomaly_detected: true,
      anomaly_severity: 'CRITICAL',
      alert_title: 'ANOMALOUS TRANSMISSION ACCELERATION DETECTED',
      alert_message: 'Empirical growth exceeds biological upper bound.',
      epidemiological_summary: 'Nipah Virus (Paramyxoviridae): Transmitted via Pteropus fruit bats.',
    };

    globalThis.fetch = vi.fn().mockResolvedValue({
      ok: true,
      json: async () => mockIntel,
    });

    const res = await pathogenApi.getPathogenIntelligence('nipah');

    expect(res.empirical_rt).toBe(1.45);
    expect(res.pathogen.name).toBe('Nipah Virus (NiV)');
    expect(res.anomaly_detected).toBe(true);
    expect(res.anomaly_severity).toBe('CRITICAL');
    expect(fetch).toHaveBeenCalledWith(
      '/api/pathogen/intelligence?pathogen_id=nipah',
      expect.anything()
    );
  });

  it('calls GET /api/pathogen/registry to fetch all reference biological profiles', async () => {
    const mockRegistry = [
      {
        id: 'dengue',
        name: 'Dengue Virus (DENV-1–4)',
      },
      {
        id: 'malaria',
        name: 'Malaria (Plasmodium falciparum / vivax)',
      },
    ];

    globalThis.fetch = vi.fn().mockResolvedValue({
      ok: true,
      json: async () => mockRegistry,
    });

    const res = await pathogenApi.getPathogenRegistry();

    expect(res.length).toBe(2);
    expect(res[0].id).toBe('dengue');
    expect(fetch).toHaveBeenCalledWith('/api/pathogen/registry', expect.anything());
  });

  it('calls GET /api/tasks/{task_id} to poll background ingestion status', async () => {
    const mockTask = {
      task_id: 42,
      dataset_id: 'ds_100',
      user_id: 1,
      status: 'READY',
      stage: 'COMPLETED',
      progress_pct: 100,
      details: 'Ingestion completed in 120 ms.',
      error_message: null,
      created_at: '2026-10-01T12:00:00Z',
    };

    globalThis.fetch = vi.fn().mockResolvedValue({
      ok: true,
      json: async () => mockTask,
    });

    const res = await tasksApi.getTaskStatus(42);

    expect(res.task_id).toBe(42);
    expect(res.status).toBe('READY');
    expect(res.progress_pct).toBe(100);
    expect(fetch).toHaveBeenCalledWith('/api/tasks/42', expect.anything());
  });
});
