import React from 'react';
import type { OverviewKPIs, DatasetContext } from '../../types/api';
import { Activity, ShieldAlert, Calendar, MapPin, Cpu } from 'lucide-react';

interface PrimarySignalProps {
  kpis: OverviewKPIs;
  context: DatasetContext;
  modelAlgorithm?: string;
}

export const PrimarySignal: React.FC<PrimarySignalProps> = ({
  kpis,
  context,
  modelAlgorithm = 'Active Model',
}) => {
  // Determine risk level based on maximum or average daily cases
  let riskLevel = 'LOW';
  let riskColor = 'text-accent border-accent/30 bg-accent/10';
  if (kpis.average_cases > 50 || kpis.max_cases_single_day > 100) {
    riskLevel = 'HIGH';
    riskColor = 'text-status-error border-status-error/30 bg-status-error/10';
  } else if (kpis.average_cases > 20 || kpis.max_cases_single_day > 40) {
    riskLevel = 'MODERATE';
    riskColor = 'text-status-warning border-status-warning/30 bg-status-warning/10';
  }

  const peakDate = kpis.peak_date || 'N/A';
  const peakLoc = kpis.peak_location || 'Monitored Region';

  return (
    <div className="console-panel-elevated p-6 border-l-4 border-l-accent mb-6">
      <div className="flex flex-wrap items-center justify-between gap-4 pb-4 border-b border-border-subtle">
        <div className="flex items-center gap-2">
          <Activity className="w-5 h-5 text-accent" />
          <span className="text-xs font-bold uppercase tracking-wider text-text-muted">
            Primary Outbreak Signal Surveillance
          </span>
        </div>
        <div className="flex items-center gap-2">
          <span
            className={`inline-flex items-center gap-1.5 px-3 py-1 rounded text-xs font-bold uppercase tracking-wide border ${riskColor}`}
          >
            <ShieldAlert className="w-3.5 h-3.5" />
            {riskLevel} REGIONAL RISK
          </span>
          <span className="text-xs text-text-muted px-2 py-1 rounded bg-bg-panel border border-border-subtle">
            {context.dataset_name}
          </span>
        </div>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6 pt-5">
        <div>
          <div className="text-xs text-text-muted font-medium mb-1">Cumulative Reported Cases</div>
          <div className="text-3xl lg:text-4xl font-extrabold text-accent tracking-tight">
            {kpis.total_cases.toLocaleString()}
          </div>
          <div className="text-xs text-text-secondary mt-1">
            Mean: {kpis.average_cases} daily incidence
          </div>
        </div>

        <div>
          <div className="text-xs text-text-muted font-medium mb-1">Peak Single-Day Surge</div>
          <div className="text-2xl font-bold text-text-primary tracking-tight">
            {kpis.max_cases_single_day.toLocaleString()} <span className="text-sm font-normal text-text-muted">cases</span>
          </div>
          <div className="text-xs text-text-secondary mt-1 flex items-center gap-1">
            <Calendar className="w-3 h-3 text-text-muted" />
            <span>Recorded: {peakDate}</span>
          </div>
        </div>

        <div>
          <div className="text-xs text-text-muted font-medium mb-1">Epicenter District</div>
          <div className="text-xl font-bold text-text-primary truncate" title={peakLoc}>
            {peakLoc}
          </div>
          <div className="text-xs text-text-secondary mt-1 flex items-center gap-1">
            <MapPin className="w-3 h-3 text-text-muted" />
            <span>Across {kpis.locations_count} monitored locations</span>
          </div>
        </div>

        <div>
          <div className="text-xs text-text-muted font-medium mb-1">Active Predictive Intelligence</div>
          <div className="text-base font-semibold text-text-primary truncate" title={modelAlgorithm}>
            {modelAlgorithm}
          </div>
          <div className="text-xs text-text-secondary mt-1 flex items-center gap-1">
            <Cpu className="w-3 h-3 text-accent" />
            <span>{context.data_quality_status} Data Quality</span>
          </div>
        </div>
      </div>
    </div>
  );
};
