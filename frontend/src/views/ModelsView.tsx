import React from 'react';
import { useApp } from '../context/AppContext';
import { MetricCell } from '../components/common/MetricCell';
import { FeatureImportanceChart } from '../components/charts/FeatureImportanceChart';
import { EmptyState } from '../components/common/EmptyState';
import { AcademicDisclaimer } from '../components/common/AcademicDisclaimer';
import { Award, CheckCircle2 } from 'lucide-react';

export const ModelsView: React.FC = () => {
  const { modelInfo, context } = useApp();

  if (!modelInfo) {
    return (
      <EmptyState
        title="Model Telemetry Unavailable"
        message="Please check that the FastAPI gateway is online."
      />
    );
  }

  const {
    best_algorithm,
    task,
    trained_at,
    test_metrics,
    candidate_comparisons,
    feature_importances,
    model_id,
  } = modelInfo;

  return (
    <div className="space-y-6">
      {/* Header */}
      <div>
        <h1 className="text-2xl font-bold text-text-primary tracking-tight">
          Model Telemetry & Performance
        </h1>
        <p className="text-xs text-text-secondary mt-1">
          Candidate validation benchmarks, signal attribution, and training lineage.
        </p>
      </div>

      {/* Champion Model Telemetry Strip */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
        <MetricCell
          label="Champion Model"
          value={best_algorithm}
          subtext={`Task: ${task.charAt(0).toUpperCase() + task.slice(1)}`}
          accent
        />
        <MetricCell
          label="Test RMSE"
          value={test_metrics.rmse !== undefined ? test_metrics.rmse.toFixed(3) : 'N/A'}
          subtext="Root Mean Squared Error"
        />
        <MetricCell
          label="Test MAE"
          value={test_metrics.mae !== undefined ? test_metrics.mae.toFixed(3) : 'N/A'}
          subtext="Mean Absolute Error"
        />
        <MetricCell
          label="Test R² Score"
          value={test_metrics.r2 !== undefined ? test_metrics.r2.toFixed(4) : 'N/A'}
          subtext="Variance Explained"
        />
      </div>

      {/* Candidate Benchmark Comparison Table */}
      <div className="console-panel p-5">
        <div className="flex items-center justify-between mb-3">
          <div className="flex items-center gap-2">
            <Award className="w-4 h-4 text-accent" />
            <h2 className="text-sm font-semibold text-text-primary">
              Candidate Algorithm Benchmark Comparison
            </h2>
          </div>
          <span className="text-[10px] text-text-muted uppercase tracking-wider font-semibold">
            {candidate_comparisons?.length || 0} Models Evaluated
          </span>
        </div>

        {candidate_comparisons && candidate_comparisons.length > 0 ? (
          <div className="overflow-x-auto">
            <table className="w-full text-xs text-left">
              <thead>
                <tr className="border-b border-border-subtle text-text-muted uppercase text-[10px] tracking-wider">
                  <th className="py-2.5 px-3">Algorithm</th>
                  <th className="py-2.5 px-3">Train RMSE</th>
                  <th className="py-2.5 px-3">Train R²</th>
                  <th className="py-2.5 px-3">Test RMSE</th>
                  <th className="py-2.5 px-3">Test MAE</th>
                  <th className="py-2.5 px-3">Test R²</th>
                  <th className="py-2.5 px-3">Selection Status</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-border-subtle">
                {candidate_comparisons.map((c: any) => {
                  const isChampion = c.algorithm_name === best_algorithm;
                  const trainM = c.train_metrics || {};
                  const testM = c.test_metrics || {};

                  return (
                    <tr
                      key={c.algorithm_name}
                      className={
                        isChampion ? 'bg-accent/5 font-medium' : 'hover:bg-bg-elevated/40'
                      }
                    >
                      <td className="py-2.5 px-3 font-semibold text-text-primary flex items-center gap-1.5">
                        {isChampion && <CheckCircle2 className="w-3.5 h-3.5 text-accent" />}
                        {c.algorithm_name}
                      </td>
                      <td className="py-2.5 px-3 font-mono text-text-secondary">
                        {trainM.rmse !== undefined ? trainM.rmse.toFixed(3) : 'N/A'}
                      </td>
                      <td className="py-2.5 px-3 font-mono text-text-secondary">
                        {trainM.r2 !== undefined ? trainM.r2.toFixed(4) : 'N/A'}
                      </td>
                      <td className="py-2.5 px-3 font-mono font-bold text-accent">
                        {testM.rmse !== undefined ? testM.rmse.toFixed(3) : 'N/A'}
                      </td>
                      <td className="py-2.5 px-3 font-mono text-text-secondary">
                        {testM.mae !== undefined ? testM.mae.toFixed(3) : 'N/A'}
                      </td>
                      <td className="py-2.5 px-3 font-mono text-text-secondary">
                        {testM.r2 !== undefined ? testM.r2.toFixed(4) : 'N/A'}
                      </td>
                      <td className="py-2.5 px-3">
                        <span
                          className={`px-2 py-0.5 rounded text-[10px] font-semibold ${
                            isChampion
                              ? 'bg-accent/15 text-accent border border-accent/30'
                              : 'bg-bg-elevated text-text-muted border border-border-subtle'
                          }`}
                        >
                          {isChampion ? '★ Selected Champion' : 'Candidate'}
                        </span>
                      </td>
                    </tr>
                  );
                })}
              </tbody>
            </table>
          </div>
        ) : (
          <EmptyState
            title="Candidate Benchmarks Unavailable"
            message="No candidate comparisons recorded."
          />
        )}
      </div>

      {/* Feature Importance & Model Metadata */}
      <div className="grid grid-cols-1 lg:grid-cols-5 gap-6">
        {/* Signal Attribution Chart */}
        <div className="console-panel p-5 lg:col-span-3">
          <div className="flex items-center justify-between mb-3">
            <h2 className="text-sm font-semibold text-text-primary">
              Signal Attribution & Feature Importance
            </h2>
            <span className="text-[10px] text-text-muted uppercase font-medium">Gini Importance</span>
          </div>
          {feature_importances && Object.keys(feature_importances).length > 0 ? (
            <FeatureImportanceChart importances={feature_importances} height={280} />
          ) : (
            <EmptyState
              title="Feature Weights Unavailable"
              message="Feature attribution weights not supported for active algorithm."
            />
          )}
        </div>

        {/* Model Training Metadata */}
        <div className="console-panel p-5 lg:col-span-2 flex flex-col justify-between">
          <div>
            <h2 className="text-sm font-semibold text-text-primary mb-3">Model Provenance</h2>
            <div className="divide-y divide-border-subtle text-xs">
              <div className="py-2 flex justify-between">
                <span className="text-text-muted">Model ID</span>
                <span className="font-mono text-text-primary truncate max-w-[140px]" title={model_id}>
                  {model_id}
                </span>
              </div>
              <div className="py-2 flex justify-between">
                <span className="text-text-muted">Active Algorithm</span>
                <span className="font-semibold text-accent">{best_algorithm}</span>
              </div>
              <div className="py-2 flex justify-between">
                <span className="text-text-muted">Prediction Task</span>
                <span className="text-text-primary capitalize">{task}</span>
              </div>
              <div className="py-2 flex justify-between">
                <span className="text-text-muted">Trained At</span>
                <span className="text-text-secondary">{trained_at || 'In-Memory Baseline'}</span>
              </div>
              <div className="py-2 flex justify-between">
                <span className="text-text-muted">Source Provider</span>
                <span className="text-text-primary">{context?.dataset_name || 'Baseline Fixture'}</span>
              </div>
            </div>
          </div>
        </div>
      </div>

      <AcademicDisclaimer />
    </div>
  );
};
