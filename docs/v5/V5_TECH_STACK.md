# SMOP V5 — Technology Stack Specification

**Document Reference:** `docs/v5/V5_TECH_STACK.md`  
**Author:** Antigravity & Claude Code  
**Date:** October 1, 2026  
**Status:** FROZEN & COMPLIANT WITH ZERO-CLOUD INVARIANT  

---

## 1. Operating Environment & Hardware Profile

* **Host Operating System:** Windows 10/11 x64, Linux (Ubuntu 22.04+), macOS (ARM64/x86_64)
* **Target Hardware Footprint:** Standard district public health workstation (4-core CPU, 8 GB RAM, standard SSD)
* **Cloud Cost Policy:** **$0.00 / Zero External Paid Infrastructure**
* **Network Requirement:** 100% Offline-capable / Local Area Network deployment

---

## 2. Backend Technology Stack

| Layer / Role | Technology | Version | Justification & Architectural Boundary |
| :--- | :--- | :--- | :--- |
| **Runtime** | Python | 3.14.6 / 3.11+ | High-performance CPython with modern typing and `datetime.UTC`. |
| **Gateway & REST API** | FastAPI | 0.115+ | Non-blocking asynchronous web gateway with automatic OpenAPI documentation. |
| **ASGI Server** | Uvicorn | 0.41.0 | Fast, standard ASGI web server. |
| **Data Persistence** | SQLite via SQLAlchemy | 2.0+ | Serverless, zero-maintenance local relational database. |
| **Password Hashing** | Argon2 via `pwdlib` | 0.2+ | Modern, memory-hard cryptographic password hashing. |
| **Session Security** | PyJWT | 2.9+ | Cryptographically signed HS256 tokens with standard expiration. |
| **Concurrency & Workers**| Python Standard Library | Built-in | `concurrent.futures.ThreadPoolExecutor(max_workers=2)` for background task queue. |
| **Tabular Computing** | Pandas | 2.2+ | In-memory dataframe manipulation and timeseries indexing. |
| **Scientific Math** | NumPy | 2.1+ | Array vectorization and numerical statistics (with zero-variance correlation guards). |
| **Machine Learning** | Scikit-Learn | 1.5+ | LinearRegression, RandomForestRegressor, StandardScaler, SimpleImputer. |
| **Model Persistence** | Joblib | 1.4+ | Fast serialization of trained Scikit-Learn pipelines. |
| **Test Framework** | Pytest | 9.0+ | Comprehensive test runner with `anyio` async fixture support. |

---

## 3. Frontend Technology Stack

| Layer / Role | Technology | Version | Justification & Architectural Boundary |
| :--- | :--- | :--- | :--- |
| **UI Framework** | React | 18.3.1 | Primary component architecture with declarative hooks. |
| **Language** | TypeScript | 5.5.3 | Strict end-to-end type contracts matching FastAPI backend schemas. |
| **Build Tooling** | Vite | 5.4.2 | Sub-second Hot Module Replacement (HMR) and optimized tree-shaken bundling. |
| **Styling Engine** | Tailwind CSS | 3.4.1 | Utility-first CSS adhering to Design Doc V2 dark aesthetic. |
| **Component Icons** | Lucide React | 0.441+ | Clean, lightweight SVG iconography. |
| **Interactive Graphics**| HTML5 Canvas / SVG | Native | GPU-accelerated 60 FPS interactive pathogen particle visualization (zero external 3D libraries). |
| **Client Test Runner**| Vitest | 5.0+ | Fast in-memory unit testing for API clients, auth contexts, and precedence contracts. |

---

## 4. Explicitly Disallowed / Purged Technologies

To protect the project from unnecessary bloat, security vulnerabilities, and deployment complexity, the following are **strictly forbidden** in V5:

1. **No External Distributed Brokers:** Celery, Redis, RabbitMQ, Kafka. (Standard library `ThreadPoolExecutor` with SQLite task state is completely sufficient).
2. **No Heavy Molecular/Genomics Engines:** PyTorch, BioPython, OpenFold, RDKit, AlphaFold. (Requires multi-gigabyte GPU clusters; unachievable on district laptops).
3. **No Heavy External PDF Compilers:** WeasyPrint, wkhtmltopdf, Puppeteer. (Uses browser native `@media print` CSS engine).
4. **No Container Orchestrators:** Kubernetes, Docker Swarm, Nomad. (Single standalone executable/service footprint).
5. **No Cloud-Lock Services:** AWS S3, Google Cloud Run, Azure Blob, Firebase. (Local disk storage under `data/uploads/` is authoritative).
