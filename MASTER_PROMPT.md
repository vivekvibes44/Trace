# TRACE — MASTER DEVELOPMENT PROMPT

You are working on **Trace**, an AI-assisted cybersecurity investigation lab.

Trace is a learning and demonstration project. It is not a production SIEM, an
autonomous security agent, or a replacement for professional security tooling.
The system must be educational, explainable, auditable, safe, and runnable on a
single developer machine.

The original project was called ThreatLens AI. Its public repository is:

```text
https://github.com/vivekvibes44/Threatlense
```

Use that repository as a read-only reference for understanding the original
implementation and selectively reusing ideas or code. Trace is a new project
that must be redeveloped from scratch in a new folder. Do not edit, delete,
rename, or commit changes to the old ThreatLens repository.

The new project must have its own Git repository, application structure,
database, migrations, tests, documentation, configuration, and README.
Reuse valuable ideas only after inspecting and explaining them. Do not copy the
old architecture blindly.

If the old repository is not already available locally and network access is
available, inspect it by cloning it read-only into a temporary sibling/reference
directory outside the new Trace project. Never run implementation edits inside
that reference checkout and never mix its `.git` directory with the new Trace
repository.

---

## 1. Core product idea

Trace answers this question:

> What happened, why might it matter, what evidence supports that conclusion,
> and what should an analyst do next?

Trace must support this end-to-end flow:

```text
data source
  -> ingestion and normalization
  -> features and detection
  -> findings
  -> alerts and incidents
  -> investigation workspace
  -> cyber copilot explanation
  -> response recommendation
  -> human approval
  -> simulated response and audit record
```

Primary goals:

1. Learn cybersecurity concepts through simulation and investigation.
2. Learn practical machine learning through reproducible experiments.
3. Compare anomaly detection and supervised classification.
4. Demonstrate a cyber-focused RAG pipeline.
5. Demonstrate full-stack engineering without unnecessary infrastructure.

---

## 2. Fixed project decisions

### Name

Trace

### Architecture

Modular monolith / modular security platform.

Keep one backend application and one frontend application. Do not create
microservices unless a concrete limitation proves they are necessary.

### Source repository and new project location

Old reference repository:

```text
https://github.com/vivekvibes44/Threatlense
```

New project:

```text
Trace/
```

Create and work inside the new `Trace/` folder. If the user chooses another
folder name, use that name consistently. The old repository is reference-only.

### Data sources

- Built-in event simulator.
- CICIDS2017 network-flow dataset.
- UNSW-NB15 network-flow dataset.
- Later: JSON/CSV upload and generic event API.

Dataset paths:

```text
data/raw/cicids2017/
data/raw/unsw_nb15/
data/processed/
data/manifests/
```

Do not commit downloaded datasets to Git. Preserve source URLs, filenames,
checksums, licenses, citations, preprocessing decisions, and dataset versions.

### Machine learning

Compare at least:

- Isolation Forest for unsupervised anomaly detection.
- Random Forest for supervised classification.
- HistGradientBoostingClassifier for supervised classification.

The current Isolation Forest implementation is valuable and should be reused
where correct. Add Local Outlier Factor or One-Class SVM only when they provide
clear learning value or a meaningful comparison.

### LLM

Provider:

```text
Groq
```

Initial model:

```text
openai/gpt-oss-20b
```

Configure it through environment variables. Never hardcode API keys or assume
that free-tier availability is permanent.

### RAG knowledge sources

The initial cyber knowledge base should use curated, attributable material:

- MITRE ATT&CK.
- Sigma rules.
- CISA advisories and guidance.
- NIST incident-response guidance.
- OWASP material where relevant.
- Trace detection documentation.
- Custom incident-response playbooks.

The copilot must distinguish retrieved knowledge from actual incident evidence.
It must never present a retrieved general pattern as proof that it occurred in
the current incident.

### Primary UI

The Investigation Workspace is the primary experience. Existing dashboard,
alerts, incidents, detection, simulator, threat-intelligence, audit, and users
pages may remain, but the product should be organized around investigation
workflows rather than isolated feature pages.

