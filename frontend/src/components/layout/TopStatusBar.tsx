import React from 'react';
import { useApp } from '../../context/AppContext';
import { RefreshCw, Clock, LogIn, LogOut, User as UserIcon } from 'lucide-react';
import { StatusBadge } from '../common/StatusBadge';
import { AuthModal } from '../auth/AuthModal';

export const TopStatusBar: React.FC = () => {
  const {
    context,
    modelInfo,
    isOnline,
    isRefreshing,
    lastUpdated,
    refreshAll,
    user,
    isAuthenticated,
    logout,
    isAuthModalOpen,
    setAuthModalOpen,
    authModalMode,
    openAuthModal,
  } = useApp();

  const modelName = modelInfo?.best_algorithm || 'Predictive Model';

  let dateRangeStr = '';
  if (context?.date_range?.start && context?.date_range?.end) {
    dateRangeStr = `${context.date_range.start} → ${context.date_range.end}`;
  } else if (context?.row_count) {
    dateRangeStr = `${context.row_count.toLocaleString()} observations`;
  }

  return (
    <>
      <header className="bg-bg-workspace border-b border-border-subtle px-6 py-2.5 flex flex-wrap items-center justify-between gap-4 text-xs select-none">
        {/* Left: System Status & Telemetry */}
        <div className="flex flex-wrap items-center gap-4 lg:gap-6">
          {/* Gateway Health */}
          <div className="flex items-center gap-2">
            <span
              className={`w-2 h-2 rounded-full ${
                isOnline ? 'bg-status-success' : 'bg-status-error animate-ping'
              }`}
            />
            <span className="font-semibold tracking-wide text-text-secondary">
              {isOnline ? 'GATEWAY OPERATIONAL' : 'GATEWAY OFFLINE'}
            </span>
          </div>

          {/* Source Badge */}
          {context && (
            <div className="flex items-center gap-2 pl-4 border-l border-border-subtle">
              <span className="text-text-muted uppercase text-[10px] font-medium tracking-wider">
                SOURCE:
              </span>
              <StatusBadge
                sourceType={context.source_type}
                fallbackUsed={context.fallback_used}
                datasetName={context.dataset_name}
              />
            </div>
          )}

          {/* Model Identifier */}
          {modelInfo && (
            <div className="flex items-center gap-2 pl-4 border-l border-border-subtle">
              <span className="text-text-muted uppercase text-[10px] font-medium tracking-wider">
                MODEL:
              </span>
              <span className="text-text-primary font-semibold">{modelName}</span>
            </div>
          )}
        </div>

        {/* Right: Date Coverage, Refresh Action & Identity */}
        <div className="flex items-center gap-3">
          {dateRangeStr && (
            <div className="hidden sm:flex items-center gap-1.5 text-text-muted text-[11px]">
              <Clock className="w-3.5 h-3.5" />
              <span>{dateRangeStr}</span>
            </div>
          )}

          {lastUpdated && (
            <span className="text-text-muted text-[11px] hidden md:inline">
              Updated {lastUpdated}
            </span>
          )}

          <button
            onClick={refreshAll}
            disabled={isRefreshing}
            className="flex items-center gap-1.5 px-2.5 py-1 rounded bg-bg-panel hover:bg-bg-elevated text-text-secondary hover:text-text-primary border border-border-subtle transition-all active:scale-95 disabled:opacity-50"
            title="Refetch all system telemetry from backend"
          >
            <RefreshCw
              className={`w-3.5 h-3.5 text-accent ${isRefreshing ? 'animate-spin' : ''}`}
            />
            <span className="font-medium">Refresh</span>
          </button>

          {/* Identity & Workspace Controls */}
          <div className="pl-3 border-l border-border-subtle flex items-center gap-2">
            {isAuthenticated && user ? (
              <div className="flex items-center gap-2">
                <div className="flex items-center gap-1.5 px-2.5 py-1 rounded-full bg-accent/10 border border-accent/30 text-accent">
                  <UserIcon className="w-3.5 h-3.5" />
                  <span className="font-semibold text-[11px] max-w-[130px] truncate" title={user.email}>
                    {user.full_name || user.email.split('@')[0]}
                  </span>
                </div>
                <button
                  onClick={logout}
                  className="flex items-center gap-1 px-2 py-1 rounded text-text-muted hover:text-status-error hover:bg-bg-elevated border border-transparent hover:border-border-subtle transition-all"
                  title="Sign out of personal workspace"
                >
                  <LogOut className="w-3.5 h-3.5" />
                  <span className="hidden sm:inline">Sign Out</span>
                </button>
              </div>
            ) : (
              <button
                onClick={() => openAuthModal('login')}
                className="flex items-center gap-1.5 px-3 py-1 rounded-lg bg-bg-panel hover:bg-bg-elevated text-accent hover:text-accent-hover border border-accent/40 hover:border-accent font-semibold transition-all shadow-sm active:scale-95"
              >
                <LogIn className="w-3.5 h-3.5" />
                <span>Sign In</span>
              </button>
            )}
          </div>
        </div>
      </header>

      {/* Global Auth Modal */}
      <AuthModal
        isOpen={isAuthModalOpen}
        onClose={() => setAuthModalOpen(false)}
        defaultMode={authModalMode}
      />
    </>
  );
};
