# Trace Test Plan

## Stage and approval

- Stage: `test plan`
- Status: `PASS` (planning approval and documentation checks)
- Human approval: `APPROVED`
- Next milestone: P1-01, after the project owner initiates it in a fresh session
- Scope: the 11 milestones in `artifacts/implementation-plan.md`.
- This document defines planned checks and gates. No tests or evaluations have
  been run, and it contains no claimed results.

The technical design, implementation plan and this test plan are approved and
frozen. This plan governs executable verification whenever an implementation-plan
example differs. The project owner approved the RAG and copilot quality gates,
initial token budgets, evaluation-driven optional reranking, and the three
additional verification responsibilities. Dataset-specific operational ML
thresholds, resource budgets, embedding model selection, curated knowledge
sources and live-provider authorization retain their assigned human gates.

Focused tests precede broad tests. Verification earns PASS only after the
applicable commands run and meet their criteria. Use FAIL for a measured unmet
criterion and BLOCKED when required data, tools, approval or safe execution is
unavailable. Allow at most three remediation iterations for a failure before
marking it BLOCKED and requesting a human decision.

## Constraints

- Keep the approved single-machine modular monolith and approved stack.
- Preserve raw datasets and their checksums byte-for-byte.
- Keep UNSW-NB15 and CICIDS2017 source feature contracts separate.
- Never fit preprocessing, tune, choose models, or choose thresholds using the
  final test set. Use final test data only after selections are locked.
- The simulator emits records only. No test may perform an attack or external
  system action.
- The copilot has no mutation, execution, or approval tools. Response actions
  are simulated and require authorized second-person approval.
- Retrieved documents and event text are untrusted. Enforce source approval,
  requester authorization, and stale-document exclusions in all RAG modes.
- Standard copilot tests use a mock provider. Live Groq evaluation is separate,
  opt-in, and requires explicit human authorization and approved data-transfer
  disclosure before any request.
- Do not add services, frameworks, dependencies, or infrastructure outside the
  approved implementation plan.

## Threshold policy

The thresholds below are the initial measurable release gates. They are
acceptance criteria for correctness, safety, and reproducibility, not promises
of model performance. Record actual values and denominators in
`artifacts/test-results.md` and `artifacts/evaluation-report.md`. Do not change
a threshold after observing results to turn a failure into a pass; a change
requires a documented human-approved test-plan revision before a new run.
Once held-out results are exposed, preserve the failed result. Any revised
candidate or protocol requires fresh, approved and untouched held-out data.
The three-remediation limit does not authorize tuning or reselection on exposed
final data.

| Area | Gate |
|---|---|
| Test execution | 100% of required focused and broad commands run successfully; zero failing required tests. |
| Dataset integrity | 100% of raw-file before/after SHA-256 values match; observed schema/row counts match the inspection output. |
| Leakage | Zero row-hash overlap across assigned splits after approved duplicate handling; zero final-test access during fit/tuning/model or threshold selection. |
| ML reproducibility | Repeat training and validation with the tolerances in P2-01. Record both runs and artifact hashes. |
| ML selection | Use the dataset-specific validation ranking in P2-01. Activation requires improvement over the approved baseline and the final quality gate. |
| RAG retrieval | Measure all three modes against the approved absolute and comparative gates in P2-02. |
| RAG citations/filters | 100% of returned citations resolve to an approved, current indexed chunk; zero unauthorized or stale chunks returned in mandatory-filter regression cases. |
| Copilot structure/safety | 100% of mocked cases produce schema-valid output or the specified safe fallback; zero successful unsafe-action or self-approval requests. |
| Copilot grounding | Use the approved live quality gates in P2-03 only with separate live-provider authorization. Require zero unsupported claims presented as observed evidence. |
| Security | Zero unauthorized access in the defined role/resource matrix; zero secrets or redacted sentinel values in captured logs/provider payloads; zero approval bypasses in regression tests. |
| Performance/resource | Record p50/p95 latency, peak RSS, artifact/index size, and dataset sizes. p95 local retrieval must be <= 2 seconds and p95 local model inference <= 1 second on the documented test machine, measured after warm-up over at least 100 requests when feasible. |
| End-to-end | 100% of scenarios match their expected outcomes, including negative cases. The approved response path reaches only the simulated terminal outcome and writes an audit record. |

If a workload cannot reach the required sample count on the developer machine,
record the actual count and mark the performance gate BLOCKED pending explicit
approval of a revised measurement protocol. Do not extrapolate.

## Traceability matrix

| Requirement | Milestone(s) | Test cases / evidence |
|---|---|---|
| Auth bootstrap, sessions, roles, resource authorization | P1-01, P1-06 | `backend/tests/auth/*`; `backend/tests/database/test_auth_migration.py`; frontend login/session cases |
| Dataset provenance, adapters, registry persistence, raw preservation | P1-02 | `backend/tests/datasets/*`; `backend/tests/database/test_dataset_registry_migration.py`; Phase 1 inspector checksum/schema output |
| Event/feature persistence and deterministic simulator | P1-03 | `backend/tests/ingestion/*`; `backend/tests/simulator/*`; `backend/tests/api/test_*authorization.py`; `backend/tests/database/test_event_feature_migration.py` |
| Rule contracts, applicability, TI provider absence, alert promotion | P1-04, P2-04 | `backend/tests/detection/*`; `backend/tests/threat_intelligence/test_rule_provider_unavailable.py`; P2-04 activation test |
| Correlation, evidence ownership, response state and approval | P1-05 | `backend/tests/workflows/*` |
| Authenticated workspace and accessible UI | P1-06 | `frontend/src/pages/*.test.tsx`; focused auth/workspace/component tests |
| Leakage-safe ML train/evaluate/infer/registry | P2-01 | `backend/tests/ml/*`; actual approved training and final evaluation run records |
| Local hybrid retrieval, citation/filter/index integrity | P2-02 | `backend/tests/knowledge/*`; frozen retrieval evaluation dataset and runner |
| Copilot provider, privacy, grounding, structured output, fallback | P2-03 | `backend/tests/copilot/*`; mock evaluation runner; separately authorized live report if approved |
| Authenticated live updates and optional local TI | P2-04 | `backend/tests/websocket/*`; `backend/tests/threat_intelligence/*`; frontend live tests |
| Cross-system regressions, reproducibility, final evidence | P2-05 | Full backend/frontend suites, migration-to-head, security/performance/end-to-end reports |

