# Trace Implementation Plan

## Stage

- Stage: `implementation plan`
- Status: `PASS`
- Human approval: `APPROVED`
- Next milestone: P1-01, after the project owner initiates it in a fresh session

This plan is a revised implementation sequence. It does not implement code,
create the test plan, alter raw datasets, regenerate manifests/reports, or
modify existing tests.

## Constraints and implementation discipline

- Keep Trace a modular monolith on one developer machine.
- Preserve the approved intent and technical design unless a change is called
  out below as requiring human approval.
- Do not modify raw datasets or silently change dataset meaning.
- Never train, tune, or select thresholds on the final test set.
- Never expose secrets in source, fixtures, logs, API responses, or artifacts.
- The copilot remains read-only and has no execution, mutation, or approval
  tools.
- All response actions remain simulated and require backend-enforced,
  second-person approval.
- Use Ponytail full mode during implementation: smallest complete change,
  existing patterns, minimal dependencies, preserved validation/security/error
  handling/accessibility/tests, and no unapproved scope expansion.
- Use Graphify when available for useful architecture or flow visuals;
  otherwise use Mermaid or Markdown. Graphify is not a required dependency.
- Use Unslop only after implementation and before final review. Every accepted
  cleanup must be tested, and Unslop must not alter evaluation results.
- Stop at every human approval gate.

## Verification authority

The project owner approved `artifacts/test-plan.md`. It is the authoritative
source for executable verification commands, setup, isolation and timing.
The command examples in this implementation plan are references. Use the
test-plan commands at their approved gates wherever an example differs.

## Ordered milestone overview

| ID | Priority | Milestone | Approval gate |
|---|---|---|---|
| P1-01 | P1 | Foundation, database bootstrap, authentication, and authorization | Approve secured foundation |
| P1-02 | P1 | Dataset registry, profiling, and source adapters | Approve dataset contracts |
| P1-03 | P1 | Deterministic simulator, event normalization, and feature windows | Approve event/feature contracts |
| P1-04 | P1 | Findings, all approved rule detectors, and alert promotion | Approve finding/detection contracts |
| P1-05 | P1 | Incidents, investigations, and canonical response workflow | Approve investigation/response boundary |
| P1-06 | P1 | Frontend shell, authentication, navigation, and Investigation Workspace | Approve first vertical slice |
| P2-01 | P2 | Leakage-aware ML lifecycle and model registry | Approve milestone verification and any authorized validation evidence |
| P2-02 | P2 | Local metadata-aware hybrid RAG | Approve milestone verification and any authorized development retrieval evidence |
| P2-03 | P2 | Groq copilot, grounding, and safety controls | Approve mocked milestone verification |
| P2-04 | P2 | Live updates and optional threat-intelligence enrichment | Approve review scope |
| P2-05 | P2 | Integration, documentation, reproducibility, review, and validation | Final validation gate |

Every milestone below has a goal, inputs, exact files, implementation work,
tests, command, acceptance criteria, risks, and rollback point.

## P1-01 — Foundation, database bootstrap, authentication, and authorization

### Goal

Create the smallest runnable Trace backend/frontend foundation and implement
authentication before exposing any protected feature route.

### Inputs

- Approved intent and technical design.
- Empty application area in the current repository.
- FastAPI/React technology constraints.
- Old ThreatLens authentication and audit behavior as read-only reference.

### Files changed

Create:

- `backend/requirements.txt`
- `backend/requirements-dev.txt`
- `backend/app/__init__.py`
- `backend/app/main.py`
- `backend/app/core/config.py`
- `backend/app/core/logging.py`
- `backend/app/database/base.py`
- `backend/app/database/session.py`
- `backend/app/database/types.py`
- `backend/app/auth/passwords.py`
- `backend/app/auth/sessions.py`
- `backend/app/auth/dependencies.py`
- `backend/app/auth/roles.py`
- `backend/app/models/user.py`
- `backend/app/models/audit.py`
- `backend/app/services/auth_bootstrap.py`
- `backend/app/services/login_throttle.py`
- `backend/app/cli.py`
- `backend/app/schemas/auth.py`
- `backend/app/schemas/users.py`
- `backend/app/api/routes/health.py`
- `backend/app/api/routes/auth.py`
- `backend/app/api/routes/users.py`
- `backend/app/api/dependencies.py`
- `backend/app/api/middleware.py`
- `backend/alembic.ini`
- `backend/alembic/env.py`
- `backend/alembic/versions/0001_auth_foundation.py`
- `backend/tests/test_health.py`
- `backend/tests/auth/test_passwords.py`
- `backend/tests/auth/test_sessions.py`
- `backend/tests/auth/test_authorization.py`
- `backend/tests/auth/test_auth_api.py`
- `backend/tests/database/test_auth_migration.py`
- `backend/.env.example`
- `frontend/package.json`
- `frontend/package-lock.json`
- `frontend/tsconfig.json`
- `frontend/vite.config.ts`
- `frontend/index.html`
- `frontend/src/main.tsx`
- `frontend/src/App.tsx`
- `frontend/src/services/api.ts`
- `frontend/src/services/auth.ts`
- `frontend/src/hooks/useAuth.ts`
- `frontend/src/components/common/RequireAuth.tsx`
- `frontend/src/pages/LoginPage.tsx`
- `frontend/src/pages/NotFoundPage.tsx`
- `frontend/src/test/setup.ts`
- `frontend/src/pages/LoginPage.test.tsx`

### Implementation work

- Configure the backend and frontend with pinned/locked dependencies and
  environment-only secrets.
- Configure SQLite sessions, UTC timestamps, foreign keys, and migrations.
- Implement password hashing, session handling, login/logout/current-user
  routes, roles, and backend authorization dependencies.
- Add resource-level authorization helpers before any resource route is
  exposed.
- Keep health and login routes intentionally public; all feature/data routes
  added later must depend on authentication and authorization.
- Add audit logging for authentication and denied access.
- Add a `create-admin` CLI that prompts for a password and refuses to replace
  an existing administrator. This is the only initial bootstrap path; ship no
  default account or credentials. After bootstrap, an authorized administrator
  creates a second named user through the protected user-management route for
  role/resource authorization checks.
- Implement configurable authentication throttling, session expiry and logout
  revocation (including administrator-triggered session revocation), secure
  HttpOnly/SameSite cookies, production Secure flag, and Origin plus CSRF
  protection for cookie-authenticated state changes. Define bounded idle and
  absolute expiry behavior and test it with a controllable clock.
- Keep services internal until their authorization dependencies exist.
- Add a minimal frontend shell and login flow only.

### Tests

- Password hashing and no plaintext persistence.
- Session cookie/token behavior and logout.
- Role and resource-level authorization.
- Generic authentication failures and throttling boundary behavior.
- Admin bootstrap, second-user authorization, session expiry/revocation,
  cookie/CSRF/Origin checks, and throttling tests.
- Public health/login versus protected route behavior.
- Migration from an empty database.
- Frontend login, redirect, unauthorized, and session-expiry states.

### Verification command

```powershell
Set-Location backend
alembic upgrade head
python -m pytest tests/test_health.py tests/auth tests/database/test_auth_migration.py -q
python -m app.cli create-admin --help
Set-Location ..
Set-Location frontend
npm test -- --run LoginPage
npm run build
Set-Location ..
```

### Acceptance criteria

- The backend and frontend start with documented environment setup.
- Passwords are hashed and secrets are not committed or logged.
- No protected route is reachable without authentication and authorization.
- Resource ownership/role checks are backend-enforced.
- A clean database reaches the migration head.

### Risks

- Incorrect session-cookie settings can expose authentication state.
- Adding feature routes before dependencies are wired can bypass authorization.
- Dependency lock differences can block local setup.

### Rollback point

Remove only the foundation application files and migration in one rollback;
preserve all Phase 1 tools, manifests, reports, and artifacts.

## P1-02 — Dataset registry, profiling, and source adapters

### Goal

Represent the observed datasets as immutable, provenance-preserving Trace
metadata and expose source adapters without assuming compatible features.

### Inputs

- `tools/inspect_unsw.py`
- `tests/test_inspect_unsw.py`
- `data/manifests/*.json`
- `data/processed/reports/*.md`
- Actual UNSW Parquet and CICIDS CSV schemas.

### Files changed

Create:

- `backend/app/datasets/__init__.py`
- `backend/app/datasets/manifests/models.py`
- `backend/app/datasets/manifests/service.py`
- `backend/app/datasets/repository.py`
- `backend/app/models/dataset.py`
- `backend/app/schemas/datasets.py`
- `backend/app/api/routes/datasets.py`
- `backend/alembic/versions/0002_dataset_registry.py`
- `backend/app/datasets/profiling/service.py`
- `backend/app/datasets/importers/base.py`
- `backend/app/datasets/importers/unsw_nb15.py`
- `backend/app/datasets/importers/cicids2017.py`
- `backend/app/datasets/preparation/schema.py`
- `backend/app/datasets/preparation/provenance.py`
- `backend/tests/datasets/test_manifest_service.py`
- `backend/tests/datasets/test_profiling.py`
- `backend/tests/datasets/test_unsw_adapter.py`
- `backend/tests/datasets/test_cicids_adapter.py`
- `backend/tests/database/test_dataset_registry_migration.py`
- `tests/fixtures/datasets/unsw_small.parquet`
- `tests/fixtures/datasets/cicids_small.csv`