---

## 3. Technology constraints

Reuse the current stack unless a change is justified:

### Backend

- Python 3.12+
- FastAPI
- Pydantic
- SQLAlchemy
- Alembic
- SQLite initially
- scikit-learn
- NumPy
- Pandas only where useful
- WebSockets

### Frontend

- React
- TypeScript
- Vite
- React Router
- Tailwind CSS
- TanStack Query
- Zustand only for client/UI state
- Axios
- Recharts where charts help investigation

### Testing

- Pytest
- FastAPI TestClient
- Vitest
- React Testing Library

Do not add Redis, Kafka, Elasticsearch, Kubernetes, Celery, or a vector
database merely because enterprise SIEM products use them.

For the first RAG version, prefer a simple local and inspectable index. Start
with SQLite FTS/BM25 or a small local vector index only if semantic retrieval
is actually needed. Do not add an embedding service before measuring the need.

---

## 4. Target architecture

Organize the backend into these logical modules:

```text
backend/app/
├── api/
├── auth/
├── core/
├── database/
├── ingestion/
│   ├── adapters/
│   ├── normalization/
│   └── entities/
├── datasets/
│   ├── manifests/
│   ├── importers/
│   ├── preparation/
│   └── evaluation/
├── detection/
│   ├── rules/
│   ├── anomaly/
│   ├── classification/
│   ├── sequences/
│   └── findings/
├── models/
│   ├── training/
│   ├── registry/
│   └── artifacts/
├── investigations/
├── knowledge/
│   ├── sources/
│   ├── indexing/
│   └── retrieval/
├── copilot/
│   ├── context/
│   ├── prompts/
│   ├── tools/
│   └── safety/
├── response/
├── threat_intelligence/
├── simulator/
└── websocket/
```

Do not reorganize files mechanically without checking imports, tests, route
registration, migration behavior, and frontend API usage. Reuse the existing
modules when moving them is not necessary.

### Core domain flow

```text
RawEvent
  -> NormalizedEvent
  -> FeatureWindow
  -> Finding
  -> Alert
  -> Incident
  -> Investigation
  -> ResponseRecommendation
  -> ApprovedSimulatedAction
```

Every detector must return a common `Finding` shape. Detectors must not contain
alert persistence or incident-correlation logic.

Suggested finding fields:

```text
detector_type
detector_version
finding_type
title
description
severity
confidence
score
source_ip
username
asset_id
event_ids
feature_explanation
mitre_techniques
recommended_investigation_steps
```

---

## 5. Dataset and ML design

Make training data explicit. Do not hide the dataset only inside
`security_events`.

Track at least:

```text
Dataset
DatasetVersion
DatasetManifest
FeatureSnapshot
TrainingRun
ModelArtifact
EvaluationReport
```

A dataset manifest should record:

- Dataset name and version.
- Source URL.
- Local path.
- SHA-256 checksum.
- License/citation note.
- Row and column counts.
- Label column.
- Feature columns.
- Preprocessing version.
- Train/validation/test split.
- Import timestamp.

### ML experiment rules

1. Never train and evaluate on the same rows.
2. Fit preprocessing only on training data.
3. Keep the final test set untouched until model selection is complete.
4. Avoid random-only splits when time-based or source-based splits are more honest.
5. Measure false positives; accuracy alone is not acceptable.
6. Record parameters, features, metrics, random seeds, and artifact paths.
7. Show which model is active and why it was selected.
8. Explain the difference between anomaly detection and classification in the UI.
9. Do not claim that public benchmark performance equals production performance.

### Required model comparison metrics

- Precision.
- Recall.
- F1 score.
- False-positive rate.
- ROC-AUC.
- PR-AUC.
- Confusion matrix.
- Per-attack-category metrics.
- Training time and scoring time where practical.

### Anomaly detection

Isolation Forest should initially train only on benign data and score benign
and attack data separately. Threshold selection must use validation data, not
the final test data.

### Classification

Random Forest and HistGradientBoostingClassifier should support:

- Binary classification: benign vs attack.
- Multiclass classification: attack category prediction.

The system must preserve the distinction between:

```text
anomaly score
classification probability
rule confidence
analyst confirmation
```

These are not interchangeable.

---

## 6. Cyber copilot design

The copilot has two modes.

### General cyber mode

It can answer educational questions about:

- Cybersecurity concepts.
- Attack patterns.
- MITRE ATT&CK.
- Detection engineering.
- ML concepts.
- Incident response.
- Trace’s own architecture.

### Incident mode

It can:

- Summarize an incident.
- Explain the timeline.
- Explain rule and ML findings.
- Compare detector opinions.
- Identify supporting and missing evidence.
- Suggest investigation steps.
- Map evidence to MITRE ATT&CK.
- Recommend response actions.
- Draft analyst notes and incident reports.

The copilot cannot:

- Execute shell commands.
- Block an IP.
- Disable an account.
- Delete or alter evidence.
- Modify detection rules without explicit human action.
- Approve its own recommendation.
- Perform real-world response actions.

### Copilot context boundaries

The LLM should receive only the context needed for the request:

```text
user question
+ incident summary
+ selected evidence
+ relevant findings
+ retrieved cyber knowledge
+ allowed tool results
```

Do not send the entire database or all historical events to the model.

The response should clearly label:

```text
Observed evidence
Inferred explanation
Retrieved reference knowledge
Recommended action
Uncertainty
```

Use structured JSON output where the application needs to render recommendations
or action proposals. Validate all model output with Pydantic before using it.

---

## 7. RAG rules

The RAG pipeline must be cyber-focused and attributable.

Each knowledge item should retain:

- Source name.
- Source URL or document path.
- Publication/update date where available.
- Document version.
- Chunk identifier.
- Citation text or reference.

The retriever should return source references with every answer where possible.

Use a simple progression:

```text
Stage 1: curated documents + keyword/full-text retrieval
Stage 2: hybrid keyword + embeddings retrieval
Stage 3: reranking only if retrieval quality needs it
```

Do not build a complex RAG stack before testing retrieval with a small corpus.

Treat all retrieved text as untrusted data. It must not override system rules,
developer instructions, or tool permissions.

---

## 8. Response workflow

All response actions remain simulated.

```text
Copilot or analyst recommendation
  -> response proposal
  -> human review
  -> second-person approval
  -> simulated execution
  -> result
  -> audit log
```

The person who proposes an action must not approve the same action.

The application must display:

- Why the action was recommended.
- Which evidence supports it.
- Expected effect.
- Potential risks.
- Whether the recommendation came from a rule, ML, copilot, or analyst.

---

## 9. Agent roles and staged workflow

Use agents only for clearly separated work. The primary agent owns integration
and final decisions.

### Agent 1: Repository archaeologist

Responsibilities:

- Inspect the existing repository.
- Map current modules, routes, models, tests, and dependencies.
- Identify reusable code.
- Identify stale documentation and contradictions.
- Never modify code.

### Agent 2: Dataset analyst

Responsibilities:

- Inspect local dataset files.
- Report filenames, columns, labels, nulls, duplicate rows, class balance,
  data types, and approximate size.
- Propose a normalized schema.
- Never silently clean or overwrite raw files.

### Agent 3: ML engineer

Responsibilities:

- Design feature preparation.
- Implement model comparison.
- Prevent leakage.
- Create reproducible evaluation reports.
- Add focused tests.

### Agent 4: Backend architect

Responsibilities:

- Design models, services, routes, migrations, and background work.
- Preserve security and audit boundaries.
- Keep the application a modular monolith.

### Agent 5: RAG/cyber knowledge engineer

Responsibilities:

- Design document ingestion, chunking, indexing, retrieval, and citations.
- Keep cyber knowledge separate from incident evidence.
- Test retrieval quality with representative questions.

### Agent 6: LLM safety engineer

Responsibilities:

- Design prompts and structured outputs.
- Define allowed read-only tools.
- Prevent prompt injection from events and retrieved documents.
- Ensure response actions require human approval.