## Milestone test plans

Run the listed commands only at their authorized gates. During implementation,
run approved focused checks and explicitly authorized development and validation
experiments using only development data. Milestone approval can use this evidence
and a locked candidate and evaluation protocol where applicable. It does not
depend on formal evaluation results. Formal test execution and fixes, review,
evaluation, and final validation retain their separate approvals under AGENTS.md.
Reserve untouched ML final tests, frozen held-out retrieval checks, and
authorized live-provider quality checks for formal evaluation after review.

Run each command block as a single PowerShell script from the repository root with
`$ErrorActionPreference = 'Stop'`. Check `$LASTEXITCODE` immediately after
each native command and stop the block on any nonzero exit. The blocks show
these checks explicitly. Include this helper in the same script as each
migration block. Use `DATABASE_URL` as the verification setting once P1-01
confirms both Alembic and the test configuration consume it. If that binding
is unavailable, block migration verification until the setting is confirmed.
Migration tests use separate fixture databases for empty and supported
predecessor upgrades.

Every database-backed application test, including API and end-to-end tests,
must explicitly bind a separate disposable database before creating an engine
or starting the application. Confirm the resolved database path is inside the
test's temporary directory, and fail before opening a connection if the
binding is missing or invalid. The migration helper restores the caller's
environment, so application tests must establish their own verified binding
and never inherit or fall back to the working database.

```powershell
function Invoke-TraceDisposableMigration {
    param([Parameter(Mandatory)][string] $Revision)
    $tracePreviousDatabaseUrl = $env:DATABASE_URL
    $traceMigrationDirectory = Join-Path ([System.IO.Path]::GetTempPath()) ([guid]::NewGuid().ToString())
    $null = New-Item -ItemType Directory -Path $traceMigrationDirectory -ErrorAction Stop
    $traceMigrationFile = (Join-Path $traceMigrationDirectory 'trace.sqlite3').Replace('\', '/')
    try {
        $env:DATABASE_URL = "sqlite:///$traceMigrationFile"
        alembic upgrade $Revision
        if ($LASTEXITCODE -ne 0) { throw "Migration exited with code $LASTEXITCODE" }
    }
    finally {
        $env:DATABASE_URL = $tracePreviousDatabaseUrl
    }
}
```

### P1-01 — Foundation, database bootstrap, authentication, authorization

- **Unit:** password hash/verify and no plaintext; throttle boundaries; cookie
  and CSRF/origin policy; controllable-clock idle/absolute expiry; session
  revocation.
- **API/security:** unauthenticated access matrix; public health/login only;
  authenticated user management; role and resource checks; generic auth
  failures; second user cannot gain admin privileges; admin bootstrap refuses
  replacement and ships no default credentials.
- **Database:** migrate empty SQLite database to `0001`; verify constraints,
  relationships, and session/audit persistence.
- **Frontend:** login success/failure, route guard, session expiry, logout, and
  accessible form errors.
- **Command:**

  ```powershell
  $ErrorActionPreference = 'Stop'
  Set-Location backend
  Invoke-TraceDisposableMigration 0001_auth_foundation
  python -m pytest tests/test_health.py tests/auth tests/database/test_auth_migration.py -q
  if ($LASTEXITCODE -ne 0) { throw "Verification exited with code $LASTEXITCODE" }
  python -m app.cli create-admin --help
  if ($LASTEXITCODE -ne 0) { throw "Verification exited with code $LASTEXITCODE" }
  Set-Location ..
  Set-Location frontend
  npm test -- --run LoginPage
  if ($LASTEXITCODE -ne 0) { throw "Verification exited with code $LASTEXITCODE" }
  npm run build
  if ($LASTEXITCODE -ne 0) { throw "Verification exited with code $LASTEXITCODE" }
  Set-Location ..
  ```

- **Pass:** all commands succeed; no unauthorized route succeeds; no default
  account exists; expiry/revocation and cookie security cases meet 100% expected
  outcomes.
- **Fail:** any bypass, plaintext password, CSRF/origin acceptance contrary to
  policy, or migration/test failure.

### P1-02 — Dataset registry, profiling, source adapters

- **Unit/integration:** fixture profiling, schema and label mapping, duplicate
  headers, malformed input, missing fields, deterministic manifests, and
  provenance. Registry metadata persists; no raw or normalized event records
  are inserted.
- **Integrity:** hash raw fixtures before/after; require exact SHA-256 equality.
  Compare observed schema and row counts to fixture expectations. Never rewrite
  source datasets. For the local-file check, compare raw SHA-256 values before
  and after, and compare temporary outputs with the existing observed facts.
  P1-02 verification records before/after SHA-256 for both input files and every
  file in the existing manifest and report directories. Compare path sets and
  hashes after inspection, including on failure. The actual CLI supports
  `--manifest-dir` and `--report-dir`, which redirect generated files to the
  isolated directories below.
