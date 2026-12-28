# Trace Technical Design

## Stage

- Stage: `technical design`
- Status: `PASS` (documentation review only)
- Human approval: `APPROVED` for the reconciled technical design
- Next milestone: P1-01, after the project owner initiates it in a fresh session

The project owner approved and froze this design and the implementation scope.
The approval covers the architecture, technology boundaries, eleven milestones,
seven database migrations and local metadata-aware hybrid RAG design.

## Confirmed facts

- Trace is an educational, explainable, auditable cybersecurity investigation
  lab for one developer machine.
- The product is constrained to a modular monolith with one backend and one
  frontend.
- The primary experience is the Investigation Workspace.
- The old ThreatLens repository is a read-only reference, not Trace source.
- The current Trace repository contains Phase 1 CSV/Parquet inspection code,
  focused tests, local manifests, and reports, but no application backend,
  frontend, database, migrations, detection system, RAG system, or copilot.
- Local UNSW-NB15 files are Parquet with 36 columns, including `attack_cat` and
  `label`, without source/destination identity fields.
- Local CICIDS2017 files are headered CSV with 79 columns and a final `Label`
  column. Their headers can contain duplicate names and they do not provide an
  `attack_cat` field in the inspected files.
- The Phase 1 inspector uses PyArrow batch iteration for Parquet, streaming CSV
  reads, SHA-256 checksums, schema inspection, label counts, duplicate counts,
  and deterministic manifests.
- The required model comparison includes Isolation Forest, Random Forest, and
  HistGradientBoostingClassifier.
- The initial LLM provider is Groq with model `openai/gpt-oss-20b`, configured
  through environment variables.
- All response actions must be simulated and require human approval by a second
  person.
- The project owner approved the reconciled design, implementation plan and
  test plan. The local metadata-aware hybrid RAG architecture is approved.
  Implementation has yet to begin.

## Design decisions

### 1. Target modular-monolith architecture

Trace will use one Python/FastAPI backend and one React/TypeScript frontend.
The backend will be a modular monolith with explicit domain boundaries and
service interfaces. Modules communicate through typed contracts and services,
not direct database manipulation from unrelated modules.

The proposed flow is:

```mermaid
flowchart LR
    A[Simulator or Dataset Adapter] --> B[Raw Event]
    B --> C[Ingestion and Normalization]
    C --> D[Feature Windows]
    D --> E[Rule, Anomaly, and Classification Detectors]
    E --> F[Common Findings]
    F --> G[Alerts]
    G --> H[Incident Correlation]
    H --> I[Investigation Workspace]
    I --> J[Evidence-Bounded Copilot Draft]
    J --> K[Authorized Human Submits Proposal]
    K --> L[Different Authorized Human Approves]
    L --> M[Simulated Action and Audit]
```

The application will not introduce microservices, queues, or distributed
storage unless a later approved design demonstrates a concrete limitation that
the modular monolith cannot address.

### 2. Backend module boundaries

The backend will follow the logical boundaries in the master prompt:

| Module | Responsibility | Boundary rule |
|---|---|---|
| `api` | HTTP/WebSocket route adapters and request/response schemas | No detector or persistence logic in routes |
| `auth` | Password hashing, administrator bootstrap, sessions, throttling, roles, resource authorization | Authentication and authorization precede protected routes |
| `core` | Configuration, logging, security helpers, shared policies | No feature-specific business logic |
| `database` | Engine, sessions, base types, migrations integration | Access through repositories/services |
| `ingestion` | Source adapters, normalization, canonical event entities | Raw input is untrusted and retained as provenance |
| `datasets` | Manifests, adapters, preparation, split metadata, evaluation inputs | Does not train models or persist incident events directly |
| `detection` | Rules, anomaly models, classifiers, feature windows, findings | Returns findings; does not create alerts or incidents |
| `models` | Training runs, artifact registry, active-model selection | Records reproducibility and artifact provenance |
| `investigations` | Incident workspace, notes, evidence, hypotheses, timeline | Does not execute response actions |
| `knowledge` | Approved source registry, structure-aware chunks, local embeddings, dense index, FTS5/BM25, hybrid retrieval, citations, evaluation | Mandatory authorization/source/currentness filters; retrieved text is untrusted |
| `copilot` | Context allow-list, redaction, budgets, versioned prompts, provider abstraction, Groq, validation, evaluation | Draft only; no submit, shell, mutation, execution, or approval tools |
| `response` | Proposal contracts, state machine, approvals, simulated execution, audit | Human submission and distinct second-person approval; no real-world side effects |
| `threat_intelligence` | Local indicators and optional enrichment | Enrichment is distinct from observed evidence |
| `simulator` | Safe synthetic event generation and scenario labels | Generates records only; never sends real traffic |
| `websocket` | Authenticated bounded notifications | Sends state-change notifications, not full database dumps |

