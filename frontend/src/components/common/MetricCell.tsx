import React from 'react';

interface MetricCellProps {
  label: string;
  value: string | number;
  subtext?: string;
  accent?: boolean;
  className?: string;
}

export const MetricCell: React.FC<MetricCellProps> = ({
  label,
  value,
  subtext,
  accent = false,
  className = '',
}) => {
  return (
    <div className={`console-panel p-4 flex flex-col justify-between ${className}`}>
      <span className="text-[11px] font-semibold uppercase tracking-wider text-text-muted mb-1">
        {label}
      </span>
      <span
        className={`text-2xl font-bold tracking-tight my-0.5 ${
          accent ? 'text-accent' : 'text-text-primary'
        }`}
      >
        {value}
      </span>
      {subtext && (
        <span className="text-xs text-text-secondary mt-1 truncate" title={subtext}>
          {subtext}
        </span>
      )}
    </div>
  );
};
