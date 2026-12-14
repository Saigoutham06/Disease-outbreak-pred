/**
 * API Contracts and Data Types matching backend Pydantic models in src/gateway/contracts.py
 */

export type SourceType = 'user_upload' | 'mock_fallback';

export interface DatasetContext {
  source_type: SourceType;
  source_label: string;
  dataset_name: string;
  row_count: number;
  column_count: number;
  date_range?: {
    start?: string;
    end?: string;
    valid_count?: number;
    [key: string]: any;
  } | null;
  location_count: number;
  locations_list: string[];
  missingness_summary: Record<string, any>;
  data_quality_status: string;
  quality_notes: string[];
  fallback_used: boolean;
  fallback_reason?: string | null;
  adaptation_lineage?: {
    filename?: string;
    stage?: string;
    mappings?: Record<string, string>;
    unmapped?: string[];
    dropped_fields?: string[];
    unit_transformations?: Record<string, string>;
    row_count_raw?: number;
    row_count_canonical?: number;
    compatibility?: string;
    [key: string]: any;
  } | null;
  compatibility_status?: string | null;
}

export interface OverviewKPIs {
  total_cases: number;
  average_cases: number;
  max_cases_single_day: number;
  peak_date?: string | null;
  peak_location?: string | null;
  average_temperature: number;
  average_rainfall: number;
  average_humidity: number;
  locations_count: number;
  time_span_days: number;
}

export interface TimeSeriesPoint {
  date: string;
  cases: number;
  temperature?: number | null;
  rainfall?: number | null;
  humidity?: number | null;
  location?: string | null;
}

export interface LocationSummary {
  location: string;
  total_cases: number;
  average_cases: number;
  peak_cases: number;
  latitude?: number | null;
  longitude?: number | null;
}

export interface EnvironmentalCorrelation {
  variable: string;
  correlation_with_cases: number;
}

export interface AnalysisResponse {
  context: DatasetContext;
  kpis: OverviewKPIs;
  time_series: TimeSeriesPoint[];
  location_summaries: LocationSummary[];
  environmental_correlations: EnvironmentalCorrelation[];
}

export interface PredictionRequest {
  location: string;
  temperature: number;
  rainfall: number;
  humidity: number;
  previous_cases?: number;
  date?: string | null;
}

export interface PredictionResponse {
  predicted_cases: number;
  risk_category: string;
  model_name: string;
  model_id: string;
  trained_at: string;
  source_type: SourceType;
  fallback_used: boolean;
  evaluation_metrics: Record<string, number>;
  risk_thresholds: Record<string, number>;
  disclaimer: string;
}

export interface CandidateComparison {
  algorithm_name: string;
  train_metrics?: Record<string, number>;
  test_metrics?: Record<string, number>;
  selected?: boolean;
}

export interface ModelInfoResponse {
  model_id: string;
  task: string;
  best_algorithm: string;
  trained_at: string;
  source_type: SourceType;
  test_metrics: Record<string, number>;
  candidate_comparisons: CandidateComparison[];
  feature_importances: Record<string, number>;
  risk_thresholds: Record<string, number>;
}

export interface HealthResponse {
  status: string;
  service: string;
}

// --- V4 Identity, Workspaces, and History Types ---

export interface User {
  id: number;
  email: string;
  full_name?: string | null;
  created_at: string;
}

export interface TokenResponse {
  access_token: string;
  token_type: string;
  user: User;
}

export interface DatasetItem {
  id: string;
  filename: string;
  file_type: string;
  file_size: number;
  status: string;
  is_active: boolean;
  uploaded_at: string;
  row_count?: number | null;
  column_count?: number | null;
}

export interface DatasetListResponse {
  datasets: DatasetItem[];
  active_dataset_id?: string | null;
}

export interface PredictionRecord {
  id: number;
  location: string;
  temperature?: number | null;
  rainfall?: number | null;
  humidity?: number | null;
  previous_cases?: number | null;
  predicted_cases: number;
  risk_category: string;
  model_id?: string | null;
  created_at: string;
}

export interface PredictionHistoryResponse {
  predictions: PredictionRecord[];
  total_count: number;
}

// --- V5 Ingestion Tasks, Activation, and Pathogen Intelligence Types ---

export interface TaskStatusResponse {
  task_id: number;
  dataset_id?: string | null;
  user_id: number;
  status: string;
  stage: string;
  progress_pct: number;
  details?: string | null;
  error_message?: string | null;
  created_at?: string | null;
}

export interface PathogenRegistryEntry {
  id: string;
  name: string;
  family: string;
  class: string;
  primary_vector: string;
  transmission_mode: string;
  incubation_days: {
    min: number;
    typical: number;
    max: number;
  };
  serial_interval_days: number;
  baseline_r0: {
    min: number;
    max: number;
  };
  secondary_attack_rate_pct: number;
  case_fatality_rate_pct: number;
  morphology: {
    shape: string;
    envelope: boolean;
    diameter_nm: number;
    genome?: string;
  };
  surveillance_indicators: string[];
}

export interface PathogenIntelligenceResponse {
  pathogen: PathogenRegistryEntry;
  empirical_rt: number;
  growth_rate_per_day: number;
  doubling_time_days: number | null;
  anomaly_detected: boolean;
  anomaly_severity: 'NORMAL' | 'MODERATE' | 'CRITICAL' | string;
  alert_title: string;
  alert_message: string;
  epidemiological_summary: string;
}