### 3. Frontend structure

The frontend will use the existing approved stack and a layered structure:

```text
types -> API services -> TanStack Query hooks -> pages/components
                                      \
                                       -> WebSocket live-state store
```

The Investigation Workspace will be the primary route and will compose:

- incident summary and severity;
- timeline and selected evidence;
- detector findings and explanations;
- MITRE/threat-intelligence context;
- investigation notes and hypotheses;
- copilot response sections with citations and uncertainty;
- response recommendation and approval state.

Assigned supporting pages are login/navigation, dashboard, dataset registry,
findings, alerts, incidents, Investigation Workspace, lightweight ML evaluation
(P2-01), and knowledge retrieval inspection (P2-02). Copilot appears in the
workspace (P2-03); live-update status appears in the workspace (P2-04). Other
standalone simulator, detection, threat-intelligence, audit, and user pages are
deferred unless separately approved. TanStack Query owns server state; Zustand
is limited to client/UI state such as bounded live notifications. Existing
auth UI is extended in place, not replaced.

### 4. Dataset and manifest handling

The existing Phase 1 inspection tool remains the read-only boundary for raw
dataset discovery. It produces deterministic per-file and combined manifests
under `data/manifests/` and human-readable reports under
`data/processed/reports/`.

The application dataset design will add explicit persisted metadata for:

- dataset identity and source citation;
- dataset versions and file checksums;
- observed schema and semantic label mapping;
- feature columns and excluded columns;
- preprocessing version;
- split status and split boundaries once created;
- import/inspection provenance.

Raw files remain immutable and outside Git. Dataset inspection is not the same
as importing rows into the event database. A later approved importer may read a
manifest and create normalized events, but it must retain dataset version and
source-row provenance.

### 5. UNSW and CICIDS schema adapters

Each source gets an adapter that preserves the source schema while mapping
available semantics into the common representation.

#### UNSW-NB15 adapter

- Reads the observed 36-column Parquet schema through PyArrow batches.
- Uses `label` and `attack_cat` when present.
- Does not invent `id`, source IP, destination IP, source port, or destination
  port fields.
- Uses a generated stable record key derived from dataset version, file
  checksum, row position, and source partition when an upstream identifier is
  absent.
- Retains all source feature values in source-specific feature payloads.

#### CICIDS2017 adapter

- Reads the observed 79-column headered CSV schema.
- Preserves `Label` as the original source label. Verify its exact semantics
  against observed local dataset facts before defining any derived binary or
  multiclass mapping; do not infer the mapping from the column name.
- The original `attack_cat` field is unavailable. A derived multiclass target
  is distinct: `data/manifests/cicids2017_combined.json` records local `Label`
  values including `BENIGN`, `DDoS`, and `PortScan`. Derived binary/multiclass
  mappings are permitted only for verified local values, with a versioned,
  approved mapping and explicit unknown-value handling. Preserve original labels.
- Records duplicate header names as source-schema warnings and uses stable
  internal disambiguation only in the adapter contract.
- Does not invent source/destination identity fields that are not present.

Both adapters must report unavailable fields explicitly so later detection and
UI code cannot mistake missing network identity for a benign or empty value.

### 6. Common Trace event and feature representation

The canonical domain flow is:

```text
RawEvent -> NormalizedEvent -> FeatureWindow -> Finding
```

`RawEvent` contains source name, dataset version, source file checksum,
source-row reference, raw payload or source feature record, and ingestion
metadata.

`NormalizedEvent` contains:

- stable Trace event ID;
- event time when available and ingestion time;
- source and dataset provenance;
- optional source/destination identity, protocol, service, and state;
- normalized numeric and categorical features;
- original source label and, separately, any explicitly derived binary or
  multiclass target; labels are targets/ground truth only, never predictive
  input features;
