# SMOP V6 — Conceptual System Design (`DESIGN_v6.md`)

**Document Type:** Conceptual Architecture & Governance Design (Version 6 — No Code)  
**Project:** Collaborative Multi-Lab Infectious Disease Early-Warning Platform  
**Status:** Conceptual Draft for Review — Interoperability Endpoint Kept Abstract  
**Epistemic Labels Used:** `[ESTABLISHED FACT]`, `[ASSUMPTION]`, `[ESTIMATE]`

---

## 1. High-Level Architecture in Plain Language

Think of the platform like a **regional weather-forecasting network built out of independent local weather stations**—except each "station" is a participating laboratory that strictly controls what it chooses to broadcast.

### How the Pieces Fit Together
Instead of forcing every laboratory to abandon its existing software and use one monolithic database, the platform sits **above** laboratories as a lightweight collaborative hub with five plain-language layers:

```
┌─────────────────────────────────────────────────────────────────────────┐
│  PARTICIPATING LABORATORIES (Independent, Private Internal Systems)     │
│  [Lab A: LIMS / Excel]   [Lab B: Hospital LIS]   [Lab C: Sequencing]    │
│           │                       │                       │             │
│    (Local PII Stripping & Selective Consent Filter — INSIDE THE LAB)    │
└───────────┼───────────────────────┼───────────────────────┼─────────────┘
            ▼                       ▼                       ▼
┌─────────────────────────────────────────────────────────────────────────┐
│  1. ABSTRACT INTEROPERABILITY LAYER (The Gateway / Hook)                │
│     • Single well-defined entry point for external lab systems          │
│     • Authenticates the lab, checks schema, blocks any accidental PII   │
│     • Translates incoming lab dialects into one canonical signal format │
└───────────────────────────────────┬─────────────────────────────────────┘
                                    ▼
┌─────────────────────────────────────────────────────────────────────────┐
│  2. CONSENT, GOVERNANCE & LEDGER LAYER                                  │
│     • Enforces each lab's chosen visibility tier (Private / Peer / Open)│
│     • Records provenance (which lab, when, version, consent tag)        │
│     • Maintains immutable audit logs of who viewed or commented         │
└───────────────────────────────────┬─────────────────────────────────────┘
                                    ▼
┌─────────────────────────────────────────────────────────────────────────┐
│  3. COLLABORATIVE REVIEW & PEER-FEEDBACK LAYER                          │
│     • Lets authorized labs & epidemiologists inspect shared signals     │
│     • Structured feedback (corroboration, assay-artifact flags, notes)  │
└───────────────────────────────────┬─────────────────────────────────────┘
                                    ▼
┌─────────────────────────────────────────────────────────────────────────┐
│  4. PROBABILISTIC SURVEILLANCE & RISK ENGINE (Builds on SMOP V1–V5)     │
│     • Combines multi-lab signals + environmental/baseline priors        │
│     • Computes empirical growth velocity (Rt) & probabilistic risk bands│
│     • Explicitly reports confidence intervals and data gaps             │
└───────────────────────────────────┬─────────────────────────────────────┘
                                    ▼
┌─────────────────────────────────────────────────────────────────────────┐
│  5. DECISION-SUPPORT CONSOLE                                            │
│     • Regional risk dashboards, uncertainty bands, peer-review feeds,   │
│       and printable epidemiological bulletins                           │
└─────────────────────────────────────────────────────────────────────────┘
```

### Continuity with Existing SMOP (V1–V5)
In plain terms, SMOP V1–V5 already proved how to take messy tabular files, normalize schemas and units, run supervised ML models, isolate workspaces per user, and compute empirical $R_t$ `[ESTABLISHED FACT]`. **Version 6** does not discard that engine; it adds the **Interoperability Layer**, **Selective Data-Sharing Governance**, **Cross-Lab Peer Review**, and **Probabilistic Uncertainty Framing** on top of it `[ASSUMPTION]`.

---

## 2. Data-Sharing Model: Privacy, Consent, and Governance

A collaborative health platform only survives if participating laboratories feel **safe** sharing early, imperfect signals `[ESTABLISHED FACT]`. Therefore, sharing is **opt-in, selective, and revocable**.

