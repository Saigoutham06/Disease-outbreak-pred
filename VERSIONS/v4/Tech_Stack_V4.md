# SMOP V4 — Technology Stack

## Purpose
V1, V2, and V3 are the completed intelligence-engine milestones. V4 adds an application layer around them: identity, authentication, protected workspace, dataset ownership, and history.

## Version Boundary
- **V1:** Core ML, preprocessing, feature engineering, training, evaluation, inference, analytics.
- **V2:** Dynamic dataset adaptation, deterministic semantic mapping, normalization, compatibility, lineage.
- **V3:** Autonomous dataset understanding: semantic, temporal, spatial, unit, capability, and model-readiness reasoning.
- **V4:** Applicationization, authentication, protected workspace, ownership, and application history.

## Architecture

```text
React + Tailwind
      ↓ HTTPS / JSON
FastAPI + Uvicorn
      ↓
Authentication / Application Layer
      ↓
V3 Dataset Understanding
      ↓
V2 Dynamic Adaptation
      ↓
V1 ML + Analytics + Inference
      ↓
Application Data Layer
```

## Frontend
### React
- Application UI
- Login/signup
- Protected routes
- Dataset workspace
- Analytics, models, predictions
- API state management

### Tailwind CSS
- Responsive styling
- Existing SMOP dark analytical design system
- Authentication and workspace layouts

### Existing visualization stack
Retain the current chart/map libraries. Visualization must consume API data rather than hardcoded business values.

**Frontend must never perform ML, duplicate gateway logic, or silently substitute mock data.**

## API Gateway
### FastAPI
- Authentication endpoints
- Protected application routes
- Dataset upload
- Context/lineage/analysis/model/prediction routes

### Uvicorn
- ASGI runtime

### Responsiveness invariant
Keep synchronous V3/V2/V1 activation work off the FastAPI event loop. Preserve the existing `asyncio.to_thread` approach unless measurement proves a safer alternative.

## Authentication
Recommended initial stack:
- `pwdlib` with Argon2 password hashing
- JWT access tokens, or secure HttpOnly-cookie sessions if the existing architecture supports them cleanly

Required capabilities:
- register
- login
- logout
- current-user endpoint
- protected routes
- token/session expiry
- user isolation

Passwords must never be stored in plaintext.

## Application Database
### SQLite initially
Suitable for the academic/local application phase.

Suggested entities:
- `users`
- `datasets`
- `processing_runs`
- `prediction_runs`
- optional `dataset_versions`

### SQLAlchemy
Use as the persistence abstraction if an ORM is introduced.

The application DB stores ownership and application metadata; it does not replace the V1/V2/V3 analytical pipeline.

## Dataset Storage
Track:
- owner/user ID
- original filename
- file type
- file size
- dataset hash
- upload timestamp
- processing status
- active/inactive state

Original uploaded files remain immutable.

## Intelligence Engine
### V3
- schema profiling
- semantic understanding
- temporal reasoning
- spatial reasoning
- unit reasoning
- relationship discovery
- target/feature candidate analysis
- capability discovery
- model-readiness analysis

**Frozen during V4.**

### V2
- deterministic semantic mapping
- type/unit normalization
- compatibility checking
- canonical representation
- lineage

**Frozen during V4.**

### V1
- preprocessing
- feature engineering
- model training/evaluation
- model selection
- model persistence
- inference
- analytics

**Frozen during V4 except for proven compatibility defects.**

## Machine Learning
### Scikit-learn
Current candidate models include Linear Regression and Random Forest.

### Joblib
Model serialization and persistence.

**Performance rule:** Do not force `n_jobs=-1`. Existing benchmarks found single-core Random Forest faster for the project's small tabular workloads.

## Data Processing
- **Pandas:** ingestion, cleaning, feature engineering, temporal analysis, aggregation.
- **NumPy:** numerical operations and model preparation.

## Existing API Contract
Preserve existing routes unless a change is explicitly justified:

```text
GET  /api/health
GET  /api/context
GET  /api/analysis
POST /api/predict
POST /api/upload
GET  /api/model/info
```

V4 may add:

```text
POST /api/auth/register
POST /api/auth/login
POST /api/auth/logout
GET  /api/auth/me
```

## Security Baseline
- password hashing
- authorization checks
- user-owned dataset isolation
- input validation
- upload size/type validation
- safe filenames
- environment-based secrets
- no credentials/tokens in logs
- restricted CORS
- controlled error responses

## Testing
### Backend
- pytest
- auth tests
- authorization tests
- ownership tests
- API contract tests
- V1/V2/V3 regression tests

### Frontend
Add tests for login, signup, logout, protected routes, invalid/expired auth, and authenticated API requests.

## Development
```text
Python 3.x
FastAPI
Uvicorn
React
Vite
Tailwind CSS
SQLite
Git
```

## Explicitly Out of Scope for V4
- Kubernetes
- microservices
- Redis/Celery/distributed workers
- enterprise SSO
- multi-region deployment
- paid cloud infrastructure
- hospital/EHR integrations
- genomic sequencing pipelines
- AlphaFold/ESMFold integration
- virtual drug screening
- operational Disease X claims

These remain future research/deployment directions.

## Architectural Principle

V4 is an **application shell around the completed intelligence engine**:

```text
React
  ↓
FastAPI
  ↓
Authentication / Application Layer
  ↓
V3
  ↓
V2
  ↓
V1
```