- normalization notes and raw-record reference.

Missing source identity is represented as unavailable/null with provenance, not
as a fabricated address or asset.

`FeatureWindow` contains a window ID, dataset/model feature version, ordered
event IDs, window boundaries when timestamps exist, feature vector, and split
role. Predictive features use only information available at prediction time;
labels and later events are excluded. No evaluation exception permits future
information to enter a predictive feature window.

### 7. ML experiment and model registry design

The dataset and model lifecycle will be explicit:

```text
Dataset -> DatasetVersion -> DatasetManifest
DatasetVersion -> FeatureSnapshot -> TrainingRun
TrainingRun -> ModelArtifact -> EvaluationReport
```

`TrainingRun` records dataset version, feature version, split identity,
preprocessing parameters, model parameters, random seeds, training time, and
artifact location. `ModelArtifact` records algorithm, version, feature names,
active status, checksum, and compatibility metadata. `EvaluationReport` records
binary and multiclass results where applicable.

Isolation Forest trains initially on benign training data and scores benign and
attack validation/test data. Random Forest and HistGradientBoostingClassifier
support binary and multiclass tasks. Threshold selection uses validation data;
the final test set remains untouched until model selection is complete.

The registry must keep anomaly score, classification probability, rule
confidence, and analyst confirmation as separate fields and meanings.

P2-01 separates training from inference. Profile dataset versions and preserve
separate UNSW/CICIDS feature contracts. Establish majority-class supervised
and documented benign-only anomaly baselines. Use approved time/source/partition
splits and canonical duplicate-content checks across splits; resolve overlap
before fit. Fit preprocessing and imbalance handling on training data only.
Bound tuning, pre-register selection metrics and tie-breaks, and select models
and thresholds on validation only. Final-test evaluation follows locked selection.

Persist fitted preprocessing and estimator as one versioned, checksummed bundle.
Load only trusted configured artifacts after checksum, schema, feature-version
and algorithm validation. Validate inference inputs and emit common Findings
through existing alert promotion. Separate global importance from individual
prediction explanations and anomaly deviations; these do not establish causation.
Rollback restores the previous verified model or leaves ML inactive if none
exists. Monitor volume, latency, missing features, errors, score distributions
and drift indicators without automatic retraining or activation.

### 8. Finding contracts

Every detector returns a common `Finding` contract and never persists alerts or
correlates incidents.

Required conceptual fields:

```text
detector_type
detector_version
finding_type
title
description
severity
confidence
score
source_ip (optional)
username (optional)
asset_id (optional)
event_ids
feature_explanation
mitre_techniques
recommended_investigation_steps
```

Rule findings explain the rule and threshold. Anomaly findings explain the
score, threshold, and unusual features. Classification findings explain the
predicted class and probability. The system must preserve the detector source
and uncertainty when findings are aggregated.

Every finding records score type and detector version: anomaly score,
classification probability and rule confidence remain distinct from analyst
confirmation. Required features determine applicability; missing features yield
an explicit non-applicability diagnostic, never fabricated observations. One
central severity policy maps detector output. Separate alert promotion applies
versioned deduplication keys/windows and retains evidence and promotion reasons.
P1-04 implements all seven rule contracts; threat-intelligence matching remains
inactive until the P2-04 local provider is available.

### 9. Incident and investigation boundaries

The detection layer emits findings. An alert service deduplicates and stores
findings as alerts. A correlation service groups related alerts into incidents
and records correlation reasons. It must not silently merge detector opinions
or convert an ML score into analyst confirmation.

An investigation belongs to an incident and owns notes, hypotheses, evidence
references, and a merged timeline. Evidence records point to immutable event,
finding, alert, or enrichment records. The investigation workspace reads these
contracts and does not mutate detector results.

### 10. RAG knowledge boundaries

Knowledge ingestion is separate from incident ingestion. A knowledge source
record retains source name, URL/path, publication/update date when available,
document version, chunk ID, and citation text.

