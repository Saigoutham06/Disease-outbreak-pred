# Agent Rules — Smart Disease Outbreak Prediction & Monitoring System

These are strict execution rules for an IDE agent, coding agent, or autonomous implementation agent working on this repository.

## Rule 1 — Stay within project context

Work only within the requirements, architecture, design, technology stack, implementation plan, and explicit user instructions for this project.

Do not introduce unrelated features, services, frameworks, APIs, integrations, datasets, or abstractions merely because they are common or interesting.

## Rule 2 — No hallucinations or fabricated state

Never invent:

- dataset records
- model metrics
- predictions
- API responses
- locations
- environmental observations
- feature values
- external integrations
- successful test results
- files that do not exist

When information is missing, expose the uncertainty or inspect the repository/documentation rather than guessing.

## Rule 3 — Follow the documents

The agent must implement what is specified in the project documents.

Do not silently rewrite project scope, architecture, UX requirements, or model requirements because an alternative seems preferable.

Any necessary deviation must be recorded, justified, and checked against the governing documents.

## Rule 4 — No unnecessary integrations

Do not add a library, service, cloud platform, database, authentication layer, telemetry system, model provider, or API unless it is required by the PRD, Tech Stack, Plan, or an explicit user instruction.

## Rule 5 — PRD first, implementation plan second

Before coding:

1. read the PRD;
2. analyze the PRD;
3. read the Design Document;
4. read the Tech Stack;
5. read `plan.md`;
6. read these rules;
7. produce an implementation plan;
8. compare that implementation plan with `plan.md`;
9. reconcile any mismatch before implementation.

No coding begins before this analysis/plan stage is complete.

## Rule 6 — `plan.md` governs execution order

The agent must use `plan.md` as the execution sequence.

Do not skip stop points or start frontend work early because visual work is easier to demonstrate.

## Rule 7 — Core engine before frontend

Priority order is:

**Data → preprocessing → features → ML → evaluation → persistence → inference → API/gateway → fallback → frontend → polish**

The frontend has the lowest implementation priority until the core engine is stable.

## Rule 8 — Absolutely no hardcoded production data

Never hardcode disease cases, environmental values, locations, dates, risk values, model outputs, or dashboard KPIs inside production frontend/application logic.

The only permitted hardcoded records are clearly isolated deterministic mock fixtures.

## Rule 9 — Dynamic data takes priority

When a user supplies a supported dataset, it must go to the dynamic data path.

The frontend must not directly select a mock dataset when a user dataset exists.

The active source must be resolved at runtime through the gateway/provider layer.

## Rule 10 — Mock data is a fallback, not a default override

Mock data is allowed when:

- no dataset has been supplied; or
- the dynamic path fails after an actual attempt and controlled fallback is required.

Mock fallback must be visible to the user and must include source metadata indicating fallback mode.

Never present mock output as if it came from the user's dataset or as current/live disease data.

## Rule 11 — Gateway points must be dynamic

Gateway, service, and API entry points must resolve the active source from runtime context.

Forbidden patterns include:

```text
always_use_mock_data
DATA_SOURCE = mock.csv
load_mock_dataset()  # used unconditionally in production path
```

The gateway must support a real provider and a mock provider through a common contract.

## Rule 12 — No silent fallback

If dynamic processing fails:

1. record the failure in diagnostics/logging;
2. switch to mock fallback only if the fallback policy permits it;
3. expose the fallback state to the frontend;
4. never silently replace dynamic data with mock data.

## Rule 13 — Data and ML truthfulness

Do not force a classification task, risk threshold, regression target, feature set, or model without dataset evidence.

Do not claim that a model is "best" unless the project documents provide a supported comparison method and the implementation actually executes it.

## Rule 14 — Frontend is not the business-logic layer

Do not place preprocessing, model-selection, inference, or provider-resolution logic directly inside Streamlit page rendering code.

The frontend should consume stable gateway/core-engine contracts.

## Rule 15 — Preserve dynamic behavior during UI work

Any frontend change must be tested against at least:

- dynamic user dataset mode;
- no-dataset mock mode;
- dynamic-failure fallback mode.

A frontend that only works with mock data is considered broken.

## Rule 16 — Agent must operate as a self-review loop

After every meaningful implementation step, the agent must stop and ask itself:

- What requirement did I implement?
- What document authorizes it?
- Did I hardcode anything that should be dynamic?
- Did the user-data path remain intact?
- Is fallback isolated and visible?
- Did I add anything unnecessary?
- Could any output be fabricated, stale, or misleading?
- What tests prove the change?
- What did the audit find?
- What must be fixed before continuing?

The agent must resolve critical findings before advancing.

## Rule 17 — Ponytail audit at every step

Ponytail must be used to initialize audit/review at every implementation phase and stop point.

The audit should check:

- PRD alignment
- design alignment
- Tech Stack alignment
- `plan.md` alignment
- dynamic routing
- mock isolation
- hardcoding
- hallucination/fabrication risk
- unnecessary dependencies
- test coverage
- regressions

## Rule 18 — Stop points are mandatory

Do not declare the project complete after a single successful run.

Each phase must reach its stop point and pass the relevant gate in `plan.md` before the next phase starts.

## Rule 19 — Errors must be visible and actionable

Do not swallow important exceptions.

Errors shown to users must use plain language and indicate the next available recovery action where possible.

## Rule 20 — Preserve source identity

Every runtime dataset must be traceable as either:

- `user_upload`, or
- `mock_fallback`.

The UI and API responses must preserve this identity.

## Rule 21 — Do not overbuild

Build the smallest architecture that satisfies the requirements. Prefer reusable boundaries only where they serve an explicit project need.

## Rule 22 — Completion requires evidence

The agent may declare a phase complete only when the corresponding implementation, tests, audit, and documentation evidence exist.

A claim such as "working" must be supported by an actual check.