Modify only if required for reusable inspection functions:

- `tools/inspect_unsw.py`
- `requirements-data.txt`

### Implementation work

- Define dataset, dataset version, file, schema, label, feature, checksum,
  provenance, and split-status contracts.
- Persist dataset/version/file registry records and expose an authenticated,
  resource-authorized registry API. Persist inspection metadata only; event
  rows are handled by the later ingestion milestone.
- Profile row counts, data types, nulls/empty values, duplicate rows, labels,
  attack categories, and schema warnings.
- Use the UNSW 36-column Parquet schema as observed; do not invent IDs or
  source/destination fields.
- Use the CICIDS 79-column CSV schema as observed; preserve `Label`, duplicate
  header warnings, and unavailable attack-category/network identity fields.
- Keep UNSW and CICIDS feature contracts separate. A shared semantic interface
  may expose optional fields, but no combined feature matrix is assumed.
- Preserve raw file checksums and row references; persist dataset registry
  metadata (dataset, version, file, schema, provenance, and checksum records),
  but do not insert raw or normalized event rows. Event-row persistence begins
  in P1-03.

### Tests

- Manifest determinism and provenance round-trip.
- Dataset profiling counts and schema validation.
- UNSW Parquet adapter and CICIDS CSV adapter.
- Optional/missing identity fields.
- Unsupported format, missing file, malformed row, and duplicate-header cases.
- Raw-file byte preservation using fixture checksums.
- Dataset registry API authorization tests.
- Registry migration foreign keys reference the auth user table from `0001`;
  later event/feature rows reference dataset versions from `0002`.

### Verification command

```powershell
Set-Location backend
alembic upgrade 0002_dataset_registry
python -m pytest tests/datasets tests/database/test_dataset_registry_migration.py -q
Set-Location ..
python -m pytest tests/test_inspect_unsw.py -q
python -m tools.inspect_unsw data/raw/unsw_nb15/UNSW_NB15_training-set.parquet data/raw/unsw_nb15/UNSW_NB15_testing-set.parquet --dataset-name unsw_nb15
```

### Acceptance criteria

- Each dataset version records path, checksum, schema, labels, feature columns,
  preprocessing version, and split status.
- UNSW and CICIDS remain separate source-specific contracts.
- No raw file, existing manifest, or existing report is modified.
- Dataset registry metadata is persisted; raw and normalized event rows are
  not inserted in this milestone.

### Risks

- Dataset mirrors may differ in labels, headers, encodings, or feature sets.
- Exact duplicate accounting can require memory proportional to distinct row
  hashes.
- Missing timestamps and identity fields limit later correlation.

### Rollback point

Remove the new dataset application modules and fixtures; retain the Phase 1 CLI,
manifests, and reports unchanged.

## P1-03 — Deterministic simulator, event normalization, and feature windows

### Goal

Define canonical event/feature contracts and provide safe local synthetic data
for deterministic end-to-end testing before public-dataset ML integration.

### Inputs

- Approved P1-02 source adapters.
- Old ThreatLens normalization and simulator behavior as read-only reference.
- Trace `RawEvent -> NormalizedEvent -> FeatureWindow` design.

### Files changed

Create:

- `backend/app/ingestion/entities/raw_event.py`
- `backend/app/ingestion/entities/normalized_event.py`
- `backend/app/ingestion/entities/feature_window.py`
- `backend/app/ingestion/normalization/service.py`
- `backend/app/ingestion/adapters/base.py`
- `backend/app/ingestion/service.py`
- `backend/app/ingestion/persistence.py`
- `backend/app/ingestion/repository.py`
- `backend/app/detection/features/persistence.py`
- `backend/app/models/event.py`
- `backend/app/models/feature.py`
- `backend/app/models/simulation_run.py`
- `backend/alembic/versions/0003_events_features_simulations.py`
- `backend/app/simulator/__init__.py`
- `backend/app/simulator/generator.py`
- `backend/app/simulator/scenarios.py`
- `backend/app/simulator/profiles.py`
- `backend/app/simulator/contracts.py`
- `backend/app/schemas/events.py`
- `backend/app/schemas/features.py`
- `backend/app/schemas/simulation.py`
- `backend/app/api/routes/events.py`
- `backend/app/api/routes/simulations.py`
- `backend/tests/ingestion/test_normalization.py`
- `backend/tests/ingestion/test_ingestion_service.py`
- `backend/tests/ingestion/test_feature_windows.py`
- `backend/tests/simulator/test_determinism.py`
- `backend/tests/simulator/test_scenarios.py`
- `backend/tests/api/test_event_authorization.py`
- `backend/tests/api/test_simulation_authorization.py`
- `backend/tests/database/test_event_feature_migration.py`
- `tests/fixtures/events/valid_events.json`
- `tests/fixtures/events/invalid_events.json`

### Implementation work

- Define `RawEvent`, `NormalizedEvent`, and `FeatureWindow` schemas with source
  provenance, optional identity, event IDs, timestamps, features, and labels.
- Normalize aliases, UTC values, categorical/numeric fields, control
  characters, bounds, and validation notes.
- Implement a deterministic simulator with scenario IDs, explicit seeds,
  expected observations, and separate ground-truth labels.
- Generate records only; never send traffic, call external systems, or execute
  attacks.
- Add bounded batch ingestion and feature-window generation.
- Persist raw/normalized event references and feature windows through dedicated
  services/repositories. Persist simulation-run seed, scenario, status, and
  counts as metadata only; keep ground-truth labels separate from event
  features.
- Migration `0003` depends on `0002_dataset_registry`: raw/normalized event
  and feature-window rows carry dataset-version references where applicable;
  simulation-run metadata may reference the initiating user and dataset
  version, both with explicit nullable semantics for simulator-only runs.
- Keep events/simulations protected by authentication and resource-level
  authorization.

### Tests

- Normalization aliases, invalid values, missing identity, and provenance.
- Batch bounds and structured rejection reasons.
- Simulator same-seed determinism and different-seed variation.
- Scenario labels separate from observed event fields.
- Expected observations for every implemented scenario.
- No network/external side effects using mocked side-effect boundaries.
- Feature-window ordering and no-label/no-future leakage.

### Verification command

```powershell
Set-Location backend
alembic upgrade 0003_events_features_simulations
python -m pytest tests/database/test_event_feature_migration.py -q
python -m pytest tests/ingestion tests/simulator tests/api -q
Set-Location ..
```

### Acceptance criteria

- A seeded simulator run produces reproducible records and ground truth.
- Simulator records cannot cause real external actions.
- Valid input produces stable normalized events with provenance.
- Invalid input is rejected and unavailable identity remains unavailable.
- No event/simulation endpoint is public without auth dependencies.

### Risks

- Synthetic labels can accidentally leak into features or evaluation.
- Scenario thresholds may overfit the first rule detector.
- Source records without timestamps cannot support all windows.

### Rollback point

Disable simulator and ingestion routes while retaining dataset metadata and
schema contracts; do not delete raw or manifest data.

## P1-04 — Findings, all approved rule detectors, and alert promotion

### Goal

Implement the common finding contract and all approved ThreatLens-derived rule
detectors with explicit applicability, score semantics, severity mapping, alert
promotion, deduplication, and correlation inputs.

### Inputs

- P1-03 normalized events/features.
- Old ThreatLens rules: brute force, port scan, multiple accounts, suspicious
  login, privilege escalation, data transfer, and threat-intelligence match.
- Approved finding fields.

### Files changed

Create:

- `backend/app/detection/findings/contracts.py`
- `backend/app/detection/findings/service.py`
- `backend/app/detection/rules/base.py`
- `backend/app/detection/rules/brute_force.py`
- `backend/app/detection/rules/port_scan.py`
- `backend/app/detection/rules/multiple_accounts.py`
- `backend/app/detection/rules/suspicious_login.py`
- `backend/app/detection/rules/privilege_escalation.py`
- `backend/app/detection/rules/data_transfer.py`
- `backend/app/detection/rules/threat_intel_match.py`
- `backend/app/detection/rules/registry.py`
- `backend/app/detection/rules/applicability.py`
- `backend/app/detection/severity.py`
- `backend/app/detection/service.py`
- `backend/app/alerts/service.py`
- `backend/app/models/finding.py`
- `backend/app/models/alert.py`
- `backend/app/schemas/findings.py`
- `backend/app/schemas/alerts.py`
- `backend/app/api/routes/findings.py`
- `backend/app/api/routes/alerts.py`
- `backend/alembic/versions/0004_findings_alerts.py`
- `backend/tests/detection/test_finding_contract.py`
- `backend/tests/detection/test_rule_applicability.py`
- `backend/tests/detection/test_all_rules.py`
- `backend/tests/detection/test_severity_mapping.py`
- `backend/tests/detection/test_alert_promotion.py`
- `backend/tests/detection/test_alert_deduplication.py`
- `backend/tests/threat_intelligence/test_rule_provider_unavailable.py`

