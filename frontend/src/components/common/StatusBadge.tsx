import React from 'react';
import type { SourceType } from '../../types/api';

interface StatusBadgeProps {
  sourceType: SourceType;
  fallbackUsed?: boolean;
  datasetName?: string;
  className?: string;
}

export const StatusBadge: React.FC<StatusBadgeProps> = ({
  sourceType,
  fallbackUsed,
  datasetName,
  className = '',
}) => {
  if (fallbackUsed) {
    return (
      <span
        className={`inline-flex items-center gap-1.5 px-2.5 py-0.5 rounded text-xs font-semibold tracking-wide bg-status-warning/15 text-status-warning border border-status-warning/30 ${className}`}
        title="Dynamic service failed; running in fallback mode with mock data"
      >
        <span className="w-1.5 h-1.5 rounded-full bg-status-warning animate-pulse" />
        ▲ FALLBACK MODE {datasetName ? `(${datasetName})` : ''}
      </span>
    );
  }

  if (sourceType === 'user_upload') {
    return (
      <span
        className={`inline-flex items-center gap-1.5 px-2.5 py-0.5 rounded text-xs font-semibold tracking-wide bg-accent/15 text-accent border border-accent/30 ${className}`}
        title="Active user dynamic dataset loaded into analytical engine"
      >
        <span className="w-1.5 h-1.5 rounded-full bg-accent" />
        ● DYNAMIC DATA {datasetName ? `(${datasetName})` : ''}
      </span>
    );
  }

  return (
    <span
      className={`inline-flex items-center gap-1.5 px-2.5 py-0.5 rounded text-xs font-semibold tracking-wide bg-status-info/15 text-status-info border border-status-info/30 ${className}`}
      title="Baseline synthetic fixture; upload a CSV/XLSX to activate dynamic data"
    >
      <span className="w-1.5 h-1.5 rounded-full bg-status-info" />
      ● MOCK MODE — No user dataset
    </span>
  );
};
