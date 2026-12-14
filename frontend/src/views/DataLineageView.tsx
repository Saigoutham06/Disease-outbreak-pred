import React from 'react';
import { useApp } from '../context/AppContext';
import { EmptyState } from '../components/common/EmptyState';
import { AcademicDisclaimer } from '../components/common/AcademicDisclaimer';
import {
  GitBranch,
  ArrowRight,
  CheckCircle2,
  FileText,
  Binary,
  Layers,
  ShieldCheck,
  Cpu,
} from 'lucide-react';

export const DataLineageView: React.FC = () => {
  const { context } = useApp();
  const lineage = context?.adaptation_lineage;

  const pipelineStages = [
    { id: 1, label: 'Raw Ingestion', desc: 'Preserves raw bytes', icon: FileText },
    { id: 2, label: 'Schema Profiler', desc: 'Inspects types & nulls', icon: Binary },
    { id: 3, label: '8-Tier Mapper', desc: 'Deterministic semantics', icon: Layers },
    { id: 4, label: 'Type/Unit Normalizer', desc: 'Safe conversions', icon: GitBranch },
    { id: 5, label: 'Compatibility Engine', desc: 'Validates model inputs', icon: ShieldCheck },
    { id: 6, label: 'Canonical Model', desc: '100% train/infer parity', icon: Cpu },
  ];

  const mappings = lineage?.mappings || {};
  const transformations = lineage?.transformations || [];
  const droppedColumns = lineage?.dropped_columns || {};

  return (
    <div className="space-y-6">
      {/* Header */}
      <div>
        <h1 className="text-2xl font-bold text-text-primary tracking-tight">
          Data Lineage & Adaptation Audit
        </h1>
        <p className="text-xs text-text-secondary mt-1">
          Traceability of raw user datasets through the 8-tier semantic mapping and normalization pipeline.
        </p>
      </div>

      {/* 6-Stage Pipeline Visualizer */}
      <div className="console-panel p-6">
        <div className="text-[11px] font-bold text-accent uppercase tracking-wider mb-4">
          V2 Dynamic Adaptation Pipeline Flow
        </div>

        <div className="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-6 gap-3">
          {pipelineStages.map((stage, idx) => {
            const Icon = stage.icon;
            return (
              <div
                key={stage.id}
                className="console-panel-elevated p-3 relative flex flex-col justify-between border-t-2 border-t-accent"
              >
                <div>
                  <div className="flex items-center justify-between text-[10px] text-text-muted mb-1">
                    <span>STAGE 0{stage.id}</span>
                    <Icon className="w-3.5 h-3.5 text-accent" />
                  </div>
                  <div className="text-xs font-semibold text-text-primary">{stage.label}</div>
                  <div className="text-[10px] text-text-secondary mt-0.5">{stage.desc}</div>
                </div>
                {idx < pipelineStages.length - 1 && (
                  <ArrowRight className="hidden lg:block w-3.5 h-3.5 text-accent/40 absolute -right-2 top-1/2 -translate-y-1/2 z-10" />
                )}
              </div>
            );
          })}
        </div>
      </div>

      {lineage ? (
        <>
          {/* Lineage Audit Summary */}
          <div className="grid grid-cols-1 md:grid-cols-4 gap-4 text-xs">
            <div className="console-panel p-4">
              <span className="text-text-muted block text-[10px] uppercase font-semibold">
                Source File
              </span>
              <span className="font-bold text-text-primary truncate block mt-1" title={lineage.source_filename}>
                {lineage.source_filename || context?.dataset_name}
              </span>
            </div>
            <div className="console-panel p-4">
              <span className="text-text-muted block text-[10px] uppercase font-semibold">
                Raw Dimension
              </span>
              <span className="font-bold text-text-primary block mt-1">
                {lineage.raw_row_count} rows × {lineage.raw_column_count} cols
              </span>
            </div>
            <div className="console-panel p-4">
              <span className="text-text-muted block text-[10px] uppercase font-semibold">
                Canonical Dimension
              </span>
              <span className="font-bold text-accent block mt-1">
                {lineage.clean_row_count} rows × {lineage.clean_column_count} cols
              </span>
            </div>
            <div className="console-panel p-4">
              <span className="text-text-muted block text-[10px] uppercase font-semibold">
                Compatibility State
              </span>
              <span className="font-bold text-status-success block mt-1">
                ● {context?.compatibility_status || 'COMPATIBLE'}
              </span>
            </div>
          </div>

          <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
            {/* Semantic Column Mappings */}
            <div className="console-panel p-5">
              <h2 className="text-sm font-semibold text-text-primary mb-3">
                Deterministic Semantic Mappings
              </h2>
              <div className="overflow-x-auto">
                <table className="w-full text-xs text-left">
                  <thead>
                    <tr className="border-b border-border-subtle text-text-muted uppercase text-[10px] tracking-wider">
                      <th className="py-2 px-3">Canonical Field</th>
                      <th className="py-2 px-3">Source Header</th>
                      <th className="py-2 px-3">Mapping Rule Tier</th>
                      <th className="py-2 px-3">Status</th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-border-subtle">
                    {Object.entries(mappings).map(([canon, src]) => (
                      <tr key={canon} className="hover:bg-bg-elevated/40">
                        <td className="py-2 px-3 font-semibold text-accent">{canon}</td>
                        <td className="py-2 px-3 font-mono text-text-secondary">{String(src)}</td>
                        <td className="py-2 px-3 text-text-muted text-[11px]">8-Tier Rules</td>
                        <td className="py-2 px-3">
                          <span className="inline-flex items-center gap-1 text-[10px] font-semibold text-accent">
                            <CheckCircle2 className="w-3 h-3" /> Auto-Mapped
                          </span>
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </div>

            {/* Normalization & Transformations Audit */}
            <div className="console-panel p-5 flex flex-col justify-between">
              <div>
                <h2 className="text-sm font-semibold text-text-primary mb-3">
                  Applied Transformations & Discarded Columns
                </h2>

                <div className="space-y-4 text-xs">
                  <div>
                    <span className="text-text-muted font-medium text-[11px] block mb-1">
                      Conversions Applied
                    </span>
                    {transformations.length > 0 ? (
                      <div className="space-y-1">
                        {transformations.map((t: string, idx: number) => (
                          <div
                            key={idx}
                            className="p-2 rounded bg-bg-workspace text-text-secondary border border-border-subtle font-mono text-[11px]"
                          >
                            {t}
                          </div>
                        ))}
                      </div>
                    ) : (
                      <p className="text-text-muted text-[11px]">
                        No non-metric unit conversions were required.
                      </p>
                    )}
                  </div>

                  <div>
                    <span className="text-text-muted font-medium text-[11px] block mb-1">
                      Dropped / Discarded Attributes
                    </span>
                    {Object.keys(droppedColumns).length > 0 ? (
                      <div className="space-y-1">
                        {Object.entries(droppedColumns).map(([col, reason]) => (
                          <div
                            key={col}
                            className="p-2 rounded bg-bg-elevated/50 text-text-muted border border-border-subtle text-[11px] flex justify-between"
                          >
                            <span className="font-mono text-text-secondary">{col}</span>
                            <span>{String(reason)}</span>
                          </div>
                        ))}
                      </div>
                    ) : (
                      <p className="text-text-muted text-[11px]">Zero unused attributes.</p>
                    )}
                  </div>
                </div>
              </div>
            </div>
          </div>
        </>
      ) : (
        <EmptyState
          title="Baseline Mock Fixture Active"
          message="The system is currently running on the baseline synthetic fixture. Upload a custom CSV or XLSX dataset in the Dataset Lab to view live end-to-end V2 adaptation lineage."
        />
      )}

      <AcademicDisclaimer />
    </div>
  );
};