The approved design is local metadata-aware hybrid retrieval. Structure-aware
preprocessing/chunking preserves headings, versions, source provenance, trust
levels, checksums and citation IDs. Local embeddings record model/version,
dimensions and preprocessing version. A versioned local dense vector artifact
and SQLite FTS5/BM25 index support independent semantic and keyword baselines.
A unified retrieval service preserves exact identifiers during query processing.
Mandatory authorization, source approval and non-stale version filters apply to
all modes and fallbacks; optional document/context relevance filters only narrow
eligible results. RRF fuses rankings; its scores are not calibrated probabilities.
Bounded top-K and retrieval-specific relevance handling are evaluation-driven.
Reranking is optional only after measured need and human approval.

Validate citation IDs against approved current chunks. Incremental indexing reuses
unchanged content and excludes changed/removed stale versions while retaining
history. Validate source/chunk/vector/FTS consistency before atomic activation.
Rollback/fallback may use a previous verified index only under current source
approval, requester authorization and stale restrictions; otherwise return
insufficient evidence. Evaluate all three retrieval modes and latency. Local
embedding dependencies are assigned to P2-02; no embedding service or dedicated
vector database server is introduced.

```mermaid
flowchart LR
    S[Approved source versions] --> C[Structure-aware chunks and citations]
    C --> D[Local versioned dense index]
    C --> F[SQLite FTS5 BM25]
    Q[Query and mandatory access/source filters] --> D
    Q --> F
    D --> R[RRF and relevance policy]
    F --> R
    R --> V[Validate citations and current eligibility]
    V --> O[References or insufficient evidence]
```

The retriever cannot write incident evidence or response actions.

Incident evidence is assembled separately and passed to the copilot as selected
context. Retrieved general knowledge is labeled as reference knowledge and can
never serve as proof that an incident event occurred.

### 11. Groq copilot boundaries and safety

The copilot has general cyber and incident modes. Its context is limited to the
user question, incident summary, selected evidence, relevant findings,
retrieved knowledge, and allowed read-only results.

The Groq provider and model are configured through environment variables. API
keys are never hardcoded or stored in logs.

The copilot has no shell, network-mutation, evidence-mutation, account, IP
blocking, rule-editing, or approval tools. Structured outputs are validated
before use. The rendered response must distinguish:

```text
Observed evidence
Inferred explanation
Retrieved reference knowledge
Recommended action
Uncertainty
```

Prompt injection in event data or retrieved documents is treated as untrusted
content and cannot override system or developer rules.

The provider abstraction retains initial Groq model `openai/gpt-oss-20b` via
environment configuration. Version prompts and allow-list context separately
for educational and incident modes. Redact sensitive fields and enforce token
budgets before transmission. An authorized user must accept the external Groq
data-transfer disclosure; never transmit raw datasets, credentials, the whole
database or unselected history. Validate structured outputs with Pydantic.
Citation validity means an ID resolves; claim grounding separately asks whether
the supplied passage supports the claim. Validate both evidence references and
knowledge citations. Input/output guardrails enforce uncertainty, insufficient-
evidence fallbacks and unsafe-action refusal. Bounded timeouts, retries and
rate-limit handling fail safely. Log versions, latency, outcomes and redaction
counts without unrestricted content. Use the assigned evaluation cases/runner;
mock tests and separately authorized live Groq evaluations remain distinct.
The copilot drafts only; it cannot submit, execute or approve proposals.

### 12. Response recommendation and approval flow

The response boundary is:

```text
analyst or copilot recommendation
  -> explicit authorized human submission of a response proposal
  -> human review
  -> approval by a different authorized human
  -> simulated execution
  -> result
  -> audit record
```

Recommendations retain reason, supporting evidence, expected effect, risks,
origin, and status. The proposer cannot approve the same action. Simulated
execution produces a result only inside Trace and has no external side effect.

The canonical `backend/app/response/` service separates contracts and approval
enforcement from simulated execution. Backend transitions are PROPOSED to
APPROVED to EXECUTING to EXECUTED, with REJECTED, CANCELLED and FAILED branches
as assigned in P1-05. Approvals bind proposal ID and version. Any proposal change
invalidates all approvals for earlier versions, including approved but unexecuted
ones. Idempotency keys prevent duplicate proposal/execution transitions.
Backend role/resource authorization and proposer/approver separation apply on
every transition. Audit actor, origin, version, evidence, decision and outcome;
execution has no external side effects.

### 13. Database entities and relationships

