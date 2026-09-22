# Smart Disease Outbreak Prediction & Monitoring System
# Design Doc V2 — Frontend Redesign & Implementation Prompt

**Version:** 2.0  
**Status:** Frontend Design Authority  
**Purpose:** Replace/supersede the previous frontend visual direction for the final UI build  
**Project Root:** `D:\SMOP`

---

# 1. DESIGN AUTHORITY

This document is the visual and UX authority for the frontend implementation stage.

The previous design specification may remain in the repository for history/reference, but the frontend agent must use **Design Doc V2** for the new visual direction.

This document does not replace `PRD.md`, `plan.md`, `V2/plan_v2.md`, `Tech Stack.docx`, `V2/Tech Stack_v2.docx`, `rule.md`, or `agent.agents.md`. Those remain authoritative for product behavior, architecture, technology, implementation sequence, and engineering rules.

Design Doc V2 changes the **presentation layer only**, unless a genuine API/UI contract gap is discovered.

# 2. REDESIGN OBJECTIVE

Redesign the current frontend because the previous visual treatment is not the desired final experience.

The new interface must feel like a **serious epidemiological intelligence product**, not a generic student dashboard, copied admin template, marketing page, or collection of decorative KPI cards.

Target experience:

> **Epidemiological intelligence console + modern analytics product + clear SaaS usability.**

The UI should communicate:

- what is happening
- where it is happening
- what the model knows
- what the model predicts
- data quality
- whether the source is dynamic, mock, or fallback
- what changed after an upload

# 3. CORE DESIGN PRINCIPLES

## 3.1 Data First

Visual hierarchy must prioritize actual analytical information.

Preferred hierarchy:

**System state → Page context → Primary insight → Supporting evidence → Details**

Do not prioritize decorative visuals over analytical results.

## 3.2 One Strong Primary Insight Per Screen

Each page has one obvious purpose:

- Overview → current outbreak state
- Analytics → patterns in the data
- Predictions → model prediction
- Geographic Risk → where risk/cases are concentrated
- Dataset Lab → what happened to the uploaded dataset
- Models → model status and performance
- Data Lineage → adaptation traceability
- About → project purpose and limitations

Do not fill pages with unrelated widgets.

## 3.3 Reduce Card Spam

Do not recreate the old dashboard as a wall of rounded cards.

Prefer:

- large analytical canvases
- connected sections
- subtle dividers
- compact metadata strips
- expandable details
- meaningful whitespace

## 3.4 Strong Visual Hierarchy

Use one dominant title, one dominant analytical area, one secondary analytical area, and compact supporting information.

Avoid oversized headings, decorative hero sections, heavy gradients, excessive shadows, and animations without a functional purpose.

# 4. VISUAL DIRECTION — “EPIDEMIOLOGICAL INTELLIGENCE CONSOLE”

The visual language should combine:

- deep analytical workspace
- high-clarity data surfaces
- restrained status colors
- precise typography
- subtle depth
- strong spatial hierarchy
- professional monitoring-console behavior

The design should feel closer to a **mission-control / intelligence workstation** than a conventional admin dashboard.

# 5. COLOR SYSTEM

## Base

- Primary background: `#0A0F14`
- Secondary workspace: `#0E151D`
- Panel: `#131C25`
- Elevated panel: `#17212B`
- Primary text: `#F3F7FA`
- Secondary text: `#98A7B5`
- Muted text: `#647381`
- Border: `rgba(255,255,255,0.08)`

## Primary Accent

- Analytical accent: `#54E6C1`

Use for active navigation, selected controls, dynamic-data state, important analytical highlights, and primary interaction.

Do not flood the interface with accent color.

## Semantic Status

- Success / healthy: `#54E6C1`
- Warning: `#F4B942`
- Error: `#FF5E5B`
- Information: `#70A7FF`
- Muted: `#647381`

Use semantic tones carefully and never rely on color alone.

# 6. TYPOGRAPHY

Primary font:

`Inter`

Fallback:

`system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif`

Suggested hierarchy:

- Page title: 22–30px, semibold
- Section heading: 15–18px, semibold
- Primary metric: 28–40px, semibold/bold
- Body: 13–15px
- Metadata: 11–13px
- Labels: 11–12px, medium/semibold

The visual tone should be precise, not oversized.

# 7. SPACING

Use a consistent 4px-based scale:

`4 / 8 / 12 / 16 / 20 / 24 / 32 / 40`

Primary page padding: `24–32px`  
Section spacing: `24–32px`

# 8. APPLICATION SHELL

Use a compact, stable shell:

```text
┌───────────────────────────────────────────────────────────────────┐
│ SYSTEM STATUS       PAGE CONTEXT                 ACTIONS         │
├───────────────┬───────────────────────────────────────────────────┤
│               │                                                   │
│ NAVIGATION    │                    MAIN WORKSPACE                │
│               │                                                   │
│ Overview      │  Page title                                      │
│ Analytics     │  Context / filters                               │
│ Predictions   │                                                   │
│ Risk Map      │  Primary analytical area                         │
│ Dataset Lab   │                                                   │
│ Models        │  Supporting evidence                             │
│ Lineage       │                                                   │
│ About         │  Details                                         │
│               │                                                   │
└───────────────┴───────────────────────────────────────────────────┘
```

# 9. SIDEBAR

Navigation:

### Monitor
- Overview
- Analytics
- Geographic Risk

### Predict
- Predictions
- Models

### Data
- Dataset Lab
- Data Lineage

### System
- About

Do not add unrelated SaaS sections such as billing, notifications, or user management unless the actual project requires them.

The active item should use a subtle accent background, accent indicator, and strong contrast.

# 10. TOP STATUS BAR

Persistent runtime context should include, where supplied by the backend:

```text
SYSTEM
● OPERATIONAL

DATA SOURCE
● DYNAMIC

MODEL
...

LAST UPDATE
...

[Refresh]
```

Never hardcode model version, timestamp, data source, or health status.

# 11. GLOBAL DATA-SOURCE INDICATOR

Mandatory states:

- Dynamic user data
- Mock data
- Fallback data

Example:

`● DYNAMIC DATA`

`● MOCK MODE — No user dataset`

`▲ FALLBACK MODE — Dynamic service unavailable`

The state must come from the backend/gateway.

# 12. OVERVIEW PAGE

Purpose:

> What is the current state of the system?

Preferred structure:

```text
Overview
Regional outbreak intelligence

[Source State] [Dataset] [Refresh]

┌──────────────────────────────────────────────┐
│ PRIMARY OUTBREAK SIGNAL                      │
│ Current cases / risk / change / context      │
└──────────────────────────────────────────────┘

┌───────────────────────┐ ┌────────────────────┐
│ CASES TREND           │ │ RISK DISTRIBUTION  │
└───────────────────────┘ └────────────────────┘

┌───────────────────────┐ ┌────────────────────┐
│ ENVIRONMENTAL SIGNALS │ │ DATA HEALTH        │
└───────────────────────┘ └────────────────────┘

RECENT ACTIVITY / EVENTS
```

Avoid a KPI wall.

# 13. PRIMARY OUTBREAK SIGNAL

This is the visual anchor of the Overview page.

Potential dynamic fields:

- latest cases
- risk level
- change from previous period
- selected location
- data timestamp
- active model

Show only fields provided by the API.

# 14. ANALYTICS PAGE

Purpose:

> Explore disease and environmental patterns.

Structure:

```text
Analytics
Explore disease and environmental patterns

[Location] [Date range] [Metric] [Compare] [Refresh]

┌───────────────────────────────────────────────────────┐
│ PRIMARY TIME SERIES                                    │
└───────────────────────────────────────────────────────┘

┌───────────────────────────┐ ┌────────────────────────┐
│ ENVIRONMENTAL RELATION    │ │ DISTRIBUTION           │
└───────────────────────────┘ └────────────────────────┘

┌───────────────────────────────────────────────────────┐
│ CORRELATION / FEATURE DETAILS                          │
└───────────────────────────────────────────────────────┘
```

# 15. ACTUAL VS PREDICTED

When both are supplied by the backend:

- actual/observed → solid line
- predicted/forecast → dashed line
- confidence interval → subtle translucent band

Clearly label the distinction.

Never imply predicted values are observed values.

# 16. GEOGRAPHIC RISK PAGE

Purpose:

> Where is the problem concentrated?

The map is the primary experience.

Use only backend-provided location/coordinate data.

Never create fictional coordinates or hardcoded markers.

If reliable geographic data is absent, show an explicit unavailable state.

# 17. PREDICTIONS PAGE

Prediction should feel like a controlled analytical workflow.

```text
Predictions
Generate a model-backed estimate

┌───────────────────────┐
│ INPUT CONFIGURATION   │
│ Location              │
│ Feature inputs        │
│ Model context         │
│ [Run Prediction]      │
└───────────────────────┘

        ↓

┌──────────────────────────────────────────┐
│ RESULT                                   │
│ Predicted value                          │
│ Risk classification                      │
│ Confidence / interval if supplied        │
│ Model metadata                            │
└──────────────────────────────────────────┘
```

Call the actual backend prediction endpoint.

Do not calculate predictions in the frontend.

# 18. PREDICTION RESULT DESIGN

Strong hierarchy:

```text
PREDICTION

143
estimated cases

HIGH RISK

Model: ...
Version: ...
Generated: ...
```

All values must be runtime values.

# 19. DATASET LAB

This is a key V2 screen.

Purpose:

> Upload, inspect, understand, and validate a dataset.

Include:

- CSV/XLSX upload
- source filename
- row count
- column count
- health
- compatibility
- source mode
- column mapping
- transformations
- model compatibility

Example:

```text
Dataset Lab

┌────────────────────────────────────────────────────────┐
│ DROP CSV / XLSX HERE                                  │
│ Drag & drop or browse                                  │
└────────────────────────────────────────────────────────┘

Current Dataset
Source | Rows | Columns | Health | Compatibility | Mode

Column Mapping
source column → canonical field → status

Transformation Summary
- type conversions
- unit conversions
- duplicates
- missing values

Model Compatibility
READY / INCOMPLETE / AMBIGUOUS / INVALID
```

Only display actual backend adaptation metadata.

# 20. DATA LINEAGE

Make the V2 adaptation process understandable:

```text
Uploaded file
   ↓
Schema profile
   ↓
Column mapping
   ↓
Normalization
   ↓
Compatibility
   ↓
Canonical data
   ↓
Model
```

Use a drawer or full-page audit view.

# 21. MODEL PAGE

Show actual model traceability:

- model name
- task
- version
- training timestamp
- status
- actual evaluation metrics
- feature set
- dataset lineage

Do not show models or metrics that do not exist in the backend.

# 22. LOADING / EMPTY / ERROR / FALLBACK

Every major API interaction must have explicit states.

### Loading
Use content-aware skeletons.

### Empty
Explain what is missing and what the user can do.

### Error
Explain the issue without fabricating data.

### Fallback
Clearly identify fallback state.

Example:

```text
▲ FALLBACK MODE

The dynamic data source is unavailable.
The application is displaying project mock data.

[Retry Dynamic Source]
```

# 23. DYNAMIC DATA REFRESH CONTRACT

After valid upload:

```text
UPLOAD
  ↓
PROCESS
  ↓
DYNAMIC MODE
  ↓
REFETCH
  ↓
RENDER NEW DATA
```

Old mock values must disappear.

A successful dynamic request must never be replaced by mock state.

After fallback recovery:

`FALLBACK → VALID DYNAMIC REQUEST → DYNAMIC`

# 24. MOCK DATA RULE

Mock data is valid only when the backend declares mock mode.

The frontend must not import mock CSV files directly for production rendering.

All data must cross the API/gateway boundary.

# 25. VISUALIZATION RULES

Use the project's approved visualization tooling.

Charts should have:

- meaningful titles
- units
- readable axes
- hover details
- actual/predicted distinction when relevant
- dynamic sizing
- missing-data handling

Do not create charts merely to fill whitespace.

# 26. TABLE RULES

Tables should be compact and analytical.

Use sorting where useful, horizontal scrolling when necessary, readable status badges, and tooltips for truncated values.

