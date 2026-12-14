# SMOP V4 — Applicationization & Identity Plan

## 1. Objective
V1, V2, and V3 are treated as completed intelligence-engine milestones. V4 turns SMOP into a coherent application by adding identity, authentication, protected workspaces, dataset ownership, and user history.

The broader "Planetary Novel Pathogen / Disease X" direction in the session report is treated as future research, not the next implementation milestone.

## 2. Baseline
The supplied report states:
- V1 core stable.
- V2 adaptation frozen.
- V3 autonomous engine integrated.
- FastAPI event-loop blocking remediated.
- Analytics lazily evaluated with thread-safe caching.
- Upload benchmarks improved from roughly 232–259 ms to 122–145 ms.
- Event-loop freeze reduced from 127.20 ms to 0 ms in the reported tests.
- 63/63 backend tests and 9/9 frontend tests pass.
- Git working tree is clean.

## 3. Non-Negotiable Version Freeze
### V1
Do not change ML semantics, feature engineering, evaluation, or inference.

### V2
Do not change semantic mapping, compatibility, unit normalization, or canonicalization to support authentication.

### V3
Do not change dataset-understanding semantics to support the application layer.

### V4
All authentication, ownership, session, application-state, and identity UI work belongs here.

## 4. V4 Architecture

```text
React + Tailwind
      ↓
FastAPI
      ↓
Auth / Application Layer
      ↓
V3 → V2 → V1
      ↓
SQLite application metadata
```

## 5. Phase V4-0 — Audit Before Coding
Read:
- project rules
- V1/V2/V3 plans
- architecture docs
- current React frontend
- FastAPI routes
- gateway lifecycle
- mock/dynamic routing
- test structure
- artifact lifecycle

Produce an implementation map before editing code.

**Stop:** no code changes until the architecture map is understood.

## 6. Phase V4-1 — Authentication Design
Minimum user record:
```text
id
email
password_hash
created_at
updated_at
```

Required endpoints:
```text
POST /api/auth/register
POST /api/auth/login
POST /api/auth/logout
GET  /api/auth/me
```

Recommended initial password hashing: Argon2 via `pwdlib`.

Choose JWT or secure HttpOnly-cookie sessions based on the existing architecture. Document the choice.

Requirements:
- never store plaintext passwords
- validate credentials
- expire sessions/tokens
- protect secrets with environment variables
- consistent authentication failures

## 7. Phase V4-2 — Application Database
Start with SQLite.

Suggested entities:
```text
users
datasets
processing_runs
prediction_runs
dataset_versions (optional)
```

Use SQLAlchemy if an ORM is introduced.

The DB stores application metadata/ownership, not the intelligence engine's analytical state.

## 8. Phase V4-3 — Dataset Ownership
Every user-uploaded dataset must have an owner.

Track:
```text
dataset_id
user_id
filename
file_type
file_size
hash
uploaded_at
status
active
```

Suggested processing states:
```text
UPLOADED
UNDERSTANDING
ADAPTING
READY
INCOMPATIBLE
FAILED
```

User A must never be able to access User B's datasets by manipulating IDs or requests.

## 9. Phase V4-4 — Processing Lifecycle
Preserve:

```text
Login
 ↓
Workspace
 ↓
Upload
 ↓
V3 Understanding
 ↓
V2 Adaptation
 ↓
V1 Processing / ML
 ↓
Active Dataset
 ↓
Analytics / Models / Predictions
```

Only application ownership/state is added; V3/V2/V1 meaning is unchanged.

## 10. Phase V4-5 — Prediction History
Store minimal metadata:
```text
prediction_id
user_id
dataset_id
model_id
created_at
input_summary
prediction_output
```

Do not store unnecessary sensitive information.

## 11. Phase V4-6 — React Authentication UI
Add:
```text
/login
/signup
```

Protect the existing application shell.

Login:
- email
- password
- validation
- loading state
- error state
- successful redirect

