# SMOP — Comprehensive Final Engineering Report (V1 to V5)
## Smart Disease Outbreak Prediction & Monitoring System

---

**Document ID:** `SMOP-FINAL-REPORT-V1-TO-V5`  
**Project Root:** `D:\SMOP`  
**Current Architecture:** Version 5 (Production-Hardened, Fully Verified)  
**Verification Status:** **100% Passed (100 / 100 Automated Tests Passing Across Full Stack)**  
**Independent Auditor:** Claude Code (Phase 1, Phase 3, and Phase 6 Audits)  
**Primary Builder:** Antigravity (Implementation, Refactoring & Test Execution)  
**Target Environment:** Local Workstation / Institute Server (Windows, Python 3.14, Node.js 20+, React 18, Vite 8)  
**Financial / Operating Cost:** **\$0.00 (Zero External Cloud Dependencies, Zero Paid APIs)**  

---

## Table of Contents
1. [Executive Summary & Project Mission](#1-executive-summary--project-mission)
2. [Architectural Blueprint & Layer Hierarchy](#2-architectural-blueprint--layer-hierarchy)
3. [Version 1 (V1) — The Core Intelligence Engine](#3-version-1-v1--the-core-intelligence-engine)
4. [Version 2 (V2) — Dynamic Dataset Adaptation Engine](#4-version-2-v2--dynamic-dataset-adaptation-engine)
5. [Version 3 (V3) — Autonomous Dataset Understanding Engine](#5-version-3-v3--autonomous-dataset-understanding-engine)
6. [Performance Remediation Phase — Non-Blocking Responsiveness](#6-performance-remediation-phase--non-blocking-responsiveness)
7. [Version 4 (V4) — Applicationization, Identity & Workspace Isolation](#7-version-4-v4--applicationization-identity--workspace-isolation)
8. [Version 5 (V5) — Production Hardening & Pathogen Intelligence](#8-version-5-v5--production-hardening--pathogen-intelligence)
9. [Full-Stack Test & Verification Scorecard](#9-full-stack-test--verification-scorecard)
10. [Core Invariants & Security Posture](#10-core-invariants--security-posture)
11. [Repository Artifacts & Documentation Map](#11-repository-artifacts--documentation-map)
12. [System Operations & Deployment Guide](#12-system-operations--deployment-guide)

---

## 1. Executive Summary & Project Mission

The **Smart Disease Outbreak Prediction & Monitoring System (SMOP)** was conceptualized and engineered to bridge the critical gap between raw, messy public health field data and high-reliability predictive epidemiology.

### The Real-World Problem
Public health agencies, academic medical centers, and frontline epidemiologists frequently encounter surveillance data that is:
- **Heterogeneous:** Column headers differ across jurisdictions (`cases`, `total_cases`, `positive_count`, `dengue_cases`).
- **Mixed Units:** Weather parameters are collected in varying systems (Fahrenheit vs. Celsius, inches vs. millimeters).
- **Incomplete:** High missingness rates, unstandardized dates, and variable geographic coordinates.
- **Cost-Prohibitive:** Many commercial epidemiological platforms rely on expensive cloud SaaS subscriptions, GPU clusters, or external proprietary APIs that developing regions or student researchers cannot afford.

### The SMOP Solution
SMOP is an autonomous, locally executed, zero-cloud-cost platform that:
1. Ingests arbitrary CSV/XLSX surveillance files and autonomously normalizes schemas, dates, and units.
2. Trains competing machine learning models (OLS vs. Random Forest) to produce calibrated outbreak risk forecasts.
3. Provides multi-user isolation so multiple researchers can maintain independent datasets on a shared local server.
4. Extends surveillance to novel pathogens (**"Disease X"**) using empirical transmission dynamics ($R_t$) without speculative black-box guesswork.
5. Produces print-ready clinical epidemiological bulletins, clean CSV data, and structured JSON feeds for public health action.

---

## 2. Architectural Blueprint & Layer Hierarchy

The SMOP platform is organized as a strictly decoupled, modular multi-tier architecture:

```
┌────────────────────────────────────────────────────────────────────────┐
│                   PRESENTATION LAYER (React 18 + Tailwind)             │
│  - Monitoring Console (Overview, Analytics, Geographic Risk)            │
│  - Prediction Console & Real-time Transmission Anomaly Warnings        │
│  - Pathogen Intelligence (Interactive 2D Virion Kinetic Canvas)         │
│  - Dataset Lab (1-Click Dataset Activation & Workspace Management)     │
│  - Surveillance Export (Printable HTML Bulletin, CSV, JSON)            │
└───────────────────────────────────┬────────────────────────────────────┘
                                    │ HTTP / JSON API (REST)
┌───────────────────────────────────▼────────────────────────────────────┐
│                  GATEWAY & APPLICATION LAYER (FastAPI)                 │
│  - Unified Ingestion Service (src/v5/ingestion.py)                     │
│  - Async Worker Queue: ThreadPoolExecutor(max_workers=2)               │
│  - User Gateway Manager: Bounded OrderedDict LRU Cache (cap: 20)       │
│  - Multi-Tenant Authentication: Argon2id + JWT Bearer Tokens (src/v4/) │
│  - Physical Disk Persistence: data/uploads/{user_id}/{dataset_id}.bin  │
└───────────────────────────────────┬────────────────────────────────────┘
                                    │ In-Memory & Pipeline Coordination
┌───────────────────────────────────▼────────────────────────────────────┐
│              AUTONOMOUS COGNITIVE LAYER (V3 Engine - FROZEN)           │
│  - Semantic Role Deduction (Target, Environmental, Spatial, Temporal)  │
│  - Composite Temporal Synthesis (ISO 8601 Timeline Resolution)         │
│  - Spatial Hierarchy Resolution & Centroid Extraction                  │
│  - Multi-Disease Capability Discovery & Filtering                      │
└───────────────────────────────────┬────────────────────────────────────┘
                                    │ Canonical Data Normalization
┌───────────────────────────────────▼────────────────────────────────────┐
│              DYNAMIC ADAPTATION LAYER (V2 Engine - FROZEN)             │
│  - Automated Profiler & Semantic Mapper                                │
│  - Unit & Type Normalizer (Fahrenheit→Celsius, Inches→Millimeters)     │
│  - Compatibility Verifier & Audit Lineage Engine                       │
│  - Precedence Enforcer: USER DATA > MOCK DATA                          │
└───────────────────────────────────┬────────────────────────────────────┘
                                    │ Standardized Features & Tensors
┌───────────────────────────────────▼────────────────────────────────────┐
│              CORE INTELLIGENCE LAYER (V1 ML Engine - FROZEN)           │
│  - Preprocessing & Cleaning (Boundary Guards, Frozen Median Imputers)  │
│  - Feature Engineering (Lags, Rolling Averages, Weather Interactions)  │
│  - Model Tournament: OLS Linear Regression vs Random Forest Regressor   │
│  - Calibrated Risk Tertiles (Low, Moderate, High)                      │
│  - Golden Baseline Outbreak Dataset                                    │
└────────────────────────────────────────────────────────────────────────┘
```

---

## 3. Version 1 (V1) — The Core Intelligence Engine

*Target Release:* `v1.0.0-core-stable`  
*Directories:* `src/data/`, `src/features/`, `src/models/`, `src/preprocessing/`, `src/inference/`

### Objectives & Deliverables
V1 established the mathematical and predictive core of SMOP, implementing clean tabular data transformations and reproducible model training:

1. **Ingestion & Validation:**
   - Standardized CSV ingestion checking minimum data shape, required schema columns (`date`, `location`, `cases`, `temperature`, `rainfall`, `humidity`).
   - Boundary checks enforcing non-negative cases and physically realistic meteorological ranges (-50°C to +60°C, 0–500mm rain, 0–100% humidity).

2. **Preprocessing & Cleaning:**
   - Pre-computed median imputers persisted during training to prevent inference-time data leakage.
   - Out-of-bounds capping to eliminate measurement corruption.

3. **Feature Engineering:**
   - Temporal lag features ($t-1$, $t-7$) to capture transmission inertia.
   - 7-day and 14-day rolling moving averages and standard deviations.
   - Environmental interaction indices: `temp_humidity_index = temperature * humidity`.

4. **Model Tournament & Inference:**
   - Competing algorithms: Ordinary Least Squares (OLS) vs. Random Forest Regressor (`n_estimators=100`).
   - Strict temporal train/test split (80/20 chronologically ordered) to reflect real-world forecasting.
   - Evaluation metrics: Root Mean Squared Error (RMSE), Mean Absolute Error (MAE), $R^2$ Score.
   - Calibrated Risk Categories: LOW, MODERATE, HIGH based on empirical target distribution tertiles.

5. **Golden Baseline Dataset:**
   - Curated synthetic outbreak dataset for offline system bootstrapping and CI/CD verification.

---

## 4. Version 2 (V2) — Dynamic Dataset Adaptation Engine

*Target Release:* `v2.0.0-adaptation-stable`  
*Directory:* `src/adaptation/`

### Objectives & Deliverables
V2 transformed SMOP from a rigid pipeline requiring exact column names into an adaptive engine capable of accepting arbitrary real-world epidemiologic datasets:

1. **Automated Schema Profiler:**
   - Scans uploaded CSV and Excel (XLSX) files, inferring types, null distributions, cardinality, and string patterns.

2. **Semantic Mapping Engine:**
   - Uses dictionary alias matching and fuzzy token similarity to map non-standard column headers (`district_name`, `temp_fahrenheit`, `precip_in`, `positive_cases`) to canonical ML targets.

3. **Unit & Type Normalization:**
   - Automatically detects imperial unit hints in headers or data magnitudes:
     - Fahrenheit to Celsius: $C = (F - 32) \times \frac{5}{9}$
     - Inches to Millimeters: $mm = in \times 25.4$
     - Kelvin to Celsius: $C = K - 273.15$

4. **Audit Lineage Engine:**
   - Tracks every transformation step, mapped header, and dropped invalid row, producing a transparent lineage record displayed directly in the user interface.

5. **The Precedence Invariant (`USER DATA > MOCK DATA`):**
   - Established the unbreakable rule: When a user uploads a valid dataset, the mock baseline is immediately suppressed across all analytics, KPIs, maps, and prediction models.

---

## 5. Version 3 (V3) — Autonomous Dataset Understanding Engine

*Target Release:* `v3.0.0-understanding`  
*Directory:* `src/v3/`

### Objectives & Deliverables
V3 introduced cognitive reasoning over surveillance data, eliminating reliance on hardcoded column rules:

1. **Semantic Role Deduction:**
   - Autonomously assigns semantic roles: `PRIMARY_TARGET`, `SECONDARY_SIGNAL`, `TEMPORAL_INDEX`, `SPATIAL_HIERARCHY`, `ENVIRONMENTAL_COFACTOR`, or `METADATA_IGNORE`.

2. **Composite Temporal Synthesis:**
   - Reconstructs ISO continuous dates from fragmented fields (e.g., combining separate `Year`, `Month`, `Epidemiological_Week`, and `Day` columns).

3. **Spatial Hierarchy Resolution:**
   - Identifies geographic structures (Country $\to$ State $\to$ District $\to$ Sub-district), extracts location centroids, and resolves latitude/longitude coordinates.

4. **Multi-Disease Capability Discovery:**
   - Scans categorical columns for pathogen markers (e.g., `Dengue`, `Malaria`, `Typhoid`), extracts distinct target disease slices, and validates modeling feasibility.

5. **Zero-Mock Discipline:**
   - If an uploaded dataset lacks critical predictive signals, the system rejects it transparently with actionable feedback rather than silently replacing it with mock data.

---

## 6. Performance Remediation Phase — Non-Blocking Responsiveness

*Target Release:* Post-V3 Remediation  
*Files:* `src/gateway/dynamic_provider.py`, `tests/test_responsiveness.py`

### Objectives & Deliverables
Under heavy uploads (10,000+ rows), synchronous pandas/scikit-learn calculations previously threatened to block FastAPI's asynchronous event loop:

1. **Event Loop Non-Blocking Guarantee:**
   - Refactored file parsing and model fitting to execute in background thread pools via `run_in_threadpool`, maintaining **0.0 ms event loop lag** during uploads.

2. **Lazy Analytical Caching:**
   - Replaced eager KPI/correlation generation on upload with on-demand cached evaluation. Heavy summary metrics are computed only when requested by the dashboard and memoized.

3. **Immediate Cache Invalidation:**
   - Guaranteed that switching or clearing datasets instantly invalidates cached metrics, eliminating stale state leaks.

---

## 7. Version 4 (V4) — Applicationization, Identity & Workspace Isolation

*Target Release:* `v4.0.0-application`  
*Directories:* `src/v4/`, `frontend/src/components/auth/`

### Objectives & Deliverables
V4 turned SMOP into a secure, multi-tenant academic research workstation:

1. **Cryptographic Identity Management:**
   - Implemented password hashing with **Argon2id** (`argon2-cffi`), the state-of-the-art memory-hard hashing standard.
   - Stateless **JWT (JSON Web Token)** Bearer authentication signed with HS256 and configurable expiration.

2. **Relational Persistence Layer:**
   - Integrated **SQLite** via **SQLAlchemy 2.0 ORM** with clean schemas:
     - `User`: Researcher profile, email, hashed credentials, registration timestamp.
     - `Dataset`: Uploaded metadata, original filename, active workspace flag, dimensions.
     - `ProcessingRun`: Traceability of adaptation runs, status, and lineage.
     - `PredictionAudit`: Complete history of all inference queries, input parameters, and generated risk scores.

3. **Multi-Tenant Workspace Isolation:**
   - Created `UserGatewayManager` resolving dynamic providers per user ID.
   - Enforced strict isolation: Researcher A cannot see, query, activate, or delete datasets belonging to Researcher B.

4. **Frontend Identity Integration:**
   - Built interactive Sign In / Sign Up modals, token persistence in `localStorage`, and authenticated HTTP request interceptors.

---

## 8. Version 5 (V5) — Production Hardening & Pathogen Intelligence

*Target Release:* `v5.0.0-production-release` (Current)  
*Directories:* `src/v5/`, `docs/v5/`, `frontend/src/views/PathogenIntelligenceView.tsx`

### Objectives & Deliverables
V5 was executed under a formal **Dual-Agent Engineering Orchestration Protocol** (Antigravity = Primary Builder; Claude Code = Independent Engineering Auditor). It addressed technical debt, disk persistence, memory management, and grounded surveillance for novel pathogens ("Disease X"):

```
    USER (Final Authority)
             ↓
    ANTIGRAVITY (Builder) ───[Builds / Runs Tests]───┐
             ↕                                       │
    CLAUDE CODE (Auditor) ───[Audits / Challenges]───┘
```

#### Major V5 Achievements:

1. **Technical Debt & Warning Remediation:**
   - Replaced naive `datetime.utcnow()` with `datetime.now(timezone.utc)` across SQLAlchemy models in [`src/v4/models.py`](file:///d:/SMOP/src/v4/models.py).
   - Replaced deprecated `HTTP_422_UNPROCESSABLE_ENTITY` with `HTTP_422_UNPROCESSABLE_CONTENT` in [`api/app.py`](file:///d:/SMOP/api/app.py).
   - Added standard deviation zero-variance guard in [`src/gateway/dynamic_provider.py`](file:///d:/SMOP/src/gateway/dynamic_provider.py), preventing division-by-zero during Pearson correlation calculation on flat test datasets.
   - Enforced strict 20 MB upload size limit returning `HTTP 413 Payload Too Large`.
   - **Result:** Eliminated **25 of 26 warnings** under Python 3.14 (96.1% reduction). The single remaining warning is internal to FastAPI 0.115's routing library.

2. **Physical Raw Dataset Disk Persistence:**
   - Uploaded binary files are written directly to `data/uploads/{user_id}/{dataset_id}.bin` with SHA-256 integrity verification.
   - Enforced path traversal guards via `is_relative_to(user_dir)`.
   - Implemented `POST /api/datasets/{dataset_id}/activate` and a **1-click "Activate" button** in the UI, enabling researchers to switch the active workspace dataset instantly without re-uploading bytes over the network.

3. **Bounded LRU Memory Cache:**
   - Wrapped active user providers inside a thread-safe `collections.OrderedDict` bounded to `MAX_ACTIVE_USER_PROVIDERS = 20`.
   - Evicted providers transparently re-hydrate from disk on demand in ~122 ms, eliminating out-of-memory crashes on multi-user servers.

4. **Unified Ingestion & Asynchronous Task Queue:**
   - Centralized all validation, adaptation, and persistence logic in `UnifiedIngestionService` ([`src/v5/ingestion.py`](file:///d:/SMOP/src/v5/ingestion.py)).
   - Implemented a zero-cost `ThreadPoolExecutor(max_workers=2)` queue with status polling via `GET /api/v5/tasks/{task_id}`.

5. **Etiological & Pathogen Surveillance Intelligence (EPSI):**
   - **Grounded Disease X Surveillance:** Replaced unfeasible speculative genomic requirements with empirical mathematical epidemiology.
   - **Biological Prior Knowledge Base:** Created [`data/pathogen_registry.json`](file:///d:/SMOP/data/pathogen_registry.json) with 8 pathogen profiles:
     - Dengue Virus (Flaviviridae, Baseline $R_0$: 1.5–2.5)
     - Malaria / *Plasmodium falciparum* (Plasmodiidae, Baseline $R_0$: 1.5–4.0)
     - SARS-CoV-2 / COVID-19 (Coronaviridae, Baseline $R_0$: 2.5–3.5)
     - Cholera / *Vibrio cholerae* (Vibrionaceae, Baseline $R_0$: 1.5–2.8)
     - Nipah Virus (Paramyxoviridae, Baseline $R_0$: 0.4–0.5)
     - Avian Influenza A/H5N1 (Orthomyxoviridae, Baseline $R_0$: 0.6–1.2)
     - Zika Virus (Flaviviridae, Baseline $R_0$: 1.8–3.0)
     - Novel Outbreak / Pathogen X Generic (Undifferentiated prior)
   - **Transmission Dynamics Engine:** Implemented [`src/v5/pathogen.py`](file:///d:/SMOP/src/v5/pathogen.py) calculating:
     - Empirical growth rate: $r = \frac{\ln(C_{\text{recent}} + 1) - \ln(C_{\text{prev}} + 1)}{\Delta t}$
     - Effective reproduction number: $R_t = 1 + r \cdot T_g$
     - Epidemic doubling time: $T_d = \frac{\ln(2)}{r}$
     - Anomaly alerts: Flagging `RT_ACCELERATION_CRITICAL` and `HYPER_EXPONENTIAL_DOUBLING` whenever empirical velocity exceeds biological bounds by >20%.

6. **Multi-Format Surveillance Export Engine:**
   - Implemented [`src/v5/export.py`](file:///d:/SMOP/src/v5/export.py) delivering:
     - `GET /api/v5/export/bulletin`: Formal printable epidemiological bulletin formatted with CSS `@media print`.
     - `GET /api/v5/export/cases.csv`: RFC 4180-compliant clean tabular timeseries export.
     - `GET /api/v5/export/surveillance.json`: Structured surveillance and telemetry interchange record.

7. **Frontend Console Enhancements:**
   - **Virion Kinetic Simulation:** Interactive HTML5 `<canvas>` simulation where virion speed, particle density, and color scale dynamically with empirical $R_t$, complete with mouse repulsion physics.
   - **Real-Time Outbreak Alerts:** Anomaly banner in the Predictions console alerting researchers when transmission velocity accelerates.
   - **Dataset Activation Controls:** Seamless workspace asset switching.

---

## 9. Full-Stack Test & Verification Scorecard

The complete SMOP platform was subjected to automated verification across both backend and frontend environments:

```
========================================================================================
                                FULL-STACK TEST SUMMARY
========================================================================================
Test Runner            Scope                       Items Run    Passed    Failed    Time
----------------------------------------------------------------------------------------
Pytest (Python 3.14)   Backend Core & Gateway         81          81        0      9.01s
Vitest (Node.js 20+)   Frontend React & API           19          19        0      0.50s
Vite Production Build  TypeScript & Asset Bundling    2,487 mod.  CLEAN     0      1.20s
----------------------------------------------------------------------------------------
TOTAL AUTOMATED TESTS:                               100         100        0     ~10.7s
========================================================================================
```

### Pytest Backend Breakdown (81 Tests across 16 Modules)
- `tests/test_adaptation.py`: 6 passed (V2 dynamic schema adaptation & normalizer)
- `tests/test_api.py`: 6 passed (FastAPI endpoints, mock baseline, dynamic lifecycle)
- `tests/test_e2e.py`: 1 passed (End-to-end user journey)
- `tests/test_features.py`: 2 passed (Feature scaling, risk tertile thresholds)
- `tests/test_gateway.py`: 4 passed (Gateway precedence & dynamic provider routing)
- `tests/test_ingestion.py`: 5 passed (CSV ingestion, schema validation, profiler)
- `tests/test_models.py`: 2 passed (OLS vs RF tournament, standalone predictor)
- `tests/test_preprocessing.py`: 3 passed (Cleaning, boundary enforcement, frozen imputers)
- `tests/test_responsiveness.py`: 5 passed (Non-blocking event loop, lazy analytical caching)
- `tests/test_ui.py`: 12 passed (UI client precedence, mock fallback, error states)
- `tests/test_v2_regression.py`: 3 passed (XLSX adaptation, bad schema rejection)
- `tests/test_v3_diverse_datasets.py`: 8 passed (Fahrenheit/inches units, heterogeneous formats)
- `tests/test_v3_engine.py`: 6 passed (Semantic tagging, temporal synthesis, spatial resolution)
- `tests/test_v4_auth.py`: 9 passed (Registration, Argon2 hashing, JWT login, workspace isolation)
- `tests/test_v5_lifecycle.py`: 4 passed (Disk persistence, dataset reactivation, LRU eviction, export)
- `tests/test_v5_pathogen.py`: 5 passed (Pathogen registry, empirical $R_t$, anomaly surge detection)

### Vitest Frontend Breakdown (19 Tests across 4 Modules)
- `src/__tests__/v5.test.ts`: 4 passed (Dataset activation, pathogen intelligence, registry, background tasks)
- `src/__tests__/auth.test.ts`: 6 passed (Registration, login, Bearer token injection, dataset deletion)
- `src/__tests__/precedence.test.ts`: 4 passed (`USER DATA > MOCK DATA` precedence invariant)
- `src/__tests__/api.test.ts`: 5 passed (Health check, context, models, predictions, error handling)

### Production Build Verification
```
vite v8.3.0 building client environment for production...
✓ 2487 modules transformed.
dist/index.html                   0.80 kB │ gzip:   0.47 kB
dist/assets/index-DVk1t1IZ.css   37.59 kB │ gzip:  11.32 kB
dist/assets/index-BIAP3_yu.js   885.95 kB │ gzip: 252.79 kB
✓ built in 1.20s with 0 errors
```

---

## 10. Core Invariants & Security Posture

1. **Zero External Cloud Costs:** 100% of computation (data profiling, feature engineering, ML fitting, transmission calculations, reporting) executes locally without cloud egress costs.
2. **Precedence Invariant (`USER DATA > MOCK DATA`):** User uploads strictly override mock data across all endpoints.
3. **Multi-Tenant Authorization:** Raw binary files stored in `data/uploads/{user_id}/` are secured using path traversal validation (`is_relative_to(user_dir)`). A user cannot read or activate another researcher's dataset.
4. **Memory Exhaustion Guard:** The LRU provider manager evicts inactive providers after 20 active slots, re-hydrating them from disk only when requested.
5. **Architectural Protection of V1/V2/V3:** Frozen layers remain unmodified, ensuring legacy models and baseline behaviors remain stable.

---

## 11. Repository Artifacts & Documentation Map

All specifications, plans, and reports are maintained in the repository:

| Document Path | Description | Author / Phase |
| :--- | :--- | :--- |
| [`docs/v5/V5_FINAL_AUDIT.md`](file:///d:/SMOP/docs/v5/V5_FINAL_AUDIT.md) | Independent Final Verification Audit & Sign-Off | Claude Code (Phase 6) |
| [`docs/v5/V5_TEST_REPORT.md`](file:///d:/SMOP/docs/v5/V5_TEST_REPORT.md) | Full 100-Test Execution & Warning Scorecard | Antigravity |
| [`docs/v5/V5_IMPLEMENTATION_LOG.md`](file:///d:/SMOP/docs/v5/V5_IMPLEMENTATION_LOG.md) | Historical Log of All Engineering Changes (Entries 1–7) | Antigravity |
| [`docs/v5/V5_ARCHITECTURE.md`](file:///d:/SMOP/docs/v5/V5_ARCHITECTURE.md) | Formal V5 Architecture & Dataflow Specification | Antigravity |
| [`docs/v5/V5_TECH_STACK.md`](file:///d:/SMOP/docs/v5/V5_TECH_STACK.md) | Formal V5 Technology Stack Specification | Antigravity |
| [`docs/v5/V5_PLAN.md`](file:///d:/SMOP/docs/v5/V5_PLAN.md) | Master V5 Implementation Plan | Antigravity |
| [`docs/v5/V5_PLAN_AUDIT.md`](file:///d:/SMOP/docs/v5/V5_PLAN_AUDIT.md) | 16-Point Plan Safety Audit & Authorization | Claude Code (Phase 3) |
| [`docs/v5/V5_ANTIGRAVITY_RESPONSES.md`](file:///d:/SMOP/docs/v5/V5_ANTIGRAVITY_RESPONSES.md) | Technical Responses to Audit Questions | Antigravity (Phase 2) |
| [`docs/v5/V5_PRE_IMPLEMENTATION_AUDIT.md`](file:///d:/SMOP/docs/v5/V5_PRE_IMPLEMENTATION_AUDIT.md) | Independent Pre-Implementation Audit | Claude Code (Phase 1) |
| [`data/pathogen_registry.json`](file:///d:/SMOP/data/pathogen_registry.json) | Grounded Biological Knowledge Base (8 Pathogens) | SMOP Intelligence |

---

## 12. System Operations & Deployment Guide

### Prerequisites
- Windows 10/11
- Python 3.10+ (Tested on Python 3.14.6)
- Node.js 18+ (Tested on Node.js 20+)

### Step 1: Start the FastAPI Backend
Open a terminal in `d:\SMOP`:
```powershell
python -m uvicorn api.app:app --host 127.0.0.1 --port 8000 --reload
```
- Interactive Swagger API Documentation: [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs)
- Alternative Redoc Documentation: [http://127.0.0.1:8000/redoc](http://127.0.0.1:8000/redoc)

### Step 2: Start the React Frontend Console
Open a second terminal in `d:\SMOP\frontend`:
```powershell
npm run dev
```
- Researcher Web Interface: [http://localhost:5173](http://localhost:5173)

### Step 3: Run the Complete Automated Test Suites
```powershell
# Run Backend Test Suite (81 Tests)
python -m pytest

# Run Frontend Test Suite (19 Tests)
cd frontend
npm test -- --run
```

---

*Report certified and saved to repository records on October 6, 2026.*
