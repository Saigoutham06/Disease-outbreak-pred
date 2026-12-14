import React, { useState } from 'react';
import { useApp } from '../context/AppContext';
import { predictCases } from '../api/prediction';
import type { PredictionRequest, PredictionResponse } from '../types/api';
import { AcademicDisclaimer } from '../components/common/AcademicDisclaimer';
import {
  Sparkles,
  ShieldAlert,
  Cpu,
  AlertCircle,
  History,
  Clock,
  Lock,
  AlertTriangle,
} from 'lucide-react';

export const PredictionsView: React.FC = () => {
  const {
    context,
    modelInfo,
    analysis,
    pathogenData,
    isAuthenticated,
    predictionHistory,
    fetchPredictionHistory,
    openAuthModal,
  } = useApp();

  const locations = context?.locations_list || [];
  const kpis = analysis?.kpis;

  // Form input states initialized dynamically from runtime KPIs
  const [selectedLocation, setSelectedLocation] = useState<string>(
    locations[0] || 'Default District'
  );
  const [targetDate, setTargetDate] = useState<string>(
    new Date().toISOString().split('T')[0]
  );
  const [temperature, setTemperature] = useState<number>(
    kpis?.average_temperature ? Math.round(kpis.average_temperature) : 25
  );
  const [rainfall, setRainfall] = useState<number>(
    kpis?.average_rainfall ? Math.round(kpis.average_rainfall) : 10
  );
  const [humidity, setHumidity] = useState<number>(
    kpis?.average_humidity ? Math.round(kpis.average_humidity) : 60
  );
  const [previousCases, setPreviousCases] = useState<number>(
    kpis?.average_cases ? Math.round(kpis.average_cases) : 15
  );

  // Inference state
  const [status, setStatus] = useState<'READY' | 'RUNNING' | 'SUCCESS' | 'FAILED'>('READY');
  const [result, setResult] = useState<PredictionResponse | null>(null);
  const [errorMessage, setErrorMessage] = useState<string | null>(null);

  const handlePredict = async (e: React.FormEvent) => {
    e.preventDefault();
    setStatus('RUNNING');
    setErrorMessage(null);

    const req: PredictionRequest = {
      location: selectedLocation,
      temperature: Number(temperature),
      rainfall: Number(rainfall),
      humidity: Number(humidity),
      previous_cases: Number(previousCases),
      date: targetDate,
    };

    try {
      const response = await predictCases(req);
      setResult(response);
      setStatus('SUCCESS');
      if (isAuthenticated) {
        fetchPredictionHistory();
      }
    } catch (err: any) {
      setStatus('FAILED');
      setErrorMessage(err.detail || err.message || 'Inference execution failed.');
    }
  };

  return (
    <div className="space-y-6">
      {/* Header */}
      <div>
        <h1 className="text-2xl font-bold text-text-primary tracking-tight">
          Predictive Inference Console
        </h1>
        <p className="text-xs text-text-secondary mt-1">
          Execute supervised machine learning estimates backed by{' '}
          <strong className="text-accent">{modelInfo?.best_algorithm || 'Trained Model'}</strong>.
        </p>
      </div>

      {/* Pathogen Surveillance Anomaly Banner */}
      {pathogenData?.anomaly_detected && (
        <div className="console-panel p-4 bg-status-error/10 border-status-error/30 flex items-start gap-3">
          <AlertTriangle className="w-4 h-4 text-status-error shrink-0 mt-0.5" />
          <div className="space-y-1">
            <div className="flex items-center gap-2">
              <span className="text-xs font-bold uppercase tracking-wider text-status-error">
                {pathogenData.alert_title} (Empirical Rₜ: {pathogenData.empirical_rt.toFixed(2)})
              </span>
              <span className="px-1.5 py-0.5 rounded text-[9px] font-bold uppercase tracking-wider bg-status-error/20 text-status-error">
                {pathogenData.anomaly_severity}
              </span>
            </div>
            <p className="text-xs text-text-secondary">
              {pathogenData.alert_message} Consider conservative public health buffering when planning hospital capacities.
            </p>
          </div>
        </div>
      )}

      <div className="grid grid-cols-1 lg:grid-cols-12 gap-6">
        {/* Left: Input Configuration Form */}
        <div className="console-panel p-6 lg:col-span-5">
          <div className="flex items-center gap-2 mb-4 pb-3 border-b border-border-subtle">
            <Cpu className="w-4 h-4 text-accent" />
            <h2 className="text-sm font-semibold text-text-primary uppercase tracking-wider text-[11px]">
              Input Parameter Configuration
            </h2>
          </div>

          <form onSubmit={handlePredict} className="space-y-4 text-xs">
            {/* Location Select */}
            <div>
              <label className="block text-text-muted mb-1 font-medium">Target District</label>
              <select
                value={selectedLocation}
                onChange={(e) => setSelectedLocation(e.target.value)}
                className="w-full bg-bg-elevated text-text-primary p-2.5 rounded border border-border-subtle focus:border-accent focus:outline-none"
              >
                {locations.length > 0 ? (
                  locations.map((loc) => (
                    <option key={loc} value={loc}>
                      {loc}
                    </option>
                  ))
                ) : (
                  <option value="Default District">Default District</option>
                )}
              </select>
            </div>

            {/* Target Date */}
            <div>
              <label className="block text-text-muted mb-1 font-medium">Forecast Horizon Date</label>
              <input
                type="date"
                value={targetDate}
                onChange={(e) => setTargetDate(e.target.value)}
                className="w-full bg-bg-elevated text-text-primary p-2 rounded border border-border-subtle focus:border-accent focus:outline-none"
              />
            </div>

            {/* Prior Cases */}
            <div>
              <div className="flex justify-between mb-1">
                <span className="text-text-muted font-medium">Prior Cases (Lag-1)</span>
                <span className="font-mono text-accent">{previousCases}</span>
              </div>
              <input
                type="number"
                min="0"
                max="5000"
                value={previousCases}
                onChange={(e) => setPreviousCases(Number(e.target.value))}
                className="w-full bg-bg-elevated text-text-primary p-2 rounded border border-border-subtle focus:border-accent focus:outline-none font-mono"
              />
            </div>

            {/* Temperature Slider */}
            <div>
              <div className="flex justify-between mb-1">
                <span className="text-text-muted font-medium">Expected Temperature</span>
                <span className="font-mono text-text-primary">{temperature}°C</span>
              </div>
              <input
                type="range"
                min="-10"
                max="50"
                step="0.5"
                value={temperature}
                onChange={(e) => setTemperature(Number(e.target.value))}
                className="w-full accent-accent bg-bg-elevated"
              />
            </div>

            {/* Rainfall Slider */}
            <div>
              <div className="flex justify-between mb-1">
                <span className="text-text-muted font-medium">Expected Rainfall</span>
                <span className="font-mono text-text-primary">{rainfall} mm</span>
              </div>
              <input
                type="range"
                min="0"
                max="300"
                step="1"
                value={rainfall}
                onChange={(e) => setRainfall(Number(e.target.value))}
                className="w-full accent-accent bg-bg-elevated"
              />
            </div>

            {/* Humidity Slider */}
            <div>
              <div className="flex justify-between mb-1">
                <span className="text-text-muted font-medium">Relative Humidity</span>
                <span className="font-mono text-text-primary">{humidity}%</span>
              </div>
              <input
                type="range"
                min="10"
                max="100"
                step="1"
                value={humidity}
                onChange={(e) => setHumidity(Number(e.target.value))}
                className="w-full accent-accent bg-bg-elevated"
              />
            </div>

            <button
              type="submit"
              disabled={status === 'RUNNING'}
              className="w-full py-2.5 px-4 mt-2 rounded bg-accent hover:bg-accent-hover text-bg-primary font-bold text-xs flex items-center justify-center gap-2 transition-all disabled:opacity-50"
            >
              {status === 'RUNNING' ? (
                <>
                  <span className="w-3.5 h-3.5 rounded-full border-2 border-bg-primary border-t-transparent animate-spin" />
                  Running Backend Inference...
                </>
              ) : (
                <>
                  <Sparkles className="w-4 h-4" />
                  Execute Predictive Inference
                </>
              )}
            </button>
          </form>
        </div>

        {/* Right: Prediction Telemetry Result */}
        <div className="console-panel p-6 lg:col-span-7 flex flex-col justify-between">
          <div>
            <div className="flex items-center justify-between mb-4 pb-3 border-b border-border-subtle">
              <span className="text-[11px] font-bold text-text-muted uppercase tracking-wider">
                Prediction Telemetry
              </span>
              <span
                className={`px-2 py-0.5 rounded text-[10px] font-bold uppercase tracking-wider ${
                  status === 'SUCCESS'
                    ? 'bg-accent/15 text-accent border border-accent/30'
                    : status === 'RUNNING'
                    ? 'bg-status-info/15 text-status-info border border-status-info/30'
                    : status === 'FAILED'
                    ? 'bg-status-error/15 text-status-error border border-status-error/30'
                    : 'bg-bg-elevated text-text-muted border border-border-subtle'
                }`}
              >
                STATUS: {status}
              </span>
            </div>

            {status === 'SUCCESS' && result ? (
              <div className="space-y-6">
                {/* Result Highlight Hero */}
                <div className="console-panel-elevated p-6 border-l-4 border-l-accent">
                  <div className="flex items-center justify-between mb-2">
                    <span className="text-xs uppercase font-bold text-text-muted tracking-wider">
                      Forecast Estimate
                    </span>
                    <span
                      className={`inline-flex items-center gap-1 px-3 py-1 rounded text-xs font-bold uppercase tracking-wide border ${
                        result.risk_category === 'HIGH'
                          ? 'bg-status-error/15 text-status-error border-status-error/30'
                          : result.risk_category === 'MODERATE'
                          ? 'bg-status-warning/15 text-status-warning border-status-warning/30'
                          : 'bg-accent/15 text-accent border-accent/30'
                      }`}
                    >
                      <ShieldAlert className="w-3.5 h-3.5" />
                      {result.risk_category} RISK
                    </span>
                  </div>

                  <div className="my-4">
                    <div className="text-5xl font-black text-accent tracking-tight">
                      {result.predicted_cases.toFixed(1)}
                    </div>
                    <div className="text-xs font-medium text-text-secondary mt-1">
                      Estimated Disease Cases in {selectedLocation}
                    </div>
                  </div>

                  <div className="grid grid-cols-2 gap-4 pt-4 border-t border-border-subtle text-xs">
                    <div>
                      <span className="text-text-muted block text-[10px] uppercase">
                        Model Architecture
                      </span>
                      <span className="font-semibold text-text-primary">{result.model_name}</span>
                    </div>
                    <div>
                      <span className="text-text-muted block text-[10px] uppercase">
                        Model Serial ID
                      </span>
                      <span className="font-mono text-text-secondary text-[11px] truncate block" title={result.model_id}>
                        {result.model_id}
                      </span>
                    </div>
                  </div>
                </div>

                {/* Validation Benchmark Metrics */}
                <div className="console-panel p-4 text-xs">
                  <div className="font-semibold text-text-primary mb-2">
                    Model Evaluation Metrics (Out-of-Sample Test)
                  </div>
                  <div className="grid grid-cols-3 gap-4">
                    <div className="bg-bg-workspace p-3 rounded border border-border-subtle">
                      <span className="text-text-muted block text-[10px]">Test RMSE</span>
                      <span className="text-sm font-bold font-mono text-accent">
                        {result.evaluation_metrics.rmse?.toFixed(3) || 'N/A'}
                      </span>
                    </div>
                    <div className="bg-bg-workspace p-3 rounded border border-border-subtle">
                      <span className="text-text-muted block text-[10px]">Test MAE</span>
                      <span className="text-sm font-bold font-mono text-text-primary">
                        {result.evaluation_metrics.mae?.toFixed(3) || 'N/A'}
                      </span>
                    </div>
                    <div className="bg-bg-workspace p-3 rounded border border-border-subtle">
                      <span className="text-text-muted block text-[10px]">Test R²</span>
                      <span className="text-sm font-bold font-mono text-text-primary">
                        {result.evaluation_metrics.r2?.toFixed(4) || 'N/A'}
                      </span>
                    </div>
                  </div>
                </div>
              </div>
            ) : status === 'FAILED' ? (
              <div className="p-6 rounded bg-status-error/10 border border-status-error/30 text-xs text-status-error">
                <div className="flex items-center gap-2 font-bold mb-2">
                  <AlertCircle className="w-4 h-4" />
                  <span>Inference Request Failed</span>
                </div>
                <p>{errorMessage}</p>
              </div>
            ) : (
              <div className="p-12 text-center text-text-muted text-xs">
                <Sparkles className="w-8 h-8 mx-auto mb-3 opacity-30 text-accent" />
                <p className="font-medium text-text-secondary">Ready for Inference Input</p>
                <p className="mt-1 max-w-sm mx-auto">
                  Configure location and environmental variables on the left, then click{' '}
                  <strong>Execute Predictive Inference</strong> to invoke the backend model.
                </p>
              </div>
            )}
          </div>
        </div>
      </div>

      {/* V4 Identity & Multi-tenant Prediction Audit Trail */}
      <div className="console-panel p-5">
        <div className="flex flex-wrap items-center justify-between gap-3 mb-4">
          <div className="flex items-center gap-2">
            <div className="w-7 h-7 rounded-lg bg-accent/15 border border-accent/30 flex items-center justify-center text-accent">
              <History className="w-3.5 h-3.5" />
            </div>
            <div>
              <h2 className="text-sm font-bold text-text-primary tracking-tight">
                Personal Prediction History
              </h2>
              <p className="text-[11px] text-text-muted">
                Audit trail of supervised inference executions isolated to your researcher account.
              </p>
            </div>
          </div>

          {isAuthenticated ? (
            <div className="flex items-center gap-2 text-xs text-text-muted">
              <Clock className="w-3.5 h-3.5" />
              <span>{predictionHistory.length} recorded run{predictionHistory.length === 1 ? '' : 's'}</span>
            </div>
          ) : (
            <button
              onClick={() => openAuthModal('login')}
              className="flex items-center gap-1.5 px-3 py-1 rounded-lg bg-accent/10 hover:bg-accent/20 text-accent border border-accent/30 font-semibold text-xs transition-all"
            >
              <Lock className="w-3 h-3" />
              <span>Sign in to save inference logs</span>
            </button>
          )}
        </div>

        {isAuthenticated ? (
          predictionHistory.length > 0 ? (
            <div className="overflow-x-auto">
              <table className="w-full text-xs text-left">
                <thead>
                  <tr className="border-b border-border-subtle text-text-muted uppercase text-[10px] tracking-wider">
                    <th className="py-2.5 px-3">Timestamp</th>
                    <th className="py-2.5 px-3">Location</th>
                    <th className="py-2.5 px-3">Conditions</th>
                    <th className="py-2.5 px-3">Predicted Cases</th>
                    <th className="py-2.5 px-3">Risk Assessment</th>
                    <th className="py-2.5 px-3">Model</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-border-subtle">
                  {predictionHistory.map((item) => (
                    <tr key={item.id} className="hover:bg-bg-elevated/40 transition-colors">
                      <td className="py-2.5 px-3 font-mono text-text-muted text-[11px]">
                        {new Date(item.created_at).toLocaleString()}
                      </td>
                      <td className="py-2.5 px-3 font-medium text-text-primary">
                        {item.location}
                      </td>
                      <td className="py-2.5 px-3 font-mono text-[11px] text-text-secondary">
                        {item.temperature ?? '—'}°C | {item.rainfall ?? '—'}mm | {item.humidity ?? '—'}%
                      </td>
                      <td className="py-2.5 px-3 font-mono font-bold text-accent">
                        {item.predicted_cases.toFixed(1)}
                      </td>
                      <td className="py-2.5 px-3">
                        <span
                          className={`inline-flex items-center gap-1 px-2 py-0.5 rounded text-[10px] font-bold uppercase tracking-wide border ${
                            item.risk_category === 'HIGH'
                              ? 'bg-status-error/15 text-status-error border-status-error/30'
                              : item.risk_category === 'MODERATE'
                              ? 'bg-status-warning/15 text-status-warning border-status-warning/30'
                              : 'bg-accent/15 text-accent border-accent/30'
                          }`}
                        >
                          {item.risk_category}
                        </span>
                      </td>
                      <td className="py-2.5 px-3 font-mono text-[10px] text-text-muted truncate max-w-[120px]" title={item.model_id || ''}>
                        {item.model_id || 'Trained Model'}
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          ) : (
            <div className="p-6 text-center text-text-muted text-xs bg-bg-workspace/30 rounded border border-border-subtle">
              <History className="w-6 h-6 mx-auto mb-2 opacity-30 text-accent" />
              <p>No predictions recorded yet in this workspace session.</p>
              <p className="mt-1 text-[11px]">
                Run your first prediction above to establish an immutable audit history.
              </p>
            </div>
          )
        ) : (
          <div className="p-6 text-center text-text-muted text-xs bg-bg-workspace/30 rounded border border-border-subtle">
            <Lock className="w-6 h-6 mx-auto mb-2 opacity-30 text-accent" />
            <p className="font-semibold text-text-secondary">Guest Mode Active</p>
            <p className="mt-1 text-[11px] max-w-sm mx-auto">
              Inference requests executed in guest mode are ephemeral. Sign in to automatically persist and audit every outbreak prediction run.
            </p>
          </div>
        )}
      </div>

      <AcademicDisclaimer />
    </div>
  );
};