### What Stays Strictly Private (Never Leaves the Lab)
* Patient names, national IDs, phone numbers, street addresses, or exact dates of birth.
* Raw clinical charts, physician notes, and hospital admission records.
* Internal sample barcode IDs that can be traced back to an individual patient.
* Unreleased proprietary assay protocols or raw multi-gigabyte sequencing reads (unless a lab separately chooses to deposit them in GISAID/GenBank and share only the public accession ID).

### What Labs May Choose to Share (Minimal Surveillance Signal)
Each lab selectively publishes a lightweight **Surveillance Signal Packet** containing only the fields it authorizes:
* **Pathogen & Variant/Lineage (Optional):** e.g., `Dengue (DENV-2)`, `SARS-CoV-2 (JN.1)`, or `Unclassified respiratory cluster` (acknowledging that routine labs often know the pathogen or syndrome before any variant sequencing exists `[ESTABLISHED FACT]`).
* **Coarse Geography:** District, municipality, or postal-prefix level—never street-level coordinates.
* **Time Window:** Reporting date or epidemiological week, plus a flag indicating whether counts include backlogged samples.
* **Aggregated Counts & Denominators:** Positive detections, total tests performed (if shared, enabling positivity rate), and sample type (e.g., clinical swab vs. wastewater).
* **Confidence / Verification Status:** e.g., `Preliminary / Unconfirmed`, `Lab-Confirmed`, or `Sequencing-Verified`.

### Three-Tier Consent & Visibility Model
Every shared packet carries an explicit **Consent Tier** chosen by the originating lab:
1. **Tier 1 — Private Workspace (Lab-Only):** Data is analyzed for the lab's own internal forecasting and anomaly detection; zero visibility to other institutions.
2. **Tier 2 — Trusted Peer Circle (Consortium Review):** Visible only to pre-approved partner labs and designated epidemiologists for early peer review, corroboration, and feedback. Not publicly downloadable or republishable without explicit permission.
3. **Tier 3 — Public Health / Open Alert:** Aggregated regional risk summaries and confirmed trends shared broadly with public health authorities and researchers, with mandatory attribution to contributing labs.

