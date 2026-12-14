import React from 'react';
import { AcademicDisclaimer } from '../components/common/AcademicDisclaimer';
import { ShieldCheck, Cpu, Database, GitBranch, Layers } from 'lucide-react';

export const AboutView: React.FC = () => {
  return (
    <div className="space-y-6">
      {/* Header */}
      <div>
        <h1 className="text-2xl font-bold text-text-primary tracking-tight">
          About the Epidemiological Intelligence Console
        </h1>
        <p className="text-xs text-text-secondary mt-1">
          Academic predictive analytics prototype combining machine learning, meteorological covariates, and dynamic dataset adaptation.
        </p>
      </div>

      {/* Main Narrative Panel */}
      <div className="console-panel p-6 space-y-6 text-xs text-text-secondary leading-relaxed">
        {/* Section 1 */}
        <div>
          <h2 className="text-sm font-bold text-accent uppercase tracking-wider mb-2 flex items-center gap-2">
            <Cpu className="w-4 h-4 text-accent" />
            1. System Objective
          </h2>
          <p>
            The <strong>Smart Disease Outbreak Prediction & Monitoring System (SMOP)</strong> is an
            academic predictive analytics platform engineered to monitor, profile, and forecast
            regional disease outbreaks. Developed as a B.Tech Data Science capstone project, it fuses
            historical disease case reporting with meteorological covariates (ambient temperature,
            precipitation volume, and relative humidity).
          </p>
        </div>

        {/* Section 2 */}
        <div>
          <h2 className="text-sm font-bold text-accent uppercase tracking-wider mb-2 flex items-center gap-2">
            <GitBranch className="w-4 h-4 text-accent" />
            2. V2 Dynamic Dataset Adaptation Engine
          </h2>
          <p>
            V2 introduces an additive schema profiling, 8-tier deterministic semantic mapping, and unit
            normalization pipeline. Heterogeneous user CSV/XLSX datasets with arbitrary column names and
            units (e.g. °F vs °C, inches vs mm) are safely mapped into canonical feature representations
            without guessing or LLM hallucinations, ensuring 100% train/inference parity.
          </p>
        </div>

        {/* Section 3 */}
        <div>
          <h2 className="text-sm font-bold text-accent uppercase tracking-wider mb-2 flex items-center gap-2">
            <Layers className="w-4 h-4 text-accent" />
            3. Architecture & Invariants
          </h2>
          <ul className="list-disc pl-5 space-y-1.5 mt-2">
            <li>
              <strong className="text-text-primary">Dynamic Precedence:</strong> Valid user datasets
              strictly override baseline mock data across all models, charts, and telemetry.
            </li>
            <li>
              <strong className="text-text-primary">Zero Fabrication:</strong> Missing target features
              fail with explicit diagnostics rather than silent mock fallback.
            </li>
            <li>
              <strong className="text-text-primary">Source Immutability:</strong> Original user files
              remain untouched; all transformations produce derived in-memory representations.
            </li>
            <li>
              <strong className="text-text-primary">Clean Decoupling:</strong> The React presentation
              layer strictly consumes normalized gateway contracts from FastAPI without duplicating
              analytical or ML logic.
            </li>
          </ul>
        </div>

        {/* Section 4 */}
        <div>
          <h2 className="text-sm font-bold text-accent uppercase tracking-wider mb-2 flex items-center gap-2">
            <Database className="w-4 h-4 text-accent" />
            4. Technology Architecture
          </h2>
          <div className="grid grid-cols-2 sm:grid-cols-4 gap-3 pt-2 text-[11px]">
            <div className="p-3 rounded bg-bg-elevated border border-border-subtle">
              <span className="text-text-muted block text-[10px]">Core Runtime</span>
              <span className="font-semibold text-text-primary">Python 3.14 + Pandas</span>
            </div>
            <div className="p-3 rounded bg-bg-elevated border border-border-subtle">
              <span className="text-text-muted block text-[10px]">API Gateway</span>
              <span className="font-semibold text-text-primary">FastAPI + Uvicorn</span>
            </div>
            <div className="p-3 rounded bg-bg-elevated border border-border-subtle">
              <span className="text-text-muted block text-[10px]">ML & Inference</span>
              <span className="font-semibold text-text-primary">Scikit-learn + Joblib</span>
            </div>
            <div className="p-3 rounded bg-bg-elevated border border-border-subtle">
              <span className="text-text-muted block text-[10px]">Frontend UI</span>
              <span className="font-semibold text-text-primary">React + Tailwind CSS</span>
            </div>
          </div>
        </div>

        {/* Section 5 */}
        <div>
          <h2 className="text-sm font-bold text-accent uppercase tracking-wider mb-2 flex items-center gap-2">
            <ShieldCheck className="w-4 h-4 text-accent" />
            5. Clinical Limitations & Disclaimer
          </h2>
          <p>
            This system is an academic simulation and demonstration prototype. It does not provide medical
            diagnoses, clinical triage, or official public-health emergency alerts. Correlation between
            climatic variables and outbreak incidence does not establish clinical causation.
          </p>
        </div>
      </div>

      <AcademicDisclaimer />
    </div>
  );
};