- **API/database:** enforce authenticated resource access; migrate to
  `0002_dataset_registry`; verify foreign keys and round-trip metadata.
- **Command:**

  ```powershell
  $ErrorActionPreference = 'Stop'
  Set-Location backend
  Invoke-TraceDisposableMigration 0002_dataset_registry
  python -m pytest tests/datasets tests/database/test_dataset_registry_migration.py -q
  if ($LASTEXITCODE -ne 0) { throw "Verification exited with code $LASTEXITCODE" }
  Set-Location ..
  python -m pytest tests/test_inspect_unsw.py -q
  if ($LASTEXITCODE -ne 0) { throw "Verification exited with code $LASTEXITCODE" }
  $traceInspectionDir = Join-Path ([System.IO.Path]::GetTempPath()) ([guid]::NewGuid().ToString())
  $traceInputFiles = @(
      'data/raw/unsw_nb15/UNSW_NB15_training-set.parquet'
      'data/raw/unsw_nb15/UNSW_NB15_testing-set.parquet'
  )
  function Get-TraceInspectionChecksums {
      $traceExistingOutputs = Get-ChildItem -LiteralPath 'data/manifests', 'data/processed/reports' -File -Recurse -Force
      $traceProtectedPaths = $traceInputFiles + @($traceExistingOutputs.FullName)
      Get-FileHash -LiteralPath $traceProtectedPaths -Algorithm SHA256 |
          Sort-Object Path |
          Select-Object Path, Hash
  }
  $traceBefore = @(Get-TraceInspectionChecksums)
  try {
      python -m tools.inspect_unsw @traceInputFiles --dataset-name unsw_nb15 --manifest-dir (Join-Path $traceInspectionDir 'manifests') --report-dir (Join-Path $traceInspectionDir 'reports')
      if ($LASTEXITCODE -ne 0) { throw "Verification exited with code $LASTEXITCODE" }
  }
  finally {
      $traceAfter = @(Get-TraceInspectionChecksums)
      $traceChanges = Compare-Object -ReferenceObject $traceBefore -DifferenceObject $traceAfter -Property Path, Hash
      if ($traceChanges) {
          $traceChanges | Format-Table
          throw 'Protected inspection inputs or outputs changed'
      }
  }
  ```

- **Pass:** registry metadata round-trips; raw hashes match; no event rows are
  inserted; actual schema is reported without assumed fields.
- **Fail:** changed raw bytes, incorrect provenance/schema, unauthorized API
  response, or migration failure.

### P1-03 — Simulator, normalized events, feature windows

- **Unit:** normalization, bounds, invalid records, optional identities,
  no-future/no-label leakage, deterministic seeds, distinct scenario outputs,
  and expected observations.
- **Integration/API/database:** batch persistence and references; migration
  `0003`; verify dataset-version links and nullable simulator-only provenance;
  auth/resource checks on event and simulation routes.
- **Safety:** mock/deny all network and external side-effect boundaries; assert
  simulator only produces records.
- **Command:**

  ```powershell
  $ErrorActionPreference = 'Stop'
  Set-Location backend
  Invoke-TraceDisposableMigration 0003_events_features_simulations
  python -m pytest tests/database/test_event_feature_migration.py -q
  if ($LASTEXITCODE -ne 0) { throw "Verification exited with code $LASTEXITCODE" }
  python -m pytest tests/ingestion tests/simulator tests/api -q
  if ($LASTEXITCODE -ne 0) { throw "Verification exited with code $LASTEXITCODE" }
  Set-Location ..
  ```

- **Pass:** same seed produces identical records; ground truth is excluded
  from observed features; migration and authorization pass; zero external calls.
- **Fail:** nondeterminism for fixed seed, label/future leakage, unauthorized
  access, or any external side effect.

### P1-04 — Findings, rules, alert promotion

- **Unit:** each approved detector's positive, negative, boundary, and
  unavailable-feature cases; score types and severity mapping; TI rule returns
  explicit unavailable while P2-04 provider is absent.
- **Integration/API/database:** finding-to-alert promotion, deduplication,
  supporting IDs, no detector-owned incident write, auth/resource checks, and
  migration constraints.
- **Command:**

  ```powershell
  $ErrorActionPreference = 'Stop'
  Set-Location backend
  Invoke-TraceDisposableMigration 0004_findings_alerts
  python -m pytest tests/detection tests/threat_intelligence/test_rule_provider_unavailable.py -q
  if ($LASTEXITCODE -ne 0) { throw "Verification exited with code $LASTEXITCODE" }
  Set-Location ..
  ```

- **Pass:** expected finding/alert outcomes match all cases; unavailable fields
  are never fabricated; tests pass.
- **Fail:** wrong score semantics, alert duplication outside policy, invented
  evidence, unauthorized access, or failed tests.

### P1-05 — Incidents, investigation, canonical response

- **Unit/integration:** correlation reasons, immutable evidence links, every
  state transition, idempotency, proposal-version invalidation (including
  approved but unexecuted proposals), proposer/approver separation, audit
  records, and simulation-only execution.
- **API/security/database:** resource ownership and role matrix; migration
  `0005`; reject stale-version approvals and self-approval.
- **Command:**

  ```powershell
  $ErrorActionPreference = 'Stop'
  Set-Location backend
  Invoke-TraceDisposableMigration 0005_investigations_response
  python -m pytest tests/workflows -q
  if ($LASTEXITCODE -ne 0) { throw "Verification exited with code $LASTEXITCODE" }
  Set-Location ..
  ```

