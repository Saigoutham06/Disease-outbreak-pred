# Smart Disease Outbreak Prediction & Monitoring System — V2 Implementation Plan

**Version:** 2.0  
**Iteration:** Dynamic Dataset Adaptation  
**Baseline:** V1 completed and tested  
**Status:** V2 implementation plan

> V2 is an additive iteration on the completed V1 system. V0 and V1 artifacts remain preserved. V2 must protect V1 behavior and extend it through clean contracts, not rebuild the application.

## 1. Purpose

V2 adds a Dynamic Dataset Adaptation Engine between raw dataset ingestion and the validated V1 core. Its purpose is to allow supported CSV/Excel datasets whose column names, order, types, and compatible representations differ from the model-ready contract to be safely adapted into that contract.

The original uploaded file must remain unchanged. V2 creates a derived representation and a traceable adaptation report.

The project source already establishes a dataset-aware preprocessing philosophy: inspect missing values, duplicates, data types, outliers, and feature suitability; do not apply arbitrary transformations; and finalize the ML task/model only after inspecting the actual dataset. V2 turns those principles into explicit architecture. 

## 2. Version Preservation

### V0
Preserve historical artifacts and decisions. Do not delete or overwrite them.

### V1
V1 is the completed core product:

- data ingestion
- preprocessing
- feature engineering
- model training/evaluation
- model persistence
- inference
- API/gateway
- mock provider
- Streamlit frontend

V1 must remain runnable after V2 changes.

### V2
V2 adds:

- dataset profiling
- deterministic semantic column mapping
- safe type normalization
- safe unit normalization
- canonicalization
- feature compatibility validation
- adaptation lineage/reporting
- stronger dynamic/mock/fallback routing tests

## 3. Mandatory V1 Baseline Freeze

Before any V2 implementation:

1. Recursively inspect the repository.
2. Read all relevant specifications and implementation files.
3. Run the V1 test suite.
4. Inspect V1 data, preprocessing, model, inference, API, gateway, mock, and frontend contracts.
5. Record the V1 baseline.
6. Create a Git tag such as `v1.0.0-core-stable` when appropriate.

If V1 is already broken before V2 begins, stop and report it. Do not bury a V1 regression under V2 work.

## 4. Documentation and Authority

At the start of V2, inspect at minimum:

- `PRD.md`
- `Tech Stack.docx`
- `plan.md`
- `README.md`
- `rule.md`
- `agent.agents.md`
- `Smart_Disease_Outbreak_Design_Doc_Aeon_Inspired.docx`
- `V2/plan_v2.md`
- `V2/Tech Stack_v2.docx`
- all relevant source, test, and configuration files

Authority order:

1. `PRD.md`
2. `V2/Tech Stack_v2.docx`
3. `V2/plan_v2.md`
4. `agent.agents.md`
5. `rule.md`
6. `README.md`
7. Design document
8. Existing implementation

Conflicts must be identified and resolved according to this hierarchy. Never silently invent requirements.

## 5. V2 Target Architecture

```text
CSV / XLS / XLSX
       |
       v
Dataset Ingestion
       |
       v
Schema Profiler
       |
       v
Deterministic Semantic Column Mapper
       |
       v
Type / Unit Normalizer
       |
       v
V1 Preprocessing + Feature Engineering
       |
       v
Canonical / Model-Ready Contract
       |
       v
Model Feature Compatibility Engine
       |
       v
V1 ML / Inference Engine
       |
       v
FastAPI Gateway
       |
       v
Streamlit Frontend
```

## 6. Dynamic Data Source Contract

### Case A — No dataset supplied

```text
No dataset
 -> Mock Provider
 -> Gateway
 -> Frontend
```

This is valid demonstration/development mode.

### Case B — Valid compatible dataset supplied

```text
User CSV/XLSX
 -> Dynamic Provider
 -> V2 Adaptation
 -> V1 Core
 -> Gateway
 -> Frontend
```

Dynamic data always takes precedence over mock data.

### Case C — Dataset supplied but incompatible

```text
User Dataset
 -> Adaptation
 -> Compatibility Failure
 -> Diagnostic
 -> STOP
```

Do not silently switch to mock data.

### Case D — Valid dynamic input but runtime infrastructure failure

```text
Valid Dynamic Input
 -> Runtime Failure
 -> Record Failure
 -> Visible Mock Fallback, only if policy allows
```

Fallback must be visible and non-sticky.

A later successful dynamic request must restore dynamic mode.

## 7. Critical Invariants

1. The gateway resolves the source at runtime.
2. No successful dynamic request may route to mock data.
3. The gateway must never permanently point to a mock file.
4. Mock data is isolated in a mock provider/fixture area.
5. An incompatible user dataset must stop with a diagnostic rather than masquerading as mock data.
6. A permitted fallback must disclose fallback mode.
7. The original uploaded file is never modified in place.
8. The adapter never fabricates missing business values.
9. The adapter never silently guesses ambiguous mappings.
10. The frontend never becomes a second business-data source of truth.

