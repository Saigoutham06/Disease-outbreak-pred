# Smart Disease Outbreak Prediction & Monitoring System — Implementation Plan

## 0. Document Control

- **Project:** Smart Disease Outbreak Prediction & Monitoring System
- **Plan Version:** 1.0
- **Primary Product:** Academic predictive analytics prototype
- **Primary UI:** Streamlit dashboard
- **Required API layer:** FastAPI dynamic data/inference gateway
- **Primary implementation priority:** Core data/ML engine first; frontend last
- **Design reference:** Aeon — Predictive Analytics SaaS Website, adapted for this project
- **Source hierarchy:** PRD → Design Document → Tech Stack → this Plan → agent rules

## 1. Non-Negotiable Product Rules

### 1.1 Dynamic-first data flow

The application must not hardcode disease cases, locations, dates, environmental readings, model outputs, or dashboard KPIs into production UI code.

The runtime data path must be:

```text
User dataset supplied?
        |
       YES --------------------> Dynamic API / Data Gateway
        |                               |
        |                               +--> validate -> parse -> profile -> preprocess
        |                               |                 -> model -> prediction
        |                               |
        |                               +--> if runtime/API processing fails
        |                                             |
        |                                             v
        |                                        Mock fallback
        |
       NO ---------------------> Mock data provider
```

### 1.2 Mock data is fallback infrastructure, not the application source of truth

- Mock data must live in a dedicated mock/fixture area.
- Mock data must never be silently used when valid user data is available.
- When user data is supplied and the dynamic path fails, the UI must show an explicit **Fallback / Mock Mode** state.
- The UI must never label mock output as user-provided data, live data, or current public-health information.
- The gateway must resolve the provider at runtime; it must not be hardwired to a particular mock file.

### 1.3 Frontend-last rule

The frontend is implemented only after the ingestion, preprocessing, feature pipeline, training, model persistence, inference, and gateway contracts are stable.

The frontend is an adapter/presentation layer. It must not own business logic that belongs in the core engine.

### 1.4 No arbitrary ML assumptions

The final regression/classification task, target definition, feature set, and model are finalized only after inspecting the selected dataset.

### 1.5 Transparency

Historical observations and model predictions must remain visibly distinct. The dashboard must expose model/task context and the academic-prototype disclaimer.

## 2. Required Technology Stack

| Layer | Technology | Responsibility |
|---|---|---|
| Language | Python 3.x | Core implementation |
| Data processing | Pandas + NumPy | Ingestion, validation, transformations |
| Data files | CSV, XLS, XLSX where supported | User-provided datasets |
| API | FastAPI | Dynamic ingestion, data gateway, inference endpoints |
| API runtime | Uvicorn | Local ASGI server |
| ML | Scikit-learn | Candidate models, preprocessing, metrics |
| Time-series | Only if justified by dataset/task | Use only when required by the data and plan |
| Model persistence | Joblib | Persist/load trained artifacts |
| UI | Streamlit | Dashboard and prediction interface |
| Charts | Plotly | Interactive analytical visualizations |
| Mapping | Plotly/Streamlit-compatible mapping | Geographic visualization |
| Testing | Pytest | Unit/integration tests |
| Version control | Git/GitHub | Source and documentation history |
| Agent audit | Ponytail IDE plugin | Audit/review loop at every implementation step |

### 2.1 Frontend technology rules

1. Streamlit is the presentation layer; it must not become the source of truth for data.
2. No static production lists of cases, locations, trends, environmental values, predictions, or KPIs.
3. All displayed values must originate from the active runtime data provider.
4. The UI must use a provider/gateway contract rather than importing a fixed mock dataset directly.
5. Uploading a supported dataset must switch the session into dynamic-data mode.
6. Removing/withholding a dataset may use mock mode.
7. Runtime failure after user upload may enter mock fallback mode only after recording the failure and displaying a clear fallback indicator.
8. UI code must not retrain models on every rerun/page interaction.
9. Model inference must be isolated from rendering code.
10. Session state may preserve filters and context, but must not store a second hardcoded source of truth.
11. Charts/maps/components must consume normalized data contracts rather than inventing their own records.
12. Risk/status meaning must not rely on color alone.
13. Frontend styling follows the Design Document: dark navy/near-black foundations, light analytical surfaces, restrained lime accent, bold hierarchy, generous whitespace.

## 3. Canonical Runtime Data Contract

The gateway should expose a normalized internal contract so that the frontend is independent of the original dataset schema.

Minimum conceptual payloads:

### DatasetContext