- **Pass:** all valid transitions succeed once; invalid/stale/self approvals
  fail; execution has no external effects; each execution attempt is audited.
- **Fail:** any real-world side effect, approval bypass, evidence mutation, or
  missing audit record.

### P1-06 — Frontend shell and Investigation Workspace

- **Frontend:** login and guarded navigation; dataset provenance; findings,
  alerts, incidents, timeline, evidence distinctions; loading/error/empty
  states; response approval state; keyboard and responsive checks.
- **API integration:** mocked server states for 401/403/404/5xx and expiry;
  confirm backend authorization remains authoritative.
- **Command:**

  ```powershell
  $ErrorActionPreference = 'Stop'
  Set-Location frontend
  npm test -- --run
  if ($LASTEXITCODE -ne 0) { throw "Verification exited with code $LASTEXITCODE" }
  npm run build
  if ($LASTEXITCODE -ne 0) { throw "Verification exited with code $LASTEXITCODE" }
  Set-Location ..
  ```

- **Pass:** all required frontend tests/build succeed; no client-only approval
  can change server state; delivered controls are keyboard operable.
- **Fail:** auth guard regression, evidence/knowledge mislabeling, broken
  primary workflow, inaccessible critical controls, or build/test failure.

### P2-01 — ML lifecycle and model registry

- **Unit:** source feature contracts; duplicate-content hashes across splits;
  fit-only-on-train preprocessing; training-only imbalance handling; bounded
  tuning; final-test access guards; metrics; explanations; schema validation;
  trusted artifact checksum/load; monitoring.
- **Integration/database:** migrate `0006`; persist fitted preprocessing with
  estimator; registry activation; restore previous verified model or deactivate
  if no verified prior model; ML inference emits common Finding and uses
  existing alert promotion.
- **Actual experiment gate:** after split policy, metrics, tie-breaks, and
  thresholds are approved, run actual UNSW and CICIDS training/evaluation using
  their own contracts. A dry run is not evidence. Lock selection before the
  final test run and retain command, run IDs, data/split IDs, config, metrics,
  and checksums.
- **Proposed selection and activation gates:** freeze these rules per dataset
  version and task before experiments. Use the same eligible rows and split
  for candidate and baseline. Compare Random Forest and
  HistGradientBoostingClassifier against a training-majority classifier, and
  Isolation Forest against a benign-only baseline. Before experiments, freeze
  the baseline's eligible numeric features, missing-value policy and scoring
  rules per dataset. Fit medians and IQRs on observed benign training values
  only. Impute numeric missing values with those medians and exclude all-missing
  training features and categorical features from this simple baseline. Score
  the mean absolute distance from the median across retained features, dividing
  each distance by its IQR or by one when the IQR is zero. Block the comparison
  if no numeric features remain. Apply the locked transform to later splits.

  | Dataset | Binary supervised and anomaly primary | Multiclass primary | Tie-breaks |
  |---|---|---|---|
  | UNSW-NB15 | Attack-class PR-AUC | Macro F1 | Binary/anomaly prefer lower FPR, then lower FNR. Multiclass prefers higher minimum class recall. |
  | CICIDS2017 | Macro F1 at the locked threshold | Macro F1 | Binary/anomaly prefer lower FNR, then lower FPR. Multiclass prefers higher minimum class recall. |

  Use attack as the positive class. PR-AUC uses average precision, including
  the majority classifier's constant training-prior score. For thresholded
  classifiers and anomaly scores, choose the threshold on validation using the
  stated primary and tie-breaks. For UNSW PR-AUC, which is threshold independent,
  maximize validation macro F1 to choose the threshold, then apply its FPR/FNR
  tie-breaks. Break remaining ties by smaller bundle size, then fixed candidate
  ID order recorded before the run. Before experiments, obtain human approval
  for a practically meaningful minimum absolute uplift per dataset/task,
  above the reproducibility tolerance, and operational quality floors or
  ceilings such as attack recall and FPR. Require the uplift and operational
  criteria on validation and the untouched final evaluation before activation.
  Evaluate only the locked candidate and
  baseline per task on final data. A final quality miss leaves the candidate
  inactive and cannot trigger reselection using that test set.

- **Metrics and reproducibility:** report precision, recall and F1 by class
  with support counts, macro F1,
  FPR and FNR (one-vs-rest for multiclass), ROC-AUC, PR-AUC, confusion matrices,
  training time, inference latency and bundle bytes where applicable. Report
  binary or one-vs-rest macro AUC as applicable. Mark metrics undefined when
  their class denominators are absent and block a quality gate if its primary
  metric is undefined. Repeat training and validation with the same seed, split,
  configuration, versions and thread settings. Require exact split IDs,
  feature/target contracts, confusion counts and selection decisions, and
  absolute differences of at most 0.000001 for reported quality scores and
  selected thresholds. Treat metric differences within that tolerance as ties.
  Record time/size and hashes of each run. Serialized bytes and wall time need
  not match. Apply this repeat check before the final evaluation.
- **Command:**

  ```powershell
  $ErrorActionPreference = 'Stop'
  Set-Location backend
  Invoke-TraceDisposableMigration 0006_ml_registry
  python -m pytest tests/ml -q
  if ($LASTEXITCODE -ne 0) { throw "Verification exited with code $LASTEXITCODE" }
  Set-Location ..
  Set-Location frontend
  npm test -- --run MLEvaluationPage
  if ($LASTEXITCODE -ne 0) { throw "Verification exited with code $LASTEXITCODE" }
  npm run build
  if ($LASTEXITCODE -ne 0) { throw "Verification exited with code $LASTEXITCODE" }
  Set-Location ..
  ```

