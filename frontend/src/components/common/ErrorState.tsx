import React from 'react';
import { AlertTriangle, RefreshCw } from 'lucide-react';

interface ErrorStateProps {
  title?: string;
  message: string;
  details?: string;
  onRetry?: () => void;
  className?: string;
}

export const ErrorState: React.FC<ErrorStateProps> = ({
  title = 'System Gateway Error',
  message,
  details,
  onRetry,
  className = '',
}) => {
  return (
    <div
      className={`console-panel p-6 border-l-4 border-l-status-error bg-status-error/5 ${className}`}
    >
      <div className="flex items-start gap-3">
        <div className="p-2 rounded bg-status-error/10 text-status-error mt-0.5">
          <AlertTriangle className="w-5 h-5" />
        </div>
        <div className="flex-1">
          <h3 className="text-sm font-semibold text-text-primary mb-1">{title}</h3>
          <p className="text-xs text-status-error mb-2">{message}</p>
          {details && (
            <div className="text-[11px] font-mono p-2.5 rounded bg-bg-primary text-text-secondary border border-border-subtle overflow-x-auto mb-3">
              {details}
            </div>
          )}
          {onRetry && (
            <button
              onClick={onRetry}
              className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded text-xs font-medium bg-bg-elevated hover:bg-bg-workspace text-text-primary border border-border-subtle transition-colors"
            >
              <RefreshCw className="w-3.5 h-3.5 text-accent" />
              Retry Connection
            </button>
          )}
        </div>
      </div>
    </div>
  );
};