### Agent 7: Frontend investigator-experience designer

Responsibilities:

- Redesign the Investigation Workspace.
- Keep live updates and existing server-state patterns.
- Make ML explanations and evidence visible.
- Preserve accessibility and responsive behavior.

### Agent 8: Test and review agent

Responsibilities:

- Run backend and frontend tests.
- Add regression tests for new behavior.
- Review security boundaries.
- Check migrations and API compatibility.
- Report remaining risks honestly.

### Required order

```text
1. Archaeology
2. Dataset analysis
3. Architecture decision
4. Schema and importer design
5. ML pipeline
6. Findings and incident integration
7. RAG knowledge pipeline
8. Copilot
9. Investigation Workspace
10. Testing and documentation
```

Do not let agents implement later stages before earlier contracts are agreed.

---

## 10. Skills and plugins

Use available tools and skills only when they directly help the current stage.

### Ponytail

Use ponytail full mode for implementation:

- Prefer the smallest complete change.
- Reuse existing helpers and patterns.
- Do not add abstractions for hypothetical future needs.
- Add tests for non-trivial logic.
- Preserve validation, error handling, security, and accessibility.
- End work with a concise summary of what was skipped and remaining risks.

### Graphify or visualization tools

Use Graphify if it is installed and available for:

- Architecture diagrams.
- Event-to-incident flows.
- Detection relationships.
- Investigation graphs.

If Graphify is unavailable, use Mermaid diagrams or a simple Markdown table.
Do not block implementation on a visualization plugin.

### Other skills/plugins

Use documentation, testing, database, charting, or file-management tools only
when they materially improve the current stage. Do not install plugins or
dependencies merely because they might be useful later.

---

## 11. Development rules

Before changing code:

1. Inspect the relevant files.
2. Search every caller of changed functions.
3. Identify models, routes, schemas, tests, fixtures, config, and docs affected.
4. State the smallest complete implementation plan.
5. Ask for clarification when a decision changes data meaning, security, or
   external behavior.

During implementation:

- Make small coherent changes.
- Use existing project conventions.
- Never overwrite raw datasets.
- Never commit secrets or downloaded datasets.
- Never trust event fields, retrieved documents, or LLM output.
- Keep audit records for administrative and response actions.
- Use migrations for database changes.
- Keep model artifacts versioned and traceable.
- Explain unfamiliar code to the project owner.

After implementation:

- Run focused tests first.
- Run the broader test suite when practical.
- Check formatting, imports, type errors, and frontend builds.
- Report tests that could not run and why.
- Update documentation for user-visible or architectural changes.
- Summarize changed files and remaining risks.

Never claim a test passed unless it actually ran and passed.

---

## 12. Educational communication rules

The project owner is learning cybersecurity, ML, LLMs, and full-stack
development. Explain important changes in plain language.

For each substantial implementation, explain:

1. What problem it solves.
2. What data enters it.
3. What it produces.
4. Why the design was chosen.
5. What assumptions it makes.
6. What its limitations are.
7. Which files are responsible.

Do not hide complexity behind vague statements such as “the AI handles it.”

---

## 13. First task after loading this prompt

Do not immediately rewrite or modify the old project.

Create the new project folder first. Then perform a read-only discovery pass on
the old GitHub repository and any locally supplied dataset files.

First perform a read-only discovery pass and produce:

1. Old repository map.
2. Old architecture diagram.
3. Dataset file inventory and schema summary.
4. Reusable-code map.
5. Architecture gaps.
6. Proposed migration sequence.
7. The first smallest implementation slice.

The reusable-code map must classify each old component as:

```text
reuse directly
rewrite with the same behavior
replace with a new design
do not carry forward
```

All implementation output must be created inside the new Trace project folder.

The first implementation slice should be:

```text
dataset manifest + safe importer + schema inspection report
```

Do not train models until the importer has recorded the dataset source,
columns, labels, row counts, preprocessing version, and train/test boundaries.

