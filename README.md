# Smart Disease Outbreak Prediction & Monitoring System

An academic predictive analytics prototype that analyzes historical disease and environmental data, applies machine learning where supported by the selected dataset, provides geographical exploration, and presents results through a Streamlit dashboard.

## Project intent

The system is designed for academic learning, demonstration, and portfolio use. It is not a clinical diagnosis system and not an official public-health outbreak warning tool.

## Governing documents

Read these before making implementation changes:

1. `PRD.md` — product requirements
2. `Design Document` — visual/UX and dashboard behavior
3. `Tech Stack.docx` — technical constraints and frontend rules
4. `plan.md` — phase-by-phase implementation plan and stop points
5. `rule.md` / `agent.agents.md` — strict coding-agent rules

The PRD and Design Document are the primary product sources. The plan operationalizes them. Rules govern how the coding agent executes the plan.

## Architecture

```text
                  +----------------------+
                  |   Streamlit Frontend |
                  +----------+-----------+
                             |
                             v
                  +----------------------+
                  | Dynamic API Gateway   |
                  |       FastAPI         |
                  +----------+-----------+
                             |
                 +-----------+-----------+
                 |                       |
                 v                       v
       +-------------------+   +-------------------+
       | Dynamic Provider  |   |   Mock Provider   |
       | CSV/XLS/XLSX/user |   | project fixtures  |
       +---------+---------+   +---------+---------+
                 |                       |
                 +-----------+-----------+
                             v
                  +----------------------+
                  | Data Processing      |
                  | Preprocessing         |
                  | Feature Engineering  |
                  +----------+-----------+
                             |
                             v
                  +----------------------+
                  | ML / Evaluation      |
                  | Model Persistence    |
                  | Inference             |
                  +----------------------+
```

## Dynamic data behavior

### Case A — user supplies a dataset

The application must route the file through the dynamic API/gateway. This includes supported Excel files (`.xls` / `.xlsx`) and CSV/tabular datasets.

```text
Upload -> FastAPI -> Dynamic Provider -> Validate/Profile -> Preprocess -> Model/Analysis -> Streamlit
```

The frontend must not switch to a fixed mock dataset merely because the mock provider is easier to call.

### Case B — no dataset supplied

The application may use the project mock provider so the dashboard remains demonstrable without external data.

### Case C — dynamic runtime failure

If a user dataset was supplied but the dynamic path fails, the application may fall back to mock data as a degraded mode.

The fallback must be visible to the user. The UI should communicate that:

- the dynamic path failed,
- mock data is being used,
- displayed results are not generated from the uploaded dataset.

No fallback may be silent.

## Core implementation principle

**Build the core engine before the frontend.**

The following must stabilize first:

1. ingestion
2. validation
3. preprocessing
4. feature pipeline
5. model training
6. evaluation
7. model persistence
8. inference
9. dynamic API/gateway
10. mock fallback provider

Only then should the Streamlit interface be integrated.

## Data and model rules

- Never hardcode production disease data.
- Never hardcode dashboard KPIs, chart values, map points, or prediction results.
- Never assume the final dataset schema before inspecting the dataset.
- Never assume regression/classification before the dataset supports the task.
- Never fabricate missing values, locations, model metrics, or predictions.
- Historical observations and model predictions must remain visually distinct.
- Do not use maps or correlations as proof of causation.

## Frontend rules

The frontend is an adapter over the gateway and core engine.

Every displayed value must originate from runtime data supplied by the gateway. The frontend should consume normalized response contracts instead of constructing its own data records.

Required dashboard views:

- **Overview** — KPI/context snapshot, disease trend, environmental summary, geographic preview
- **Trends** — time series, environmental relationships, time/location filters
- **Locations** — interactive geographic distribution and location detail
- **Predict** — compatible inputs, validation, prediction output, model context
- **Model** — task, model name, metrics, validation/training context, artifact state
- **Data** — dataset identity, row count, date coverage, schema, missingness
- **About** — methodology, limitations, academic disclaimer, sources