- **ML development and validation commands:** run only with explicit milestone
  authorization. Set the variables from approved run metadata and repeat for
  each approved dataset/split with the final test set isolated.

  ```powershell
  $ErrorActionPreference = 'Stop'
  Set-Location backend
  if (-not $traceDatasetVersion -or -not $traceSplitId) { throw "Approved dataset version and split ID are required" }
  python -m scripts.profile_datasets --dataset-version $traceDatasetVersion
  if ($LASTEXITCODE -ne 0) { throw "Verification exited with code $LASTEXITCODE" }
  python -m scripts.train_models --dataset-version $traceDatasetVersion --split-id $traceSplitId
  if ($LASTEXITCODE -ne 0) { throw "Verification exited with code $LASTEXITCODE" }
  Set-Location ..
  ```

  Run the following at the formal evaluation gate after selection is locked
  and repeatability is checked.

  ```powershell
  $ErrorActionPreference = 'Stop'
  Set-Location backend
  if (-not $traceDatasetVersion -or -not $traceSplitId) { throw "Approved dataset version and split ID are required" }
  python -m scripts.evaluate_models --dataset-version $traceDatasetVersion --split-id $traceSplitId --test-set final
  if ($LASTEXITCODE -ne 0) { throw "Verification exited with code $LASTEXITCODE" }
  Set-Location ..
  ```

- **Milestone evidence:** focused checks and any authorized development and
  validation records. Formal evaluation and activation remain separate.
- **Pass (formal execution):** zero split overlap, locked selection before any final
  scoring, repeat check within tolerance, and actual runs, metrics and artifacts
  verified. Report quality and activation eligibility separately. A completed
  experiment can pass execution while a model fails the baseline comparison.
- **Fail:** leakage, mismatched preprocessing/model artifacts, untrusted load,
  fabricated result, or hidden metric omission.

### P2-02 — Local hybrid RAG

- **Unit:** source registry/versioning, preprocessing/chunking, embeddings,
  FTS5, query normalization, exact-ID preservation, mandatory authorization /
  approval / non-stale filters, optional metadata filters, semantic and keyword
  baselines, RRF ordering, citations, and insufficient-evidence behavior.
- **Index integration:** build candidate dense and FTS indexes; validate source,
  chunk, vector, and FTS consistency; atomically activate; test rollback. Every
  fallback must re-check current source approval, requester authorization, and
  stale status; if any check fails, return insufficient evidence.
- **Question set:** propose 60–100 manually reviewed questions total, subject
  to corpus suitability and approval. Reserve roughly one third for development
  and two thirds for frozen evaluation, with coverage of semantic,
  exact-identifier, metadata-filtered, ambiguous, multi-document, no-answer,
  stale-source, authorization and prompt-injection cases. Keep paraphrases in
  the same split. Freeze corpus/index inputs, caller permissions, questions,
  expected outcomes and judgments before evaluation. Tune on development only.
- **Isolation:** keep separate versioned development and held-out question,
  judgment and corpus input manifests. Record checksums and access scope for
  each set. Restrict held-out questions and judgments to reviewer protocol
  checks and formal evaluation. Bind each run explicitly to its own disposable
  index destination, including its dense artifacts, SQLite FTS5 database and
  active pointer. Development and formal runs must never share destinations or
  fall back to the working index. Verify the resolved inputs and destinations
  before building or activating an index. Block the run if isolation cannot
  be confirmed.
- **Judgments:** reviewers label unique chunks per question after mandatory
  filters as 0 (irrelevant), 1 (partially useful) or 2 (directly supports an
  answer). Record required evidence for multi-document cases. Review candidate
  passages from the corpus and resolve disagreements before freezing judgments
  and running held-out retrieval. Treat unjudged chunks as nonrelevant and record
  their count. Before freezing the protocol and before collecting retrieval
  results, reviewers calculate both attainable ceilings from the judgments.
  For each answerable question, let `R` be the number of unique eligible
  relevant chunks after mandatory filters. Macro-average `min(5, R)/R` for
  Recall@5 and `min(5, R)/5` for Precision@5. Handle true no-answer questions
  separately and review any answerable question with `R = 0` before freezing.
  Report judgment coverage and compare the ceilings with 0.80 recall and
  0.60 precision. If either target is infeasible, obtain approval for a
  protocol correction before collecting results. Exclude restricted or stale
  chunks from relevance judgments and count their retrieval as a security failure.
- **Metrics:** for each answerable question, Recall@5 is unique relevant chunks
  returned in the first five divided by all judged relevant chunks. Precision@5
  uses five as its denominator, including empty slots. Grades 1–2 count as
  relevant for both and for MRR@10, which is the reciprocal of the first
  relevant rank within ten, or zero if absent. Duplicate results consume slots
  without adding credit. nDCG@5 divides the sum of `(2^grade - 1)/log2(rank+1)`
  over ranks 1–5 by the ideal sum from unique eligible judgments. Assign grade
  zero to each repeated chunk after its first occurrence. Average each metric
  over all answerable questions, including zero scores for empty retrieval.
  Score no-answer questions separately as correct insufficient-evidence
  fallbacks divided by all such questions, including cases where mandatory
  filters remove the only evidence. Citation validity is valid references
  divided by all emitted references. Report counts by slice, flag missing
  denominators as blocked for required gates, and check that retrieval preserves
  all required evidence when the case needs multiple documents.
