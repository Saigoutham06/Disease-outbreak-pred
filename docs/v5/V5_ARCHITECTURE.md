# SMOP V5 — System Architecture Specification
**Document Reference:** `docs/v5/V5_ARCHITECTURE.md`  
**Author:** Antigravity (Primary Builder) & Claude Code (Independent Auditor)  
**Date:** October 1, 2026  
**Status:** ACTIVE ARCHITECTURAL SPECIFICATION  

---

## 1. Why V5 Exists (Empirical Rationale)

### 1.1 What Limitations Exist Today?
Prior to V5, an empirical audit of the repository revealed three fundamental operational bottlenecks:
1. **Volatile In-Memory Dataset Lifecycle:**
   - In `src/v4/service.py`, when a user uploaded a CSV or XLSX dataset, the bytes were parsed into RAM and then immediately discarded.
   - `Dataset.storage_path` in SQLite remained null. If a user switched datasets or restarted the application, their previously analyzed assets could not be reactivated without re-uploading from local disk.
2. **Unbounded Multi-Tenant RAM Growth:**
   - In `src/v4/user_resolver.py`, `UserGatewayManager._user_providers` mapped `user_id` to an instantiated `DynamicProvider` indefinitely.
   - Each `DynamicProvider` holds 5 Pandas DataFrames, fitted Scikit-Learn pipelines, and cached analytics. As concurrent users scale, process memory grows monotonically without eviction, creating an inevitable Out-Of-Memory (OOM) server crash.
3. **Synchronous Ingestion Freezes for Large Datasets:**
   - Uploading a dataset over 2,000 rows held the HTTP connection open while the server executed schema profiling, temporal synthesis, spatial mapping, cleaning, imputation, and model competition.
   - On slower district computers, large surveillance datasets triggered HTTP gateway timeouts (504) or UI browser lockups.
4. **Epidemiological Context Void:**
   - The system predicted numbers of cases, but lacked biological and etiological context (e.g. transmission vector, biological incubation periods, and baseline reproduction number $R_0$) needed by surveillance officers to interpret whether a caseload spike represents expected seasonal variation or an anomalous variant surge.

### 1.2 Why Do These Limitations Matter?
Public health surveillance operates in high-stakes environments. If a district officer cannot toggle between last month's Dengue dataset and this month's surveillance data, or if the server crashes during multi-user reporting, the software fails its mission. Furthermore, pure numbers without epidemiological anomaly thresholds lead to misdiagnosed outbreak alerts.

### 1.3 Why V5 Solves It
V5 provides:
* **Permanent Disk Persistence & 1-Click Reactivation:** Storing encrypted/sanitized raw bytes on disk (`data/uploads/{user_id}/{dataset_id}.bin`) with SHA-256 integrity validation and an explicit `POST /api/datasets/{id}/activate` endpoint.
* **Bounded LRU Memory Eviction:** A thread-safe `OrderedDict` cache (`max=20`) that caps memory consumption and transparently re-hydrates evicted providers from disk upon access.
* **Asynchronous Task Queue:** A lightweight `ThreadPoolExecutor(max_workers=2)` worker with SQLite task states (`UPLOADED` $\to$ `UNDERSTANDING` $\to$ `ADAPTING` $\to$ `READY`) and polling endpoint (`GET /api/tasks/{task_id}`).
* **Etiological & Pathogen Surveillance Intelligence (EPSI):** An offline biological knowledge base (`data/pathogen_registry.json`) paired with empirical instantaneous reproduction number ($R_t$) calculations to alert when transmission acceleration exceeds biological expectations.
* **Multi-Format Surveillance Export:** Automated printable PDF bulletins and standardized CSV/JSON exports.

### 1.4 Why the Solution Belongs in V5 (and Not V1/V2/V3)
* **V1 is the statistical ML core:** Modifying V1 would risk altering mathematical invariants, feature scaling, or tournament selection logic.
* **V2 is the tabular adaptation pipeline:** Modifying V2 would risk breaking semantic header mapping or unit conversion rules.
* **V3 is the autonomous reasoning engine:** Modifying V3 would risk compromising role classification and spatial/temporal synthesis.
* **V5 is the operational application orchestration layer:** It encapsulates background task execution, memory caching, disk storage, and etiological reporting around the frozen analytical engines without touching a single line of frozen code.

### 1.5 Measurable Outcomes Expected
1. **0.0 ms Event Loop Lag:** Preserved under concurrent uploads.
2. **Memory Ceiling:** Server process memory capped under 500 MB even with 50+ registered users.
3. **Dataset Switching Latency:** Sub-150 ms reactivation of stored datasets from disk.
4. **Zero Test Warnings:** 100% elimination of all 26 deprecation and runtime warnings.
5. **100% Test Pass Rate:** Across all 87+ existing and new test suites.

---

## 2. System Architecture Diagram