- `source_type`: `user_upload` | `mock_fallback`
- `dataset_name`
- `source_label`
- `uploaded_at` when applicable
- `row_count`
- `date_range`
- `location_count`
- `schema`
- `missingness_summary`
- `data_quality_status`

### AnalysisResponse

- `context`
- `historical_series`
- `environmental_series`
- `location_summary`
- `risk_summary` when supported
- `model_context`

### PredictionResponse

- `prediction`
- `prediction_type`
- `model_name`
- `model_version` when available
- `generated_at`
- `data_source_type`
- `evaluation_context`
- `fallback_used`

The exact schema can be refined during Phase 1, but the source-provider metadata and fallback state are mandatory.

## 4. Gateway Rules

The gateway is the only approved runtime entry point for application data.

### Required provider resolution

```text
resolve_data_provider(request)
    |
    +-- user dataset present -> dynamic provider
    |
    +-- no user dataset -> mock provider
    |
    +-- dynamic provider error -> log error + mock fallback + visible fallback state
```

The resolver must not contain a permanent rule such as `use_mock_data = true` or `DATA_SOURCE = mock.csv`.

### Dataset ingestion requirements

- Accept supported tabular files.
- Detect file type.
- Validate schema and basic data quality.
- Infer/confirm candidate date, location, environmental, historical, and target fields.
- Preserve the original dataset identity for traceability.
- Normalize into the internal data contract.
- Reject incompatible inputs clearly.

## 5. Implementation Phases

### Phase 0 — Documentation Lock

Read and analyze, in this order:

1. PRD
2. Design Document
3. Tech Stack document
4. `plan.md`
5. `rule.md` / `agent.agents.md`

Before code is written, the coding agent must produce an implementation plan aligned to this document.

**Stop Point 0:** No implementation begins until the agent has shown the mapped implementation plan.

### Phase 1 — Repository and Architecture Skeleton

Create the modular structure for:

```text
project/
├── app.py
├── api/
├── src/
│   ├── data/
│   ├── preprocessing/
│   ├── features/
│   ├── models/
│   ├── inference/
│   ├── evaluation/
│   └── gateway/
├── mock/
├── tests/
├── notebooks/
├── models/
├── requirements.txt
├── README.md
├── plan.md
├── rule.md
└── agent.agents.md
```

Do not implement decorative frontend screens in this phase.

**Ponytail Gate:** initialize audit/review and verify architecture against PRD and Tech Stack.

**Stop Point 1:** Architecture passes documentation alignment and dependency review.

### Phase 2 — Data Ingestion Engine

Implement:

- CSV/XLS/XLSX loading where supported
- file validation
- dataset profiling
- schema detection
- missingness detection
- duplicate detection
- data-type normalization
- error reporting

Create automated tests using at least one clean dataset, one partially missing dataset, and one invalid dataset.

**Ponytail Gate:** audit correctness, schema assumptions, and unnecessary dependencies.

**Stop Point 2:** A dataset can be loaded and profiled without any frontend code.

### Phase 3 — Preprocessing and Feature Pipeline

Implement deterministic preprocessing and feature engineering based only on justified dataset characteristics.

Requirements:

- no arbitrary transformations
- reproducible preprocessing
- train/inference parity
- explicit feature/target definitions
- no data leakage between training and evaluation

**Ponytail Gate:** audit transformations and feature traceability.

**Stop Point 3:** A processed dataset and feature contract are stable and testable.

### Phase 4 — ML Engine

Determine whether the dataset supports regression, classification, or both.

Train candidate models appropriate to the task. Use report-approved candidates first; introduce another model only when the task/data requires it and the change is documented.

Evaluation must use task-appropriate metrics.

Persist the selected model and preprocessing artifacts.

**Ponytail Gate:** review target definition, leakage risk, evaluation setup, persistence, and reproducibility.

**Stop Point 4:** Training and evaluation can run independently of the UI.

### Phase 5 — Prediction / Inference Engine

Implement a standalone inference service/function that:

1. receives normalized compatible inputs
2. validates the input contract
3. loads the correct persisted artifacts
4. applies the same preprocessing
5. generates prediction
6. returns model/data-source metadata

Never silently substitute an unrelated model.

**Ponytail Gate:** audit inference parity and stale-artifact risks.

**Stop Point 5:** Inference passes automated tests against known compatible inputs.

### Phase 6 — Dynamic API and Gateway

Implement FastAPI endpoints for:

- health/status
- dataset upload
- dataset profile/metadata
- analysis data
- prediction
- model status