### Implementation work

- Define the common `Finding` contract with detector type/version, finding
  type, title/description, severity, confidence, score type, event IDs,
  feature explanation, MITRE techniques, and recommended steps.
- Define each rule's required feature/event contract and applicability.
- If required features are unavailable, return an explicit non-applicability
  diagnostic and no false observed finding; do not fabricate values.
- Map severity through one central policy and preserve source score semantics.
- Promote qualifying findings to alerts in a separate alert service.
- Deduplicate alerts with a versioned key and time window; retain supporting
  event/finding IDs and promotion reason.
- Keep alert promotion separate from incident correlation.
- Defer activation of `threat_intel_match.py` until P2-04 provides the local
  provider. P1-04 may report it as explicitly unavailable, but must not execute
  it without a provider.
- Protect all finding/alert routes with authentication and resource checks.

### Tests

- Contract validation for every detector source.
- Positive, negative, boundary, and unavailable-feature cases for all seven
  rules.
- Severity mapping and score-type preservation.
- Alert promotion, deduplication, and supporting evidence links.
- No detector writes incidents directly.
- Authorization for finding/alert access.

### Verification command

```powershell
Set-Location backend
alembic upgrade head
python -m pytest tests/detection tests/threat_intelligence/test_rule_provider_unavailable.py -q
Set-Location ..
```

### Acceptance criteria

- Every approved rule has an assigned module, feature contract, applicability
  behavior, severity policy, and focused tests.
- Findings are distinct from alerts, ML outputs, TI enrichment, and analyst
  confirmation.
- Alert promotion is deterministic, deduplicated, and traceable.

### Risks

- Rules may be inapplicable to one public dataset's schema.
- Correlation/deduplication keys can suppress distinct activity if too broad.
- Fixed thresholds can create false positives and must remain visible.

### Rollback point

Disable individual detector registrations or alert promotion while preserving
normalized events and finding records for diagnosis.

## P1-05 — Incidents, investigations, and canonical response workflow

### Goal

Connect alerts to investigations and define one canonical response service with
separate contracts, approval enforcement, simulated execution, idempotency, and
audit records.

### Inputs

- P1-04 findings and alerts.
- Approved technical design entities.
- Old ThreatLens correlation/investigation/response behavior as read-only
  reference.

### Files changed

Create:

- `backend/app/correlation/service.py`
- `backend/app/investigations/service.py`
- `backend/app/investigations/timeline.py`
- `backend/app/response/contracts.py`
- `backend/app/response/workflow.py`
- `backend/app/response/execution.py`
- `backend/app/response/audit.py`
- `backend/app/models/incident.py`
- `backend/app/models/investigation.py`
- `backend/app/models/evidence.py`
- `backend/app/models/response.py`
- `backend/app/schemas/incidents.py`
- `backend/app/schemas/investigations.py`
- `backend/app/schemas/response.py`
- `backend/app/api/routes/incidents.py`
- `backend/app/api/routes/investigations.py`
- `backend/app/api/routes/response.py`
- `backend/alembic/versions/0005_investigations_response.py`
- `backend/tests/workflows/test_correlation.py`
- `backend/tests/workflows/test_investigation_evidence.py`
- `backend/tests/workflows/test_response_state_machine.py`
- `backend/tests/workflows/test_response_authorization.py`
- `backend/tests/workflows/test_response_idempotency.py`

### Implementation work

- Correlate alerts into incidents with explicit, human-readable reasons and
  bounded strategies.
- Give each incident one investigation workspace with evidence links, notes,
  hypotheses, and merged timeline references.
- Use `backend/app/response/` as the only canonical response service location;
  do not create a parallel `services/response.py`.
- Separate response contracts/approval enforcement from simulated execution.
- Define state machine:

  ```text
  PROPOSED -> APPROVED -> EXECUTING -> EXECUTED
      |          |           |
      v          v           v
  REJECTED   CANCELLED    FAILED
  ```

- Bind an approval to recommendation ID and proposal version. Changing a
  proposal invalidates every approval associated with all previous versions,
  including approved but unexecuted proposals; those approvals cannot authorize
  execution of the changed proposal.
- Require a unique idempotency key for proposal and execution transitions.
- Enforce proposer/approver separation and resource-level authorization in the
  backend.
- Simulated execution has no external side effects and always writes an audit
  record with origin, actor, outcome, and evidence references.

### Tests

- Alert-to-incident correlation and reason recording.
- Investigation evidence ownership and immutable references.
- Every response-state transition and invalid transition.
- Proposal-version-bound approval and self-approval rejection.
- Idempotent repeated approval/execution requests.
- Simulated execution has no external call.
- Backend authorization for analyst/admin actions.

### Verification command

```powershell
Set-Location backend
alembic upgrade head
python -m pytest tests/workflows -q
Set-Location ..
```

### Acceptance criteria

- A finding can flow to alert, incident, investigation, recommendation,
  approval, simulated execution, and audit.
- Correlation never converts a detector score into analyst confirmation.
- Only the canonical response service owns approval/execution transitions.
- No real network, account, host, or evidence mutation occurs.

### Risks

- Correlation can over-group unrelated alerts.
- Approval-version errors can allow stale proposals to execute.
- Evidence ownership can be weakened by mutable or deleted records.

### Rollback point

Disable response execution first, then response routes/migration; retain
incident and investigation records for diagnosis.

## P1-06 — Frontend shell, authentication, navigation, and workspace

### Goal

Deliver the minimum frontend navigation and Investigation Workspace while
keeping all authorization in the backend.

### Inputs

- P1-01 authentication routes.
- P1-04 findings/alerts APIs.
- P1-05 incidents/investigations/response APIs.
- Approved frontend structure.

### Files changed

Create:

- `frontend/src/types/api.ts`
- `frontend/src/types/auth.ts`
- `frontend/src/services/queryClient.ts`
- `frontend/src/hooks/useDatasetRegistry.ts`
- `frontend/src/hooks/useFindings.ts`
- `frontend/src/hooks/useAlerts.ts`
- `frontend/src/hooks/useIncidents.ts`
- `frontend/src/hooks/useInvestigation.ts`
- `frontend/src/hooks/useResponse.ts`
- `frontend/src/layouts/AppLayout.tsx`
- `frontend/src/components/common/LoadingState.tsx`
- `frontend/src/components/common/ErrorState.tsx`
- `frontend/src/components/common/Navigation.tsx`
- `frontend/src/pages/DashboardPage.tsx`
- `frontend/src/pages/DatasetsPage.tsx`
- `frontend/src/pages/FindingsPage.tsx`
- `frontend/src/pages/AlertsPage.tsx`
- `frontend/src/pages/IncidentsPage.tsx`
- `frontend/src/pages/InvestigationWorkspacePage.tsx`
- `frontend/src/components/investigation/IncidentSummary.tsx`
- `frontend/src/components/investigation/Timeline.tsx`
- `frontend/src/components/investigation/EvidencePanel.tsx`
- `frontend/src/components/investigation/FindingPanel.tsx`
- `frontend/src/components/investigation/ResponsePanel.tsx`
- `frontend/src/pages/DashboardPage.test.tsx`
- `frontend/src/pages/DatasetsPage.test.tsx`
- `frontend/src/pages/FindingsPage.test.tsx`
- `frontend/src/pages/AlertsPage.test.tsx`
- `frontend/src/pages/IncidentsPage.test.tsx`
- `frontend/src/pages/InvestigationWorkspacePage.test.tsx`

Modify:

- `frontend/src/services/api.ts` — add typed protected-resource clients while
  preserving P1-01 transport and credential settings.
- `frontend/src/services/auth.ts` — preserve the P1-01 login/logout contract;
  make only required integration changes.
- `frontend/src/hooks/useAuth.ts` — integrate existing auth state with
  navigation without changing session security behavior.
- `frontend/src/components/common/RequireAuth.tsx` — extend the existing
  protected-route component.
- `frontend/src/pages/LoginPage.tsx` — retain the P1-01 login flow and make
  only required navigation/accessibility adjustments.
- `frontend/src/App.tsx`
- `frontend/src/main.tsx`

P1-01 authentication behavior, API credential handling, and session-expiry
semantics remain authoritative; this milestone must not replace them.
The wildcard page-test entry covers newly added page tests only; modify the
existing `frontend/src/pages/LoginPage.test.tsx` only for necessary integration
coverage.

### Implementation work

- Implement application navigation with auth-aware route handling.
- Extend existing authentication files in place; do not recreate or replace
  P1-01 password, cookie, CSRF/Origin, throttling, or revocation behavior.
- Add login/session-expiry UI while retaining backend enforcement.
- Deliver minimum dataset registry, findings, alerts, incident list, and
  Investigation Workspace views.
- Render evidence, findings, unavailable fields, detector explanations,
  timeline, notes, and response approval state distinctly.
- Keep server state in TanStack Query and client-only state separate.
- Defer optional ML evaluation, knowledge inspection, copilot, and live-update
  views to their assigned P2 milestones.

### Tests

