# SMOP V3 — Autonomous Dataset Understanding & Compatibility Engine

**Version:** V3  
**Status:** Planning / implementation specification  
**Project root:** `D:\SMOP`

## 0. V3 mission

V3 is an additive backend-engine upgrade whose purpose is to make SMOP genuinely flexible with heterogeneous real-world CSV/XLSX datasets.

The user's intended interaction is:

**Upload dataset → system understands dataset → explains dataset → determines what the dataset can support → adapts it where justified → validates model compatibility → sends model-ready data into the existing V1/V2 core.**

The user should not have to manually rename columns, manually assemble dates, manually convert units, or manually reshape a dataset when the transformation can be established safely from evidence.

V3 must **never** solve flexibility by hardcoding one specific dataset.

---

# 1. Non-negotiable V2 freeze

V2 is frozen.

V3 MUST NOT modify:

- `src/adaptation/` V2 implementation
- `src/gateway/`
- V2 contracts
- V2 compatibility logic
- V2 normalization implementation
- V2 lineage implementation
- V1 preprocessing
- V1 feature engineering
- V1 model training
- V1 inference
- model artifacts
- FastAPI business logic
- existing tests that establish V1/V2 behavior

V3 must compose around V2 rather than rewriting it.

Required concept:

```text
V3 Understanding / Adaptation
          ↓
V2 Core Adaptation (unchanged)
          ↓
V1 Core Analytical Engine (unchanged)
```

If a V3 requirement appears to require a V2 code change, STOP and document the reason. Prefer a new V3 wrapper, adapter, registry, or contract over modifying V2.

---

# 2. Baseline protection

Before implementation:

1. Verify `v1.0.0-core-stable`.
2. Verify `v2.0.0-adaptation-stable`.
3. Run the existing V1/V2 test suites.
4. Record the baseline.
5. Do not rewrite Git history.

V2 remains the regression baseline throughout V3.

---

# 3. The V3 problem definition

Current V2 is deterministic and safe, but it can be too rigid when a real-world dataset uses:

- different column names
- abbreviated headers
- multiple geographic levels
- separate date components
- non-canonical units
- extra columns
- multiple diseases
- additional clinical/environmental attributes
- different but interpretable data representations

The attached compatibility report demonstrated this class of issue: a dataset with `state_ut`, `district`, `Disease`, `Cases`, `Deaths`, `day`, `mon`, `year`, `Latitude`, `Longitude`, `preci`, `LAI`, and `Temp` was rejected by the existing V2 adaptation step until its fields were manually adapted. The same report found that the underlying V1 preprocessing and ML engine worked after canonicalization.

V3 addresses this general class of problem, not just the reported dataset.

---

# 4. V3 is not "more guessing"

The core principle is:

**More autonomy + more evidence, not more guessing.**

V3 must infer only when supported by evidence.

Evidence may include:

- column names
- aliases
- tokens/stems
- data types
- value distributions
- value ranges
- units
- missingness
- uniqueness
- temporal structure
- spatial structure
- relationships between columns
- dataset-level context
- active task/model contracts

When evidence is insufficient:

```text
DO NOT GUESS
      ↓
REPORT AMBIGUITY
      ↓
REQUEST CONFIRMATION OR BLOCK THE DEPENDENT OPERATION
```

---

# 5. V3 pipeline

```text
USER CSV / XLSX
      ↓
FILE INGESTION
      ↓
DATASET PROFILER
      ↓
DATASET UNDERSTANDING ENGINE
      ↓
COLUMN ROLE INFERENCE
      ↓
TEMPORAL / SPATIAL / UNIT UNDERSTANDING
      ↓
DATA QUALITY ASSESSMENT
      ↓
ANALYTICAL CAPABILITY DISCOVERY
      ↓
MODEL CONTRACT MATCHING
      ↓
V3 ADAPTATION PLAN
      ↓
CANONICAL REPRESENTATION
      ↓
EXISTING V2 ADAPTATION (UNCHANGED)
      ↓
EXISTING V1 CORE (UNCHANGED)
      ↓
INFERENCE / ANALYSIS
      ↓
API / FRONTEND
```

Where possible, V3 should produce a canonical intermediate object that lets the unchanged V2/V1 stack operate without modification.

