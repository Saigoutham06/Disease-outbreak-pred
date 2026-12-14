import React, { type ReactNode } from 'react';
import { Sidebar } from './Sidebar';
import { TopStatusBar } from './TopStatusBar';
import { useApp } from '../../context/AppContext';
import { AlertTriangle, X } from 'lucide-react';

interface AppShellProps {
  children: ReactNode;
}

export const AppShell: React.FC<AppShellProps> = ({ children }) => {
  const { context, error, clearError } = useApp();

  return (
    <div className="flex min-h-screen bg-bg-primary text-text-primary">
      {/* Navigation Rail */}
      <Sidebar />

      {/* Main Analytical Canvas */}
      <div className="flex-1 flex flex-col min-w-0">
        {/* Top Status Bar */}
        <TopStatusBar />

        {/* Fallback Mode Banner */}
        {context?.fallback_used && (
          <div className="bg-status-warning/15 border-b border-status-warning/30 px-6 py-2.5 flex items-center justify-between text-xs text-status-warning">
            <div className="flex items-center gap-2">
              <AlertTriangle className="w-4 h-4 shrink-0 text-status-warning" />
              <span>
                <strong>Fallback Mode Active:</strong> Dynamic dataset processing encountered an issue (
                <em>{context.fallback_reason || 'Unknown error'}</em>). Displaying baseline mock fixture.
                Upload a valid CSV/XLSX to restore dynamic operation.
              </span>
            </div>
          </div>
        )}

        {/* General Error Banner */}
        {error && (
          <div className="bg-status-error/15 border-b border-status-error/30 px-6 py-2.5 flex items-center justify-between text-xs text-status-error">
            <div className="flex items-center gap-2">
              <AlertTriangle className="w-4 h-4 shrink-0 text-status-error" />
              <span>{error}</span>
            </div>
            <button
              onClick={clearError}
              className="p-1 hover:bg-status-error/20 rounded transition-colors"
            >
              <X className="w-3.5 h-3.5" />
            </button>
          </div>
        )}

        {/* Main Content Workspace */}
        <main className="flex-1 p-6 lg:p-8 overflow-y-auto max-w-7xl w-full mx-auto">
          {children}
        </main>
      </div>
    </div>
  );
};
