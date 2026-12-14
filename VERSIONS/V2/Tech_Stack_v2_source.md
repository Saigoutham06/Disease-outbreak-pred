# SMART DISEASE OUTBREAK — TECH STACK & FRONTEND ENGINEERING RULES V2

**Version:** 2.0  
**Iteration:** Dynamic Dataset Adaptation after V1 core stabilization

## 1. Purpose

V2 preserves the V1 technology architecture and adds a Dynamic Dataset Adaptation Engine between dataset ingestion and the validated V1 core. V2 is additive, not a replacement.

The adaptation layer formalizes a dataset-aware preprocessing approach: inspect the actual dataset, infer only what can be supported by evidence, normalize compatible representations safely, and prevent incompatible data from reaching model inference.

## 2. Version Relationship

**V0:** historical artifacts preserved.  
**V1:** completed core system and baseline.  
**V2:** adaptation, canonicalization, compatibility, lineage, and dynamic-routing extension.

V1 behavior must remain regression-tested after V2 integration.

## 3. Target Architecture

```text
CSV / XLS / XLSX
       ↓
Dataset Ingestion
       ↓
Schema Profiler
       ↓
Deterministic Semantic Column Mapper
       ↓
Type / Unit Normalizer
       ↓
V1 Preprocessing + Feature Engineering
       ↓
Canonical / Model-Ready Contract
       ↓
Model Feature Compatibility Engine
       ↓
V1 ML / Inference Engine
       ↓
FastAPI Gateway
       ↓
Streamlit Frontend
```

## 4. Technology Stack

| Layer | Technology | V2 role | Engineering rule |
|---|---|---|---|
| Language | Python 3.x | Core implementation | Keep one coherent Python runtime. |
| Data | Pandas + NumPy | ingestion, profiling, transformations | No hardcoded production/business data. |
| CSV | Pandas | supported input | Validate before processing. |
| XLSX | Pandas + openpyxl | supported Excel input | Preserve original file. |
| XLS | Pandas + xlrd only if explicitly retained | optional input | Do not expand scope without requirement. |
| API | FastAPI | upload, adaptation metadata, gateway, inference | Runtime provider selection only. |
| Server | Uvicorn | ASGI runtime | Local/dev runtime. |
| ML | Scikit-learn | existing V1 core | Preserve active model contract. |
| Persistence | Joblib | model/preprocessing artifacts | Load artifacts for inference; do not retrain on UI refresh. |
| Frontend | Streamlit | presentation | Consume gateway/API contracts only. |
| Charts | Plotly | runtime analytics | Runtime data only. |
| Maps | Plotly/Streamlit-compatible | geographic display | Use reliable location data only. |
| Testing | Pytest | V1 regression + V2 adaptation | Test success, failure, fallback, recovery. |
| Version control | Git/GitHub | V1 baseline + V2 history | Preserve history and baseline tag. |
| Audit | Ponytail IDE plugin | continuous audit/review | Run at every meaningful phase and stop point. |

## 5. V2 Adaptation Components

### 5.1 Dataset Ingestion Engine

Accept supported CSV/XLSX inputs and preserve the original file.

### 5.2 Schema Profiler

Inspect, as applicable:
- source column names
- datatypes
- row/column counts
- null percentage
- unique values
- duplicates
- numeric ranges
- date-likeness
- coordinate-likeness
- candidate semantic meanings
- unit hints

### 5.3 Deterministic Semantic Mapper

Use evidence in this order:
1. exact canonical name
2. normalized name
3. approved alias
4. datatype compatibility
5. value shape
6. range plausibility
7. explicit unit hint
8. task context

Every mapping records source, target, reason, and confidence/status.

Do not silently guess ambiguous mappings.

Do not introduce LLM-based mapping unless a future requirements revision explicitly requires it.

### 5.4 Type and Unit Normalizer

Convert only safe, compatible representations. Unknown or ambiguous units become diagnostic states rather than guesses.

### 5.5 Canonical Contract

Conceptual fields can include:

`date`, `location`, `latitude`, `longitude`, `temperature`, `rainfall`, `humidity`, `previous_cases`, `disease_cases`.

Actual requirements are controlled by the active task/model contract.

### 5.6 Feature Compatibility Engine

Compare canonical available features against the active model feature contract before inference.

Possible states:

