import React from 'react';
import { AlertCircle } from 'lucide-react';

interface EmptyStateProps {
  title: string;
  message: string;
  actionText?: string;
  onAction?: () => void;
  className?: string;
}

export const EmptyState: React.FC<EmptyStateProps> = ({
  title,
  message,
  actionText,
  onAction,
  className = '',
}) => {
  return (
    <div
      className={`console-panel p-8 text-center flex flex-col items-center justify-center min-h-[220px] ${className}`}
    >
      <div className="w-10 h-10 rounded-full bg-bg-elevated flex items-center justify-center text-text-muted mb-3 border border-border-subtle">
        <AlertCircle className="w-5 h-5" />
      </div>
      <h3 className="text-sm font-semibold text-text-primary mb-1">{title}</h3>
      <p className="text-xs text-text-secondary max-w-md mb-4">{message}</p>
      {actionText && onAction && (
        <button
          onClick={onAction}
          className="px-3 py-1.5 rounded text-xs font-medium bg-bg-elevated hover:bg-bg-workspace text-accent border border-accent/40 transition-colors"
        >
          {actionText}
        </button>
      )}
    </div>
  );
};