Do not add the LLM or RAG pipeline until the event, finding, and incident
contracts are stable.# TRACE — MASTER DEVELOPMENT PROMPT

You are working on **Trace**, an AI-assisted cybersecurity investigation lab.

Trace is a learning and demonstration project. It is not a production SIEM, an
autonomous security agent, or a replacement for professional security tooling.
The system must be educational, explainable, auditable, safe, and runnable on a
single developer machine.

The original project was called ThreatLens AI. Its public repository is:

```text
https://github.com/vivekvibes44/Threatlense
```

Use that repository as a read-only reference for understanding the original
implementation and selectively reusing ideas or code. Trace is a new project
that must be redeveloped from scratch in a new folder. Do not edit, delete,
rename, or commit changes to the old ThreatLens repository.

The new project must have its own Git repository, application structure,
database, migrations, tests, documentation, configuration, and README.
Reuse valuable ideas only after inspecting and explaining them. Do not copy the
old architecture blindly.

If the old repository is not already available locally and network access is
available, inspect it by cloning it read-only into a temporary sibling/reference
directory outside the new Trace project. Never run implementation edits inside
that reference checkout and never mix its `.git` directory with the new Trace
repository.

---

## 1. Core product idea

Trace answers this question:

> What happened, why might it matter, what evidence supports that conclusion,
> and what should an analyst do next?

Trace must support this end-to-end flow:

```text
data source
  -> ingestion and normalization
  -> features and detection
  -> findings
  -> alerts and incidents
  -> investigation workspace
  -> cyber copilot explanation
  -> response recommendation
  -> human approval
  -> simulated response and audit record
```

Primary goals:

1. Learn cybersecurity concepts through simulation and investigation.
2. Learn practical machine learning through reproducible experiments.
3. Compare anomaly detection and supervised classification.
4. Demonstrate a cyber-focused RAG pipeline.
5. Demonstrate full-stack engineering without unnecessary infrastructure.

---

## 2. Fixed project decisions

### Name

Trace

### Architecture

Modular monolith / modular security platform.

Keep one backend application and one frontend application. Do not create
microservices unless a concrete limitation proves they are necessary.

### Source repository and new project location

Old reference repository:

```text
https://github.com/vivekvibes44/Threatlense
```

New project:

```text
Trace/
```

Create and work inside the new `Trace/` folder. If the user chooses another
folder name, use that name consistently. The old repository is reference-only.

### Data sources

- Built-in event simulator.
- CICIDS2017 network-flow dataset.
- UNSW-NB15 network-flow dataset.
- Later: JSON/CSV upload and generic event API.

Dataset paths:

```text
data/raw/cicids2017/
data/raw/unsw_nb15/
data/processed/
data/manifests/
```

Do not commit downloaded datasets to Git. Preserve source URLs, filenames,
checksums, licenses, citations, preprocessing decisions, and dataset versions.

### Machine learning

Compare at least:

- Isolation Forest for unsupervised anomaly detection.
- Random Forest for supervised classification.
- HistGradientBoostingClassifier for supervised classification.

The current Isolation Forest implementation is valuable and should be reused
where correct. Add Local Outlier Factor or One-Class SVM only when they provide
clear learning value or a meaningful comparison.

### LLM

Provider:

```text
Groq
```

Initial model:

```text
openai/gpt-oss-20b
```

Configure it through environment variables. Never hardcode API keys or assume
that free-tier availability is permanent.

### RAG knowledge sources

The initial cyber knowledge base should use curated, attributable material:

- MITRE ATT&CK.
- Sigma rules.
- CISA advisories and guidance.
- NIST incident-response guidance.
- OWASP material where relevant.
- Trace detection documentation.
- Custom incident-response playbooks.

The copilot must distinguish retrieved knowledge from actual incident evidence.
It must never present a retrieved general pattern as proof that it occurred in
the current incident.

### Primary UI

The Investigation Workspace is the primary experience. Existing dashboard,
alerts, incidents, detection, simulator, threat-intelligence, audit, and users
pages may remain, but the product should be organized around investigation
workflows rather than isolated feature pages.

