# SMOP V3 MASTER BACKEND ENGINE PROMPT

PROJECT ROOT:
`D:\SMOP`

## MISSION

Implement **V3 — Autonomous Dataset Understanding & Compatibility Engine**.

V1 and V2 already exist and are frozen.

Your job is NOT to rebuild them.

Your job is to add a generalized intelligence layer that lets a user provide a CSV/XLSX dataset and have the system:

1. inspect it,
2. understand it,
3. explain it,
4. determine what it can support,
5. safely adapt it,
6. determine model compatibility,
7. pass the compatible representation into the existing V2/V1 core.

---

## ABSOLUTE FREEZE

DO NOT MODIFY:

- `src/adaptation/` V2 implementation
- V2 contracts
- V2 normalization
- V2 compatibility engine
- V2 lineage
- V1 preprocessing
- V1 feature engineering
- V1 model training
- V1 inference
- model artifacts
- gateway routing behavior
- existing V1/V2 tests

Treat:

`v1.0.0-core-stable`

and:

`v2.0.0-adaptation-stable`

as frozen baselines.

If you think V2 must change, STOP. Prove why. Prefer a V3 wrapper/adapter/registry/contract instead.

---

## REQUIRED FIRST ACTION

Read and analyze:

- `PRD.md`
- `plan.md`
- `rule.md`
- `agent.agents.md`
- `README.md`
- `Tech Stack.docx`
- `V2/plan_v2.md`
- `V2/Tech Stack_v2.docx`
- `Design Doc V2.md` where relevant to API/data presentation
- `PROJECT_REPORT.md`
- `REPORT.md`
- `dataset_compatibility_and_flexibility_report.md` if present

Then recursively inspect:

- `src/`
- `api/`
- `tests/`
- existing frontend
- model artifacts
- configuration
- dependency files

Do not code before understanding the actual V1/V2 implementation.

---

## REQUIRED PRE-CODING OUTPUT

Before writing code, report:

### A. V1 baseline
What is frozen?

### B. V2 baseline
What is frozen?

### C. Current failure mode
Why can heterogeneous real-world datasets still fail?

### D. V3 insertion point
Exactly where will V3 sit?

### E. Reuse map
Which V1/V2 components will V3 call rather than replace?

### F. New modules
Which modules must V3 create?

### G. Test plan
How will V3 be proven general rather than dataset-specific?

---

# V3 CORE PRINCIPLE

The system must first answer:

> WHAT IS THIS DATASET?

It should NOT start with:

> HOW DO I FORCE THIS DATASET INTO MY SCHEMA?

The pipeline is:

```text
UPLOAD
→ PROFILE
→ UNDERSTAND
→ EXPLAIN
→ DETERMINE CAPABILITIES
→ CHECK MODEL CONTRACT
→ PLAN ADAPTATION
→ TRANSFORM SAFELY
→ V2 UNCHANGED
→ V1 UNCHANGED
```

---

# NO GUESSING RULE

You are NOT being asked to blindly guess.

You are being asked to make evidence-backed interpretations.

Use:

- column names
- aliases
- token/stem evidence
- datatypes
- value distributions
- ranges
- units
- missingness
- uniqueness
- temporal structure
- spatial structure
- column relationships
- dataset context
- model contract

When evidence is insufficient:

DO NOT GUESS.

Return:

`AMBIGUOUS`

or:

`UNRESOLVED`

with an explanation.

---

# DATASET UNDERSTANDING ENGINE

Build a V3 understanding layer capable of describing:

- row count
- column count
- datatypes
- missingness
- duplicates
- date structure
- spatial structure
- categorical dimensions
- numerical measures
- likely identifiers
- possible targets
- environmental variables
- clinical variables
- domain indicators
- dataset granularity
- multi-disease state

The engine must generate structured metadata.

---

# COLUMN SEMANTIC UNDERSTANDING

For every important column produce:

- source name
- detected type
- possible semantic role
- unit candidate
- confidence
- evidence
- transformation plan
- status

Example:

```text
Temp
→ temperature
→ Kelvin
→ convert to Celsius
→ HIGH CONFIDENCE
```

Do not make a decision with no evidence.

---

# DATASET-LEVEL REASONING

Understand relationships between columns.

Examples:

```text
year + month + day
→ date

state + district
→ geographic hierarchy

disease + cases
→ incidence by disease

temperature + rainfall + humidity
→ environmental variables
```

Do not reason only one column at a time.

---

# TEMPORAL UNDERSTANDING

Detect:

- datetime columns
- date strings
- year/month/day
- year/week
- temporal ordering
- daily/weekly/monthly granularity

If:

```text
year
month
day
```

are compatible:

construct a canonical date.

Do not do this if the evidence is inconsistent.

---

# SPATIAL UNDERSTANDING

Detect:

- country
- state/province
- district/county
- city
- facility/site
- latitude
- longitude

Recognize hierarchy.

Do not collapse:

`state`

and:

`district`

into the same semantic concept.

Model spatial granularity must be respected.

---

# UNIT UNDERSTANDING

Detect units using evidence.

Safe conversions may include:

- Kelvin → Celsius
- Fahrenheit → Celsius
- inches → millimetres

Never use a raw numerical range alone as proof of a unit.

Record:

- detected unit
- evidence
- conversion
- confidence

---

# DATA QUALITY ENGINE

Profile:

- nulls
- duplicates
- invalid dates
- invalid coordinates
- invalid numeric values
- type inconsistencies
- constant columns
- high-cardinality identifiers
- potential leakage
- outliers

Do not automatically delete suspicious data without documenting the reason.

---

# CAPABILITY DISCOVERY

After understanding the dataset, determine what analytical functions it can legitimately support.

Examples:

```text
TEMPORAL_ANALYSIS
GEOSPATIAL_ANALYSIS
DISEASE_ANALYSIS
ENVIRONMENTAL_ANALYSIS
REGRESSION
CLASSIFICATION
FORECASTING
DESCRIPTIVE_ANALYTICS
```

Do not claim a capability just because the application supports it.

The dataset must support it.

---

# MULTI-DISEASE RULE

If a disease column contains multiple disease categories:

detect:

`MULTI_DISEASE`

Do not silently combine diseases.

Determine whether:

- a disease selector is required,
- a disease-specific task is possible,
- the current model contract supports it.

---

# TARGET / FEATURE UNDERSTANDING

Classify columns where evidence supports:

- target candidates
- predictor candidates
- dimensions
- identifiers
- metadata
- leakage candidates

Do not automatically select a target when multiple candidates are equally plausible.

---

# MODEL CONTRACT ENGINE

Do not hardcode the dataset around the current model.

Define/inspect model contracts containing:

- task
- required features
- optional features
- target
- temporal granularity
- spatial granularity
- supported data types
- minimum data requirements
- model version

Then evaluate:

```text
DATASET
+
MODEL CONTRACT
=
COMPATIBILITY
```

---

# ADAPTATION PLAN

Before modifying a representation, generate an explicit plan:

```text
source column
→ semantic field
→ unit conversion
→ derived field if justified
→ final canonical field
```

Record every transformation.

---

# ORIGINAL FILE IMMUTABILITY

Never edit or overwrite the user's original uploaded file.

Input:

```text
dataset.xlsx
```

must remain unchanged.

Derived data may be created in memory or in a dedicated derived-data location.

---

# V2 INTEGRATION

V3 must integrate INTO V2.

Preferred:

```text
V3
  ↓
canonical/intermediate representation
  ↓
V2 existing adaptation
  ↓
V1 existing engine
```

V2 source files remain unchanged.

Do not duplicate V2 logic unnecessarily.

Reuse V2 components when the V3 representation is already compatible.

---

# GATEWAY

Preserve current semantics:

NO DATASET
→ MOCK

VALID DATASET
→ DYNAMIC

INCOMPATIBLE DATASET
→ DIAGNOSTIC

AUTHORIZED RUNTIME FAILURE
→ EXISTING FALLBACK POLICY

A valid dynamic dataset must NEVER be replaced by mock data.

Fallback must never become sticky.

---

# V3 TEST REQUIREMENT

Do not validate V3 against only one real-world dataset.

Create/use multiple structurally different test fixtures.

Required categories:

1. Canonical
2. Renamed headers
3. Abbreviated headers
4. Shuffled columns
5. Extra columns
6. Composite dates
7. Multi-level geography
8. Multi-disease
9. Different units
10. Missing columns
11. Ambiguous semantics
12. Malformed values
13. Duplicate rows
14. Missing values
15. Dynamic upload
16. V2 regression
17. V1 regression
18. Dynamic precedence
19. Fallback
20. Recovery from fallback

The pass criterion is generalization, not one-file success.

---

# V3 STOP POINTS

V3-0 Baseline verification

V3-1 Contracts

V3-2 Profiling

V3-3 Semantic understanding

V3-4 Temporal reasoning

V3-5 Spatial reasoning

V3-6 Unit reasoning

V3-7 Capability discovery

V3-8 Model contracts

V3-9 Adaptation planning

V3-10 V2 integration

V3-11 V1/V2 regression

V3-12 Diverse dataset validation

V3-13 Gateway validation

V3-14 Final audit

At every stop point:

IMPLEMENT
→ TEST
→ SELF-QUESTION
→ PONYTAIL AUDIT
→ FIX
→ RE-TEST
→ RE-AUDIT
→ PASS

---

# SELF-QUESTION LOOP

At every stop point ask:

1. What requirement am I implementing?
2. Is this dataset-specific?
3. What evidence supports this?
4. What happens if evidence is weak?
5. Could this transformation corrupt valid data?
6. Is V2 still untouched?
7. Is V1 still untouched?
8. Am I duplicating V2?
9. Am I fabricating any data?
10. Could mock data leak into this path?
11. Would this work on a different dataset?
12. What test proves it?
13. What will Ponytail flag?

Do not continue blindly.

---

# PONYTAIL

Ponytail audit is mandatory at every V3 stop point.

Ponytail must verify:

- V2 source files unchanged
- V1 source files unchanged
- no dataset-specific patches
- no hallucinated semantics
- no fabricated values
- no silent transformations
- no unnecessary dependencies
- no duplicated V2 components
- regression safety
- traceable transformations

---

# DEPENDENCY RULE

Use the existing stack.

Preferred:

- Python
- Pandas
- NumPy
- openpyxl
- Scikit-learn where actually required
- Joblib
- FastAPI
- Uvicorn
- Pytest
- Python standard library

Do not introduce:

- cloud AI APIs
- LLM APIs
- databases
- heavy frameworks
- new backend runtimes

unless a documented requirement proves they are necessary.

---

# FINAL ACCEPTANCE

V3 is complete only when:

- a user can upload a structurally different CSV/XLSX dataset
- the system profiles it
- the system explains what it contains
- the system detects temporal structure
- the system detects spatial structure
- the system detects meaningful units
- the system identifies likely analytical roles
- the system identifies supported capabilities
- the system evaluates model compatibility
- the system creates an evidence-backed adaptation plan
- the system preserves the original file
- the system produces a compatible representation when justified
- the existing V2 code remains unchanged
- the existing V1 code remains unchanged
- V1/V2 tests continue to pass
- multiple diverse datasets pass
- dynamic data still takes precedence over mock
- fallback remains controlled
- Ponytail audits pass

Final question:

> Can the system understand a new real-world dataset without requiring a developer to add a special case for that dataset?

The answer must be demonstrated with tests.

DO NOT PATCH ONE DATASET.

BUILD THE GENERAL ENGINE.