```text
┌──────────────────────────────────────────────────────────────────────────────┐
│                    REACT 18 + TAILWIND CSS PRESENTATION LAYER               │
│  - TopStatusBar (Health, Source Badge, User Profile, Session Controls)       │
│  - DatasetLabView (Upload Dropzone, Workspace Datasets Table, Task Progress) │
│  - PredictionsView (Inference Console, Personal History, Anomaly Alerts)    │
│  - PathogenIntelligenceView (Interactive Particle Visualizer, Rt vs R0)     │
│  - SurveillanceBulletinModal (Printable @media print PDF Export)            │
└──────────────────────────────────────┬───────────────────────────────────────┘
                                       │ HTTP REST / JSON (Bearer JWT)
┌──────────────────────────────────────▼───────────────────────────────────────┐
│                       FASTAPI 0.115+ APPLICATION GATEWAY                     │
│  - Auth Router (/api/auth/*: register, login, me, logout)                    │
│  - Workspace Router (/api/datasets/*: list, delete, activate)                │
│  - Task Router (/api/tasks/*: poll status, progress, diagnostics)            │
│  - Core ML Endpoints (/api/upload, /api/context, /api/analysis, /api/predict)│
│  - Pathogen Router (/api/pathogen/intelligence: Rt calculation, anomaly alert)│
│  - Export Router (/api/export/bulletin, /api/export/csv, /api/export/json)   │
└──────────────────┬──────────────────────────────────────────┬────────────────┘
                   │                                          │
┌──────────────────▼───────────────────┐  ┌───────────────────▼────────────────┐
│  V5 ASYNC WORKER & PERSISTENCE       │  │  V4 MULTI-TENANT USER GATEWAY      │
│  - ThreadPoolExecutor (max_workers=2)│  │  - UserGatewayManager              │
│  - data/uploads/{user_id}/{ds_id}.bin│  │  - Bounded LRU Cache (max=20)      │
│  - UnifiedIngestionService           │  │  - On-demand disk re-hydration     │
└──────────────────┬───────────────────┘  └───────────────────┬────────────────┘
                   │                                          │
                   └─────────────────────┬────────────────────┘
                                         │
┌────────────────────────────────────────▼─────────────────────────────────────┐
│                    FROZEN CORE ANALYTICAL ENGINES                            │
│  ┌────────────────────────────────────────────────────────────────────────┐  │
│  │ V3 Autonomous Understanding Engine (Semantic, Spatial, Temporal Roles) │  │
│  └───────────────────────────────────┬────────────────────────────────────┘  │
│  ┌───────────────────────────────────▼────────────────────────────────────┐  │
│  │ V2 Dynamic Adaptation Pipeline (Canonical Mapping, Unit Normalization) │  │
│  └───────────────────────────────────┬────────────────────────────────────┘  │
│  ┌───────────────────────────────────▼────────────────────────────────────┐  │
│  │ V1 Core ML & Inference (OLS vs RF Tournament, Dynamic Risk Stratification)│
│  └────────────────────────────────────────────────────────────────────────┘  │
└────────────────────────────────────────┬─────────────────────────────────────┘
                                         │
┌────────────────────────────────────────▼─────────────────────────────────────┐
│                       LOCAL APPLICATION PERSISTENCE                          │
│  - SQLite (data/smop_v4.db): users, datasets, processing_runs, prediction_runs│
│  - Disk Storage (data/uploads/{user_id}/*.bin): raw uploaded byte assets      │
│  - Knowledge Base (data/pathogen_registry.json): 25+ biological profiles     │
└──────────────────────────────────────────────────────────────────────────────┘
```

---

## 3. Component Details & Data Flow

### 3.1 Ingestion & Activation Lifecycle
1. **Upload Request (`POST /api/upload`):**
   - Verifies user authentication.
   - Enforces 20 MB size limit.
   - Generates UUIDv4 `dataset_id` and computes SHA-256 hash.
   - Writes raw bytes to `data/uploads/{user_id}/{dataset_id}.bin` ensuring path containment (`is_relative_to()`).
   - If `async=false` or file $\le$ 2,000 rows, executes synchronously via `UnifiedIngestionService` in worker threadpool and returns `DatasetContext`.
   - If `async=true` or file > 2,000 rows, submits task to `ThreadPoolExecutor`, creates `ProcessingRun(status=UPLOADED)`, and returns `202 Accepted` with `task_id`.
2. **Reactivation Request (`POST /api/datasets/{dataset_id}/activate`):**
   - Verifies `dataset.user_id == current_user.id`.
   - Loads stored bytes from `data/uploads/{user_id}/{dataset_id}.bin`.
   - Verifies SHA-256 checksum against database record.
   - Invokes `user_gateway_manager.set_user_dataset(user_id, bytes, dataset.filename)`.
   - Updates SQLite: sets target dataset `is_active = True`, sets previous active datasets to `is_active = False`.
   - Returns active `DatasetContext`.

### 3.2 Bounded LRU Provider Cache
* Implemented via `collections.OrderedDict[int, DynamicProvider]`.
* When a provider is accessed, it moves to the end (`move_to_end`).
* When capacity exceeds `MAX_ACTIVE_USER_PROVIDERS` (20), the oldest entry is popped.
* On cache miss, if user has an active dataset in SQLite, the provider is dynamically reconstructed from disk bytes.

### 3.3 Pathogen Anomaly Engine
* Given timeseries $C_t$ (cases at time $t$) from active dataset:
  * Computes empirical growth rate: $r = \frac{\ln(C_t + 1) - \ln(C_{t-k} + 1)}{k}$.
  * Estimates effective reproduction number using serial interval $T_c$: $R_t = 1 + r \cdot T_c$.
  * Matches pathogen against `data/pathogen_registry.json`.
  * If $R_t > R_{0,\text{max}} \times 1.2$, flags an **Epidemiological Transmission Anomaly**.