### Governance Principles
* **Data Ownership:** The originating laboratory retains 100% ownership of its contributed signals and can retract, correct, or downgrade a signal's visibility tier at any time (with retractions logged transparently so downstream forecasts update cleanly).
* **Mandatory Attribution & Anti-Scooping:** Any exported bulletin or analytical summary must credit contributing laboratories (similar in spirit to GISAID's attribution model `[ESTABLISHED FACT]`), unless a lab explicitly opts for anonymous aggregation.
* **Structured Peer Feedback (Not Unmoderated Chat):** Reviewers can attach typed feedback tags—such as *Corroborated Nearby*, *Potential Assay Artifact*, *Reporting Backlog*, or *Request Confirmatory Testing*—which the originating lab is notified of immediately.

---

## 3. Interoperability Approach and Relevant Standards

### The Abstract Interoperability Layer (Gateway / Hook)
Because laboratories already run diverse LIMS platforms, hospital databases, and spreadsheet workflows, the platform defines an **abstract interoperability boundary**—a single, standardized integration hook—rather than building custom one-off code for every lab's internal software.

**Conceptually, what this abstract gateway does (without prescribing implementation):**
1. **Mutual Verification & Handshake:** Verifies *which* registered laboratory is connecting and whether its credentials authorize pushing data to the requested consent tier.
2. **Edge Privacy Gate (Zero-PII Enforcement):** Inspects incoming payloads at the boundary and **hard-rejects** anything that looks like patient-level identifiers (names, phone numbers, personal IDs, exact birthdates, or small-cell counts below a privacy threshold such as $k < 5$ in Tier 2/3) *before* data ever reaches storage.
3. **Dialect Translation (Schema & Unit Normalization):** Maps incoming standard healthcare formats or structured lab feeds into the platform's single canonical surveillance model—building conceptually on SMOP's existing V2/V3 semantic mapping and unit normalization approach `[ESTABLISHED FACT]`.
4. **Provenance Stamping & Idempotency:** Stamps every accepted packet with an immutable lab identifier, timestamp, schema version, and checksum, preventing duplicate counting if a lab's system retries a transmission.
5. **Bidirectional Feedback Hook:** Allows a lab's system (or staff) to receive confirmation receipts, validation errors, peer-review notifications, and updated regional risk estimates back through the same boundary.

### Relevant Healthcare & Public Health Standards
To avoid inventing a proprietary dead-end format, the conceptual gateway aligns with established international standards `[ESTABLISHED FACT]`:
* **HL7 FHIR (Fast Healthcare Interoperability Resources):** Modern web-friendly healthcare exchange standard; conceptually relevant resources include `Observation` (lab test results), `MeasureReport` (aggregated counts/denominators), `Location`, and `Organization` `[ESTABLISHED FACT]`.
* **HL7 v2 (ORU^R01):** Legacy messaging standard still used by a large share of existing clinical LIMS installations worldwide; an external adapter can translate HL7 v2 feeds into aggregated gateway payloads `[ESTABLISHED FACT]`.
* **LOINC (Logical Observation Identifiers Names and Codes):** Standardizes *what* test was performed (e.g., distinguishing Dengue NS1 antigen vs. RT-PCR) `[ESTABLISHED FACT]`.
* **SNOMED CT & ICD-11:** Standardizes pathogen, organism, and clinical syndrome terminology so two labs calling the same pathogen by different local strings map cleanly `[ESTABLISHED FACT]`.
* **ISO 8601 & ISO 3166 / GeoJSON:** Standardizes timestamps, epidemiological weeks, and coarse geographic boundaries `[ESTABLISHED FACT]`.
* **Pango / Nextclade Nomenclature:** Standardizes viral lineage/variant naming when sequencing data is available `[ESTABLISHED FACT]`.

---

## 4. Privacy, Security, and Data-Ownership Considerations

> **Why This Section Is Critical:** Adding an interoperability layer that connects external laboratory systems dramatically expands the security threat surface compared to a standalone local tool `[ESTABLISHED FACT]`. The security concerns raised during design must be treated as **first-class architectural constraints**, not afterthoughts.

### Threat Model Specific to the Interoperability Layer

| Threat / Security Concern | Why It Matters Here | Conceptual Safeguard |
| :--- | :--- | :--- |
| **1. Accidental PII / PHI Leakage** | A misconfigured lab script might accidentally export patient names or MRNs through the gateway. | **Defense in depth:** (a) De-identification happens *inside* the lab before transmission; (b) the interoperability gateway enforces a strict allow-list schema and rejects unexpected fields or PII patterns; (c) minimum cell-suppression thresholds (e.g., suppress counts $< 5$ in shared tiers) prevent small-population re-identification `[ESTABLISHED FACT]`. |
| **2. Unauthorized Access & Spoofed Labs** | An attacker impersonating a legitimate lab could inject fake outbreak signals to trigger public panic or market disruption. | Strong per-laboratory cryptographic identity (e.g., short-lived signed credentials or mutual authentication), strict role-based access control (RBAC), and anomaly checks on sudden abnormal submission volumes `[ESTABLISHED FACT]`. |
| **3. Data Poisoning & Malicious Payloads** | Compromised or buggy lab connectors could send corrupted schemas, oversized payloads, or fabricated surges that distort forecasts. | Strict payload size caps, schema validation before parsing, quarantine of unverified sudden spikes until peer-corroborated, and full provenance tracking so any poisoned source can be isolated and rolled back without corrupting other labs' data `[ASSUMPTION]`. |
| **4. Cross-Tenant Data Leakage** | Tier 1 (Private) or Tier 2 (Consortium) signals from Lab A must never leak into Lab B's dashboard or model outputs. | Strict tenant isolation at both storage and query boundaries, plus **privacy-safe aggregation**: if a regional forecast blends signals from multiple labs, it must not allow a rival lab to reverse-engineer another lab's private counts `[ESTABLISHED FACT]`. |
| **5. Man-in-the-Middle & Storage Compromise** | Surveillance data in transit or at rest could be intercepted or tampered with. | Mandatory end-to-end encryption in transit (TLS 1.3), encryption at rest for stored records, cryptographic integrity hashes on every ingested packet, and immutable audit trails `[ESTABLISHED FACT]`. |
| **6. Legal & Regulatory Non-Compliance** | Health data is heavily regulated (e.g., India's DPDP Act 2023, HIPAA in the US, GDPR in the EU) `[ESTABLISHED FACT]`. | **Data minimization by design:** By refusing patient-level PII altogether and operating solely on consented, aggregated, de-identified surveillance signals, regulatory exposure is sharply reduced—though institutional Data Use Agreements (DUAs) remain mandatory for any real-world deployment `[ESTABLISHED FACT]`. |

---

## 5. Conceptual Prediction & Risk Scoring — and Its Limitations

### How Probabilistic Risk Scoring Works (The Weather-Forecasting Analogy)
Just as a weather forecast says *"65% chance of heavy rain in District X over the next 72 hours (expected range: 30–60 mm)"* rather than *"exactly 42 mm will fall,"* the platform produces **probabilistic outbreak risk assessments** `[ASSUMPTION]`:

1. **Multi-Signal Fusion:** Combines four complementary streams:
   * *Multi-lab incidence & test positivity:* Rising positivity across **two or more independent labs** in adjacent regions carries far higher weight than a single-lab spike (which might be a local batch upload or testing campaign).
   * *Empirical transmission velocity:* Rolling growth rate ($r$), effective reproduction number ($R_t$), and doubling time ($T_d$), adjusted for actual calendar intervals and known reporting lags.
   * *Environmental & seasonal context:* Weather and climate co-factors (temperature, rainfall, humidity) for climate-sensitive pathogens (e.g., Dengue, Malaria, Cholera).
   * *Peer-review confidence modifiers:* Signals corroborated by peer epidemiologists retain full weight; signals flagged as "suspected backlog" or "assay artifact" have their uncertainty widened rather than silently deleted.
2. **Probabilistic Risk Output:** Instead of a single misleading number, the system outputs:
   * **Risk Probability Tier:** e.g., Low (<20%), Elevated (20–50%), High (50–80%), Critical (>80%) probability of exceeding the regional baseline threshold within the next 7–14 days.
   * **Uncertainty Band (Prediction Interval):** A lower, median, and upper bound (e.g., 10th–50th–90th percentiles) that visibly widens when fewer labs are reporting or denominators are missing.
   * **Explainable Drivers:** Plain-language attribution explaining *why* risk rose (e.g., *"Driven by 3-lab positivity increase in Region B and Rt = 1.42; confidence moderate due to missing test denominators from Lab C"*).

### Honest Limitations (What the Model Cannot Do)
1. **Garbage In, Garbage Out (Reporting Bias):** If communities are not seeking tests, or labs are not reporting negative test denominators, the platform cannot distinguish a silent outbreak from low transmission `[ESTABLISHED FACT]`.
2. **No Biological Magic for Novel Pathogens ("Disease X"):** For a truly brand-new pathogen, historical baseline $R_0$, serial interval, and climate sensitivity are **unknown** `[ESTABLISHED FACT]`. Early forecasts must rely on broad generic priors and therefore carry wide uncertainty bands until field epidemiology supplies real parameters `[ESTABLISHED FACT]`.
3. **Behavioral & Policy Feedback Loops:** Unlike the weather, **people react to forecasts** `[ESTABLISHED FACT]`. If a high-risk warning triggers lockdowns, vector control, or mask mandates, actual cases will drop below the forecast—which means a "wrong" high-risk forecast may actually represent a successful public health intervention `[ESTABLISHED FACT]`.
4. **Correlation Is Not Causation:** Environmental correlations (e.g., rainfall correlating with Dengue) can break down during unseasonal events, urban infrastructure changes, or novel strain introductions `[ESTABLISHED FACT]`.
5. **Advisory Role Only:** Outputs are strictly **decision-support indicators** for trained public health professionals—never automated triggers for clinical treatment or legal public health orders `[ESTABLISHED FACT]`.