---

# 6. V3 output contract

The understanding stage must produce structured metadata, not only a transformed DataFrame.

Conceptual outputs:

```text
DatasetProfile
DatasetUnderstanding
ColumnSemantics
TemporalStructure
SpatialStructure
UnitFindings
QualityReport
CapabilityReport
AdaptationPlan
CompatibilityReport
```

These should be serializable and traceable.

---

# 7. Dataset understanding

The engine must first answer:

**"What is this dataset?"**

Minimum understanding dimensions:

### Dataset identity

- file type
- row count
- column count
- source filename
- schema signature/fingerprint

### Data structure

- tabular shape
- column types
- categorical fields
- numerical fields
- date/time fields
- identifiers
- repeated measures
- likely primary dimensions

### Domain understanding

Determine whether the dataset appears to represent:

- disease/epidemiological observations
- environmental observations
- demographic observations
- geographic observations
- clinical indicators
- other structured information

The engine must not force a dataset into the disease model if evidence does not support it.

---

# 8. Column semantic understanding

For every significant column, generate an evidence-backed description.

Example:

```text
Source column: Temp

Detected type: numeric

Possible semantic role:
temperature

Unit candidate:
Kelvin

Evidence:
- header semantics
- numerical range
- coexistence with environmental variables

Confidence:
HIGH

Transformation:
Kelvin → Celsius
```

Another example:

```text
Source column: District Name

Role:
geographic administrative unit

Granularity:
district

Confidence:
HIGH
```

Do not silently rename the original source file.

---

# 9. Dataset-level relationship reasoning

V3 must not analyze every column independently.

It should recognize relationships such as:

```text
year + month + day
→ composite temporal field

state + district
→ geographic hierarchy

disease + cases
→ disease incidence dimension

temperature + rainfall + humidity
→ environmental covariates

disease + location + date + cases
→ epidemiological panel structure
```

This dataset-level reasoning is a core V3 capability.

---

# 10. Temporal understanding

Detect temporal structure from:

- datetime columns
- date strings
- year/month/day components
- year-week structures
- monthly/weekly/daily patterns
- sequence/order information

If separate components exist:

```text
year + month + day
→ canonical date
```

Only perform the synthesis when bounds and structure support it.

If multiple candidate date constructions compete:

```text
AMBIGUOUS TEMPORAL STRUCTURE
```

Do not guess.

---

# 11. Spatial understanding

Detect:

- country
- state/province
- district/county
- city
- facility/site
- latitude
- longitude

Construct a geographic hierarchy when evidence supports it.

Example:

```text
Country
  ↓
State
  ↓
District
```

The engine must distinguish spatial granularity from a generic "location" field.

Never automatically downgrade or upgrade granularity merely to satisfy a model.

Model resolution must be checked.

---

# 12. Unit understanding

Detect units from:

1. explicit header metadata
2. string values
3. documented metadata
4. physical/statistical plausibility
5. dataset context

Safe examples may include:

```text
°F → °C
K → °C
in → mm
```

But conversion is allowed only when confidence is sufficient.

Never use a broad numeric-range rule as the sole evidence for a unit.

---

# 13. Data-quality understanding

Profile:

- missing values
- duplicate rows
- invalid values
- inconsistent types
- impossible dates
- coordinate plausibility
- outliers
- constant columns
- high-cardinality identifiers
- suspicious target leakage candidates

The quality report must distinguish:

```text
OBSERVED
INFERRED
TRANSFORMED
UNRESOLVED
```

---

# 14. Analytical capability discovery

After understanding the dataset, determine what it can legitimately support.

Possible capabilities:

```text
TEMPORAL_ANALYSIS
GEOSPATIAL_ANALYSIS
DISEASE_STRATIFICATION
ENVIRONMENTAL_ANALYSIS
REGRESSION
CLASSIFICATION
FORECASTING
DESCRIPTIVE_ANALYTICS
```

The engine must never claim a capability without supporting data.

Example:

```text
Cases + Date
→ temporal analysis

Cases + District + Date
→ district-level temporal analysis

Cases + Temperature + Rainfall
→ environmental association analysis

Cases + required model features
→ prediction candidate
```

---

# 15. Multi-disease handling

If a dataset contains a disease dimension:

```text
Disease
Acute Diarrhoeal Disease
Malaria
Dengue
...
```

V3 must detect that the dataset is multi-disease.

It must not silently combine diseases into a single target.

Possible states:

```text
SINGLE_DISEASE
MULTI_DISEASE
MULTI_DISEASE_REQUIRES_SELECTION
TARGET_AMBIGUOUS
```

The correct state must be determined from the actual dataset/model contract.

---

# 16. Target and feature role inference

V3 must identify:

- target candidates
- predictor candidates
- identifier columns
- dimensions
- metadata columns
- leakage candidates

Example:

```text
Cases
→ target candidate

Deaths
→ secondary clinical measure

Disease
→ dimension

District
→ spatial dimension

Unnamed: 0
→ row identifier candidate
```

These are inferences and must be accompanied by evidence.

---

# 17. Model contract engine

Do not make the dataset adapt to a hardcoded model.

Instead:

```text
DATASET UNDERSTANDING
        +
MODEL CONTRACTS
        ↓
COMPATIBILITY DECISION
```

A model contract should describe:

- task
- required features
- optional features
- target
- temporal granularity
- spatial granularity
- supported data types
- minimum data requirements
- model version

The system should determine whether the dataset can satisfy the contract.

---

# 18. Adaptation plan

V3 should produce an explicit plan before transforming data.

Example:

```text
SOURCE
Temp
  ↓
temperature
  ↓
Kelvin → Celsius

SOURCE
year + mon + day
  ↓
date

SOURCE
district
  ↓
district

SOURCE
Cases
  ↓
disease_cases
```

The plan must be inspectable and reproducible.

---

# 19. No modification of original source

The uploaded file remains immutable.

Never overwrite:

```text
uploaded_dataset.xlsx
```

Create derived representations instead.

---

# 20. Canonical representation

V3 should produce a canonical model-ready representation only after understanding and validating the data.

Canonical fields may include:

```text
date
location/district
latitude
longitude
temperature
rainfall
humidity
previous_cases
disease_cases
```

The exact required fields must come from the active model contract.

Do not force every dataset into every field.

---

# 21. V2 integration

V3 may call or wrap V2 functionality.

V2 code itself remains unchanged.

Preferred pattern:

```text
V3 understands/adapts dataset
        ↓
V2 receives compatible representation
        ↓
V2 executes unchanged
        ↓
V1 executes unchanged
```

If a V3 output is already sufficiently canonical, V3 should avoid duplicating V2 work.

---

# 22. Gateway behavior

The existing dynamic/mock routing remains authoritative.

V3 must not change the routing semantics:

### No user dataset

```text
→ existing mock path
```

### Valid user dataset

```text
→ V3 understanding
→ adaptation
→ existing dynamic path
→ V2/V1
```

### Incompatible dataset

```text
→ diagnostic
→ no silent mock substitution
```

### Runtime infrastructure failure

```text
→ existing documented fallback policy
```

Successful dynamic data must never be replaced by mock data.

---

# 23. Explainability requirement

V3 should be able to explain:

- what it found
- what it inferred
- why it inferred it
- what it changed
- what it did not change
- what remains uncertain
- why the model is or is not compatible

This is a core product capability.

---

# 24. Test strategy

V3 must be tested using multiple structurally different datasets.

At minimum include tests for:

1. canonical dataset
2. renamed columns
3. abbreviated columns
4. shuffled columns
5. extra columns
6. missing columns
7. composite date
8. multiple geographic levels
9. multiple diseases
10. unit conversion
11. ambiguous semantics
12. malformed data
13. duplicate rows
14. missing values
15. unsupported dataset type
16. valid dynamic upload
17. V2 compatibility
18. V1 regression
19. dynamic-vs-mock precedence
20. fallback recovery

The goal is not merely "does this dataset work?"

The goal is:

**"Does the generalized engine work across datasets with different structures?"**

---

# 25. V3 stop points

## V3-0 — Baseline Freeze Verification

All V1/V2 tests pass.

## V3-1 — Contract Design

V3 data-understanding contracts defined.

## V3-2 — Dataset Profiler

Deep dataset profiling works.

## V3-3 — Semantic Understanding

Column/domain role inference works.

## V3-4 — Temporal Reasoning