Signup:
- email
- password
- confirmation
- validation
- account creation

Use the existing SMOP visual language; do not redesign the product.

## 12. Phase V4-7 — Authenticated Workspace
Retain existing navigation:
```text
Monitor
  Overview
  Analytics
  Geographic Risk

Predict
  Predictions
  Models

Data
  Dataset Lab
  Data Lineage

System
  About
```

Add only:
- user identity
- account menu
- logout
- current workspace/dataset state

## 13. Phase V4-8 — Dynamic/Mock/Fallback Rules
Preserve existing rules:

**Valid user dataset:** dynamic data takes precedence.

**No user dataset:** baseline mock fixture may be used and must be disclosed.

**Incompatible dataset:** explicit diagnostic; never silently switch to mock.

**Runtime failure:** only use the existing controlled fallback behavior.

Authentication must not alter these rules.

## 14. Phase V4-9 — Authorization
Likely public:
```text
GET /api/health
POST /api/auth/register
POST /api/auth/login
```

Likely protected:
```text
GET /api/context
GET /api/analysis
POST /api/predict
POST /api/upload
GET /api/model/info
```

Verify the final classification against actual application requirements before implementation.

## 15. Phase V4-10 — Testing
Authentication:
- registration
- duplicate registration
- password hashing
- valid login
- invalid login
- logout
- current-user

Authorization:
- protected route rejection
- authenticated access
- cross-user dataset isolation
- cross-user history isolation

Regression:
- all existing V1/V2/V3 tests remain green
- all V4 tests green
- frontend tests remain green

## 16. Phase V4-11 — Performance Regression
Authentication must not reintroduce the fixed responsiveness problem.

Verify:
- event loop remains non-blocking
- `/api/upload` retains thread offloading
- analytics remain lazy
- no duplicate requests from auth state
- login does not trigger unnecessary dashboard processing

Benchmark:
```text
Login
Upload
Activation
Analysis
Prediction
Logout
```

## 17. Phase V4-12 — Security Review
Audit:
- password storage
- token/session handling
- secret management
- CORS
- authorization
- dataset ownership
- ID enumeration
- upload validation
- error leakage
- logging
- expiration/logout

No secrets in Git.

## 18. Ponytail Self-Audit
At every stop point ask:
1. What changed?
2. Why?
3. What could it affect?
4. Did V1 change?
5. Did V2 change?
6. Did V3 change?
7. Did dynamic-data precedence remain intact?
8. Did mock leakage occur?
9. Did stale state appear?
10. Did authorization become unsafe?
11. Did performance regress?
12. Did complexity increase without need?

If uncertain, stop and investigate.

## 19. Definition of Done
V4 is complete when:
- registration works
- login works
- logout works
- protected routes work
- datasets have owners
- prediction history has owners
- React handles authenticated state
- existing screens remain functional
- V1/V2/V3 behavior remains unchanged
- mock/dynamic/fallback behavior remains correct
- regression and auth tests pass
- performance regression checks pass
- no secrets are committed
- Git is clean
- a V4 milestone/tag can be created

## 20. Explicitly Out of Scope
Do not implement merely for scope expansion:
- planetary pathogen intelligence
- genomic sequencing
- K-mer pipelines
- AlphaFold/ESMFold
- drug-repurposing screening
- hospital/EHR integrations
- multi-tenant production infrastructure
- cloud-scale distributed processing
- Kubernetes
- distributed ML workers
- enterprise SSO

## 21. Future Roadmap
```text
V1  Core ML & Analytics
 ↓
V2  Dynamic Dataset Adaptation
 ↓
V3  Autonomous Dataset Understanding
 ↓
Performance Remediation
 ↓
V4  Applicationization & Authentication
 ↓
V5  Background Processing / Job Architecture
 ↓
V6  Production Deployment & Scalability
 ↓
Future Research: Novel Pathogen / Genomic Intelligence
```
