# Trace Intent

## Stage status

- Stage: `intent`
- Status: `PASS`
- Human approval: `APPROVED`
- Planning is closed. P1-01 awaits the project owner's separate kickoff.

## Project goals

Trace is an educational, explainable, auditable cybersecurity investigation lab
that runs on one developer machine. Its central question is:

> What happened, why might it matter, what evidence supports that conclusion,
> and what should an analyst do next?

The project will demonstrate this end-to-end flow:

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

The project goals are to:

- teach practical cybersecurity concepts through safe simulation and
  investigation;
- teach reproducible machine-learning experiments;
- compare anomaly detection with supervised classification;
- demonstrate a cyber-focused, attributable RAG pipeline;
- demonstrate full-stack engineering without unnecessary infrastructure.

## User goals

The primary user is a learner and analyst working through a security event or
incident. The user should be able to:

- inspect security data and understand its provenance;
- understand what happened and why a detector produced a finding;
- distinguish observed evidence from inference and general cyber knowledge;
- investigate alerts and incidents in a central Investigation Workspace;
- compare detector opinions and see uncertainty and limitations;
- receive educational explanations and recommended next steps from the
  copilot;
- review and approve simulated response recommendations safely;
- learn how anomaly scores, classification probabilities, rule confidence, and
  analyst confirmation differ.

## Functional requirements

Trace must provide the following capabilities over the project stages:

1. Support built-in event simulation and the CICIDS2017 and UNSW-NB15
   network-flow datasets.
2. Preserve dataset source information, checksums, schemas, labels, feature
   columns, preprocessing versions, and train/validation/test split status.
3. Ingest and normalize events into a common representation.
4. Generate features and findings from detection components.
5. Require every detector to return a common finding shape containing detector
   identity, finding type, explanation, confidence or score, supporting event
   IDs, applicable MITRE techniques, and investigation steps.
6. Keep detector logic separate from alert persistence and incident
   correlation.
7. Support alerts, incidents, investigations, evidence, timelines, and the
   Investigation Workspace.
8. Compare Isolation Forest, Random Forest, and
   HistGradientBoostingClassifier where applicable.
9. Evaluate ML with precision, recall, F1, false-positive rate, ROC-AUC,
   PR-AUC, confusion matrices, per-category metrics, and timing where
   practical.
10. Prevent ML leakage by fitting preprocessing only on training data,
    separating final evaluation data, and recording experiment metadata.
11. Provide cyber knowledge retrieval from curated, attributable sources such
    as MITRE ATT&CK, Sigma, CISA, NIST, OWASP where relevant, Trace detection
    documentation, and custom response playbooks.
12. Keep retrieved knowledge separate from current-incident evidence and return
    source references where possible.
13. Provide a Groq-backed copilot using the configured initial model
    `openai/gpt-oss-20b`, with structured validated output where needed.
14. Make the copilot distinguish observed evidence, inferred explanation,
    retrieved reference knowledge, recommended action, and uncertainty.
15. Support simulated response proposals, second-person approval, simulated
    execution, and audit records.
16. Keep live updates and supporting dashboard, alert, incident, detection,
    simulator, threat-intelligence, audit, and user views subordinate to the
    Investigation Workspace.

## Non-functional requirements

- Use a modular-monolith architecture with one backend and one frontend.
- Run on a single developer machine without unnecessary infrastructure.
- Use the established stack: Python/FastAPI/Pydantic/SQLAlchemy/Alembic/
  SQLite/scikit-learn/NumPy/Pandas where useful, plus React/TypeScript/Vite/
  React Router/Tailwind/TanStack Query/Zustand/Axios/Recharts where useful.
- Keep the system educational, explainable, auditable, safe, and inspectable.
- Preserve authentication, authorization, validation, error handling, audit
  boundaries, accessibility, and data integrity.
- Do not modify or commit downloaded raw datasets.
- Keep model artifacts, manifests, metrics, parameters, random seeds, and
  preprocessing versions traceable.
- Never claim model, retrieval, copilot, test, or security success without
  executing and recording the relevant checks.
- Prefer the smallest complete change, existing project patterns, and minimal
  dependencies.

## Non-goals

Trace is not intended to be:

- a production SIEM or replacement for professional security tooling;
- an autonomous security agent;
- a system that performs real-world response actions;
- a copilot that executes commands, blocks IPs, disables accounts, alters or
  deletes evidence, modifies detection rules without explicit human action, or
  approves its own recommendation;
- a microservice platform;
- a justification for adding Redis, Kafka, Elasticsearch, Kubernetes, Celery,
  or a vector database without a demonstrated need;
- a complex RAG stack before retrieval quality has been measured;
- a feature expansion beyond the approved stage scope.

## Success criteria

The intent is successful when the approved product direction supports all of
the following:

1. A learner can follow data from source through investigation to a simulated,
   human-approved response.
2. The Investigation Workspace is the primary product experience.
3. Findings are explainable, traceable to evidence, and separate from alerts
   and incidents.
4. Dataset provenance and ML experiment boundaries are explicit and
   reproducible.
5. Anomaly scores, classification probabilities, rule confidence, and analyst
   confirmation are never treated as interchangeable.
6. Retrieved knowledge is attributable and never presented as incident proof.
7. Copilot recommendations are structured, evidence-grounded, uncertainty-
   aware, and unable to perform or self-approve real actions.
8. Security, auditability, accessibility, validation, and data integrity remain
   part of every implementation stage.
9. The system remains a maintainable modular monolith for a single machine.
10. Each stage produces its required artifact and stops at its human approval
    gate.

## Assumptions

- The old ThreatLens repository is read-only reference material and is not
  Trace source code.
- Trace will be redeveloped inside this repository rather than mechanically
  reorganizing the old project.
- The existing local dataset inspection tool, manifests, and reports are data
  foundation work and do not imply that application, ML, RAG, or copilot
  features already exist.
- The local UNSW-NB15 files are Parquet files and the local CICIDS2017 files
  are headered CSV files; their actual schemas remain the source of truth.
- SQLite is the initial database choice.
- The initial LLM provider is Groq and the initial model is
  `openai/gpt-oss-20b`, configured through environment variables.
- Human approval is required between workflow stages; no stage advances
  automatically.
- Graphify, Ponytail, and Unslop are used when available and appropriate;
  Mermaid or Markdown is acceptable when Graphify is unavailable.

## Risks

- Public datasets may omit source/destination identity fields or contain
  duplicates, class imbalance, inconsistent labels, or dataset-specific
  artifacts.
- Dataset leakage or invalid split design could produce misleading ML results.
- Public benchmark metrics may not represent production detection quality.
- Retrieved documents or event data may contain prompt injection or misleading
  instructions.
- LLM output may be incorrect, overconfident, or unsafe without strict
  validation and human approval.
- A single-machine modular monolith has limited scale and availability.
- Optional external providers or model availability may change over time.
- Scope may expand prematurely across ML, RAG, copilot, frontend, and response
  features before their contracts are stable.

## Unresolved questions

These questions must be resolved in later approved stages and must not be
silently decided during implementation:

- What exact normalized event and feature contracts should represent both
  UNSW-NB15 and CICIDS2017 without inventing unavailable network identity?
- Which dataset split policy is most honest for each dataset after schema and
  ordering inspection?
- Which finding fields and detector-version semantics are required for the
  first cross-detector contract?
- What minimum Investigation Workspace workflow should be implemented first?
- Which curated knowledge documents and versions will be included in the
  initial RAG corpus?
- What retrieval quality questions and grounding tests will define an
  acceptable first RAG version?
- What structured copilot response schema is needed by the UI?
- Which simulated response recommendations are appropriate for the first safe
  workflow?
- Which deployment-hardening items are required before final validation?

## Approval decisions required

Human approval is required for:

1. This product intent and its scope boundaries.
2. The transition from intent to technical design.
3. The normalized event, feature, finding, alert, incident, investigation, and
   response contracts.
4. Dataset split and preprocessing decisions that affect data meaning or ML
   validity.
5. The initial RAG source set, retrieval approach, and citation behavior.
6. The copilot structured-output and safety boundaries.
7. Any change that introduces a dependency, external service, real-world side
   effect, or scope beyond the approved stage.

## Approval gate

The project owner approved this intent before technical design. The design,
implementation plan and test plan have since received final planning approval.
The approved scope is frozen and later milestone and stage approvals still apply.