Implement runtime provider resolution exactly as specified in Section 4.

The API must return source metadata so the UI can state whether it is using user data or mock fallback.

**Ponytail Gate:** audit that no endpoint is fixed to a mock dataset and that dynamic uploads reach the real pipeline.

**Stop Point 6:** User-uploaded data successfully travels through API → preprocessing → model/inference → response.

### Phase 7 — Mock Provider and Fallback Layer

Create a deterministic mock dataset and mock provider strictly for:

- empty-state demonstrations
- development without a user upload
- degraded fallback when the dynamic path fails

Mock data must use the same normalized contract as dynamic data.

Fallback must be observable:

- `source_type = mock_fallback`
- UI warning/banner
- error cause retained in diagnostics/logs

**Ponytail Gate:** confirm mock provider cannot override a successful dynamic provider.

**Stop Point 7:** Switching between dynamic and mock sources occurs through the gateway, not by frontend hardcoding.

### Phase 8 — Frontend Integration (Last Priority)

Implement the Streamlit dashboard only after the core engine and gateway are stable.

Required views:

- Overview
- Trends
- Locations
- Predict
- Model
- Data
- About

Follow the design document for layout, visual tokens, responsiveness, data visualization, and disclaimer placement.

**Frontend rule:** every chart, KPI, card, table, map, and prediction result must bind to gateway responses.

**Ponytail Gate:** audit frontend against runtime data paths, dynamic upload behavior, fallback labeling, accessibility, and design requirements.

**Stop Point 8:** The frontend works with both a real uploaded dataset and no-dataset mock mode without changing UI code.

### Phase 9 — Integration and Failure Testing

Test at minimum:

1. no dataset supplied
2. valid CSV supplied
3. valid XLSX supplied
4. invalid file supplied
5. valid dataset with missing values
6. unsupported schema
7. dynamic API unavailable
8. model artifact unavailable
9. incompatible prediction input
10. location data partially missing
11. empty filtered result
12. stale/invalid model artifact

Expected behavior must be explicit and user-facing.

**Ponytail Gate:** full audit across architecture, data, ML, API, frontend, and documentation.

**Stop Point 9:** No critical failure path is silent or misleading.

### Phase 10 — Final Documentation and Portfolio Readiness

Finalize:

- README
- architecture notes
- setup/run instructions
- dataset schema expectations
- API behavior
- fallback behavior
- model metrics
- limitations
- academic disclaimer
- Git history / project hygiene

**Final Ponytail Gate:** perform a complete audit/review and document unresolved issues before declaring completion.

**Stop Point 10:** Release candidate is documented, testable, and aligned with the governing documents.

## 6. Agent Self-Question Loop

At every implementation step, the coding agent must answer these questions before proceeding:

1. What requirement am I implementing?
2. Which document authorizes it?
3. Does it change the architecture or data contract?
4. Am I hardcoding data that should be dynamic?
5. If user data is present, will it definitely reach the dynamic provider?
6. If the dynamic path fails, is fallback visible and correctly labeled?
7. Am I adding anything not required by the PRD/Design/Tech Stack/Plan?
8. Could this change create hallucinated, fabricated, stale, or misleading output?
9. What tests prove this step works?
10. What did Ponytail's audit identify, and what was fixed?

The agent must answer these questions in its implementation notes and resolve failed answers before moving to the next stop point.

## 7. Stop-Point Reporting Format

At each stop point, the agent should report:

```text
STOP POINT: <number>
Requirement coverage: PASS / FAIL
Tests: PASS / FAIL
Dynamic data path: PASS / FAIL / N/A
Mock fallback isolation: PASS / FAIL / N/A
Frontend dependency on core engine: PASS / FAIL / N/A
Ponytail audit: PASS / ACTIONS REQUIRED
Self-review: PASS / ACTIONS REQUIRED
Blocking issues: <list>
Next phase: <phase>
```

## 8. Definition of Done

The project is done only when:

- Dynamic datasets can be uploaded and processed end-to-end.
- No user-data flow depends on a fixed mock dataset.
- Mock data is available only when no dataset is supplied or when documented dynamic failure triggers fallback.
- Fallback is visible and never masquerades as dynamic/live data.
- Core engine and inference can run without the frontend.
- Frontend consumes gateway contracts rather than hardcoded records.
- ML task and target are defensible and documented.
- Model evaluation is reproducible.
- Tests cover primary success and failure paths.
- Ponytail review has been performed at each phase.
- README, plan, rules, and tech stack remain consistent.
- The academic-prototype disclaimer is present.