- Login and protected navigation.
- Dataset registry view and provenance display.
- Findings/alerts/incident list and detail states.
- Workspace evidence/finding distinction and approval state.
- Loading, error, empty, unauthorized, and session-expiry behavior.
- Keyboard and accessibility checks for delivered controls.

### Verification command

```powershell
Set-Location frontend
npm test -- --run
npm run build
Set-Location ..
```

### Acceptance criteria

- Protected pages redirect unauthenticated users without replacing backend auth.
- The user can navigate from incidents to one investigation workspace.
- The UI never claims missing network identity as observed evidence.
- Response approvals are rendered from backend state and cannot be completed
  solely by client state.

### Risks

- API contract changes can create frontend churn.
- Optional feature pages may grow beyond the investigation-first scope.

### Rollback point

Remove optional page routes first; retain login, navigation, incident list, and
workspace foundation.

## P2-01 — Leakage-aware ML lifecycle and model registry

### Goal

Implement separate training and inference pipelines for source-specific UNSW
and CICIDS experiments with profiling, leakage controls, explainability,
trusted artifacts, activation/rollback, and basic inference monitoring.

### Inputs

- Dataset manifests/adapters from P1-02.
- Feature windows and normalized events from P1-03.
- Approved split policy for each dataset.

### Files changed

Create:

- `backend/app/datasets/profiling/validation.py`
- `backend/app/datasets/preparation/splits.py`
- `backend/app/datasets/preparation/features.py`
- `backend/app/models/training.py`
- `backend/app/models/artifact.py`
- `backend/app/models/evaluation.py`
- `backend/app/detection/anomaly/isolation_forest.py`
- `backend/app/detection/classification/random_forest.py`
- `backend/app/detection/classification/hist_gradient_boosting.py`
- `backend/app/detection/ml/baselines.py`
- `backend/app/detection/ml/contracts.py`
- `backend/app/detection/ml/explainability.py`
- `backend/app/detection/ml/inference.py`
- `backend/app/services/training.py`
- `backend/app/services/model_registry.py`
- `backend/app/services/evaluation.py`
- `backend/app/services/inference_monitoring.py`
- `backend/app/api/routes/models.py`
- `backend/app/api/routes/evaluations.py`
- `backend/app/api/routes/inference.py`
- `backend/alembic/versions/0006_ml_registry.py`
- `backend/scripts/profile_datasets.py`
- `backend/scripts/train_models.py`
- `backend/scripts/evaluate_models.py`
- `backend/scripts/__init__.py`
- `backend/tests/ml/test_profiling.py`
- `backend/tests/ml/test_source_feature_contracts.py`
- `backend/tests/ml/test_splits.py`
- `backend/tests/ml/test_duplicate_content_leakage.py`
- `backend/tests/ml/test_preprocessing.py`
- `backend/tests/ml/test_models.py`
- `backend/tests/ml/test_imbalance.py`
- `backend/tests/ml/test_tuning.py`
- `backend/tests/ml/test_explainability.py`
- `backend/tests/ml/test_artifact_trust.py`
- `backend/tests/ml/test_inference_schema.py`
- `backend/tests/ml/test_registry.py`
- `backend/tests/ml/test_monitoring.py`
- `frontend/src/pages/MLEvaluationPage.tsx`
- `frontend/src/pages/MLEvaluationPage.test.tsx`
- `frontend/src/hooks/useModelEvaluations.ts`
- `frontend/src/components/ml/MetricSummary.tsx`

Modify:

- `backend/app/api/routes/findings.py` — integrate authorized ML finding reads
  through the existing P1-04 API and preserve its contract.
- `frontend/src/App.tsx` — add the protected ML evaluation route.
- `frontend/src/layouts/AppLayout.tsx` — add the authorized ML navigation entry.

### Implementation work

- Profile and validate every dataset version before preparation.
- Establish simple baselines first: majority-class prediction for supervised
  tasks and a benign-only anomaly baseline with a documented fixed scoring
  policy. Compare later estimators against these baselines.
- Keep UNSW and CICIDS source-specific feature contracts separate; do not merge
  their matrices or assume comparable columns.
- Define leakage-aware train/validation/test splits based on approved source
  ordering/partition semantics; detect and report identical canonical row
  content across splits, and block or explicitly resolve overlap before fit.
- Pre-register per-task model-selection metrics and tie-breaking rules before
  any experiment. Use the approved test plan's measurable acceptance
  thresholds; do not infer a target from later results.
- Fit preprocessing on training data only and version the preprocessing
  artifact alongside the fitted estimator in one checksummed, versioned model
  bundle so inference cannot load mismatched preprocessing.
- Handle imbalance using training-only class weights or bounded resampling and
  record the choice.
- Train Isolation Forest on benign training data initially; train Random Forest
  and HistGradientBoostingClassifier for approved binary/multiclass tasks.
- Use bounded, validation-only hyperparameter tuning.
- Select models and thresholds only on validation data; isolate the final test
  set until final evaluation.
- Report global feature importance separately from individual prediction
  explanations. Provide classifier global importance/permutation summaries
  and per-prediction explanations where supported; provide anomaly feature-
  deviation explanations without presenting them as calibrated causes.
- Store versioned model/preprocessing artifacts with checksums and metadata.
- Load artifacts only from a trusted configured directory after checksum,
  schema, feature-version, and algorithm validation.
- Validate inference input against the feature schema before scoring.
- Convert inference results to the common P1-04 `Finding` contract with
  explicit anomaly-score or classification-probability semantics, then use
  the existing alert-promotion service; do not create a parallel alert path.
- Record basic inference monitoring: request count, latency, missing-feature
  rate, score/probability distribution summaries, errors, and drift indicators.
  Monitoring does not auto-retrain or auto-activate a model.
- Emit anomaly/classification findings with distinct score types.
- Add a lightweight protected ML evaluation page for recorded runs, metrics,
  split provenance, model activation state, and explanations. It must not
  expose training controls that bypass approved dataset/split policies.

### Tests

- Profiling and source-specific feature validation.
- Split isolation and no row overlap.
- Preprocessing fit only on training data.
- Class-imbalance strategy uses training data only.
- Bounded tuning does not inspect final test rows.
- Required metric calculations: precision, recall, F1, false-positive rate,
  ROC-AUC, PR-AUC, confusion matrix, per-category metrics, train/scoring time.
- Explainability output and unavailable-feature behavior.
- Artifact checksum, trusted loading, schema validation, registry activation,
  rollback to the prior verified model (or no active model if none exists),
  and monitoring tests.
- Protected ML evaluation page loading, empty/error states, and metric/source
  provenance display.

### Verification command

```powershell
Set-Location backend
python -m pytest tests/ml -q
Set-Location ..
Set-Location frontend
npm test -- --run MLEvaluationPage
npm run build
Set-Location ..
```

### Acceptance criteria

- UNSW and CICIDS use separate feature contracts in milestone verification.
- No final-test row influences preprocessing, tuning, thresholding, or model
  selection.
- Authorized development and validation runs record baseline and candidate
  metrics, run IDs, inputs and artifact checksums. Reserve actual final-test
  evaluation for the formal evaluation stage after selection is locked.
  Model activation for evaluated use follows the approved test-plan gates.
- Model/preprocessing artifacts are versioned, trusted, explainable, and
  reversible through the registry.
- Inference rejects incompatible feature schemas and records basic monitoring.
- Authorized users can inspect completed ML evaluation records and their data
  split provenance; results remain read-only in this view.

### Risks

- Class imbalance and dataset artifacts may make metrics unstable.
- Public benchmark metrics may not generalize to Trace simulations or real
  traffic.
- Artifact loading can be unsafe if untrusted serialized files are accepted.
- Source-specific features can make cross-dataset UI comparisons misleading.

### Rollback point

Deactivate the new model registry entry and restore the previous verified
model. If no verified prior model exists, leave ML inactive. Retain artifacts,
manifests, and evaluation evidence for diagnosis.

## P2-02 — Local metadata-aware hybrid RAG

### Goal

Build a lightweight, local, metadata-aware hybrid retrieval system with dense
and sparse baselines, reproducible evaluation, citations, incremental indexing,
and insufficient-evidence behavior without a dedicated vector server.

### Inputs

- Approved cyber sources and versions.
- Stable incident/finding/evidence contracts.
- Retrieval evaluation questions and expected source references.

### Files changed

Create:

- `backend/app/knowledge/sources/models.py`
- `backend/app/knowledge/sources/registry.py`
- `backend/app/knowledge/sources/loader.py`
- `backend/app/knowledge/indexing/preprocess.py`
- `backend/app/knowledge/indexing/chunker.py`
- `backend/app/knowledge/indexing/metadata.py`
- `backend/app/knowledge/indexing/embeddings.py`
- `backend/app/knowledge/indexing/dense_index.py`
- `backend/app/knowledge/indexing/fts5.py`
- `backend/app/knowledge/indexing/incremental.py`
- `backend/app/knowledge/retrieval/semantic.py`
- `backend/app/knowledge/retrieval/keyword.py`
- `backend/app/knowledge/retrieval/service.py`
- `backend/app/knowledge/retrieval/hybrid.py`
- `backend/app/knowledge/retrieval/filters.py`
- `backend/app/knowledge/retrieval/citations.py`
- `backend/app/knowledge/retrieval/fallbacks.py`
- `backend/app/knowledge/evaluation/dataset.py`
- `backend/app/knowledge/evaluation/metrics.py`
- `backend/app/knowledge/evaluation/latency.py`
- `backend/app/knowledge/evaluation/runner.py`
- `backend/app/models/knowledge.py`
- `backend/app/schemas/knowledge.py`
- `backend/app/api/routes/knowledge.py`
- `backend/alembic/versions/0007_knowledge_registry.py`
- `backend/scripts/build_knowledge_index.py`
- `backend/scripts/evaluate_retrieval.py`
- `backend/tests/knowledge/test_registry.py`
- `backend/tests/knowledge/test_chunking.py`
- `backend/tests/knowledge/test_dense_index.py`
- `backend/tests/knowledge/test_fts5.py`
- `backend/tests/knowledge/test_filters.py`
- `backend/tests/knowledge/test_hybrid_rrf.py`
- `backend/tests/knowledge/test_incremental_index.py`
- `backend/tests/knowledge/test_citations.py`
- `backend/tests/knowledge/test_retrieval_evaluation.py`
- `backend/tests/knowledge/test_index_activation.py`
- `backend/tests/knowledge/test_injection_resistance.py`
- `data/knowledge/README.md`
- `data/knowledge/evaluation_questions.json`
- `frontend/src/pages/KnowledgeInspectionPage.tsx`
- `frontend/src/pages/KnowledgeInspectionPage.test.tsx`
- `frontend/src/hooks/useKnowledgeRetrieval.ts`
- `frontend/src/components/knowledge/RetrievalResults.tsx`

Modify:

- `frontend/src/App.tsx` — register the protected knowledge inspection route.
- `frontend/src/layouts/AppLayout.tsx` — add the authorized navigation entry.

### Implementation work

- Register approved source documents with URL/path, version, publication date,
  provenance, trust level, checksum, and indexing status.
- Preprocess documents without losing section/title structure. Chunk using
  structure-aware boundaries and retain source citation identifiers.
- Select an embedding model through configuration and record model name,
  version, dimensions, preprocessing version, and checksum in the index
  manifest. The initial embedding implementation is local and does not call a
  hosted embedding service.
- Store dense vectors in a local versioned NumPy/SQLite-compatible artifact and
  use SQLite FTS5/BM25 for sparse retrieval. Do not introduce a dedicated vector
  database server without a new human-approved design.
- Implement metadata filters for source, version, trust level, document type,
  publication date, and allowed incident context. Mandatory filters enforce
  requester authorization, currently approved sources, and non-stale active
  document versions; optional relevance filters narrow authorized candidates.
- Add a single retrieval orchestration service that normalizes queries,
  applies mandatory filters, preserves exact identifiers (such as CVE, ATT&CK,
  Sigma, and document IDs) as literal query terms, and dispatches semantic,
  keyword, or hybrid retrieval.
- Keep semantic and keyword retrieval independently callable as baselines.
- Combine ranked results with Reciprocal Rank Fusion (RRF), recording weights,
  rank constant, top-K, filters, and index versions. Treat RRF as a rank score,
  never as a calibrated probability; apply configurable, retrieval-specific
  relevance handling based on evaluation evidence.
- Make top-K and optional relevance filters configurable and bounded. Mandatory
  approval, authorization, and stale-document filters cannot be disabled.
- Preserve and validate citation identifiers against indexed source chunks.
- Support incremental indexing: unchanged checksum/version is reused, changed
  documents create a new index version, removed documents become stale and are
  excluded from active retrieval without deleting audit history.
- Validate manifest/chunk/vector/FTS consistency before activation, then switch
  the active index pointer atomically. On failure, retain the previous verified
  index only if its sources remain approved and its documents are not stale;
  otherwise fail closed to insufficient evidence. Never use fallback to bypass
  current source approval or stale-document restrictions.
- Evaluate semantic-only, keyword-only, and hybrid retrieval for relevance,
  recall@K, precision@K, MRR/nDCG where appropriate, citation correctness, and
  latency percentiles.
- Add reranking only if evaluation demonstrates insufficient precision/ranking
  quality; its dependency and activation require approval.
- Return an insufficient-evidence result when relevance thresholds are not met;
  never fill the gap with unsupported claims.

### Tests

- Source registry/version/checksum and stale-document handling.
- Structure-aware chunk boundaries and citation preservation.
- Dense index dimensions/model-version checks.
- FTS5/BM25 independent retrieval.
- Metadata filtering and incident-context allow-list.
- RRF rank fusion and configurable top-K/relevance behavior.
- Query normalization, exact-identifier preservation, mandatory/optional
  filter semantics, and uncalibrated RRF score handling.
- Incremental rebuild and removed/changed document behavior.
- Atomic activation, consistency failure, rollback, and fallback eligibility.
- Citation validation and prompt-injection resistance.
- Retrieval relevance, citation accuracy, and latency measurement.
- Insufficient-evidence fallback.

### Verification command

```powershell
Set-Location backend
python -m pytest tests/knowledge -q
Set-Location ..
Set-Location frontend
npm test -- --run KnowledgeInspectionPage
npm run build
Set-Location ..
```

### Acceptance criteria

- Keyword-only, semantic-only, and hybrid retrieval are independently
  measurable.
- Hybrid retrieval is local, metadata-aware, versioned, and citation-preserving.
- Index rebuilds are incremental and stale content is excluded deterministically.
- Authorized development runs record retrieval quality and latency on
  development questions. Frozen held-out quality is assessed during formal
  evaluation and is outside the milestone approval criteria.
- The protected knowledge inspection page exposes query, retrieval mode,
  filters, source/citation metadata, and relevance diagnostics without exposing
  unauthorized or stale sources.
- Relevance failures produce insufficient-evidence behavior.
- No dedicated vector database server is introduced without approval.

### Risks

- Local embedding models add disk/CPU requirements and model-version drift.
- Small evaluation sets can give unreliable retrieval conclusions.
- Stale citations or changed documents can mislead incident explanations.

### Rollback point

Deactivate the dense/hybrid index and use a last verified keyword-only index
only while that index still satisfies current source approval, requester
authorization, and stale-document restrictions. If it does not, return
insufficient evidence. Retain source/index manifests and evaluation evidence.

## P2-03 — Groq copilot, grounding, and safety controls

### Goal

Integrate an evidence-bounded Groq copilot with provider abstraction, explicit
educational/incident modes, privacy controls, reliable failure behavior, and no
mutating or approval tools.

### Inputs

- Stable investigation, finding, evidence, response, and retrieval contracts.
- Approved Groq/model configuration.
- P2-02 retrieval and citation interfaces.

### Files changed

Create:

- `backend/app/copilot/providers/base.py`
- `backend/app/copilot/providers/groq.py`
- `backend/app/copilot/context/allowlist.py`
- `backend/app/copilot/context/redaction.py`
- `backend/app/copilot/context/budget.py`
- `backend/app/copilot/prompts/versions.py`
- `backend/app/copilot/prompts/general.py`
- `backend/app/copilot/prompts/incident.py`
- `backend/app/copilot/safety/input_guardrails.py`
- `backend/app/copilot/safety/output_guardrails.py`
- `backend/app/copilot/safety/policy.py`
- `backend/app/copilot/schemas.py`
- `backend/app/copilot/observability.py`
- `backend/app/copilot/service.py`
- `backend/app/copilot/evaluation/__init__.py`
- `backend/app/copilot/evaluation/dataset.py`
- `backend/app/copilot/evaluation/runner.py`
- `data/copilot/evaluation_cases.json`
- `backend/app/api/routes/copilot.py`
- `backend/tests/copilot/test_provider_abstraction.py`
- `backend/tests/copilot/test_prompt_versions.py`
- `backend/tests/copilot/test_context_allowlist.py`
- `backend/tests/copilot/test_redaction.py`
- `backend/tests/copilot/test_token_budget.py`
- `backend/tests/copilot/test_guardrails.py`
- `backend/tests/copilot/test_structured_output.py`
- `backend/tests/copilot/test_citations.py`
- `backend/tests/copilot/test_grounding.py`
- `backend/tests/copilot/test_failure_handling.py`
- `backend/tests/copilot/test_unsafe_action_refusal.py`
- `backend/tests/copilot/test_evaluation_runner.py`
- `frontend/src/components/investigation/CopilotPanel.tsx`
- `frontend/src/components/investigation/CopilotPanel.test.tsx`

### Implementation work

- Define a provider interface so Groq is replaceable without changing context
  or safety contracts.
- Version prompt templates and record prompt version in audit/observability.
- Implement educational and incident modes with different allowed context.
- Build context from an allow-list: question, selected incident summary,
  selected evidence, findings, retrieved references, and approved read-only
  results only.
- Redact configured sensitive data and enforce token/context budgets before
  provider calls. Groq is an external processor: transmit only the explicitly
  selected, redacted context after the configured disclosure policy is shown
  and accepted by an authorized user; never send raw datasets, full database
  contents, credentials, or unselected historical events.