The initial SQLite design will use SQLAlchemy and Alembic. Proposed entities
are grouped by boundary:

| Entity | Key relationships | Purpose |
|---|---|---|
| `User` | owns audit and approval records | authenticated analyst/admin identity |
| `Dataset` | has versions | logical dataset identity and citation |
| `DatasetVersion` | has manifests/files, feature snapshots, training runs | immutable dataset release |
| `DatasetManifest` | belongs to dataset version | schema, checksum, labels, splits, provenance |
| `FeatureSnapshot` | belongs to dataset version | versioned feature preparation |
| `TrainingRun` | uses dataset version and feature snapshot | reproducible experiment |
| `ModelArtifact` | produced by training run | stored model metadata and activation |
| `EvaluationReport` | belongs to training run/model | metrics and evaluation evidence |
| `SimulationRun` | produces normalized events | safe simulator provenance |
| `NormalizedEvent` | belongs to dataset/simulation source | canonical event evidence |
| `FeatureWindow` | references events and feature snapshot | detector input window |
| `Finding` | references events/windows and detector metadata | common detector output |
| `Alert` | derives from findings and events | analyst-facing detection record |
| `Incident` | groups alerts | correlated investigation unit |
| `Investigation` | belongs to incident | workspace state |
| `InvestigationNote` | belongs to investigation/user | analyst reasoning |
| `Evidence` | belongs to investigation and references records | evidence links |
| `KnowledgeSource`/`KnowledgeChunk` | source has chunks | attributable RAG corpus |
| `ResponseRecommendation` | belongs to incident/investigation | proposed simulated action |
| `ResponseApproval` | belongs to recommendation/user | second-person decision |
| `AuditLog` | records administrative/response actions | accountability |

Relationships must use foreign keys and explicit ownership rules. Raw payloads,
model artifacts, and knowledge source text must not be treated as interchangeable
with incident evidence.

These are conceptual records, not a requirement for one table per concept.
Session persistence belongs to the user and retains expiry/revocation state.
Dataset file/checksum/schema/split metadata belongs to immutable dataset versions;
P1-02 persists registry metadata only. P1-03 persists RawEvent provenance,
NormalizedEvent links and FeatureWindows, plus simulation seed/scenario/status/
counts; simulation ground truth is separate from predictors. Feature snapshots
and training runs reference dataset/feature/split versions. Model registry state
references verified model/preprocessing bundles and previous activation.
Knowledge index-version manifests bind source/chunk, embedding and FTS versions
and active pointer. Response approvals reference user, proposal and exact version.
Foreign keys and ownership checks preserve these links without extra infrastructure.

| Revision | Milestone | Predecessor |
|---|---|---|
| `0001_auth_foundation` | P1-01 | None |
| `0002_dataset_registry` | P1-02 | 0001 |
| `0003_events_features_simulations` | P1-03 | 0002 |
| `0004_findings_alerts` | P1-04 | 0003 |
| `0005_investigations_response` | P1-05 | 0004 |
| `0006_ml_registry` | P2-01 | 0005 |
| `0007_knowledge_registry` | P2-02 | 0006 |

Use the seven-revision chain above; P2-03/P2-04 add no migration in this plan.

### 14. API boundary proposals

These are proposed boundaries, not implemented routes:

| Boundary | Representative operations |
|---|---|
| Auth/users | sign-in, session identity, role-protected user management |
| Datasets | list versions, retrieve manifest, inspect split/feature provenance |
| Events | ingest validated batches, query normalized events, retrieve evidence |
| Findings/detection | run or inspect detector results and finding explanations |
| Alerts/incidents | list/detail, correlate, assign, update lifecycle |
| Investigations | open workspace, notes, evidence, hypotheses, timeline |
| Models | training-run metadata, artifacts, active model, evaluation reports |
| Knowledge | source/chunk ingestion status and read-only search with citations |
| Copilot | general question and incident-context explanation/recommendation |
| Response | propose, approve/reject, simulate, retrieve audit history |
| Live updates | authenticated bounded WebSocket notifications |

Routes validate input, authorize the current user, call a service, and return a
schema. Services own business rules and repositories own persistence. Copilot
and retrieval routes never expose unrestricted database contents.