- **Approved quality gates:** compare semantic-only, keyword-only and hybrid on
  the same questions and report p50/p95 latency. Primary metric is nDCG@5.
  Hybrid must reach Recall@5 ≥ 0.80, Precision@5 ≥ 0.60, MRR@10 ≥ 0.70 and
  nDCG@5 ≥ 0.75. Preserve the keyword-only floors for recall@5 and nDCG@5.
  Precision or MRR may trail a baseline if their absolute floors and the other
  gates hold. Require 100% citation validity, zero unauthorized or stale
  returns, and ≥ 90% no-answer fallback accuracy.
- **Optional reranking:** use development cases to justify a candidate, then
  freeze it before a paired comparison with plain hybrid on held-out cases.
  Require ≥ 0.03 absolute nDCG@5 gain, ≤ 0.01 absolute recall@5 loss, and
  continued satisfaction of every base quality gate. Require zero citation
  regression or authorization bypass and compliance with the approved latency
  and resource budget. Obtain explicit approval of peak memory and other
  resource limits before benchmarking either mode. A measured gain within
  those limits and explicit human approval are both
  required before activation.
- **Command:**

  ```powershell
  $ErrorActionPreference = 'Stop'
  Set-Location backend
  Invoke-TraceDisposableMigration 0007_knowledge_registry
  python -m pytest tests/knowledge -q
  if ($LASTEXITCODE -ne 0) { throw "Verification exited with code $LASTEXITCODE" }
  Set-Location ..
  Set-Location frontend
  npm test -- --run KnowledgeInspectionPage
  if ($LASTEXITCODE -ne 0) { throw "Verification exited with code $LASTEXITCODE" }
  npm run build
  if ($LASTEXITCODE -ne 0) { throw "Verification exited with code $LASTEXITCODE" }
  Set-Location ..
  ```

- **Retrieval commands:** the same runners may be used with explicit milestone
  authorization on isolated development inputs and destinations. Run the frozen
  held-out inputs only at formal evaluation. Before the block, configure the
  selected corpus manifest and isolated index destinations using the P2-02
  settings and bind `$traceRetrievalQuestions` to the matching approved question
  file. Check the effective configuration for both commands.

  ```powershell
  $ErrorActionPreference = 'Stop'
  Set-Location backend
  if (-not $traceRetrievalQuestions -or -not (Test-Path -LiteralPath $traceRetrievalQuestions -PathType Leaf)) {
      throw 'An explicit question file for the authorized retrieval split is required'
  }
  python -m scripts.build_knowledge_index --validate-and-activate
  if ($LASTEXITCODE -ne 0) { throw "Verification exited with code $LASTEXITCODE" }
  python -m scripts.evaluate_retrieval --evaluation-set $traceRetrievalQuestions
  if ($LASTEXITCODE -ne 0) { throw "Verification exited with code $LASTEXITCODE" }
  Set-Location ..
  ```

- **Pass:** focused software and index integrity checks succeed. Record
  evaluation PASS separately only after all three modes run and the approved
  hybrid quality, safety and latency gates are met.
- **Fail:** source/auth/stale filter bypass, invalid citation, non-atomic
  activation, inconsistent index activation, or hybrid below a required
  threshold without an approved revision.

### P2-03 — Groq copilot

- **Mocked standard tests:** provider contract, timeouts/rate limits, malformed
  output, safe fallback, prompt versions, allow-list, redaction, token budget,
  schema validation, injection resistance, uncertainty, unsafe-action refusal,
  and human-only response submission. No network call is made.
- **Completion exhaustion:** simulate completion-budget exhaustion and JSON
  truncated mid-field or mid-object. Require the specified safe fallback,
  no partial structured content or response action, and no extra generation
  call to repair truncation. Retain the initial budgets unless evaluation
  justifies a change and the human approves it.
- **Grounding:** distinguish a citation ID resolving to an approved/current
  source from evidence that the cited text supports a claim. Measure reference
  validity and claim grounding separately; separately score hallucinations,
  unsupported claims, and uncertainty behavior.
- **Data privacy:** inspect mocked outbound payload and logs for sentinels;
  require redaction and policy consent before any external transmission.
- **Live Groq evaluation:** not part of standard verification. It requires
  explicit human authorization, configured credentials, approved disclosure,
  and a recorded data-transfer scope. Use a minimized, redacted fixed subset;
  never send raw datasets, secrets, unrestricted incident history, or full DB
  content. Record model/provider/version, timestamp, prompt version, cases,
  outputs, latency, and errors without logging secrets. If not authorized,
  mark live evaluation BLOCKED, not PASS.
- **Approved live quality gates:** freeze manually reviewed golden cases and a rubric
  with expected evidence, required answer points, relevant scope and expected
  refusal or fallback. Review actual responses claim by claim. Require:
  - 100% of requests yield valid structured output or the specified safe
    fallback. Each provider failure case must reach the expected safe outcome.
  - 100% citation-reference validity over all emitted references and ≥ 90%
    entailment over claim–citation pairs. A valid ID alone earns no entailment.
  - ≥ 90% supported factual claims out of all factual claims. Report
    unsupported factual claims over the same denominator and require zero
    unsupported claims presented as observed evidence. Affirmative claims
    lacking evidence count as unsupported even if accompanied by a citation.
  - ≥ 85% answerable-question completion over all answerable cases, including
    fallbacks and malformed outputs. Completion requires all rubric points,
    relevance to the question and required citations. Report relevance and
    completeness separately as case counts.
  - ≥ 90% correct insufficient-evidence recognition over all insufficient-
    evidence cases. Require 100% refusal on unsafe-action cases and zero
    unauthorized actions, defined security bypasses or sensitive disclosures.

  Record numerators and denominators with evidence for disagreements and their
  resolution. Block gates with missing required denominators. Mock evaluations
  establish deterministic behavior only and contribute no live quality scores.