- Validate citation-reference validity (the citation ID resolves to an
  approved, current source chunk) separately from claim grounding (the cited
  passage actually supports the associated claim); a valid reference alone is
  not proof of grounding.
- Validate structured output with Pydantic-like schemas before rendering or
  persisting recommendations.
- Configure Groq/model/API key through environment variables only.
- Add bounded timeout, retry, rate-limit handling, provider failure fallback,
  and no-secret error messages.
- Add input/output guardrails, uncertainty labels, insufficient-evidence
  fallback, and unsafe-action refusal.
- Provide no shell, network mutation, account, evidence mutation, rule-edit, or
  approval tools.
- Add privacy-aware observability: prompt/model version, latency, outcome,
  redaction counts, and error class; never log secrets or unrestricted content.
- Route all response recommendations to the canonical response workflow.
  The copilot may draft a recommendation only. An authorized human must
  explicitly submit it to the canonical response workflow; the copilot has no
  submission, approval, or execution tool.
- Evaluate against the versioned `data/copilot/evaluation_cases.json` dataset
  using the assigned `app.copilot.evaluation.runner`; keep mocked tests
  separate from any separately authorized live-Groq evaluation.
- Extend that runner with the approved explicit live Groq mode. Enforce
  separate authorization, consent and frozen case selection before any
  requests. Live quality is assessed only during formal evaluation.

### Tests

- Mocked provider unit tests for normal, timeout, rate-limit, malformed-output,
  and unavailable-provider behavior.
- Separately authorized live-provider evaluation only when a human approves
  credentials and environment; no real key in standard tests.
- Context allow-list, redaction, size limits, and token budgeting.
- Prompt-version and citation/evidence-reference validation.
- Citation-reference validity and claim-grounding judgments as separate
  evaluation dimensions.
- Grounding, hallucination, uncertainty, insufficient-evidence, injection
  resistance, and unsafe-action refusal cases.
- Ensure copilot cannot mutate or approve any response.

### Verification command

```powershell
Set-Location backend
python -m pytest tests/copilot -q
python -m app.copilot.evaluation.runner --dataset ../data/copilot/evaluation_cases.json --provider mock
Set-Location ..
Set-Location frontend
npm test -- --run CopilotPanel
Set-Location ..
```

### Acceptance criteria

- Educational and incident modes are explicit and separately testable.
- Copilot context is bounded, redacted, citation-validated, and evidence-aware.
- Citation reference validity and factual claim grounding are measured
  separately; evaluation cases and runner versions are retained.
- Provider failures fail safely without exposing secrets or inventing answers.
- The copilot cannot execute, mutate, or approve actions.
- Only an authorized human can submit a copilot draft to the response service.
- Mock evidence supports milestone approval. Record live-provider evaluation
  separately if authorized during formal evaluation.

### Risks

- Provider model/version changes can alter outputs.
- Hallucinations can persist despite grounding controls.
- Prompt injection can appear in evidence or retrieved text.
- Observability can accidentally capture sensitive context.

### Rollback point

Disable copilot routes and UI while preserving the Investigation Workspace and
manual investigation/response workflow.

## P2-04 — Live updates and optional threat-intelligence enrichment

### Goal

Add authenticated bounded live notifications and optional, clearly separated
local/external enrichment after the core workflow is stable.

### Inputs

- P1-01 auth/session policy.
- P1-05 investigation/response contracts.
- P1-06 workspace.
- Old ThreatLens WebSocket/TI patterns as read-only reference.

### Files changed

Create:

- `backend/app/websocket/manager.py`
- `backend/app/api/routes/websocket.py`
- `backend/app/threat_intelligence/providers/base.py`
- `backend/app/threat_intelligence/providers/local.py`
- `backend/app/threat_intelligence/service.py`
- `backend/tests/websocket/test_authentication.py`
- `backend/tests/websocket/test_notifications.py`
- `backend/tests/threat_intelligence/test_local_provider.py`
- `backend/tests/threat_intelligence/test_enrichment_boundaries.py`
- `frontend/src/hooks/useLiveUpdates.ts`
- `frontend/src/store/live.ts`
- `frontend/src/services/live.ts`
- `frontend/src/components/common/ApiStatus.tsx`
- `frontend/src/hooks/useLiveUpdates.test.ts`
- `frontend/src/services/live.test.ts`
- `frontend/src/components/common/ApiStatus.test.tsx`
- `frontend/src/components/investigation/ResponsePanel.test.tsx`
- `backend/tests/detection/test_threat_intel_rule_activation.py` (activate and
  test the deferred P1-04 detector against the local provider)

Modify:

- `frontend/src/pages/InvestigationWorkspacePage.tsx`
- `frontend/src/components/investigation/ResponsePanel.tsx`

### Implementation work

- Authenticate WebSocket connections with the same backend session and origin
  policy.
- Send bounded notifications that invalidate relevant queries, not unrestricted
  event/database contents.
- Keep local threat-intelligence enrichment separate from observed evidence and
  analyst confirmation.
- Activate the deferred P1-04 threat-intelligence match rule only through the
  local provider contract; define unavailable, expired, and non-match results
  explicitly and preserve provider provenance in findings.
- Keep external providers optional, disabled by default, rate-limit-aware, and
  limited to approved public-address behavior.

### Tests

- WebSocket authentication, origin, authorization, reconnect, and bounded
  payload tests.
- Local TI match/cache and enrichment/evidence separation tests.
- Deferred threat-intelligence detector activation, provider failure, expired
  indicator, and finding provenance tests.
- No external provider calls in standard tests.
- Frontend live-update invalidation and stale-state tests.

### Verification command

```powershell
Set-Location backend
python -m pytest tests/websocket tests/threat_intelligence tests/detection/test_threat_intel_rule_activation.py -q
Set-Location ..
Set-Location frontend
npm test -- --run
Set-Location ..
```

### Acceptance criteria

- Live updates never bypass backend authorization or expose secrets.
- TI enrichment cannot silently become observed evidence or analyst confirmation.
- External providers are optional and disabled without explicit configuration.

### Risks

- WebSocket session edge cases can create stale or unauthorized UI state.
- External enrichment introduces privacy, rate-limit, and availability risk.

### Rollback point

Disable WebSocket and external providers; retain local investigation and
simulated response functionality.

## P2-05 — Integration, documentation, reproducibility, review, and validation

### Goal

Verify the complete safe workflow, make local reproduction explicit, and
produce the required review/evaluation/validation evidence.

### Inputs

- All approved milestone artifacts and implementation summaries.
- Stage evidence as it becomes available. Formal test results, review findings
  and evaluation results are inputs to final validation after their own gates.

### Files changed

Create or update:

- `README.md`
- `docs/architecture.md`
- `docs/datasets.md`
- `docs/ml-experiments.md`
- `docs/findings-and-incidents.md`
- `docs/rag-and-copilot.md`
- `docs/response-safety.md`
- `docs/reproducibility.md`
- `docs/adr/0001-modular-monolith.md`
- `docs/adr/0002-dataset-specific-features.md`
- `backend/.env.example`
- `backend/requirements.txt`
- `backend/requirements-dev.txt`
- `backend/requirements.lock`
- `frontend/package-lock.json`
- `.github/workflows/ci.yml`
- `backend/scripts/benchmark.py`
- `backend/tests/workflows/test_end_to_end.py`
- `backend/app/core/logging.py` if structured logging is not complete
- `artifacts/implementation-summary.md`
- `artifacts/test-results.md`
- `artifacts/code-review-report.md`
- `artifacts/evaluation-report.md`
- `artifacts/validation-report.md`

### Implementation work

- Pin and lock backend/frontend dependencies; document Python/Node versions.
- Add `.env.example` values without secrets.
- Add CI for focused tests, broad tests, migrations, frontend tests/build, and
  static checks that are actually installed.
- Add structured logs with secret/sensitive-field redaction and correlation IDs.
- Use the separately approved pre-implementation test plan's measurable
  thresholds for ML, RAG, copilot, security, and performance. Thresholds must
  be approved before evaluation execution; this plan defines no results or
  guarantees.
- Document dataset sources, checksums, licenses/citations, preprocessing,
  split policy, index rebuild procedure, model artifact procedure, and safe
  response limitations.
- Add architecture decision records for modular monolith and source-specific
  feature contracts.
- Implement the approved benchmark runner for local workloads and the approved
  end-to-end test for simulation through investigation, authorized human
  submission, second-person approval and simulated execution. Run both at
  their authorized verification gates.
- Run focused tests before broad tests.
- Run Unslop after implementation and before final review; test every accepted
  change.
- Carry P2-05 verification into the separately approved testing, review,
  evaluation and final validation stages.
- Record only evidence-backed status values.

### Tests and evaluations

Keep these responsibilities separate:

- software unit/API/database/frontend tests;
- ML split, leakage, metric, artifact, inference, and monitoring evaluation;
- RAG retrieval, citation, latency, stale-index, and injection evaluation;
- copilot grounding, hallucination, structured-output, uncertainty, provider
  failure, and unsafe-action evaluation;
- security regression for auth, authorization, redaction, secrets, audit,
  approval, and prompt injection;