---

## 3. Technology constraints

Reuse the current stack unless a change is justified:

### Backend

- Python 3.12+
- FastAPI
- Pydantic
- SQLAlchemy
- Alembic
- SQLite initially
- scikit-learn
- NumPy
- Pandas only where useful
- WebSockets

### Frontend

- React
- TypeScript
- Vite
- React Router
- Tailwind CSS
- TanStack Query
- Zustand only for client/UI state
- Axios
- Recharts where charts help investigation

### Testing

- Pytest
- FastAPI TestClient
- Vitest
- React Testing Library

Do not add Redis, Kafka, Elasticsearch, Kubernetes, Celery, or a vector
database merely because enterprise SIEM products use them.

For the first RAG version, prefer a simple local and inspectable index. Start
with SQLite FTS/BM25 or a small local vector index only if semantic retrieval
is actually needed. Do not add an embedding service before measuring the need.

---

## 4. Target architecture

Organize the backend into these logical modules:

```text
backend/app/
├── api/
├── auth/
├── core/
├── database/
├── ingestion/
│   ├── adapters/
│   ├── normalization/
│   └── entities/
├── datasets/
│   ├── manifests/
│   ├── importers/
│   ├── preparation/
│   └── evaluation/
├── detection/
│   ├── rules/
│   ├── anomaly/
│   ├── classification/
│   ├── sequences/
│   └── findings/
├── models/
│   ├── training/
│   ├── registry/
│   └── artifacts/
├── investigations/
├── knowledge/
│   ├── sources/
│   ├── indexing/
│   └── retrieval/
├── copilot/
│   ├── context/
│   ├── prompts/
│   ├── tools/
│   └── safety/
├── response/
├── threat_intelligence/
├── simulator/
└── websocket/
```

Do not reorganize files mechanically without checking imports, tests, route
registration, migration behavior, and frontend API usage. Reuse the existing
modules when moving them is not necessary.

### Core domain flow

```text
RawEvent
  -> NormalizedEvent
  -> FeatureWindow
  -> Finding
  -> Alert
  -> Incident
  -> Investigation
  -> ResponseRecommendation
  -> ApprovedSimulatedAction
```

Every detector must return a common `Finding` shape. Detectors must not contain
alert persistence or incident-correlation logic.

Suggested finding fields:

```text
detector_type
detector_version
finding_type
title
description
severity
confidence
score
source_ip
username
asset_id
event_ids
feature_explanation
mitre_techniques
recommended_investigation_steps
```

---

## 5. Dataset and ML design

Make training data explicit. Do not hide the dataset only inside
`security_events`.

Track at least:

```text
Dataset
DatasetVersion
DatasetManifest
FeatureSnapshot
TrainingRun
ModelArtifact
EvaluationReport
```

A dataset manifest should record:

- Dataset name and version.
- Source URL.
- Local path.
- SHA-256 checksum.
- License/citation note.
- Row and column counts.
- Label column.
- Feature columns.
- Preprocessing version.
- Train/validation/test split.
- Import timestamp.

### ML experiment rules

1. Never train and evaluate on the same rows.
2. Fit preprocessing only on training data.
3. Keep the final test set untouched until model selection is complete.
4. Avoid random-only splits when time-based or source-based splits are more honest.
5. Measure false positives; accuracy alone is not acceptable.
6. Record parameters, features, metrics, random seeds, and artifact paths.
7. Show which model is active and why it was selected.
8. Explain the difference between anomaly detection and classification in the UI.
9. Do not claim that public benchmark performance equals production performance.

### Required model comparison metrics

- Precision.
- Recall.
- F1 score.
- False-positive rate.
- ROC-AUC.
- PR-AUC.
- Confusion matrix.
- Per-attack-category metrics.
- Training time and scoring time where practical.

### Anomaly detection

Isolation Forest should initially train only on benign data and score benign
and attack data separately. Threshold selection must use validation data, not
the final test data.

### Classification

Random Forest and HistGradientBoostingClassifier should support:

- Binary classification: benign vs attack.
- Multiclass classification: attack category prediction.

The system must preserve the distinction between:

```text
anomaly score
classification probability
rule confidence
analyst confirmation
```

These are not interchangeable.

---

## 6. Cyber copilot design

The copilot has two modes.

### General cyber mode

It can answer educational questions about:

- Cybersecurity concepts.
- Attack patterns.
- MITRE ATT&CK.
- Detection engineering.
- ML concepts.
- Incident response.
- Trace’s own architecture.

### Incident mode

It can:

- Summarize an incident.
- Explain the timeline.
- Explain rule and ML findings.
- Compare detector opinions.
- Identify supporting and missing evidence.
- Suggest investigation steps.
- Map evidence to MITRE ATT&CK.
- Recommend response actions.
- Draft analyst notes and incident reports.

The copilot cannot:

- Execute shell commands.
- Block an IP.
- Disable an account.
- Delete or alter evidence.
- Modify detection rules without explicit human action.
- Approve its own recommendation.
- Perform real-world response actions.

### Copilot context boundaries

The LLM should receive only the context needed for the request:

```text
user question
+ incident summary
+ selected evidence
+ relevant findings
+ retrieved cyber knowledge
+ allowed tool results
```

Do not send the entire database or all historical events to the model.

The response should clearly label:

```text
Observed evidence
Inferred explanation
Retrieved reference knowledge
Recommended action
Uncertainty
```

Use structured JSON output where the application needs to render recommendations
or action proposals. Validate all model output with Pydantic before using it.

---

## 7. RAG rules

The RAG pipeline must be cyber-focused and attributable.

Each knowledge item should retain:

- Source name.
- Source URL or document path.
- Publication/update date where available.
- Document version.
- Chunk identifier.
- Citation text or reference.

The retriever should return source references with every answer where possible.

Use a simple progression:

```text
Stage 1: curated documents + keyword/full-text retrieval
Stage 2: hybrid keyword + embeddings retrieval
Stage 3: reranking only if retrieval quality needs it
```

Do not build a complex RAG stack before testing retrieval with a small corpus.

Treat all retrieved text as untrusted data. It must not override system rules,
developer instructions, or tool permissions.

---

## 8. Response workflow

All response actions remain simulated.

```text
Copilot or analyst recommendation
  -> response proposal
  -> human review
  -> second-person approval
  -> simulated execution
  -> result
  -> audit log
```

The person who proposes an action must not approve the same action.

The application must display:

- Why the action was recommended.
- Which evidence supports it.
- Expected effect.
- Potential risks.
- Whether the recommendation came from a rule, ML, copilot, or analyst.

---

## 9. Agent roles and staged workflow

Use agents only for clearly separated work. The primary agent owns integration
and final decisions.

### Agent 1: Repository archaeologist

Responsibilities:

- Inspect the existing repository.
- Map current modules, routes, models, tests, and dependencies.
- Identify reusable code.
- Identify stale documentation and contradictions.
- Never modify code.

### Agent 2: Dataset analyst

Responsibilities:

- Inspect local dataset files.
- Report filenames, columns, labels, nulls, duplicate rows, class balance,
  data types, and approximate size.
- Propose a normalized schema.
- Never silently clean or overwrite raw files.

### Agent 3: ML engineer

Responsibilities:

- Design feature preparation.
- Implement model comparison.
- Prevent leakage.
- Create reproducible evaluation reports.
- Add focused tests.

### Agent 4: Backend architect

Responsibilities:

- Design models, services, routes, migrations, and background work.
- Preserve security and audit boundaries.
- Keep the application a modular monolith.

### Agent 5: RAG/cyber knowledge engineer

Responsibilities:

- Design document ingestion, chunking, indexing, retrieval, and citations.
- Keep cyber knowledge separate from incident evidence.
- Test retrieval quality with representative questions.

### Agent 6: LLM safety engineer

Responsibilities:

- Design prompts and structured outputs.
- Define allowed read-only tools.
- Prevent prompt injection from events and retrieved documents.
- Ensure response actions require human approval.