P1-01 provides local CLI administrator bootstrap with an interactive password,
no default credentials and no replacement of an existing administrator. Protected
user creation provisions a second authorized user. Login/logout/current-user and
administrator revocation use persisted sessions with idle/absolute expiration,
password hashing, HttpOnly/SameSite cookies, Secure in production, CSRF/Origin
checks and throttling. Implement auth before exposing any protected route.

Event/simulation APIs enforce bounded records-only ingestion and resource access.
Inference validates source feature schemas and routes output through common
Findings. Retrieval inspection exposes authorized mode/filter/citation diagnostics.
Response submission is human-only; neither retrieval nor copilot can call mutating
response operations. Every feature route checks role and resource authorization.

### 15. Testing and evaluation strategy

Testing is layered:

- unit tests for normalization, adapters, feature extraction, detectors,
  findings, correlation, safety policies, and structured output validation;
- API tests for authentication, authorization, validation, pagination, and
  state transitions;
- database/migration tests for constraints and relationship ownership;
- ML tests for split integrity, preprocessing fit, leakage prevention,
  deterministic seeds, metric calculations, and artifact metadata;
- RAG tests for retrieval relevance, source citations, evidence/knowledge
  separation, and prompt-injection handling;
- copilot tests for schema validity, grounding, uncertainty, and unsafe-action
  refusal;
- frontend tests for Investigation Workspace rendering, evidence labels,
  approval states, accessibility, and session handling;
- end-to-end tests for simulated event through investigation and approved
  simulated response.

Focused tests run before broad tests. Test results and unavailable commands are
recorded in `artifacts/test-results.md`; no result is called PASS unless the
command actually ran.

Responsibilities remain separate: software unit/integration/API/database/frontend
checks; dataset provenance, schema and byte-preservation validation; ML leakage,
actual training/evaluation, artifact trust and inference checks; semantic/keyword/
hybrid RAG ranking, citation, stale-index and latency evaluation; copilot claim
grounding, hallucinations, schema, uncertainty and guardrail evaluation; security
regressions; performance/resource measurements; and deterministic end-to-end
simulation through investigation, human submission/approval and simulated audit.

`artifacts/test-plan.md` is approved and governs verification commands and
measurable thresholds. Mocked provider tests never establish live model quality. Live Groq
runs require separate authorization and data-transfer consent. Record executed
evidence in test/evaluation artifacts; no dry-run or assumed metric is a pass.

### 16. Old ThreatLens reuse decisions

| Old component | Decision | Rationale |
|---|---|---|
| Modular FastAPI/React separation | Rewrite with the same behavior | The boundary fits Trace, but Trace has a new investigation-first design |
| Authentication, roles, Argon2, cookie/JWT, origin checks, throttling | Reuse directly where compatible | Existing security patterns are valuable and already tested in the reference |
| Normalization behavior | Rewrite with the same behavior | Preserve aliasing, UTC handling, sanitization, limits, and notes under Trace contracts |
| Batch ingestion | Rewrite with the same behavior | Preserve validation and transaction boundaries while adding dataset provenance |
| Simulator scenarios | Rewrite with the same behavior | Reuse safe educational scenarios and labels |
| Rule abstractions and seven rules | Rewrite with the same behavior | Adapt outputs to the common Trace `Finding` contract |
| Isolation Forest features/model/evaluation | Rewrite with the same behavior | Reuse correct learning ideas while adding Trace registry and required comparisons |
| Alerts, incidents, investigations, evidence | Rewrite with the same behavior | Preserve useful domain behavior with explicit finding and approval boundaries |
| Response workflow | Replace with the approved design | Canonical response service, human submission, version-bound approvals and idempotent simulated execution |
| Threat-intelligence/MITRE provider concepts | Rewrite with the same behavior | Preserve local/external provider separation and evidence/enrichment distinction |
| WebSocket bounded notification pattern | Reuse directly where compatible | Fits single-instance live updates and frontend query invalidation |
| Frontend API/query/live-state patterns | Rewrite with the same behavior | Preserve patterns but reorganize around Investigation Workspace |
| Old database schema | Replace with a new design | Trace needs explicit dataset, feature, run, artifact, finding, and knowledge entities |
| Old AI assistant | Replace with a new design | Trace requires Groq, RAG citations, strict context boundaries, and validated output |
| Old dataset reader | Replace with the current Trace inspection/adapters | Actual local files are UNSW Parquet and CICIDS CSV with different schemas |
| Old roadmap and architecture status text | Do not carry forward | Reference documentation contains stale and contradictory status claims |
| Old fictional threat-indicator data | Do not carry forward as production evidence | It may be used only as clearly labeled demonstration enrichment if later approved |

