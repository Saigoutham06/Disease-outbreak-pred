# SMOP V5 — Implementation Plan: Enterprise Workspace, Pathogen Intelligence & Export Engine

**Document Reference:** `docs/v5/V5_PLAN.md`  
**Author:** Antigravity (Primary Builder) & Claude Code (Independent Auditor)  
**Date:** October 1, 2026  
**Status:** APPROVED & ACTIVE  

---

## 1. Executive Summary & Objective

**SMOP V5** elevates the Smart Disease Outbreak Prediction & Monitoring System from an in-memory single-dataset demonstration into an **enterprise-grade, zero-cloud surveillance operations platform**.

While V1 (Core ML), V2 (Adaptation), V3 (Autonomous Understanding), and V4 (Identity) established the foundational engine and user authentication, real-world deployment on district public-health workstations exposed critical operational requirements:
1. **Persistent Tabular Assets:** Uploaded raw datasets must be safely stored on disk and instantly reactivatable without re-uploading.
2. **Memory Safety & Multi-Tenancy:** In-memory provider caches must be bounded by an LRU eviction policy to prevent Out-Of-Memory (OOM) crashes across multiple researchers.
3. **Resilient Asynchronous Ingestion:** Datasets larger than 2,000 rows must process via an asynchronous worker queue without blocking the FastAPI event loop or timing out HTTP clients.
4. **Grounded Pathogen & Etiological Intelligence:** Public health officers need real-time empirical reproduction number ($R_t$) anomaly alerts and an interactive epidemiological particle visualization to communicate outbreak severity.
5. **Surveillance Bulletins & Export:** Automated generation of 1-click printable PDF bulletins and standardized CSV/JSON exports for jury evaluation and district reporting.
6. **Zero-Warning Code Health:** Complete remediation of all 26 deprecation and runtime warnings across Python 3.14, SQLAlchemy 2.0, and NumPy.

---

## 2. Invariants & Architectural Freezes