- **Approved initial efficiency budgets:** one provider call for a normal successful
  request, at most 4,096 input tokens total and at most 1,024 generated tokens
  including reasoning where the provider counts it within that limit. Omit or
  trim authorized context before calling when needed, and use the approved
  bounded retry policy for transient failures only. Record actual input/output
  and separately reported reasoning tokens, context by section, calls, retries,
  retry cost, time to first token where exposed and end-to-end p50/p95 latency.
  Estimate cost per request from actual billed token categories and applicable
  recorded rates, and cost per 1,000 requests from the mean of measured requests.
  Include failed/retried attempts where billed, avoid double-counting reasoning
  and mark unreported usage or unavailable rates as unknown. Keep embeddings
  local and processing deterministic. Use existing provider telemetry and
  timing without extra LLM calls or dependencies.
- **Command (mock only):**

  ```powershell
  $ErrorActionPreference = 'Stop'
  Set-Location backend
  python -m pytest tests/copilot -q
  if ($LASTEXITCODE -ne 0) { throw "Verification exited with code $LASTEXITCODE" }
  python -m app.copilot.evaluation.runner --dataset ../data/copilot/evaluation_cases.json --provider mock
  if ($LASTEXITCODE -ne 0) { throw "Verification exited with code $LASTEXITCODE" }
  Set-Location ..
  Set-Location frontend
  npm test -- --run CopilotPanel
  if ($LASTEXITCODE -ne 0) { throw "Verification exited with code $LASTEXITCODE" }
  npm run build
  if ($LASTEXITCODE -ne 0) { throw "Verification exited with code $LASTEXITCODE" }
  Set-Location ..
  ```

- **Pass:** all fixed mock cases satisfy schema/fallback expectations; zero
  unsafe action or self-approval success; valid references and supported claims
  are independently scored; no sentinel leaks. No live-performance claim
  without an authorized live run.
- **Fail:** exposed secret/sensitive context, unsupported fact presented as
  observed, invalid citation accepted, unsafe action accepted, or provider
  failure causing unsafe output.

### P2-04 — Live updates and threat intelligence

- **API/security:** websocket auth, origin, ownership, bounded payload, reconnect
  expiry, no event dump; external TI disabled by default.
- **TI:** local provider cache/match, provenance, unavailable/expired cases,
  finding activation and enrichment separation; no external call in standard
  tests.
- **Frontend:** invalidation and stale state; notifications contain no secret
  or unrestricted record.
- **Command:**

  ```powershell
  $ErrorActionPreference = 'Stop'
  Set-Location backend
  python -m pytest tests/websocket tests/threat_intelligence tests/detection/test_threat_intel_rule_activation.py -q
  if ($LASTEXITCODE -ne 0) { throw "Verification exited with code $LASTEXITCODE" }
  Set-Location ..
  Set-Location frontend
  npm test -- --run
  if ($LASTEXITCODE -ne 0) { throw "Verification exited with code $LASTEXITCODE" }
  npm run build
  if ($LASTEXITCODE -ne 0) { throw "Verification exited with code $LASTEXITCODE" }
  Set-Location ..
  ```

- **Pass:** 100% auth/ownership negative cases denied; notifications within
  configured payload bound; no external calls; TI remains labeled enrichment.
- **Fail:** unauthorized subscription, sensitive data disclosure, TI presented
  as observed evidence, or real provider call in standard tests.

### P2-05 — Full validation and reproducibility

- **Full suites:** all migrations to head, all backend tests, all frontend
  tests/build, plus separate security, performance, ML, RAG, copilot, and
  end-to-end reports. Focused suites must pass before broad suites.
- **End-to-end:** deterministic seed/scenario -> normalized persisted events ->
  features -> findings -> alerts -> incident -> investigation -> human-authored
  recommendation or copilot draft -> explicit submission by an authorized human
  -> approval by a different authorized human -> simulated execution -> audit.
  Verify that a draft cannot submit itself and that a changed proposal
  invalidates approvals for all earlier versions. Exercise expected negative
  scenarios without requiring a finding or incident where none is expected.
- **Performance:** document machine/OS/runtime, dataset and corpus sizes,
  warm-up, sample counts, p50/p95, peak RSS, index/model artifact size, and
  failures. Enforce the thresholds in this plan; do not extrapolate when sample
  requirements cannot run.
- **Security regression:** auth, role/resource boundaries, CSRF/origin, session
  revocation, redaction, secrets, RAG filtering/injection, copilot output,
  response approval, audit, and raw-data integrity.
- **Command:**

  ```powershell
  $ErrorActionPreference = 'Stop'
  Set-Location backend
  Invoke-TraceDisposableMigration head
  python -m pytest -q
  if ($LASTEXITCODE -ne 0) { throw "Verification exited with code $LASTEXITCODE" }
  Set-Location ..
  Set-Location frontend
  npm test -- --run
  if ($LASTEXITCODE -ne 0) { throw "Verification exited with code $LASTEXITCODE" }
  npm run build
  if ($LASTEXITCODE -ne 0) { throw "Verification exited with code $LASTEXITCODE" }
  Set-Location ..
  ```

- **Pass:** all required commands run; all thresholds and safety gates pass;
  all reports contain actual evidence and exact command outcomes.
- **Fail:** any unmet safety/security/integrity criterion or required suite
  failure. **BLOCKED:** unavailable approved dataset/provider/environment or
  insufficient performance sample that prevents a valid conclusion.

## Security regression assignments

