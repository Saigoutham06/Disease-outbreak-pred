import React from 'react';
import { useApp } from '../context/AppContext';
import { PrimarySignal } from '../components/common/PrimarySignal';
import { TimeSeriesChart } from '../components/charts/TimeSeriesChart';
import { RegionalBarChart } from '../components/charts/RegionalBarChart';
import { CorrelationChart } from '../components/charts/CorrelationChart';
import { EmptyState } from '../components/common/EmptyState';
import { ErrorState } from '../components/common/ErrorState';
import { DashboardSkeleton } from '../components/common/Skeleton';
import { AcademicDisclaimer } from '../components/common/AcademicDisclaimer';
import { ShieldCheck } from 'lucide-react';

export const OverviewView: React.FC = () => {
  const { analysis, context, modelInfo, isLoading, error, refreshAll } = useApp();

  if (isLoading && !analysis) {
    return <DashboardSkeleton />;
  }

  if (error && !analysis) {
    return (
      <ErrorState
        title="Gateway Connection Error"
        message={error}
        details="Ensure FastAPI gateway is active: python -m uvicorn api.app:app --host 127.0.0.1 --port 8000"
        onRetry={refreshAll}
      />
    );
  }

  if (!analysis || !context) {
    return (
      <EmptyState
        title="No Analytical Payload Available"
        message="Gateway returned an empty context. Please refresh or upload a dataset."
        actionText="Refresh Gateway"
        onAction={refreshAll}
      />
    );
  }

  const { kpis, time_series, location_summaries, environmental_correlations } = analysis;
  const bestAlgo = modelInfo?.best_algorithm || 'Predictive Model';

  return (
    <div className="space-y-6">
      {/* Page Header */}
      <div>
        <h1 className="text-2xl font-bold text-text-primary tracking-tight">
          Regional Outbreak Intelligence
        </h1>
        <p className="text-xs text-text-secondary mt-1">
          Surveillance monitoring, active case dynamics, and climatic correlation signals.
        </p>
      </div>

      {/* Primary Outbreak Signal Anchor */}
      <PrimarySignal kpis={kpis} context={context} modelAlgorithm={bestAlgo} />

      {/* Primary Analytical Canvas */}
      <div className="grid grid-cols-1 lg:grid-cols-5 gap-6">
        {/* Temporal Incidence Curve */}
        <div className="console-panel p-5 lg:col-span-3 flex flex-col justify-between">
          <div>
            <div className="flex items-center justify-between mb-4">
              <div>
                <h2 className="text-sm font-semibold text-text-primary">
                  Incidence Trajectory
                </h2>
                <p className="text-[11px] text-text-muted">
                  Chronological progression of observed disease cases
                </p>
              </div>
              <span className="text-[10px] font-bold uppercase tracking-wider px-2 py-0.5 rounded bg-bg-elevated text-accent border border-border-subtle">
                Daily Signal
              </span>
            </div>
            {time_series && time_series.length > 0 ? (
              <TimeSeriesChart data={time_series} height={300} />
            ) : (
              <EmptyState
                title="Zero Chronological Observations"
                message="No time-series points available in current dataset."
              />
            )}
          </div>
        </div>

        {/* Regional Distribution */}
        <div className="console-panel p-5 lg:col-span-2 flex flex-col justify-between">
          <div>
            <div className="flex items-center justify-between mb-4">
              <div>
                <h2 className="text-sm font-semibold text-text-primary">
                  Regional Distribution
                </h2>
                <p className="text-[11px] text-text-muted">Cumulative cases by district</p>
              </div>
              <span className="text-[10px] font-bold uppercase tracking-wider px-2 py-0.5 rounded bg-bg-elevated text-text-secondary border border-border-subtle">
                {location_summaries.length} Areas
              </span>
            </div>
            {location_summaries && location_summaries.length > 0 ? (
              <RegionalBarChart data={location_summaries} height={300} />
            ) : (
              <EmptyState
                title="No Regional Summaries"
                message="No geographic district summaries available."
              />
            )}
          </div>
        </div>
      </div>

      {/* Secondary Grid: Environmental Signals & Data Health */}
      <div className="grid grid-cols-1 lg:grid-cols-5 gap-6">
        {/* Environmental Associations */}
        <div className="console-panel p-5 lg:col-span-3">
          <div className="flex items-center justify-between mb-3">
            <div>
              <h2 className="text-sm font-semibold text-text-primary">
                Meteorological Associations
              </h2>
              <p className="text-[11px] text-text-muted">
                Pearson correlation coefficients ($r$) against disease incidence
              </p>
            </div>
            <span className="text-[10px] text-text-muted uppercase font-medium">Covariates</span>
          </div>
          {environmental_correlations && environmental_correlations.length > 0 ? (
            <CorrelationChart data={environmental_correlations} height={200} />
          ) : (
            <EmptyState
              title="No Covariates Available"
              message="Dataset does not contain environmental factors (temperature, rainfall, humidity)."
            />
          )}
        </div>

        {/* Dataset Telemetry & Health */}
        <div className="console-panel p-5 lg:col-span-2 flex flex-col justify-between">
          <div>
            <div className="flex items-center justify-between mb-3">
              <h2 className="text-sm font-semibold text-text-primary">Dataset Telemetry</h2>
              <span className="text-xs font-bold text-accent flex items-center gap-1">
                <ShieldCheck className="w-3.5 h-3.5" />
                {context.data_quality_status}
              </span>
            </div>
            <div className="divide-y divide-border-subtle text-xs">
              <div className="py-2.5 flex justify-between">
                <span className="text-text-muted">Total Clean Records</span>
                <span className="font-semibold text-text-primary">
                  {context.row_count.toLocaleString()} rows
                </span>
              </div>
              <div className="py-2.5 flex justify-between">
                <span className="text-text-muted">Monitored Attributes</span>
                <span className="font-semibold text-text-primary">
                  {context.column_count} features
                </span>
              </div>
              <div className="py-2.5 flex justify-between">
                <span className="text-text-muted">Monitored Locations</span>
                <span className="font-semibold text-text-primary">
                  {context.location_count} districts
                </span>
              </div>
              {context.date_range && (
                <div className="py-2.5 flex justify-between">
                  <span className="text-text-muted">Observation Window</span>
                  <span className="font-semibold text-text-primary">
                    {context.date_range.start || 'N/A'} → {context.date_range.end || 'N/A'}
                  </span>
                </div>
              )}
            </div>
          </div>
        </div>
      </div>

      {/* Mandatory Academic Disclaimer */}
      <AcademicDisclaimer />
    </div>
  );
};