### 17. Security, privacy, and data-integrity risks

- Treat event fields, dataset values, retrieved documents, and LLM output as
  untrusted input.
- Enforce backend authorization; frontend route guards are not security.
- Keep secrets in environment configuration and redact them from logs.
- Preserve raw records and provenance; never silently clean or overwrite them.
- Prevent prompt injection from retrieved knowledge or incident content.
- Prevent LLM self-approval and all real-world response side effects.
- Validate structured model output before persistence or rendering.
- Prevent data leakage through train/test contamination and feature
  preprocessing fit.
- Keep evidence immutable or append-only from the investigation perspective.
- Audit administrative, model, copilot recommendation, approval, and simulated
  response actions.
- Respect SQLite single-writer limitations and keep retention bounded for local
  event data.
- Make absent network identity explicit rather than inventing or inferring it
  as observed fact.

Enforce session expiry/revocation, cookie security, CSRF/Origin validation,
authentication throttling and resource authorization. Redact before external
provider transmission and require approved consent. Trust checks apply to model
bundles, not checksum equality alone. Validate dense/FTS/source consistency before
atomic activation and recheck current permissions for fallback retrieval. Enforce
version-bound response approvals and idempotency in the backend; preserve audit
history when disabling unsafe functionality.

### 18. Migration sequence from the current Phase 1 foundation

The approved implementation plan is the authority for exact files and commands.
Its existing eleven milestones are preserved:

| Milestone | Responsibility |
|---|---|
| P1-01 | Foundation, database bootstrap, authentication and authorization |
| P1-02 | Dataset registry, profiling and source adapters |
| P1-03 | Deterministic simulator, event normalization and feature windows |
| P1-04 | Findings, approved rule detectors and alert promotion |
| P1-05 | Incidents, investigations and canonical response workflow |
| P1-06 | Frontend shell, authentication, navigation and Investigation Workspace |
| P2-01 | Leakage-aware ML lifecycle and model registry |
| P2-02 | Local metadata-aware hybrid RAG |
| P2-03 | Groq copilot, grounding and safety controls |
| P2-04 | Live updates and optional threat-intelligence enrichment |
| P2-05 | Integration, documentation, reproducibility, review and validation |

P1 establishes the core cybersecurity vertical slice before P2. The TI match
rule stays inactive until its P2-04 provider is available. Preserve every human
approval gate. Ponytail governs minimal implementation; Unslop cleanup follows
implementation and precedes final review, with accepted changes retested.

## Assumptions

- Existing manifests/reports supply observed local dataset facts; raw data stays
  immutable and source feature contracts remain separate.
- Local embeddings and hybrid retrieval are approved; the exact embedding model
  and version remain a configuration/dependency selection for P2-02.
- SQLite and a local dense artifact remain sufficient for the curated initial
  corpus; evaluate resource limits before any proposed architecture change.
- External TI remains optional. Supporting frontend pages are limited to assigned
  milestones; unassigned pages remain deferred.

## Unresolved human decisions

- Approve dataset-specific feature selections, split/duplicate policies and
  versioned target mappings based on the verified local labels.
- Approve simulator scenarios/expected observations and allowed simulated response
  types and proposal-version policy details.
- Select the local embedding model/version and curated document versions, trust
  levels and frozen evaluation questions.
- Approve dataset-specific operational ML thresholds and benchmark resource
  budgets before the applicable runs. Authorize any live Groq evaluation and
  its data-transfer scope separately.
- Approve optional reranking only if evaluation demonstrates need.

## Approval gate

The reconciled design, implementation plan and test plan are approved and frozen.
Any additional feature, framework, dependency, infrastructure or architectural
change requires explicit human approval.

Planning is closed. The project owner will initiate P1-01 in a fresh session.
The approved test plan governs executable verification. All later stage and
milestone approval gates continue to apply.

TECHNICAL DESIGN STATUS: APPROVED