- `COMPATIBLE`
- `INCOMPLETE`
- `AMBIGUOUS`
- `INVALID`
- `UNSUPPORTED`

Block inference when required features are missing or unresolved.

### 5.7 Adaptation Lineage

Record source identity, mappings, transformations, dropped fields/reasons, missing-value handling, generated features if any, compatibility state, and active model contract/version.

## 6. Provider and Gateway Rules

### No dataset

```text
No dataset
 -> Mock Provider
 -> Gateway
 -> Frontend
```

### Valid compatible dataset

```text
User Dataset
 -> Dynamic Provider
 -> V2 Adapter
 -> V1 Core
 -> Gateway
 -> Frontend
```

### Incompatible dataset

```text
User Dataset
 -> Adaptation
 -> Compatibility Failure
 -> Diagnostic
 -> Stop
```

### Runtime infrastructure failure

```text
Valid dynamic input
 -> runtime failure
 -> record failure
 -> visible fallback if permitted
 -> Mock Provider
```

A successful dynamic request must always take precedence over mock data. Fallback must never become sticky.

The gateway must never contain a permanent mock source assignment.

## 7. Frontend Engineering Rules

The frontend is the presentation layer and the last major implementation stage.

### Prohibited

- hardcoded disease cases
- hardcoded locations
- hardcoded dates
- hardcoded environmental values
- hardcoded KPIs
- hardcoded chart arrays
- hardcoded map points
- hardcoded prediction values
- direct import of mock datasets as the normal production source
- frontend-owned preprocessing/business logic
- frontend-owned model selection or inference

### Required

- all dashboard values come from the active runtime API/gateway contract
- uploads trigger a real backend ingestion/adaptation operation
- compatible dynamic data is displayed as dynamic data
- incompatible data does not silently become mock data
- permitted fallback is visible and source-labelled
- historical observations and model predictions remain distinct
- risk meaning is never communicated by color alone
- session state is not a second source of truth for business data

### Design direction

Use the existing Aeon-inspired visual direction as project-specific inspiration: strong hierarchy, high contrast, generous whitespace, dark foundations, restrained lime accents, and clear analytical surfaces. Visual design must not override functional correctness.

## 8. V1/V2 Priority

P0 — V1 baseline + adaptation engine + compatibility + tests  
P1 — gateway integration + source/fallback integrity  
P2 — frontend integration  
P3 — visual polish

## 9. Ponytail Audit Protocol

Ponytail is mandatory at every meaningful V2 implementation step and stop point.

```text
Implement
 -> Test
 -> Self-question
 -> Ponytail audit
 -> Fix findings
 -> Re-test
 -> Re-audit
 -> Pass gate
 -> Continue
```

Ponytail must review alignment with the PRD, V1/V2 Tech Stack, V1/V2 plans, README, rule.md, agent.agents.md, and existing V1 contracts.

## 10. Testing Matrix

Required coverage includes:

1. valid CSV
2. valid XLSX
3. different column names
4. different column order
5. extra irrelevant columns
6. missing required columns
7. ambiguous mappings
8. unsupported/ambiguous units
9. malformed values
10. malformed dates
11. duplicates
12. missing values
13. successful adaptation
14. compatibility success
15. compatibility failure
16. dynamic API failure
17. visible fallback
18. recovery to dynamic mode
19. no-dataset mock mode
20. dynamic input while mock exists
21. frontend source integrity
22. V1 regression

## 11. Failure Rules

| Failure | Required response | Forbidden behavior |
|---|---|---|
| invalid file | clear validation error | pretend upload succeeded |
| incompatible schema | stop + compatibility report | fabricate missing fields |
| ambiguous mapping | confirmation/diagnostic | silent guess |
| invalid conversion | diagnostic | arbitrary coercion |
| missing model feature | block inference | invent feature |
| dynamic runtime failure | record + visible fallback if allowed | conceal fallback |
| stale fallback | restore dynamic on successful dynamic request | keep serving mock |
| missing geospatial data | flag limitation | invent coordinates |

## 12. Technical Done

V2 is complete when V1 still works; supported CSV/XLSX adaptation works; profiling, deterministic mapping, normalization, canonicalization, and compatibility work; lineage is traceable; dynamic data always overrides mock; incompatible input is not silently replaced; fallback is visible and non-sticky; frontend rendering is API-driven; required tests pass; Ponytail audits pass; and documentation matches the implementation.