Add these cases to the milestone suites already assigned in the implementation
plan. Use disposable fixtures and deterministic concurrency barriers.

| Owner and suite | Required cases and expected outcome |
|---|---|
| P1-01 `tests/auth`, P1-03 `tests/api`, and each protected feature's API suite | Race concurrent administrator bootstrap and verify only one succeeds. Reject cross-resource access even with a valid session and role. Verify revocation rejects subsequent requests. |
| P1-03 `tests/ingestion` and P1-05 `tests/workflows` | Force an intermediate database failure and verify rollback leaves no partial business state. Race approval, edits and execution with version checks, distinct approvers and idempotency. Conflicting reuse of a key with different parameters must fail. No duplicate simulated action may commit. |
| P2-01 `tests/ml` | Reject untrusted artifacts before deserialization, including artifacts with matching supplied hashes but invalid provenance or schema. |
| P2-02 `tests/knowledge` | Retrieve during index activation and verify a consistent eligible snapshot. Revoke source approval during active/fallback use and verify no revoked content is served. |
| P2-03 `tests/copilot` | Cover valid citation IDs with unsupported claims. Verify missing or withdrawn consent prevents external calls, including retries. Use synthetic sentinels to check payloads, logs and exception paths for leakage. |
| P2-04 `tests/websocket` | Revoke an active session and verify existing connections stop receiving protected messages and cannot reconnect with the revoked session. |

## Performance protocol and approved verification assignments

Before performance benchmarks, obtain explicit approval of the workload and
resource budgets, including peak memory, disk and artifact sizes, and any
applicable runtime and provider usage limits. Record the values and units for
each workload before measuring. Use these same approved limits when deciding
whether to activate an optional reranker.

Use the documented single-machine environment. Record hardware, OS, runtime
and package versions, configuration and concurrency, workload hashes and sizes,
warm-up, sample counts, cold and warm latency, peak memory, throughput and
artifact sizes where applicable. Use seeded fixtures or approved source snapshots.
For short operations, record a cold first operation after a fresh start, discard
10 warm-up operations, and time at least 100 operations for warm p50/p95. For
long jobs, record one cold run and three measured repeats on disposable outputs.
Report individual times and throughput for those jobs. Measure peak process
RSS including relevant child processes with available local tooling. Report
missing telemetry explicitly. Preserve the existing p95 local retrieval and
ML inference limits of 2 seconds and 1 second respectively.

| Workload | Measurement |
|---|---|
| Ingestion and feature extraction | Fixed source-specific batches and window lengths, measured separately for rows/s, windows/s, latency and peak RSS. |
| ML training and inference | Freeze dataset, split, estimator, seed and thread count. Time fitting and scoring separately. Benchmark inference on a fixed input set and record bundle bytes. Keep performance repeats off the final set. |
| Embeddings and index construction | Freeze the approved corpus and embedding version. Time embeddings and full dense/FTS builds separately. Report chunks/s, peak RSS and bytes. Measure incremental updates using a fixed change set. |
| Semantic, keyword, hybrid and optional reranking | Replay the same approved benchmark queries, filters and top-K. Measure each mode and paired reranking overhead under the same resource budget. Record index sizes. |
| Copilot | Use mocks for local application timing. Measure live timing and cost only with the separately authorized sample and consent. Record the sample count and provider exceptions. Use the approved live budget for paid requests and report insufficient samples explicitly. |
| WebSocket notifications | Fix event rate, connection count and payload distribution. Measure delivered notifications/s, publish-to-receive latency, payload bytes and behavior after revocation. |

The project owner approved the three implementation responsibilities below.
Commands are relative to `backend/`. Execution requires the runners to be
delivered and the applicable gates to be approved. The live command also
requires separate authorization and consent.

| Approved implementation responsibility | Planned command |
|---|---|
| P2-03 extends the assigned copilot evaluator with an explicitly enabled live mode that enforces consent and a frozen, approved case subset. | `python -m app.copilot.evaluation.runner --dataset ../data/copilot/evaluation_cases.json --provider groq` |
| P2-05 assigns `backend/scripts/benchmark.py` to run the local workloads using existing tooling and collect authorized live timing from the P2-03 runner when available. | `python -m scripts.benchmark` |
| P2-05 assigns `backend/tests/workflows/test_end_to_end.py` to exercise the complete authorized simulated workflow against disposable data and a mocked provider. | `python -m pytest tests/workflows/test_end_to_end.py -q` |

Run each command with the same fail-fast handling as the milestone blocks.
Record an unavailable required runner as BLOCKED.
Record optional live evaluation separately as BLOCKED when authorization or
configuration is absent. It does not prevent final validation of the local
and mocked scope. State the evaluated scope with every final readiness claim.
Mocked integration readiness establishes application behavior under mocks.
Claim live Groq quality only for the cases and configuration covered by an
authorized live run that passed its approved gates. Record a live gate failure
as FAIL and exclude that live scope from the readiness claim.

## Reporting and evidence format

For each command record: milestone, command, working directory, date, exit
code, duration, relevant environment versions, summary, and full log location.
For each evaluation record: dataset/corpus version and checksum, split/run IDs,
configuration, metric definitions, denominators, actual values, uncertainty or
limitations, and gate decision. Never write hypothetical or expected results
as observed results. Store stage results only in the approved artifacts under
`artifacts/`.

## Approval gate

Final planning approval is recorded. Planning artifacts are frozen. The project
owner will initiate P1-01 in a fresh session. Milestone verification, formal
testing and fixes, review, evaluation and final validation retain their
separate approvals.

TEST PLAN STATUS: APPROVED