# 27. RESPONSIVE BEHAVIOR

Primary target:

`1440 × 900`

Support common desktop and tablet widths.

At narrower widths:

- compress/collapse sidebar
- stack analytical sections
- make tables scrollable
- keep primary charts readable
- prevent horizontal page overflow

# 28. ACCESSIBILITY

Require:

- visible keyboard focus
- readable contrast
- semantic labels
- non-color status indicators
- understandable errors
- accessible controls

Never rely on color alone.

# 29. PERFORMANCE

Do not trigger unnecessary API calls.

After upload, prediction, refresh, and dynamic recovery, invalidate/refetch affected runtime data.

Do not allow stale mock responses to survive into dynamic mode.

# 30. BACKEND PRESERVATION

Do not modify backend code simply to make the frontend easier.

If a genuine API contract gap exists:

1. prove the gap
2. identify the exact required change
3. verify authorization against project documentation
4. make the smallest possible change
5. rerun backend tests
6. rerun frontend integration tests
7. trigger Ponytail review

# 31. PROHIBITED DESIGN PATTERNS

Do not build:

- generic SaaS templates
- giant hero sections
- marketing-style landing pages
- excessive KPI grids
- excessive rounded cards
- heavy gradients
- glassmorphism everywhere
- animated backgrounds
- fake charts
- fake maps
- fake numbers
- fake model metrics
- copied Dribbble layouts
- decorative analytics unrelated to the product

# 32. FRONTEND DATA INTEGRITY

Required:

```text
API / Gateway
      ↓
Frontend state
      ↓
Components
      ↓
Charts / Tables / Maps
```

Prohibited:

```text
Component → Hardcoded business data
Component → Local mock dataset
Component → Own prediction calculation
```

# 33. EXISTING SYSTEM PRESERVATION

Before redesigning:

- inspect the current frontend
- inspect actual API calls
- inspect existing state management
- inspect upload flow
- inspect dynamic/mock/fallback handling
- inspect existing V2 lineage components

Do not destroy functioning integrations merely for visual redesign.

# 34. REQUIRED FRONTEND BUILD ORDER

**F-D0** — Current UI audit  
**F-D1** — API contract verification  
**F-D2** — Application shell  
**F-D3** — Global state and source-state handling  
**F-D4** — Overview  
**F-D5** — Analytics  
**F-D6** — Geographic Risk  
**F-D7** — Predictions  
**F-D8** — Dataset Lab  
**F-D9** — Models  
**F-D10** — Data Lineage  
**F-D11** — Responsive + accessibility  
**F-D12** — Visual polish  
**F-D13** — Integration tests  
**F-D14** — Ponytail audit  
**F-D15** — Final regression

# 35. PONYTAIL REVIEW REQUIREMENT

Ponytail auditing is mandatory at every significant frontend milestone.

```text
Implement
   ↓
Test
   ↓
Self-review
   ↓
Ponytail audit
   ↓
Fix findings
   ↓
Re-test
   ↓
Re-audit
   ↓
Continue
```

Ponytail must review:

- hardcoded business data
- unnecessary dependencies
- duplicated backend logic
- incorrect API handling
- stale state
- mock leakage
- fallback misuse
- source-state visibility
- dead code
- design consistency
- accessibility
- unnecessary abstractions

# 36. SELF-QUESTION LOOP

Before each major milestone, ask:

1. What requirement am I implementing?
2. Which document authorizes it?
3. Which API provides its data?
4. Is the displayed value actually dynamic?
5. Could mock data leak into this component?
6. What happens when the API fails?
7. What happens when data is empty?
8. What happens after upload?
9. What happens after fallback recovery?
10. Am I duplicating backend logic?
11. Did I add an unnecessary dependency?
12. Does this match Design Doc V2?
13. Did I preserve V1/V2 contracts?
14. What will Ponytail flag?
15. What test proves this works?

# 37. FINAL FRONTEND ACCEPTANCE CRITERIA

The redesign is complete only when:

- the visual design is materially different from the previous version
- the UI feels like an epidemiological intelligence product
- no business data is hardcoded
- runtime API data drives the interface
- CSV upload works
- XLSX upload works
- successful dynamic upload replaces mock state
- incompatible datasets do not silently become mock data
- fallback is visible and non-sticky
- predictions come from the real backend
- charts and maps use runtime data
- model metrics are actual
- lineage data is actual
- loading, empty, and error states exist
- the academic disclaimer remains visible
- responsive and accessibility requirements are addressed
- V1/V2 backend contracts remain intact
- regression tests remain green
- frontend integration tests pass
- Ponytail audit passes

# 38. MASTER FRONTEND AGENT PROMPT

You are the frontend implementation and UI engineering agent for the Smart Disease Outbreak Prediction & Monitoring System.

V1 and V2 core systems are already implemented.

Your responsibility is to redesign and finish the frontend according to **Design Doc V2.md** while preserving the verified V1/V2 architecture.

## First action — read before coding

Before modifying anything:

1. Inspect `D:\SMOP` recursively.
2. Read:
   - `PRD.md`
   - `plan.md`
   - `README.md`
   - `rule.md`
   - `agent.agents.md`
   - `Tech Stack.docx`
   - `V2\plan_v2.md`
   - `V2\Tech Stack_v2.docx`
   - `Smart_Disease_Outbreak_Design_Doc_Aeon_Inspired.docx`
   - `Design Doc V2.md`
   - the latest V1/V2 completion/audit reports if present
3. Inspect the actual frontend source.
4. Inspect the actual API source and response models.
5. Inspect frontend tests and backend integration tests.

Do not begin by generating replacement components.

## Second action — analyze

Produce a frontend implementation analysis covering:

- current frontend architecture
- existing pages
- existing components
- API calls and response shapes
- state management
- upload flow
- dynamic/mock/fallback behavior
- V2 adaptation/lineage data
- reusable components
- broken/missing areas
- required redesign changes
- implementation risks

Then produce an implementation plan aligned with this document and the existing project plans.

## Core rules

1. Do not rebuild V1.
2. Do not rebuild V2.
3. Do not invent APIs.
4. Do not hardcode business data.
5. Do not fabricate predictions.
6. Do not fabricate model metrics.
7. Do not fabricate locations.
8. Do not import mock datasets directly into UI components.
9. Use the API/gateway as the source of runtime data.
10. Dynamic data always has precedence over mock data.
11. Incompatible user data must show a diagnostic rather than silently becoming mock data.
12. Fallback must be visible.
13. Fallback must not become sticky.
14. Do not duplicate backend ML/preprocessing logic.
15. Do not add unnecessary libraries.
16. Preserve tested V1/V2 API contracts.
17. Use Design Doc V2.md for the new visual direction.
18. Use Ponytail at every major milestone.
19. Test dynamic, mock, and fallback paths.
20. Do not declare completion without actual test evidence.

## Implementation loop

For every feature:

```text
READ
→ UNDERSTAND
→ IMPLEMENT
→ TEST
→ SELF-QUESTION
→ PONYTAIL AUDIT
→ FIX
→ RE-TEST
→ RE-AUDIT
→ PASS
```

Never skip the verification loop.

## Final agent report

At completion report:

- files inspected
- files changed
- components created
- components reused
- API endpoints used
- views completed
- dynamic data flow verified
- mock mode verified
- fallback mode verified
- dynamic precedence verified
- dataset upload verified
- V2 lineage verified
- tests run
- tests passed
- Ponytail findings
- Ponytail fixes
- remaining issues
- final UI architecture

Finally answer:

> When a valid CSV/XLSX dataset is uploaded, does the redesigned frontend display the resulting dynamic data and never silently replace it with mock data?

The answer must be based on an actual end-to-end test.

---

# 39. FINAL DESIGN DIRECTION

The application should feel like a **professional epidemiological intelligence workspace**.

The core visual formula is:

> **High-signal analytics + controlled dark workspace + restrained accent + precise typography + transparent system state + data-first interaction.**

The interface should look sophisticated because the information architecture is strong, not because it is overloaded with visual effects.

The final product must feel credible, focused, dynamic, and purpose-built for disease outbreak analysis.
