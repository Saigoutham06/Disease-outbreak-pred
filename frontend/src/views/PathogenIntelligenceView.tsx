import React, { useState, useEffect, useRef } from 'react';
import { useApp } from '../context/AppContext';
import {
  Activity,
  AlertTriangle,
  Dna,
  Zap,
  Printer,
  FileSpreadsheet,
  FileJson,
  Thermometer,
} from 'lucide-react';
import {
  openPrintableBulletin,
  downloadCasesCsv,
  downloadSurveillanceJson,
} from '../api/export';

interface Particle {
  x: number;
  y: number;
  vx: number;
  vy: number;
  radius: number;
  color: string;
  alpha: number;
}

export const PathogenIntelligenceView: React.FC = () => {
  const {
    pathogenData,
    pathogenRegistry,
    selectedPathogenId,
    setSelectedPathogenId,
    fetchPathogenData,
  } = useApp();

  const canvasRef = useRef<HTMLCanvasElement | null>(null);
  const mousePosRef = useRef<{ x: number; y: number } | null>(null);
  const [isExporting, setIsExporting] = useState<string | null>(null);

  const pathogen = pathogenData?.pathogen;
  const empiricalRt = pathogenData?.empirical_rt ?? 1.0;
  const doublingTime = pathogenData?.doubling_time_days;

  // Particle Simulation Engine
  useEffect(() => {
    const canvas = canvasRef.current;
    if (!canvas) return;
    const ctx = canvas.getContext('2d');
    if (!ctx) return;

    let animationFrameId: number;
    const width = (canvas.width = canvas.parentElement?.clientWidth || 600);
    const height = (canvas.height = 240);

    // Number of particles proportional to empirical Rt (capped at 75)
    const particleCount = Math.min(80, Math.max(25, Math.round(empiricalRt * 25)));
    const particles: Particle[] = [];

    const isHighRisk = empiricalRt >= 1.25;
    const baseColor = isHighRisk ? '#f43f5e' : empiricalRt > 1.0 ? '#f59e0b' : '#06b6d4';

    for (let i = 0; i < particleCount; i++) {
      particles.push({
        x: Math.random() * width,
        y: Math.random() * height,
        vx: (Math.random() - 0.5) * (0.8 + empiricalRt * 0.5),
        vy: (Math.random() - 0.5) * (0.8 + empiricalRt * 0.5),
        radius: Math.random() * 2.5 + 1.5,
        color: baseColor,
        alpha: Math.random() * 0.6 + 0.3,
      });
    }

    const render = () => {
      ctx.clearRect(0, 0, width, height);

      // Draw subtle background grid
      ctx.strokeStyle = 'rgba(255, 255, 255, 0.03)';
      ctx.lineWidth = 1;
      const gridSize = 30;
      for (let x = 0; x < width; x += gridSize) {
        ctx.beginPath();
        ctx.moveTo(x, 0);
        ctx.lineTo(x, height);
        ctx.stroke();
      }
      for (let y = 0; y < height; y += gridSize) {
        ctx.beginPath();
        ctx.moveTo(0, y);
        ctx.lineTo(width, y);
        ctx.stroke();
      }

      // Update and draw particles
      particles.forEach((p, idx) => {
        // Particle velocity
        p.x += p.vx;
        p.y += p.vy;

        // Wall collisions
        if (p.x < 0 || p.x > width) p.vx *= -1;
        if (p.y < 0 || p.y > height) p.vy *= -1;

        // Mouse repulsion / attraction
        const currentMouse = mousePosRef.current;
        if (currentMouse) {
          const dx = currentMouse.x - p.x;
          const dy = currentMouse.y - p.y;
          const dist = Math.sqrt(dx * dx + dy * dy);
          if (dist < 80 && dist > 1) {
            p.x -= (dx / dist) * 1.5;
            p.y -= (dy / dist) * 1.5;
          }
        }

        // Draw particle
        ctx.beginPath();
        ctx.arc(p.x, p.y, p.radius, 0, Math.PI * 2);
        ctx.fillStyle = p.color;
        ctx.globalAlpha = p.alpha;
        ctx.shadowBlur = 8;
        ctx.shadowColor = p.color;
        ctx.fill();

        // Connect nearby particles
        for (let j = idx + 1; j < particles.length; j++) {
          const p2 = particles[j];
          const dist = Math.hypot(p.x - p2.x, p.y - p2.y);
          if (dist < 45) {
            ctx.beginPath();
            ctx.moveTo(p.x, p.y);
            ctx.lineTo(p2.x, p2.y);
            ctx.strokeStyle = p.color;
            ctx.globalAlpha = (1 - dist / 45) * 0.25;
            ctx.stroke();
          }
        }
      });

      ctx.globalAlpha = 1.0;
      ctx.shadowBlur = 0;
      animationFrameId = requestAnimationFrame(render);
    };

    render();

    return () => {
      cancelAnimationFrame(animationFrameId);
    };
  }, [empiricalRt]);

  const handleSelectPathogen = (id: string) => {
    setSelectedPathogenId(id);
    fetchPathogenData(id);
  };

  const handleExportBulletin = async () => {
    setIsExporting('bulletin');
    try {
      await openPrintableBulletin();
    } finally {
      setIsExporting(null);
    }
  };

  const handleExportCsv = async () => {
    setIsExporting('csv');
    try {
      await downloadCasesCsv();
    } finally {
      setIsExporting(null);
    }
  };

  const handleExportJson = async () => {
    setIsExporting('json');
    try {
      await downloadSurveillanceJson();
    } finally {
      setIsExporting(null);
    }
  };

  return (
    <div className="space-y-6">
      {/* Header and Surveillance Export Triggers */}
      <div className="flex flex-wrap items-center justify-between gap-4">
        <div>
          <div className="flex items-center gap-2">
            <h1 className="text-2xl font-bold text-text-primary tracking-tight">
              Etiological & Pathogen Surveillance Intelligence
            </h1>
            <span className="px-2 py-0.5 rounded text-[10px] font-bold uppercase tracking-wider bg-accent/15 text-accent border border-accent/30">
              EPSI / V5
            </span>
          </div>
          <p className="text-xs text-text-secondary mt-1">
            Empirical transmission dynamics, effective reproduction rate ($R_t$) modeling, and biological prior benchmarking.
          </p>
        </div>

        {/* Export Actions */}
        <div className="flex items-center gap-2">
          <button
            onClick={handleExportBulletin}
            disabled={isExporting !== null}
            className="flex items-center gap-1.5 px-3 py-1.5 rounded-lg bg-accent/15 hover:bg-accent/25 text-accent border border-accent/40 font-semibold text-xs transition-all shadow-sm active:scale-95 disabled:opacity-50"
            title="Generate printable clinical bulletin (@media print)"
          >
            <Printer className="w-3.5 h-3.5" />
            <span>Print Bulletin</span>
          </button>

          <button
            onClick={handleExportCsv}
            disabled={isExporting !== null}
            className="flex items-center gap-1.5 px-3 py-1.5 rounded-lg bg-bg-panel hover:bg-bg-elevated text-text-secondary hover:text-text-primary border border-border-subtle font-medium text-xs transition-all active:scale-95 disabled:opacity-50"
            title="Export clean tabular observations as CSV"
          >
            <FileSpreadsheet className="w-3.5 h-3.5 text-accent" />
            <span>CSV</span>
          </button>

          <button
            onClick={handleExportJson}
            disabled={isExporting !== null}
            className="flex items-center gap-1.5 px-3 py-1.5 rounded-lg bg-bg-panel hover:bg-bg-elevated text-text-secondary hover:text-text-primary border border-border-subtle font-medium text-xs transition-all active:scale-95 disabled:opacity-50"
            title="Export full surveillance record as JSON"
          >
            <FileJson className="w-3.5 h-3.5 text-accent" />
            <span>JSON</span>
          </button>
        </div>
      </div>

      {/* Pathogen Selector Bar */}
      <div className="console-panel p-4">
        <div className="text-[11px] font-bold uppercase tracking-wider text-text-muted mb-3 flex items-center gap-2">
          <Dna className="w-3.5 h-3.5 text-accent" />
          <span>Active Pathogen Prior / Reference Model</span>
        </div>
        <div className="flex flex-wrap gap-2">
          {pathogenRegistry.map((p) => {
            const activeId = selectedPathogenId || pathogen?.id || '';
            const isSelected = p.id === activeId;
            return (
              <button
                key={p.id}
                onClick={() => handleSelectPathogen(p.id)}
                className={`px-3 py-1.5 rounded-lg text-xs font-medium transition-all flex items-center gap-2 ${
                  isSelected
                    ? 'bg-accent text-bg-workspace font-bold shadow-md shadow-accent/20'
                    : 'bg-bg-workspace hover:bg-bg-elevated text-text-secondary hover:text-text-primary border border-border-subtle'
                }`}
              >
                <span>{p.name}</span>
                <span className="text-[10px] opacity-75 font-mono">
                  R₀ {p.baseline_r0.min}-{p.baseline_r0.max}
                </span>
              </button>
            );
          })}
        </div>
      </div>

      {/* Interactive Virion Particle Field & Empirical Rt Telemetry */}
      <div className="grid grid-cols-1 lg:grid-cols-12 gap-6">
        {/* Canvas Simulation Card */}
        <div className="console-panel p-5 lg:col-span-8 flex flex-col justify-between">
          <div>
            <div className="flex items-center justify-between mb-2">
              <div className="flex items-center gap-2">
                <Activity className="w-4 h-4 text-accent" />
                <h3 className="text-xs font-bold uppercase tracking-wider text-text-primary">
                  Interactive Virion Transmission Dynamics
                </h3>
              </div>
              <span className="text-[10px] font-mono text-text-muted">
                Speed & Virion Density Scaled by Empirical Rₜ ({empiricalRt.toFixed(2)})
              </span>
            </div>
            <p className="text-[11px] text-text-muted mb-3">
              Move cursor across the particle field to interact with dynamic vector kinetic models.
            </p>
          </div>

          <div
            className="w-full rounded-lg overflow-hidden bg-bg-workspace/90 border border-border-subtle relative cursor-crosshair"
            onMouseMove={(e) => {
              const rect = e.currentTarget.getBoundingClientRect();
              mousePosRef.current = { x: e.clientX - rect.left, y: e.clientY - rect.top };
            }}
            onMouseLeave={() => {
              mousePosRef.current = null;
            }}
          >
            <canvas ref={canvasRef} className="w-full block" />
            <div className="absolute bottom-2 left-3 text-[10px] text-text-muted bg-bg-panel/80 px-2 py-0.5 rounded border border-border-subtle pointer-events-none">
              Vector Space: {pathogen?.transmission_mode || 'Airborne / Droplet'}
            </div>
          </div>
        </div>

        {/* Key Transmission Telemetry Metrics */}
        <div className="space-y-4 lg:col-span-4">
          {/* Empirical Rt Gauge Card */}
          <div className="console-panel p-5">
            <div className="flex items-center justify-between mb-3">
              <span className="text-[11px] font-bold uppercase tracking-wider text-text-muted">
                Effective Reproduction (Rₜ)
              </span>
              <span
                className={`px-2 py-0.5 rounded text-[10px] font-bold uppercase tracking-wider ${
                  empiricalRt > 1.2
                    ? 'bg-status-error/15 text-status-error border border-status-error/30'
                    : empiricalRt > 1.0
                    ? 'bg-status-warning/15 text-status-warning border border-status-warning/30'
                    : 'bg-status-success/15 text-status-success border border-status-success/30'
                }`}
              >
                {empiricalRt > 1.0 ? 'Supercritical (Spreading)' : 'Subcritical (Decaying)'}
              </span>
            </div>
            <div className="text-3xl font-black font-mono tracking-tight text-text-primary mb-2">
              {empiricalRt.toFixed(2)}
            </div>
            <div className="w-full bg-bg-workspace h-2 rounded-full overflow-hidden border border-border-subtle">
              <div
                className={`h-full transition-all duration-500 ${
                  empiricalRt > 1.2
                    ? 'bg-status-error'
                    : empiricalRt > 1.0
                    ? 'bg-status-warning'
                    : 'bg-status-success'
                }`}
                style={{ width: `${Math.min(100, (empiricalRt / 3.0) * 100)}%` }}
              />
            </div>
            <div className="flex justify-between text-[10px] font-mono text-text-muted mt-1.5">
              <span>0.0 (Suppressed)</span>
              <span className="font-bold text-accent">1.0 (Threshold)</span>
              <span>3.0+ (Outbreak)</span>
            </div>
          </div>

          {/* Doubling Time Card */}
          <div className="console-panel p-5">
            <span className="text-[11px] font-bold uppercase tracking-wider text-text-muted">
              Epidemic Doubling Time (T_d)
            </span>
            <div className="text-2xl font-black font-mono tracking-tight text-text-primary mt-2">
              {doublingTime ? `${doublingTime.toFixed(1)} days` : 'Stable / Inf'}
            </div>
            <p className="text-[11px] text-text-muted mt-1">
              {doublingTime && doublingTime < 7
                ? 'Rapid exponential surge detected in recent reporting window.'
                : 'Case trajectory is decelerating or below doubling velocity.'}
            </p>
          </div>

          {/* Clinical Tier & Serial Interval */}
          <div className="console-panel p-5 space-y-3">
            <div className="flex items-center justify-between text-xs">
              <span className="text-text-muted">Case Fatality Rate:</span>
              <span className="font-semibold text-text-primary font-mono">
                {pathogen?.case_fatality_rate_pct ?? 0}%
              </span>
            </div>
            <div className="flex items-center justify-between text-xs">
              <span className="text-text-muted">Serial Interval:</span>
              <span className="font-mono text-text-primary">
                {pathogen?.serial_interval_days ?? 4.5} days
              </span>
            </div>
            <div className="flex items-center justify-between text-xs">
              <span className="text-text-muted">Secondary Attack Rate:</span>
              <span className="font-mono text-accent text-[11px]">
                {pathogen?.secondary_attack_rate_pct ?? 0}%
              </span>
            </div>
          </div>
        </div>
      </div>

      {/* Transmission Anomalies Alert Panel */}
      {pathogenData && (
        <div
          className={`console-panel p-5 border-l-4 ${
            pathogenData.anomaly_detected
              ? 'border-l-status-error'
              : pathogenData.anomaly_severity === 'MODERATE'
              ? 'border-l-status-warning'
              : 'border-l-status-success'
          }`}
        >
          <div className="flex items-center gap-2 mb-3">
            <AlertTriangle
              className={`w-4 h-4 ${
                pathogenData.anomaly_detected
                  ? 'text-status-error'
                  : pathogenData.anomaly_severity === 'MODERATE'
                  ? 'text-status-warning'
                  : 'text-status-success'
              }`}
            />
            <h3 className="text-xs font-bold uppercase tracking-wider text-text-primary">
              Epidemiological Surveillance Status
            </h3>
            <span
              className={`px-2 py-0.5 rounded text-[9px] font-bold uppercase tracking-wider ${
                pathogenData.anomaly_severity === 'CRITICAL'
                  ? 'bg-status-error/15 text-status-error border border-status-error/30'
                  : pathogenData.anomaly_severity === 'MODERATE'
                  ? 'bg-status-warning/15 text-status-warning border border-status-warning/30'
                  : 'bg-status-success/15 text-status-success border border-status-success/30'
              }`}
            >
              {pathogenData.anomaly_severity}
            </span>
          </div>
          <div className="p-3 rounded-lg bg-bg-workspace/60 border border-border-subtle text-xs text-text-secondary">
            <strong className="text-text-primary block mb-1">{pathogenData.alert_title}</strong>
            <p>{pathogenData.alert_message}</p>
          </div>
        </div>
      )}

      {/* Pathogen Biological Profile & Surveillance Indicators */}
      {pathogen && (
        <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
          {/* Biological Profile */}
          <div className="console-panel p-5 space-y-3">
            <div className="flex items-center gap-2 pb-2 border-b border-border-subtle">
              <Dna className="w-4 h-4 text-accent" />
              <h3 className="text-xs font-bold uppercase tracking-wider text-text-primary">
                Biological Identity & Taxonomy
              </h3>
            </div>
            <div className="grid grid-cols-2 gap-3 text-xs">
              <div>
                <span className="text-text-muted text-[10px] block uppercase">Pathogen</span>
                <span className="font-semibold text-text-primary">{pathogen.name}</span>
              </div>
              <div>
                <span className="text-text-muted text-[10px] block uppercase">Family / Class</span>
                <span className="text-text-primary">
                  {pathogen.family} ({pathogen.class})
                </span>
              </div>
              <div>
                <span className="text-text-muted text-[10px] block uppercase">Baseline R₀ Range</span>
                <span className="font-mono text-text-primary">
                  {pathogen.baseline_r0.min} - {pathogen.baseline_r0.max}
                </span>
              </div>
              <div>
                <span className="text-text-muted text-[10px] block uppercase">Primary Vector</span>
                <span className="text-text-primary">{pathogen.primary_vector}</span>
              </div>
              <div>
                <span className="text-text-muted text-[10px] block uppercase">Typical Incubation</span>
                <span className="font-mono text-text-primary">
                  {pathogen.incubation_days.typical} days ({pathogen.incubation_days.min}–{pathogen.incubation_days.max})
                </span>
              </div>
              <div>
                <span className="text-text-muted text-[10px] block uppercase">Morphology</span>
                <span className="text-text-primary">
                  {pathogen.morphology.shape} ({pathogen.morphology.diameter_nm} nm)
                </span>
              </div>
            </div>
          </div>

          {/* Surveillance Indicators */}
          <div className="console-panel p-5 space-y-3">
            <div className="flex items-center gap-2 pb-2 border-b border-border-subtle">
              <Thermometer className="w-4 h-4 text-accent" />
              <h3 className="text-xs font-bold uppercase tracking-wider text-text-primary">
                Key Surveillance Indicators
              </h3>
            </div>
            <div className="space-y-2 text-xs">
              {(pathogen.surveillance_indicators || []).map((indicator, idx) => (
                <div key={idx} className="p-2.5 rounded bg-bg-workspace/50 border border-border-subtle">
                  <p className="text-text-secondary text-[11px]">{indicator}</p>
                </div>
              ))}
            </div>
          </div>
        </div>
      )}

      {/* Advisory Banner */}
      {pathogenData?.epidemiological_summary && (
        <div className="console-panel p-4 bg-bg-workspace/40 text-xs text-text-secondary flex items-start gap-3">
          <Zap className="w-4 h-4 text-accent shrink-0 mt-0.5" />
          <div>
            <strong className="text-text-primary uppercase text-[10px] tracking-wider block mb-0.5">
              Epidemiological Surveillance Summary
            </strong>
            {pathogenData.epidemiological_summary}
          </div>
        </div>
      )}
    </div>
  );
};