### 2.1 Protected Core Layers (Strict Freeze)
* **V1 Core ML:** [`src/data/`](file:///d:/SMOP/src/data/), [`src/features/`](file:///d:/SMOP/src/features/), [`src/models/`](file:///d:/SMOP/src/models/), [`src/preprocessing/`](file:///d:/SMOP/src/preprocessing/), [`src/inference/`](file:///d:/SMOP/src/inference/), [`src/evaluation/`](file:///d:/SMOP/src/evaluation/) remain strictly unchanged.
* **V2 Adaptation Engine:** [`src/adaptation/`](file:///d:/SMOP/src/adaptation/) remains strictly unchanged.
* **V3 Understanding Core:** [`src/v3/`](file:///d:/SMOP/src/v3/) algorithmic modules remain strictly unchanged.

### 2.2 Core Operational Invariants
* **USER DATA > MOCK DATA:** If a user dataset is active, all views, analytics, and predictions derive strictly from that dataset. If no dataset is active, the project mock fixture is used. Incompatible datasets are rejected with explicit diagnostics (`HTTP 422`).
* **$0 Cloud Cost / Local Compute:** Zero external microservices, zero cloud database clusters, zero proprietary paid APIs.
* **Non-Blocking Event Loop:** The FastAPI main thread must never be seized by CPU-bound data parsing or model training. Heartbeat lag must remain at 0.0 ms.

---

## 3. Implementation Phases & Stop Points

### Phase V5-1: Technical Debt & Warning Remediation
* **Goal:** Eliminate all 26 deprecation and runtime warnings.
* **Tasks:**
  1. Replace `datetime.utcnow()` with `datetime.now(datetime.UTC)` in [`src/v4/models.py`](file:///d:/SMOP/src/v4/models.py).
  2. Replace `status.HTTP_422_UNPROCESSABLE_ENTITY` with `status.HTTP_422_UNPROCESSABLE_CONTENT` in [`api/app.py`](file:///d:/SMOP/api/app.py).
  3. Add standard deviation / variance checks before computing Pearson correlation in [`src/gateway/dynamic_provider.py`](file:///d:/SMOP/src/gateway/dynamic_provider.py) to eliminate division-by-zero warnings.
* **Verification:** `pytest` captures 0 warnings.
* **Stop Point:** Claude Code audit of code health.

---

### Phase V5-2: Dataset Disk Persistence & Reactivation Engine
* **Goal:** Permanent file storage and seamless workspace dataset switching.
* **Tasks:**
  1. Create directory `data/uploads/{user_id}/`.
  2. Enforce UUIDv4 filenames on disk (`{dataset_id}.bin`) and sanitize with `is_relative_to()`.
  3. Enforce 20 MB file size limit on uploads.
  4. In `DatasetService.record_upload`, write raw bytes to disk and store `storage_path` in SQLite.
  5. Implement `POST /api/datasets/{dataset_id}/activate` verifying user ownership, re-hydrating the `DynamicProvider`, and updating `is_active = True`.
* **Verification:** Unit tests in `tests/test_v5_lifecycle.py`.
* **Stop Point:** Claude Code audit of persistence & path traversal security.

---

### Phase V5-3: Bounded LRU Provider Cache & Memory Safety
* **Goal:** Cap server RAM usage under concurrent multi-user load.
* **Tasks:**
  1. In `UserGatewayManager`, replace plain dictionary with `collections.OrderedDict` with capacity `MAX_ACTIVE_USER_PROVIDERS = 20`.
  2. Implement LRU access tracking (`move_to_end`) and eviction (`popitem(last=False)`).
  3. Implement automatic re-hydration from disk on cache miss.
* **Verification:** Test allocating 25 concurrent users; assert memory stays bounded.
* **Stop Point:** Claude Code audit of thread safety and memory bounds.

---

### Phase V5-4: Unified Ingestion Pipeline & Asynchronous Tasks
* **Goal:** Prevent code duplication and handle large files gracefully without HTTP timeouts.
* **Tasks:**
  1. Author `src/v5/ingestion.py` containing `UnifiedIngestionService.process_and_activate(...)`.
  2. Implement standard library `ThreadPoolExecutor(max_workers=2)` worker queue.
  3. Provide dual ingestion:
     - Synchronous Fast Path ($\le$ 2,000 rows): Returns `200 OK` with `DatasetContext`.
     - Async Task Path (> 2,000 rows or `async=true`): Returns `202 Accepted` with `task_id`.
  4. Implement `GET /api/tasks/{task_id}` for status polling (`UPLOADED` $\to$ `UNDERSTANDING` $\to$ `ADAPTING` $\to$ `READY`).
* **Verification:** Ingestion unit tests across small and large synthetic datasets.
* **Stop Point:** Claude Code audit of background thread execution.

---

### Phase V5-5: Etiological & Pathogen Surveillance Intelligence (EPSI)
* **Goal:** Ground the user's "Disease X" vision into empirical public-health science.
* **Tasks:**
  1. Create `data/pathogen_registry.json` cataloging 25+ outbreak pathogens (vectors, incubation days, baseline $R_0$).
  2. Implement `src/v5/pathogen.py`:
     - Calculate empirical epidemic growth rate ($r$) and effective reproduction number ($R_t$) from timeseries.
     - Compare $R_t$ against biological baseline $R_0$ and generate automated anomaly alerts when transmission surges abnormally.
  3. Implement `GET /api/pathogen/intelligence` endpoint.
* **Verification:** Unit tests in `tests/test_v5_pathogen.py`.
* **Stop Point:** Claude Code audit of mathematical and epidemiological rigor.

---

### Phase V5-6: Multi-Format Surveillance Export Engine
* **Goal:** Deliver presentation-ready deliverables for district commissioners and academic juries.
* **Tasks:**
  1. Implement `GET /api/export/bulletin` returning printable epidemiological bulletin HTML with print-ready styling.
  2. Implement `GET /api/export/csv` and `GET /api/export/json` returning clean, normalized surveillance data and model forecasts.
* **Verification:** Export endpoint validation tests.
* **Stop Point:** Claude Code audit of data output fidelity.

---

### Phase V5-7: Frontend Console Enhancements
* **Goal:** Seamless integration into the React 18 + Tailwind console.
* **Tasks:**
  1. Update `frontend/src/types/api.ts` and `frontend/src/api/` with new contracts.
  2. In `DatasetLabView.tsx`: Add "Activate Dataset" button, active badge indicator, and async progress bar.
  3. In `PredictionsView.tsx`: Integrate etiological pathogen warning banner when $R_t$ anomaly is detected.
  4. Create `PathogenIntelligenceView.tsx`: Interactive SVG/Canvas particle visualizer responding to mouse movement with hoverable biological metrics, transmission vectors, and empirical reproduction metrics.
  5. Add Surveillance Bulletin Modal / Export triggers with `@media print` support.
* **Verification:** Vitest test suite and `npm run build`.
* **Stop Point:** Claude Code audit of frontend integration.

---

### Phase V5-8: Verification, Regression & Final Audit
* **Goal:** 100% test pass rate across V1, V2, V3, V4, and V5.
* **Tasks:**
  1. Execute full backend pytest suite (all test files).
  2. Execute frontend vitest suite and production build.
  3. Update `docs/v5/V5_IMPLEMENTATION_LOG.md` and `docs/v5/V5_TEST_REPORT.md`.
  4. Claude Code conducts independent final audit and writes `docs/v5/V5_FINAL_AUDIT.md`.
* **Release Criteria:** All 26 completion checklist items satisfied.
