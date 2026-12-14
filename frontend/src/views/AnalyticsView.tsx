import React, { useState } from 'react';
import { useApp } from '../context/AppContext';
import { TimeSeriesChart } from '../components/charts/TimeSeriesChart';
import { EmptyState } from '../components/common/EmptyState';
import { MetricCell } from '../components/common/MetricCell';
import { AcademicDisclaimer } from '../components/common/AcademicDisclaimer';
import { Filter, Layers, Thermometer, CloudRain, Droplets } from 'lucide-react';

export const AnalyticsView: React.FC = () => {
  const { analysis, context } = useApp();
  const [selectedLocation, setSelectedLocation] = useState<string>('ALL');
  const [selectedCovariate, setSelectedCovariate] = useState<
    'temperature' | 'rainfall' | 'humidity' | null
  >('temperature');

  if (!analysis || !context) {
    return (
      <EmptyState
        title="Analytical Data Unavailable"
        message="Please check that the FastAPI gateway is running."
      />
    );
  }

  const { time_series, kpis, environmental_correlations } = analysis;
  const locations = context.locations_list || [];

  // Filter time series if location selected and supported in time series points
  const filteredTimeSeries =
    selectedLocation === 'ALL'
      ? time_series
      : time_series.filter(
          (p) => !p.location || p.location.toLowerCase() === selectedLocation.toLowerCase()
        );

  return (
    <div className="space-y-6">
      {/* Header & Filter Controls */}
      <div className="flex flex-wrap items-center justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold text-text-primary tracking-tight">Analytics Console</h1>
          <p className="text-xs text-text-secondary mt-1">
            Deep temporal investigation of disease dynamics against environmental variables.
          </p>
        </div>

        {/* Filters */}
        <div className="flex flex-wrap items-center gap-3">
          {/* Location Select */}
          <div className="flex items-center gap-2 bg-bg-panel px-3 py-1.5 rounded border border-border-subtle text-xs">
            <Filter className="w-3.5 h-3.5 text-text-muted" />
            <span className="text-text-muted">District:</span>
            <select
              value={selectedLocation}
              onChange={(e) => setSelectedLocation(e.target.value)}
              className="bg-transparent text-text-primary focus:outline-none cursor-pointer"
            >
              <option value="ALL" className="bg-bg-panel text-text-primary">
                All Districts ({locations.length})
              </option>
              {locations.map((loc) => (
                <option key={loc} value={loc} className="bg-bg-panel text-text-primary">
                  {loc}
                </option>
              ))}
            </select>
          </div>

          {/* Meteorological Covariate Selector */}
          <div className="flex items-center gap-2 bg-bg-panel px-3 py-1.5 rounded border border-border-subtle text-xs">
            <Layers className="w-3.5 h-3.5 text-accent" />
            <span className="text-text-muted">Overlay:</span>
            <select
              value={selectedCovariate || 'none'}
              onChange={(e) =>
                setSelectedCovariate(
                  e.target.value === 'none'
                    ? null
                    : (e.target.value as 'temperature' | 'rainfall' | 'humidity')
                )
              }
              className="bg-transparent text-text-primary focus:outline-none cursor-pointer"
            >
              <option value="temperature" className="bg-bg-panel text-text-primary">
                Temperature (°C)
              </option>
              <option value="rainfall" className="bg-bg-panel text-text-primary">
                Rainfall (mm)
              </option>
              <option value="humidity" className="bg-bg-panel text-text-primary">
                Relative Humidity (%)
              </option>
              <option value="none" className="bg-bg-panel text-text-primary">
                Cases Only
              </option>
            </select>
          </div>
        </div>
      </div>

      {/* Metric Summary Strip */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
        <MetricCell
          label="Cumulative Observed Cases"
          value={kpis.total_cases.toLocaleString()}
          subtext={`Daily mean: ${kpis.average_cases} cases`}
          accent
        />
        <MetricCell
          label="Average Temperature"
          value={`${kpis.average_temperature}°C`}
          subtext="Regional climatic mean"
        />
        <MetricCell
          label="Average Precipitation"
          value={`${kpis.average_rainfall} mm`}
          subtext="Mean rainfall recorded"
        />
        <MetricCell
          label="Mean Relative Humidity"
          value={`${kpis.average_humidity}%`}
          subtext="Atmospheric saturation"
        />
      </div>

      {/* Primary Analytical Canvas */}
      <div className="console-panel p-6">
        <div className="flex flex-wrap items-center justify-between mb-4 pb-2 border-b border-border-subtle">
          <div>
            <h2 className="text-sm font-semibold text-text-primary">
              Dual-Axis Temporal Progression
            </h2>
            <p className="text-xs text-text-muted mt-0.5">
              Continuous observed case volume plotted with meteorological covariate overlay.
            </p>
          </div>
          <div className="text-xs text-text-secondary">
            Displaying {filteredTimeSeries.length} chronological points
          </div>
        </div>

        {filteredTimeSeries.length > 0 ? (
          <TimeSeriesChart
            data={filteredTimeSeries}
            overlayCovariate={selectedCovariate}
            height={400}
          />
        ) : (
          <EmptyState
            title="No Observation Records for Selection"
            message={`Zero records match district filter '${selectedLocation}'.`}
          />
        )}
      </div>

      {/* Covariate Statistical Analysis Table */}
      <div className="console-panel p-5">
        <h2 className="text-sm font-semibold text-text-primary mb-3">
          Meteorological Correlation Telemetry
        </h2>
        {environmental_correlations && environmental_correlations.length > 0 ? (
          <div className="overflow-x-auto">
            <table className="w-full text-xs text-left">
              <thead>
                <tr className="border-b border-border-subtle text-text-muted uppercase text-[10px] tracking-wider">
                  <th className="py-2.5 px-3">Covariate Factor</th>
                  <th className="py-2.5 px-3">Pearson Correlation ($r$)</th>
                  <th className="py-2.5 px-3">Association Direction</th>
                  <th className="py-2.5 px-3">Epidemiological Note</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-border-subtle">
                {environmental_correlations.map((c) => {
                  const r = c.correlation_with_cases;
                  const isPos = r >= 0;
                  const strength =
                    Math.abs(r) > 0.6
                      ? 'Strong'
                      : Math.abs(r) > 0.3
                      ? 'Moderate'
                      : 'Weak / Inconclusive';
                  return (
                    <tr key={c.variable} className="hover:bg-bg-elevated/40">
                      <td className="py-2.5 px-3 font-semibold text-text-primary capitalize flex items-center gap-2">
                        {c.variable === 'temperature' && <Thermometer className="w-3.5 h-3.5 text-status-warning" />}
                        {c.variable === 'rainfall' && <CloudRain className="w-3.5 h-3.5 text-status-info" />}
                        {c.variable === 'humidity' && <Droplets className="w-3.5 h-3.5 text-accent" />}
                        {c.variable}
                      </td>
                      <td className="py-2.5 px-3 font-mono font-bold text-accent">
                        {r > 0 ? `+${r.toFixed(3)}` : r.toFixed(3)}
                      </td>
                      <td className="py-2.5 px-3">
                        <span
                          className={`px-2 py-0.5 rounded text-[10px] font-semibold ${
                            isPos
                              ? 'bg-accent/15 text-accent border border-accent/30'
                              : 'bg-status-error/15 text-status-error border border-status-error/30'
                          }`}
                        >
                          {isPos ? 'Positive Association' : 'Inverse Association'}
                        </span>
                      </td>
                      <td className="py-2.5 px-3 text-text-secondary">
                        {strength} linear correlation with disease incidence across observation period.
                      </td>
                    </tr>
                  );
                })}
              </tbody>
            </table>
          </div>
        ) : (
          <EmptyState
            title="Covariates Unavailable"
            message="No environmental factors detected in active dataset."
          />
        )}
      </div>

      <AcademicDisclaimer />
    </div>
  );
};