- performance checks for batch ingestion, retrieval latency, model inference,
  and bounded WebSocket payloads;
- end-to-end simulated investigation and response workflow.

### Verification command

```powershell
Set-Location backend
alembic upgrade head
python -m pytest -q
Set-Location ..
Set-Location frontend
npm test -- --run
npm run build
Set-Location ..
```

### Acceptance criteria

- All claimed commands actually run and exact results are recorded.
- CI reproduces the supported focused checks without secrets.
- Raw datasets remain byte-for-byte unchanged and uncommitted.
- The complete workflow is safe, auditable, and simulated.
- ML/RAG/copilot claims are limited to executed evaluation evidence.
- Each evaluation gate uses thresholds defined and approved in the test plan
  before execution; unrun or threshold-free evaluation is not a pass.
- Final status is one of the approved final statuses only.

### Risks

- Environment-specific dependency or build failures.
- Incomplete coverage across asynchronous/live-update paths.
- Passing educational checks do not establish production suitability.

### Rollback point

Disable incomplete optional features and mark final validation
`NOT READY FOR INTEGRATION TEST` or `BLOCKED - HUMAN DECISION REQUIRED`; do not
delete raw data, provenance, evaluation evidence, or audit history.

## Cross-cutting file responsibilities

### Backend

- `api/`: thin route adapters and authorization dependencies; never business
  logic or unprotected feature routes.
- `auth/`: password hashing, session handling, roles, resource authorization.
- `core/`: configuration, redacted structured logging, and shared policies.
- `database/` and `alembic/`: sessions, UTC types, constraints, migrations.
- `datasets/`: profiling, manifests, source-specific adapters, schemas, splits.
- `ingestion/`: raw/normalized events, adapters, normalization, batching.
- `simulator/`: deterministic scenarios, seeds, expected observations, labels.
- `detection/`: source-specific features, rules, ML detectors, findings.
- `alerts/` and `correlation/`: alert promotion, deduplication, incident links.
- `models/`: persistence models for all approved domain entities.
- `investigations/`: workspace, evidence, notes, hypotheses, timeline.
- `knowledge/`: source registry, chunking, dense/sparse indexes, hybrid
  retrieval, citations, incremental indexing, evaluation.
- `copilot/`: provider abstraction, modes, prompts, redaction, budgets,
  guardrails, structured output, observability.
- `response/`: canonical contracts, state machine, approval enforcement,
  simulated execution, audit; no parallel response service.
- `threat_intelligence/`: local/optional external enrichment only.
- `websocket/`: authenticated bounded notifications.

### Migration dependency order

| Revision | Owner | Depends on |
|---|---|---|
| `0001_auth_foundation` | P1-01 | Empty database |
| `0002_dataset_registry` | P1-02 | `0001_auth_foundation` |
| `0003_events_features_simulations` | P1-03 | `0002_dataset_registry` |
| `0004_findings_alerts` | P1-04 | `0003_events_features_simulations` |
| `0005_investigations_response` | P1-05 | `0004_findings_alerts` |
| `0006_ml_registry` | P2-01 | `0005_investigations_response` |
| `0007_knowledge_registry` | P2-02 | `0006_ml_registry` |

All new protected APIs depend on P1-01 auth and role/resource authorization.
Dataset, event, feature, finding, alert, incident, response, model, knowledge,
and copilot routes remain inaccessible until their owning migration and
authorization tests are in place. P2-03 and P2-04 add no database migration in
this plan unless implementation proves a schema change necessary; such a
change must be assigned a new ordered revision before work proceeds.

### Frontend

- `types/`: typed API/domain contracts.
- `services/`: API clients, query client, auth, and live notifications.
- `hooks/`: server-state queries and live-update subscriptions.
- `layouts/` and `components/common/`: auth-aware navigation, loading,
  errors, accessibility, and status.
- `pages/`: login, dashboard, datasets, findings, alerts, incidents, workspace;
  optional ML/knowledge/copilot views are added only in assigned milestones.
- `components/investigation/`: evidence, findings, timeline, copilot, and
  response panels.
- `store/`: bounded client/live UI state only.

## Common contract sequence

1. Preserve current manifest checksums and source schemas.
2. Register immutable dataset/version/file metadata.
3. Adapt UNSW and CICIDS separately; do not merge incompatible feature sets.
4. Define source-row provenance and generated record IDs when IDs are absent.
5. Normalize to `RawEvent` and `NormalizedEvent` with optional identity.
6. Generate versioned `FeatureWindow` values without labels/future leakage.
7. Run detectors that return typed `Finding` values.
8. Promote findings to alerts, correlate incidents, and create investigations.
9. Add knowledge references separately from incident evidence.
10. Route copilot/analyst recommendations to the canonical response state
    machine.

## ML lifecycle sequence

1. Profile and validate every dataset version.
2. Define source-specific feature contracts and an explicitly limited common
   semantic layer.
3. Select leakage-aware splits; do not merge UNSW and CICIDS by assumption.
4. Fit versioned preprocessing on training data only.
5. Establish untuned baseline models and metrics.
6. Apply training-only class-imbalance handling.
7. Perform bounded hyperparameter tuning on training/validation data only.
8. Select model and threshold on validation results.
9. Evaluate once on the untouched final test set.
10. Generate explainability outputs and inference-schema validation.
11. Store trusted, checksummed model/preprocessing artifacts.
12. Activate through the registry with rollback to the prior active version.
13. Monitor inference volume, latency, missing features, errors, score drift,
    and distribution summaries without auto-retraining.

## RAG and copilot sequence

1. Register approved documents, versions, provenance, trust levels, checksums,
   and stale status.
2. Preprocess structure-aware documents and create citation identifiers.
3. Define chunking, metadata, embedding model/version, and index versions.
4. Build local dense vectors and SQLite FTS5/BM25 sparse indexes.
5. Apply metadata and incident-context filtering.
6. Expose semantic-only and keyword-only retrieval baselines.
7. Fuse ranked results with RRF or a justified equivalent.
8. Configure bounded top-K, relevance thresholds, filters, and fallback policy.
9. Rebuild incrementally; exclude changed/removed stale documents from active
   retrieval while retaining history.
10. Evaluate retrieval quality, citation accuracy, and latency.
11. Add reranking only if evaluation demonstrates insufficient precision and
    after approval.
12. Define copilot modes, context allow-list, redaction, token budgets,
    prompt versions, schemas, provider failure policy, and guardrails.
13. Integrate Groq through the provider abstraction with timeouts/retries/
    rate-limit handling.
14. Evaluate grounding, hallucinations, citations, injection resistance,
    uncertainty, and unsafe-action refusal.
15. Log privacy-aware metadata and audit records without sensitive content.
16. Render evidence, references, interpretations, uncertainty, and
    recommendations; route every action to response approval.

## Testing and evaluation strategy

P2-01 profiling, training and validation and P2-02 index and retrieval
development runs may take place during their implementation milestones with
explicit authorization and development inputs. P2-03 milestone checks use the
mock provider. Milestone approvals use the applicable software and development
evidence and do not wait for held-out or live outcomes.

After implementation, formal testing and review proceed at their separate
approval gates under AGENTS.md. Formal evaluation then runs locked ML
final-test checks, frozen held-out retrieval checks, and live Groq quality
checks only if separately authorized. Use the approved test-plan commands and
thresholds. Preserve failed held-out evidence and require fresh approved
untouched inputs for any revised candidate or protocol. Final validation
follows its own approval and applies to the evaluated scope.

### Software testing

Use Pytest/FastAPI TestClient for backend unit/API/database/workflow tests and
Vitest/React Testing Library for frontend behavior. Run focused tests before
broad suites. Use temporary SQLite databases and tiny deterministic fixtures.

### ML evaluation

Measure precision, recall, F1, false-positive rate, ROC-AUC, PR-AUC, confusion
matrix, per-category metrics, train/scoring time, split leakage, artifact
trust, explainability, and inference monitoring. Do not guarantee performance
before executing experiments.

### RAG evaluation

Use a representative question/reference dataset to evaluate semantic, keyword,
and hybrid retrieval separately for recall@K, precision@K, MRR/nDCG where
appropriate, citation correctness, stale handling, and latency percentiles.

### Copilot evaluation

Evaluate structured output validity, grounding, unsupported-claim rate,
citation accuracy, uncertainty handling, insufficient-evidence fallback,
prompt-injection resistance, provider failure behavior, and unsafe-action
refusal. Live-provider evaluations require separate authorization.

### Security/performance/end-to-end

Test authentication, authorization, redaction, secrets, audit, approval
enforcement, resource ownership, prompt injection, batch ingestion, retrieval
latency, inference latency, WebSocket bounds, and the full deterministic
simulator-to-investigation-to-approved-simulated-response flow.

## Reproducibility and dependency plan

- Pin backend runtime/development dependencies in `backend/requirements.txt`,
  `backend/requirements-dev.txt`, and a generated lock file.
- Keep `requirements-data.txt` for the existing standalone data tool until the
  backend package consumes the same dependency boundary.
