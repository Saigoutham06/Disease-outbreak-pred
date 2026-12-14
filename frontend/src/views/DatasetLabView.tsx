import React, { useState, useRef } from 'react';
import { useApp } from '../context/AppContext';
import { MetricCell } from '../components/common/MetricCell';
import { AcademicDisclaimer } from '../components/common/AcademicDisclaimer';
import {
  Upload,
  RotateCcw,
  CheckCircle2,
  Database,
  Trash2,
  Lock,
  Layers,
  Loader2,
} from 'lucide-react';

export const DatasetLabView: React.FC = () => {
  const {
    context,
    uploadFile,
    resetToMockBaseline,
    isUploading,
    isLoading,
    isAuthenticated,
    userDatasets,
    deleteDataset,
    activateDataset,
    openAuthModal,
  } = useApp();
  const fileInputRef = useRef<HTMLInputElement>(null);
  const [dragActive, setDragActive] = useState<boolean>(false);
  const [uploadSuccessMsg, setUploadSuccessMsg] = useState<string | null>(null);
  const [deletingId, setDeletingId] = useState<string | null>(null);
  const [activatingId, setActivatingId] = useState<string | null>(null);

  const handleActivateDataset = async (id: string) => {
    setActivatingId(id);
    try {
      await activateDataset(id);
    } catch {
      // Error handled via AppContext
    } finally {
      setActivatingId(null);
    }
  };

  const handleDeleteDataset = async (id: string) => {
    if (window.confirm('Are you sure you want to delete this dataset from your workspace?')) {
      setDeletingId(id);
      try {
        await deleteDataset(id);
      } finally {
        setDeletingId(null);
      }
    }
  };

  const handleFile = async (file: File) => {
    try {
      setUploadSuccessMsg(null);
      const newCtx = await uploadFile(file);
      setUploadSuccessMsg(
        `Dataset '${newCtx.dataset_name}' (${newCtx.row_count} rows) successfully ingested and adapted!`
      );
    } catch {
      // Error handled in AppContext
    }
  };

  const handleDrag = (e: React.DragEvent) => {
    e.preventDefault();
    e.stopPropagation();
    if (e.type === 'dragenter' || e.type === 'dragover') {
      setDragActive(true);
    } else if (e.type === 'dragleave') {
      setDragActive(false);
    }
  };

  const handleDrop = (e: React.DragEvent) => {
    e.preventDefault();
    e.stopPropagation();
    setDragActive(false);
    if (e.dataTransfer.files && e.dataTransfer.files[0]) {
      handleFile(e.dataTransfer.files[0]);
    }
  };

  const lineage = context?.adaptation_lineage;
  const mappings = lineage?.mappings || {};
  const unitTransformations = lineage?.unit_transformations || {};
  const droppedFields = lineage?.dropped_fields || [];
  const missingness = context?.missingness_summary || {};

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex flex-wrap items-center justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold text-text-primary tracking-tight">Dataset Lab</h1>
          <p className="text-xs text-text-secondary mt-1">
            Dynamic tabular dataset ingestion (.csv, .xlsx), schema profiling, and feature compatibility.
          </p>
        </div>

        {/* Reset to Baseline Action */}
        <button
          onClick={resetToMockBaseline}
          disabled={isLoading || context?.source_type === 'mock_fallback'}
          className="flex items-center gap-1.5 px-3 py-1.5 rounded bg-bg-panel hover:bg-bg-elevated text-text-secondary hover:text-text-primary border border-border-subtle transition-all active:scale-95 disabled:opacity-50 text-xs"
        >
          <RotateCcw className="w-3.5 h-3.5 text-accent" />
          <span>Reset to Baseline Mock Fixture</span>
        </button>
      </div>

      {/* Upload Zone */}
      <div
        onDragEnter={handleDrag}
        onDragLeave={handleDrag}
        onDragOver={handleDrag}
        onDrop={handleDrop}
        className={`console-panel p-8 text-center border-2 border-dashed transition-all cursor-pointer ${
          dragActive
            ? 'border-accent bg-accent/5'
            : 'border-border-subtle hover:border-accent/40 bg-bg-workspace/40'
        }`}
        onClick={() => fileInputRef.current?.click()}
      >
        <input
          ref={fileInputRef}
          type="file"
          accept=".csv,.xlsx,.xls"
          className="hidden"
          onChange={(e) => e.target.files?.[0] && handleFile(e.target.files[0])}
        />

        <div className="w-12 h-12 rounded-full bg-bg-elevated flex items-center justify-center text-accent mx-auto mb-3 border border-border-subtle">
          <Upload className="w-6 h-6" />
        </div>

        <h3 className="text-sm font-semibold text-text-primary mb-1">
          {isUploading ? 'Adapting & Ingesting Dataset...' : 'Drop Tabular Dataset Here (.csv, .xlsx)'}
        </h3>
        <p className="text-xs text-text-muted max-w-md mx-auto mb-3">
          The V2 Dynamic Adaptation Engine automatically profiles columns, maps aliases, normalizes
          temperature/precipitation units, and tests feature compatibility.
        </p>

        <span className="inline-block px-3 py-1 rounded bg-bg-panel text-text-secondary text-xs border border-border-subtle">
          Click or drag & drop to upload
        </span>
      </div>

      {/* Success Notification */}
      {uploadSuccessMsg && (
        <div className="p-3 rounded bg-accent/15 border border-accent/30 text-xs text-accent flex items-center gap-2">
          <CheckCircle2 className="w-4 h-4 shrink-0" />
          <span>{uploadSuccessMsg}</span>
        </div>
      )}

      {/* V4 Workspace Datasets Management */}
      <div className="console-panel p-5">
        <div className="flex flex-wrap items-center justify-between gap-3 mb-4">
          <div className="flex items-center gap-2">
            <div className="w-7 h-7 rounded-lg bg-accent/15 border border-accent/30 flex items-center justify-center text-accent">
              <Database className="w-3.5 h-3.5" />
            </div>
            <div>
              <h2 className="text-sm font-bold text-text-primary tracking-tight">
                Workspace Datasets
              </h2>
              <p className="text-[11px] text-text-muted">
                Tabular assets permanently bound and isolated to your researcher account.
              </p>
            </div>
          </div>

          {isAuthenticated ? (
            <div className="flex items-center gap-2 text-xs text-text-muted">
              <Layers className="w-3.5 h-3.5" />
              <span>{userDatasets.length} saved asset{userDatasets.length === 1 ? '' : 's'}</span>
            </div>
          ) : (
            <button
              onClick={() => openAuthModal('login')}
              className="flex items-center gap-1.5 px-3 py-1 rounded-lg bg-accent/10 hover:bg-accent/20 text-accent border border-accent/30 font-semibold text-xs transition-all"
            >
              <Lock className="w-3 h-3" />
              <span>Sign in to manage datasets</span>
            </button>
          )}
        </div>

        {isAuthenticated ? (
          userDatasets.length > 0 ? (
            <div className="overflow-x-auto">
              <table className="w-full text-xs text-left">
                <thead>
                  <tr className="border-b border-border-subtle text-text-muted uppercase text-[10px] tracking-wider">
                    <th className="py-2.5 px-3">Dataset Name</th>
                    <th className="py-2.5 px-3">Dimensions</th>
                    <th className="py-2.5 px-3">File Size</th>
                    <th className="py-2.5 px-3">Uploaded</th>
                    <th className="py-2.5 px-3">Status</th>
                    <th className="py-2.5 px-3 text-right">Action</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-border-subtle">
                  {userDatasets.map((ds) => (
                    <tr key={ds.id} className="hover:bg-bg-elevated/40 transition-colors">
                      <td className="py-2.5 px-3 font-semibold text-text-primary">
                        {ds.filename}
                      </td>
                      <td className="py-2.5 px-3 font-mono text-[11px] text-text-secondary">
                        {ds.row_count ? `${ds.row_count.toLocaleString()} rows` : '—'} × {ds.column_count ? `${ds.column_count} cols` : '—'}
                      </td>
                      <td className="py-2.5 px-3 font-mono text-[11px] text-text-muted">
                        {(ds.file_size / 1024).toFixed(1)} KB
                      </td>
                      <td className="py-2.5 px-3 font-mono text-[11px] text-text-muted">
                        {new Date(ds.uploaded_at).toLocaleDateString()}
                      </td>
                      <td className="py-2.5 px-3">
                        {ds.is_active ? (
                          <span className="inline-flex items-center gap-1 px-2 py-0.5 rounded text-[10px] font-bold uppercase tracking-wider bg-accent/15 text-accent border border-accent/30">
                            Active Source
                          </span>
                        ) : (
                          <span className="inline-flex items-center gap-1 px-2 py-0.5 rounded text-[10px] font-medium text-text-muted bg-bg-workspace border border-border-subtle">
                            Stored
                          </span>
                        )}
                      </td>
                      <td className="py-2.5 px-3 text-right">
                        <div className="flex items-center justify-end gap-1.5">
                          {!ds.is_active && (
                            <button
                              onClick={() => handleActivateDataset(ds.id)}
                              disabled={activatingId === ds.id}
                              className="px-2 py-1 rounded bg-accent/10 hover:bg-accent/20 text-accent border border-accent/30 font-medium text-[11px] transition-all disabled:opacity-50 inline-flex items-center gap-1"
                              title="Set as active workspace dataset"
                            >
                              {activatingId === ds.id ? (
                                <Loader2 className="w-3 h-3 animate-spin" />
                              ) : (
                                <CheckCircle2 className="w-3 h-3" />
                              )}
                              <span>Activate</span>
                            </button>
                          )}
                          <button
                            onClick={() => handleDeleteDataset(ds.id)}
                            disabled={deletingId === ds.id}
                            className="p-1.5 rounded hover:bg-status-error/15 text-text-muted hover:text-status-error border border-transparent hover:border-status-error/30 transition-all disabled:opacity-50"
                            title="Delete dataset from workspace"
                          >
                            {deletingId === ds.id ? (
                              <Loader2 className="w-3.5 h-3.5 animate-spin text-status-error" />
                            ) : (
                              <Trash2 className="w-3.5 h-3.5" />
                            )}
                          </button>
                        </div>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          ) : (
            <div className="p-6 text-center text-text-muted text-xs bg-bg-workspace/30 rounded border border-border-subtle">
              <Database className="w-6 h-6 mx-auto mb-2 opacity-30 text-accent" />
              <p>Your workspace library is currently empty.</p>
              <p className="mt-1 text-[11px]">
                Upload your epidemiological datasets above to associate them with your account.
              </p>
            </div>
          )
        ) : (
          <div className="p-6 text-center text-text-muted text-xs bg-bg-workspace/30 rounded border border-border-subtle">
            <Lock className="w-6 h-6 mx-auto mb-2 opacity-30 text-accent" />
            <p className="font-semibold text-text-secondary">Guest Session</p>
            <p className="mt-1 text-[11px] max-w-sm mx-auto">
              You are working in guest mode. Datasets uploaded in guest mode are temporary. Create or sign in to an account to organize, persist, and isolate your datasets.
            </p>
          </div>
        )}
      </div>

      {/* Current Dataset Telemetry */}
      {context && (
        <>
          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
            <MetricCell
              label="Active Observations"
              value={context.row_count.toLocaleString()}
              subtext="Clean records adapted"
              accent
            />
            <MetricCell
              label="Monitored Attributes"
              value={context.column_count}
              subtext="Features in canonical schema"
            />
            <MetricCell
              label="Monitored Districts"
              value={context.location_count}
              subtext="Geographic regions"
            />
            <MetricCell
              label="Data Health Check"
              value={context.data_quality_status}
              subtext={context.compatibility_status ? `Compatibility: ${context.compatibility_status}` : 'Verified'}
            />
          </div>

          {/* Missingness Profile Table */}
          <div className="console-panel p-5">
            <h2 className="text-sm font-semibold text-text-primary mb-3">
              Column Missingness & Health Profile
            </h2>
            {Object.keys(missingness).length > 0 ? (
              <div className="overflow-x-auto">
                <table className="w-full text-xs text-left">
                  <thead>
                    <tr className="border-b border-border-subtle text-text-muted uppercase text-[10px] tracking-wider">
                      <th className="py-2.5 px-3">Canonical Feature</th>
                      <th className="py-2.5 px-3">Missingness Percentage</th>
                      <th className="py-2.5 px-3">Completeness Health</th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-border-subtle">
                    {Object.entries(missingness).map(([col, pct]) => {
                      const numPct = typeof pct === 'number' ? pct : parseFloat(pct) || 0;
                      const isClean = numPct === 0;
                      return (
                        <tr key={col} className="hover:bg-bg-elevated/40">
                          <td className="py-2.5 px-3 font-semibold text-text-primary capitalize">
                            {col.replace(/_/g, ' ')}
                          </td>
                          <td className="py-2.5 px-3 font-mono">
                            {numPct.toFixed(1)}%
                          </td>
                          <td className="py-2.5 px-3">
                            <span
                              className={`px-2 py-0.5 rounded text-[10px] font-semibold ${
                                isClean
                                  ? 'bg-accent/15 text-accent border border-accent/30'
                                  : 'bg-status-warning/15 text-status-warning border border-status-warning/30'
                              }`}
                            >
                              {isClean ? '100% Complete' : 'Imputed / Cleaned'}
                            </span>
                          </td>
                        </tr>
                      );
                    })}
                  </tbody>
                </table>
              </div>
            ) : (
              <p className="text-xs text-text-muted">No missingness profile available.</p>
            )}
          </div>

          {/* V2 Dynamic Adaptation Summary */}
          {lineage ? (
            <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
              {/* Semantic Mapping Table */}
              <div className="console-panel p-5">
                <h2 className="text-sm font-semibold text-text-primary mb-3">
                  Deterministic Column Mapping
                </h2>
                <div className="overflow-x-auto">
                  <table className="w-full text-xs text-left">
                    <thead>
                      <tr className="border-b border-border-subtle text-text-muted uppercase text-[10px] tracking-wider">
                        <th className="py-2 px-3">Source Header</th>
                        <th className="py-2 px-3">Canonical Contract</th>
                        <th className="py-2 px-3">Status</th>
                      </tr>
                    </thead>
                    <tbody className="divide-y divide-border-subtle">
                      {Object.entries(mappings).map(([canon, orig]) => (
                        <tr key={canon} className="hover:bg-bg-elevated/40">
                          <td className="py-2 px-3 font-mono text-text-muted">{orig}</td>
                          <td className="py-2 px-3 font-semibold text-accent">{canon}</td>
                          <td className="py-2 px-3">
                            <span className="px-1.5 py-0.5 rounded text-[10px] font-medium bg-accent/15 text-accent">
                              ✓ Mapped
                            </span>
                          </td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              </div>

              {/* Transformations & Dropped Attributes */}
              <div className="console-panel p-5 flex flex-col justify-between">
                <div>
                  <h2 className="text-sm font-semibold text-text-primary mb-3">
                    Transformation Telemetry
                  </h2>
                  <div className="space-y-4 text-xs">
                    <div>
                      <span className="text-text-muted block text-[11px] mb-1 font-medium">
                        Unit Normalizations
                      </span>
                      {Object.keys(unitTransformations).length > 0 ? (
                        <div className="space-y-1">
                          {Object.entries(unitTransformations).map(([k, v]) => (
                            <div
                              key={k}
                              className="p-2 rounded bg-bg-workspace text-text-secondary border border-border-subtle font-mono text-[11px]"
                            >
                              {k}: {v}
                            </div>
                          ))}
                        </div>
                      ) : (
                        <p className="text-text-muted text-[11px]">
                          Values matched canonical metric units (°C, mm, %).
                        </p>
                      )}
                    </div>

                    <div>
                      <span className="text-text-muted block text-[11px] mb-1 font-medium">
                        Unmapped / Discarded Columns
                      </span>
                      {droppedFields.length > 0 ? (
                        <div className="flex flex-wrap gap-1.5">
                          {droppedFields.map((f: string) => (
                            <span
                              key={f}
                              className="px-2 py-0.5 rounded bg-bg-elevated text-text-muted border border-border-subtle font-mono text-[11px]"
                            >
                              {f}
                            </span>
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
          ) : (
            <div className="p-4 rounded bg-bg-panel border border-border-subtle text-xs text-text-muted">
              Running on baseline fixture. Upload a custom dataset above to inspect live V2 adaptation
              mapping and unit transformations.
            </div>
          )}
        </>
      )}

      <AcademicDisclaimer />
    </div>
  );
};