Date structures are recognized.

## V3-5 — Spatial Reasoning

Geographic hierarchies are recognized.

## V3-6 — Unit Reasoning

Safe unit interpretation works.

## V3-7 — Dataset Capability Discovery

System identifies supported analytical tasks.

## V3-8 — Model Contract Matching

Dataset ↔ model compatibility works.

## V3-9 — Adaptation Planner

Transformation plans are generated and traceable.

## V3-10 — V2 Integration

V3 feeds V2 without modifying V2.

## V3-11 — V1 Regression

All V1/V2 tests remain green.

## V3-12 — Diverse Dataset Validation

Multiple real-world dataset structures are tested.

## V3-13 — Gateway Validation

Dynamic/mock/fallback semantics remain correct.

## V3-14 — Final Ponytail Audit

Ponytail reviews all V3 additions and V1/V2 boundaries.

---

# 26. Mandatory self-questioning loop

At every stop point:

1. What dataset behavior am I solving?
2. Is this general or dataset-specific?
3. What evidence supports this interpretation?
4. What happens when the evidence is absent?
5. Could this transformation corrupt valid data?
6. Is V2 untouched?
7. Is V1 untouched?
8. Am I duplicating V2?
9. Am I fabricating a value?
10. Could this cause silent mock fallback?
11. Does this work on a different dataset?
12. What test proves it?
13. What will Ponytail detect?

---

# 27. Ponytail audit requirements

At each V3 stop point:

```text
IMPLEMENT
→ TEST
→ SELF-QUESTION
→ PONYTAIL AUDIT
→ FIX
→ RE-TEST
→ RE-AUDIT
→ PASS
```

Ponytail must specifically verify:

- V2 source files unchanged
- V1 source files unchanged
- no dataset-specific branching
- no fabricated values
- no silent mapping
- no unnecessary dependencies
- clean contracts
- no duplicate V2 functionality
- no regression
- traceable transformations

---

# 28. Definition of success

V3 is successful when a user can upload a genuinely different CSV/XLSX dataset and the system can:

1. inspect it
2. describe it
3. understand its structure
4. identify useful semantic roles
5. identify temporal/spatial/unit structure
6. assess data quality
7. determine available analytical capabilities
8. determine model compatibility
9. create an evidence-backed adaptation plan
10. transform the data where justified
11. preserve the original file
12. pass the compatible representation into the unchanged V2/V1 core
13. explain what it did
14. explain what it could not determine

---

# 29. V3 non-goals

Do not:

- rewrite V2
- rewrite V1
- create a universal AI that invents semantics
- fabricate missing data
- silently repair questionable datasets
- force every dataset into the disease model
- add cloud AI services merely for "intelligence"
- add unnecessary databases
- replace deterministic validation with opaque model output

---

# 30. V3 final architecture

```text
             ANY SUPPORTED DATASET
                     ↓
              FILE INGESTION
                     ↓
            DATASET PROFILER
                     ↓
       ┌───────────────────────────┐
       │ V3 UNDERSTANDING ENGINE   │
       │                           │
       │ semantic roles            │
       │ temporal structure        │
       │ spatial structure         │
       │ units                     │
       │ data quality              │
       │ target/features           │
       │ dataset capabilities      │
       └─────────────┬─────────────┘
                     ↓
            MODEL CONTRACT ENGINE
                     ↓
            ADAPTATION PLANNER
                     ↓
             CANONICAL DATA
                     ↓
        ┌─────────────────────────┐
        │ V2 CORE — FROZEN        │
        │ unchanged                │
        └────────────┬────────────┘
                     ↓
        ┌─────────────────────────┐
        │ V1 CORE — FROZEN        │
        │ unchanged                │
        └────────────┬────────────┘
                     ↓
              FASTAPI / GATEWAY
                     ↓
            EXISTING FRONTEND
```

---

# 31. Final implementation command

Before coding:

**Read → Analyze → Baseline → Plan → Implement → Test → Ponytail → Re-test**

Do not modify V1/V2.

Do not patch V2 for individual datasets.

Make V3 general.

The correct question throughout V3 is:

> **"What is this dataset, what does it contain, what can it support, and how can I safely connect it to the existing engine?"**

That question must be answered before transforming the data.
