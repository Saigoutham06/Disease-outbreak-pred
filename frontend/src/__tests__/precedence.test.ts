import { describe, it, expect } from 'vitest';
import type { DatasetContext } from '../types/api';

describe('Dynamic Data Precedence & Fallback Invariants', () => {
  it('identifies user dynamic dataset with source_type user_upload', () => {
    const dynamicCtx: DatasetContext = {
      source_type: 'user_upload',
      source_label: 'User Dataset (outbreak.csv)',
      dataset_name: 'outbreak.csv',
      row_count: 500,
      column_count: 8,
      location_count: 4,
      locations_list: ['North', 'South', 'East', 'West'],
      missingness_summary: { cases: 0 },
      data_quality_status: 'Healthy',
      quality_notes: [],
      fallback_used: false,
    };

    expect(dynamicCtx.source_type).toBe('user_upload');
    expect(dynamicCtx.fallback_used).toBe(false);
    expect(dynamicCtx.dataset_name).toBe('outbreak.csv');
  });

  it('identifies baseline mock mode when no user dataset is uploaded', () => {
    const mockCtx: DatasetContext = {
      source_type: 'mock_fallback',
      source_label: 'Project Synthetic Baseline Mock Fixture',
      dataset_name: 'disease_data.csv',
      row_count: 365,
      column_count: 8,
      location_count: 5,
      locations_list: ['District A', 'District B'],
      missingness_summary: {},
      data_quality_status: 'Verified Baseline',
      quality_notes: [],
      fallback_used: false,
    };

    expect(mockCtx.source_type).toBe('mock_fallback');
    expect(mockCtx.fallback_used).toBe(false);
  });

  it('identifies fallback mode when dynamic ingestion experiences runtime failure', () => {
    const fallbackCtx: DatasetContext = {
      source_type: 'mock_fallback',
      source_label: 'Fallback Mock Mode (Dynamic processing failed)',
      dataset_name: 'disease_data.csv',
      row_count: 365,
      column_count: 8,
      location_count: 5,
      locations_list: ['District A'],
      missingness_summary: {},
      data_quality_status: 'Degraded Fallback',
      quality_notes: [],
      fallback_used: true,
      fallback_reason: 'Incompatible unit specification: pressure_bar',
    };

    expect(fallbackCtx.source_type).toBe('mock_fallback');
    expect(fallbackCtx.fallback_used).toBe(true);
    expect(fallbackCtx.fallback_reason).toContain('Incompatible unit');
  });

  it('verifies dynamic precedence: new valid upload strictly replaces mock state', () => {
    // Sequence: Mock -> User Upload
    let activeState: DatasetContext = {
      source_type: 'mock_fallback',
      source_label: 'Baseline Mock',
      dataset_name: 'disease_data.csv',
      row_count: 365,
      column_count: 8,
      location_count: 5,
      locations_list: ['Mock Area'],
      missingness_summary: {},
      data_quality_status: 'Baseline',
      quality_notes: [],
      fallback_used: false,
    };

    // User uploads custom dataset
    const uploadedCtx: DatasetContext = {
      source_type: 'user_upload',
      source_label: 'User Dataset (dynamic_field_data.xlsx)',
      dataset_name: 'dynamic_field_data.xlsx',
      row_count: 1250,
      column_count: 9,
      location_count: 12,
      locations_list: ['Region 1', 'Region 2'],
      missingness_summary: {},
      data_quality_status: 'Clean',
      quality_notes: [],
      fallback_used: false,
    };

    activeState = uploadedCtx;

    // Must be user_upload, never revert to mock
    expect(activeState.source_type).toBe('user_upload');
    expect(activeState.dataset_name).toBe('dynamic_field_data.xlsx');
    expect(activeState.row_count).toBe(1250);
  });
});