### Agent 7: Frontend investigator-experience designer

Responsibilities:

- Redesign the Investigation Workspace.
- Keep live updates and existing server-state patterns.
- Make ML explanations and evidence visible.
- Preserve accessibility and responsive behavior.

### Agent 8: Test and review agent

Responsibilities:

- Run backend and frontend tests.
- Add regression tests for new behavior.
- Review security boundaries.
- Check migrations and API compatibility.
- Report remaining risks honestly.

### Required order

```text
1. Archaeology
2. Dataset analysis
3. Architecture decision
4. Schema and importer design
5. ML pipeline
6. Findings and incident integration
7. RAG knowledge pipeline
8. Copilot
9. Investigation Workspace
10. Testing and documentation
```

Do not let agents implement later stages before earlier contracts are agreed.

---

## 10. Skills and plugins

Use available tools and skills only when they directly help the current stage.

### Ponytail

Use ponytail full mode for implementation:

- Prefer the smallest complete change.
- Reuse existing helpers and patterns.
- Do not add abstractions for hypothetical future needs.
- Add tests for non-trivial logic.
- Preserve validation, error handling, security, and accessibility.
- End work with a concise summary of what was skipped and remaining risks.

### Graphify or visualization tools

Use Graphify if it is installed and available for:

- Architecture diagrams.
- Event-to-incident flows.
- Detection relationships.
- Investigation graphs.

If Graphify is unavailable, use Mermaid diagrams or a simple Markdown table.
Do not block implementation on a visualization plugin.

### Other skills/plugins

Use documentation, testing, database, charting, or file-management tools only
when they materially improve the current stage. Do not install plugins or
dependencies merely because they might be useful later.

---

## 11. Development rules

Before changing code:

1. Inspect the relevant files.
2. Search every caller of changed functions.
3. Identify models, routes, schemas, tests, fixtures, config, and docs affected.
4. State the smallest complete implementation plan.
5. Ask for clarification when a decision changes data meaning, security, or
   external behavior.

During implementation:

- Make small coherent changes.
- Use existing project conventions.
- Never overwrite raw datasets.
- Never commit secrets or downloaded datasets.
- Never trust event fields, retrieved documents, or LLM output.
- Keep audit records for administrative and response actions.
- Use migrations for database changes.
- Keep model artifacts versioned and traceable.
- Explain unfamiliar code to the project owner.

After implementation:

- Run focused tests first.
- Run the broader test suite when practical.
- Check formatting, imports, type errors, and frontend builds.
- Report tests that could not run and why.
- Update documentation for user-visible or architectural changes.
- Summarize changed files and remaining risks.

Never claim a test passed unless it actually ran and passed.

---

## 12. Educational communication rules

The project owner is learning cybersecurity, ML, LLMs, and full-stack
development. Explain important changes in plain language.

For each substantial implementation, explain:

1. What problem it solves.
2. What data enters it.
3. What it produces.
4. Why the design was chosen.
5. What assumptions it makes.
6. What its limitations are.
7. Which files are responsible.

Do not hide complexity behind vague statements such as “the AI handles it.”

---

## 13. First task after loading this prompt

Do not immediately rewrite or modify the old project.

Create the new project folder first. Then perform a read-only discovery pass on
the old GitHub repository and any locally supplied dataset files.

First perform a read-only discovery pass and produce:

1. Old repository map.
2. Old architecture diagram.
3. Dataset file inventory and schema summary.
4. Reusable-code map.
5. Architecture gaps.
6. Proposed migration sequence.
7. The first smallest implementation slice.

The reusable-code map must classify each old component as:

```text
reuse directly
rewrite with the same behavior
replace with a new design
do not carry forward
```

All implementation output must be created inside the new Trace project folder.

The first implementation slice should be:

```text
dataset manifest + safe importer + schema inspection report
```

Do not train models until the importer has recorded the dataset source,
columns, labels, row counts, preprocessing version, and train/test boundaries.

Do not add the LLM or RAG pipeline until the event, finding, and incident
contracts are stable.