The UI should follow the design direction: high contrast, dark navy/near-black foundations, light analytical surfaces, generous whitespace, strong hierarchy, restrained lime accents, and data-first composition.

## Technology stack

- Python
- Pandas / NumPy
- FastAPI + Uvicorn
- Scikit-learn
- Joblib
- Streamlit
- Plotly
- Pytest
- Git/GitHub
- Ponytail IDE plugin for audit/review

The FastAPI layer is a required architectural addition for the user's dynamic-data gateway requirement; it should remain limited to that responsibility and not become an unnecessary service layer.

## V2 Dynamic Dataset Adaptation Engine

V2 adds an additive adaptation engine between raw dataset ingestion and the validated V1 core engine:

```text
Raw CSV / XLSX (Source Unaltered)
       ↓
Schema Profiler (Types, Nulls, Ranges, Unit Hints)
       ↓
Deterministic Semantic Column Mapper (8-Tier Evidence Hierarchy)
       ↓
Type & Unit Normalizer (Safe String/Date/Numeric/Unit Conversions)
       ↓
V1 Preprocessing & Feature Pipeline
       ↓
Model Feature Compatibility Engine (COMPATIBLE | INCOMPLETE | AMBIGUOUS | INVALID)
       ↓
V1 ML Inference Engine & Dynamic Gateway
```

### V2 Guarantees:
- **Source Immutability:** Uploaded files are never modified in place.
- **Zero Fabrication:** Missing business fields are never invented; incomplete datasets stop with diagnostics.
- **No Silent Guessing:** Ambiguous column mappings require confirmation rather than guessing.
- **Precedence:** Valid dynamic data always takes precedence over mock data; fallback is visible and non-sticky.

Ponytail must be used to initialize an audit/review process at every implementation phase and stop point.

At minimum, review:

- alignment with PRD
- alignment with Design Document
- alignment with Tech Stack
- alignment with `plan.md`
- dynamic-vs-mock routing
- hardcoding violations
- hallucinated/fabricated outputs
- unnecessary integrations
- test coverage
- security/reliability issues introduced by the change

The agent must fix critical findings before advancing.

## Development workflow

Use `plan.md` as the execution order. Do not jump to frontend polish because it looks incomplete while core engine work is unfinished.

At each stop point:

1. state which requirements were implemented;
2. run the relevant tests;
3. run Ponytail audit/review;
4. perform the self-question loop from `plan.md`;
5. fix blockers;
6. report the stop-point status;
7. only then continue.

## Running locally

Install requirements:

```bash
pip install -r requirements.txt
```

Run test suite:

```bash
pytest
```

Launch the FastAPI Gateway (optional backend service):

```bash
uvicorn api.app:app --port 8000 --reload
```

Launch the Streamlit Analytics Dashboard:

```bash
streamlit run app.py
```

The Streamlit interface operates standalone using in-process dynamic gateway resolution and also supports integration with the FastAPI HTTP gateway.

## Testing expectations

The test suite covers:

- Clean CSV and Excel dataset ingestion
- Missing-value handling and deterministic imputation
- Schema detection and alias mapping
- Incompatible/unsupported dataset rejection
- Dynamic API routing (`source_type = user_upload`)
- Baseline mock routing (`source_type = mock_fallback`)
- Dynamic failure -> controlled mock fallback with diagnostic metadata
- Preprocessing and feature parity across train and inference
- Model training, candidate comparison (Linear Regression vs Random Forest), and Joblib persistence
- Standalone inference and risk band classification
- Frontend source integrity (`dynamic input != mock output`)

## Limitations

The analytical quality of the output depends on dataset quality, coverage, relevance, and target definition. Environmental associations do not establish medical causation. Real-time prediction is valid only when current meteorological data is compatible with the trained model's feature space.

## Academic disclaimer

This project is an academic predictive analytics prototype. It must not be presented as medical diagnosis, clinical advice, or an official public-health decision/warning system.  
#   D i s e a s e - o u t b r e a k - p r e d