## 8. V2 Implementation Phases

### V2-0 — Repository Discovery and V1 Freeze

**Goal:** protect the baseline.

Actions:
- inspect repository recursively
- analyze required documents first
- run V1 tests
- inspect existing contracts
- record architecture and risks
- tag baseline when appropriate

**Stop point:** V1 passes before V2 changes.

**Ponytail audit:** repository, requirements, baseline, scope, and risks.

### V2-1 — Adaptation Contracts

**Goal:** create explicit contracts at the V2/V1 boundary.

Define:
- raw input contract
- schema profile contract
- mapping result contract
- canonical dataset contract
- model feature contract
- compatibility result contract
- adaptation lineage contract

**Stop point:** interfaces are explicit and do not duplicate V1 business logic.

**Ponytail audit:** contract integrity and separation of concerns.

### V2-2 — CSV/Excel Ingestion

**Goal:** establish real backend ingestion.

Support the documented file formats, at minimum CSV and XLSX. Retain XLS support only if it remains explicitly within the supported contract.

Requirements:
- validate file type
- load safely
- preserve source identity
- reject malformed files clearly
- never overwrite the source file
- remain testable without Streamlit

**Tests:** valid CSV, valid XLSX, empty file, malformed file, unsupported format.

**Stop point:** ingestion is reliable and independent from UI rendering.

**Ponytail audit:** ingestion behavior and scope.

### V2-3 — Schema Profiler

**Goal:** understand the uploaded dataset before mapping.

Profile as applicable:
- column names
- data types
- row/column counts
- missingness
- unique counts
- duplicates
- numeric ranges
- date-likeness
- coordinate-likeness
- candidate target fields
- unit hints

Output must be structured and traceable.

**Stop point:** profiler handles representative datasets and produces deterministic metadata.

**Ponytail audit:** evidence quality; no fabricated semantics.

### V2-4 — Deterministic Semantic Mapping

**Goal:** map source columns into canonical fields without silently guessing.

Preferred evidence order:

1. exact canonical match
2. normalized name match
3. approved alias
4. datatype compatibility
5. value-shape evidence
6. range plausibility
7. explicit unit hints
8. task-context compatibility

Record:
- source column
- target field
- mapping reason
- confidence/status

Suggested statuses:
- `AUTO_MAPPED`
- `NEEDS_CONFIRMATION`
- `UNRESOLVED`
- `REJECTED`

Do not introduce LLM-based mapping unless a later requirements revision explicitly authorizes it.

**Stop point:** positive, negative, and ambiguous mapping fixtures pass.

**Ponytail audit:** determinism, explainability, and scope.

### V2-5 — Type and Unit Normalization

**Goal:** safely normalize compatible representations.

Examples:

```text
"31.4" -> 31.4
"2026/09/21" -> datetime
known Fahrenheit -> Celsius
```

Rules:
- conversions must be safe and deterministic
- invalid conversions produce diagnostics
- ambiguous units are not guessed
- transformations are recorded

**Stop point:** normalization is testable and traceable.

**Ponytail audit:** transformation correctness and assumptions.

### V2-6 — V1 Preprocessing Integration

**Goal:** route canonicalized input into the existing V1 preprocessing/feature pipeline.

Do not duplicate V1 preprocessing inside the adapter.

The adapter prepares input. V1 preprocessing retains its existing responsibility.

**Stop point:** V1 preprocessing tests remain green with adapted input.

**Ponytail audit:** reuse vs duplication.

### V2-7 — Canonical / Model-Ready Contract

Conceptual fields may include:

- `date`
- `location`
- `latitude`
- `longitude`
- `temperature`
- `rainfall`
- `humidity`
- `previous_cases`
- `disease_cases`

Actual required fields are determined by the active task/model contract.

The adapter must not manufacture values for missing business fields.

**Stop point:** canonical representation is stable and documented.

**Ponytail audit:** contract consistency.

### V2-8 — Model Feature Compatibility Engine

**Goal:** prevent incompatible data from reaching inference.

Compare:

```text
Canonical available features
          vs
Active model feature contract
```

States:

- `COMPATIBLE`
- `INCOMPLETE`
- `AMBIGUOUS`
- `INVALID`
- `UNSUPPORTED`

If a required feature is missing or unresolved, inference must stop.

The diagnostic must identify the problem.

**Stop point:** compatibility is tested independently from model execution.

**Ponytail audit:** false-positive compatibility risk.

### V2-9 — Adaptation Lineage and Reporting

Record as applicable:

- source identity / filename
- input rows/columns
- output rows/columns
- mappings
- transformations
- dropped fields and reasons
- missing-value handling
- generated features, if any
- compatibility result
- active model contract/version

**Stop point:** an evaluator can answer, “What happened to my dataset?”