- Commit `frontend/package-lock.json` with `frontend/package.json`.
- Provide `backend/.env.example` without secrets.
- Record Python/Node versions and commands in `README.md` and
  `docs/reproducibility.md`.
- Version dataset manifests, preprocessing schemas, model artifacts, embedding
  indexes, prompt templates, and evaluation datasets.
- Provide explicit index rebuild and stale-document handling commands.
- Add `.github/workflows/ci.yml` only after local commands are defined and
  reproducible.
- Use structured, redacted logging with correlation IDs.
- Record architecture decisions under `docs/adr/`.

Dependencies are added only when assigned:

- FastAPI/Uvicorn/Pydantic settings for backend HTTP/configuration;
- SQLAlchemy/Alembic for SQLite persistence/migrations;
- approved password hashing/JWT/session libraries for auth;
- NumPy/scikit-learn/PyArrow for source data and ML;
- React/TypeScript/Vite/Router/Tailwind/TanStack Query/Zustand/Axios/Recharts
  and approved test libraries for the frontend;
- SQLite FTS5 is the sparse index; no dedicated vector database server;
- a local embedding model library is a P2-02 dependency only after model
  selection and approval; its model is versioned locally;
- the Groq provider client is a P2-03 dependency, configured by environment;
- no reranker dependency is added unless retrieval evaluation justifies it.

## Old ThreatLens reuse decisions

| Component | Decision | Use in Trace |
|---|---|---|
| FastAPI/React modular separation | Rewrite with same behavior | Preserve the modular-monolith boundary and redesign around investigation |
| Argon2/password/session/roles/origin checks/throttling | Reuse directly where compatible | Implement before protected routes; verify callers and tests |
| Normalization service | Rewrite with same behavior | Preserve aliases, UTC, sanitization, limits, and notes under Trace provenance |
| Ingestion batching | Rewrite with same behavior | Keep validation/transactions and add dataset version references |
| Simulator scenarios | Rewrite with same behavior | Add deterministic seeds, scenario IDs, expected observations, and safe records-only behavior |
| Seven rule detectors | Rewrite with same behavior | Add applicability, score types, severity policy, common findings, and focused tests |
| Isolation Forest | Rewrite with same behavior | Reuse sound ideas while adding source-specific features, registry, artifacts, and leakage controls |
| Alerts/correlation/investigations | Rewrite with same behavior | Preserve useful workflow with explicit finding/evidence boundaries |
| Response workflow | Replace with new design | One canonical `app/response/` state machine with versioned approvals/idempotency |
| WebSocket notifications | Reuse directly where compatible | Preserve authenticated bounded query invalidation |
| Frontend query/service patterns | Rewrite with same behavior | Use TanStack Query patterns in the Investigation Workspace |
| Old database schema | Replace with new design | Add dataset/feature/training/knowledge/finding provenance and Trace contracts |
| Old AI assistant | Replace with new design | Add Groq provider abstraction, RAG citations, modes, budgets, and safety |
| Old dataset reader | Replace with current adapters | Support actual UNSW Parquet and CICIDS CSV schemas |
| Old roadmap/status documents | Do not carry forward | They contain stale and contradictory implementation status |
| Fictional TI data | Do not treat as production evidence | Use only as clearly labeled enrichment if later approved |

## Risks and rollback policy

- **Schema mismatch:** keep source-specific adapters/contracts and stop rather
  than invent fields. Roll back the adapter only.
- **Auth bypass:** block the milestone, remove the route exposure, and retain
  tests/logs; do not continue to feature work.
- **ML leakage:** invalidate the run/artifact and rerun from the last trusted
  dataset split; never repair metrics by editing results.
- **RAG stale/citation failure:** deactivate the affected index version and
  use a verified keyword-only index only when it still satisfies current
  source approval, authorization, and stale-document constraints; otherwise
  return insufficient evidence.
- **Copilot unsafe/ungrounded behavior:** disable copilot routes/UI while
  preserving manual investigation.
- **Response approval defect:** disable execution and require a new review;
  retain audit history.
- **Dependency/build failure:** pin or roll back the milestone dependency set;
  do not add infrastructure to hide an unresolved failure.
- **Scope expansion:** stop and request approval before adding a feature,
  provider, service, dependency, or side effect.

## Explicit non-goals for this implementation cycle

- No production deployment, high availability, or multi-instance scaling.
- No microservices, Redis, Kafka, Elasticsearch, Kubernetes, Celery, or
  dedicated vector database server without a new approved design.
- No real response actions, shell execution, IP blocking, account changes, or
  evidence deletion.
- No LLM execution, mutation, rule editing, or self-approval tools.
- No final-test training, tuning, threshold selection, or model selection.
- No merging UNSW and CICIDS features without an explicit approved contract.
- No automatic raw-dataset cleaning, rewriting, or Git commit.
- No unsupported schema assumptions or fabricated network identity.
- No broad upload API outside the approved source adapters.
- No automatic retraining, model activation, or index activation from
  monitoring results.
- No optional reranker until retrieval evaluation justifies it.
- No MFA, password reset, production proxy handling, or unrelated deployment
  hardening unless separately approved.
- No feature work outside the current approved milestone.

## Change summary for this revision

### Resolved contradictions

- RAG is now a local hybrid architecture: SQLite FTS5/BM25 plus a versioned
  local dense index, with semantic-only and keyword-only baselines, RRF fusion,
  metadata filters, incremental/stale handling, evaluation, and insufficient-
  evidence fallback. A dedicated vector server remains out of scope without
  approval.
- Human architecture decision recorded: the project owner approved the local
  hybrid RAG change from the previously approved keyword-first technical
  design during this review. This approval covers the architecture change;
  P2-02 follows its milestone prerequisites and approval gate.
- The dependency plan now permits a local embedding dependency only at P2-02
  after model selection/approval, while avoiding a vector database and delaying
  reranking until evaluation justifies it.
- Response functionality has one canonical owner, `backend/app/response/`,
  with separate contracts, approval workflow, simulated execution, idempotency,
  proposal-version binding, and audit.
- Protected routes are sequenced after authentication, authorization, resource
  checks, session handling, password hashing, and auth tests.
- Database persistence is assigned in dependency order: dataset registry
  (`0002`), raw/normalized events, feature windows, and simulation metadata
  (`0003`), findings/alerts (`0004`), investigations/response (`0005`), ML
  registry (`0006`), and knowledge registry (`0007`).
- The threat-intelligence match detector is explicitly inactive until P2-04
  supplies and tests its local provider.
- P1-06 modifies existing P1-01 authentication UI files in place and preserves
  their security behavior.

### New responsibilities

- Dataset profiling/validation and source-specific feature contracts.
- Deterministic simulator with seeds, scenario IDs, expected observations, and
  separate labels.
- All seven approved rule detectors with applicability and score/severity
  behavior.
- Full ML lifecycle: imbalance, bounded tuning, explainability, trusted
  artifacts, inference validation, registry rollback, and monitoring.
- RAG provenance, chunking, embeddings, dense/sparse/hybrid retrieval,
  filtering, incremental indexing, citation checks, and latency evaluation.
- Copilot provider abstraction, prompt versions, budgets, redaction, guardrails,
  safe provider failure, privacy-aware observability, two modes, versioned
  evaluation cases/runner, separate citation-validity and claim-grounding
  checks, and authorized human submission to the response workflow.
- Protected, lightweight ML evaluation and knowledge retrieval inspection
  pages assigned to P2-01 and P2-02.
- Frontend authentication, navigation, dataset registry, findings/alerts,
  incident list, workspace, and later optional ML/knowledge/copilot views.
- Separate software, ML, RAG, copilot, security, performance, and end-to-end
  testing responsibilities.
- Dependency locking, environment templates, CI, structured logging, artifact
  versioning, index rebuild procedures, and architecture decision records.

### Assumptions

- The current Phase 1 manifests/reports remain the source of observed local
  dataset facts and are not regenerated by implementation milestones.
- A local dense index can remain bounded and inspectable for the initial curated
  corpus; scale limitations will be measured rather than assumed away.
- The exact embedding model, vector artifact format, feature split policy, and
  copilot provider client version are selected only in their assigned approved
  milestones.
- Existing old ThreatLens patterns are reference material, not code to copy
  blindly.

### Remaining human decisions

- Approve the initial local embedding model and its dependency at P2-02.
- Approve dataset-specific split policies and feature contracts.
- Approve the first simulator scenarios and expected observations.
- Approve response state names, allowed simulated recommendation types, and
  proposal-version policy.
- Approve the curated RAG source set, trust levels, and evaluation questions.
- Approve Groq credentials/environment for any live-provider evaluation.
- Approve the external Groq data-transfer disclosure/consent policy before
  enabling any live-provider request.
- Approve dataset-specific operational ML thresholds and benchmark resource
  budgets at their assigned gates.
- Approve any reranker, external provider, or infrastructure added after
  evaluation evidence.

## Approval gate

Final planning approval covers this plan, the reconciled design and the test
plan. Their approved scope is frozen. The project owner will initiate P1-01 in
a fresh session. Subsequent milestone, testing, review, evaluation and final
validation gates retain their separate approvals.

IMPLEMENTATION PLAN STATUS: APPROVED