**Ponytail audit:** traceability and disclosure.

### V2-10 — Gateway Integration

Insert the adaptation layer into the dynamic provider path without changing mock mode semantics.

The gateway must resolve the source at runtime.

Forbidden:

```text
DATA_SOURCE = mock.csv
```

or any equivalent permanent mock assignment.

**Stop point:** routing logic is deterministic, testable, and source-labelled.

**Ponytail audit:** routing invariants.

### V2-11 — Dynamic / Mock / Fallback Verification

Execute the complete routing matrix:

| Scenario | Expected behavior |
|---|---|
| no dataset | mock provider |
| valid compatible dataset | dynamic provider + adaptation + V1 core |
| incompatible dataset | stop + diagnostic |
| dynamic infrastructure failure | visible fallback if allowed |
| successful dynamic request after fallback | dynamic provider restored |

**Critical regression test:** successful dynamic input must never produce mock output.

**Stop point:** routing matrix passes.

**Ponytail audit:** source integrity and fallback semantics.

### V2-12 — Frontend Integration

Only after all core V2 gates pass.

Frontend rules:
- consume runtime API/gateway contracts
- no hardcoded business data
- no direct mock data import as production source
- upload must invoke real backend processing
- source state must be visible where applicable
- historical observations and model predictions remain distinct

**Stop point:** UI renders the correct source for every tested scenario.

**Ponytail audit:** API-to-UI integrity and design compliance.

### V2-13 — Regression and End-to-End Testing

Test:
- V1 model-ready data
- valid CSV
- valid XLSX
- variant column names
- variant column order
- extra irrelevant fields
- missing required fields
- ambiguous mappings
- malformed values
- malformed dates
- duplicates
- missing values
- dynamic API failure
- fallback
- recovery
- dynamic-over-mock integrity
- frontend source integrity

**Stop point:** V1 + V2 suites pass.

**Ponytail audit:** complete regression matrix.

### V2-14 — Documentation Synchronization

Update implementation documentation to match actual code.

Preserve V0/V1 artifacts.

Document:
- V2 architecture
- supported inputs
- adaptation behavior
- canonical contract
- compatibility behavior
- routing/fallback behavior
- testing commands
- Ponytail audit protocol

**Stop point:** documentation does not claim unfinished behavior.

**Ponytail audit:** code/docs consistency.

### V2-15 — Final Release Gate

V2 is releasable only if:

- V1 is still functional
- supported ingestion works
- profiling works
- deterministic mapping works
- safe normalization works
- canonicalization works
- compatibility blocks invalid inference
- dynamic data always takes precedence over mock
- incompatible user data is not silently replaced by mock
- permitted fallback is visible and non-sticky
- frontend is runtime-API driven
- tests pass
- Ponytail final audit passes
- documentation matches implementation

## 9. Mandatory Self-Question Loop

At every meaningful implementation step ask:

1. What am I changing?
2. Which document requires it?
3. Is this already solved by V1?
4. Can I extend instead of rewrite?
5. Am I hardcoding business data?
6. If dynamic data exists, will it definitely reach the dynamic provider?
7. Could mock data leak into the dynamic path?
8. Am I fabricating missing information?
9. Am I silently guessing an ambiguous mapping?
10. What happens when this step fails?
11. What test proves it?
12. What did Ponytail find?
13. Have critical findings been fixed?
14. Does this phase satisfy its stop point?

Do not proceed if a critical answer is unresolved.

## 10. Ponytail Audit Lifecycle

Ponytail is mandatory at every meaningful implementation step and stop point.

```text
Implement
  -> Test
  -> Self-question
  -> Ponytail audit
  -> Fix findings
  -> Re-test
  -> Re-audit
  -> Pass stop point
  -> Continue
```

Ponytail is not a substitute for tests and is not only a final review.

## 11. Failure Matrix

| Failure | Required response | Forbidden behavior |
|---|---|---|
| invalid file | clear validation error | pretend upload succeeded |
| incompatible schema | stop + compatibility report | fabricate required fields |
| ambiguous mapping | confirmation/diagnostic | silent guess |
| invalid conversion | diagnostic | arbitrary coercion |
| missing model feature | block inference | invent feature |
| dynamic infrastructure failure | record + visible fallback if allowed | conceal fallback |
| stale fallback state | restore dynamic mode after next successful dynamic request | keep serving mock |
| incomplete geospatial data | flag limitation | invent coordinates |

## 12. Definition of Done

V2 is complete only when the Dynamic Dataset Adaptation Engine is implemented, integrated with the existing V1 core, tested against positive/negative/failure/recovery scenarios, audited by Ponytail at the required gates, and documented accurately.

The final acceptance question is:

> Can a valid user CSV/XLSX dataset enter the system dynamically, be adapted to the active model contract, reach the existing V1 core, and render in the frontend without being replaced by mock data?

This must be demonstrated by automated or repeatable tests, not by assumption.
