# Trace Workflow Prompt

Work on `[STAGE_NAME]` only.

Before acting, read:

1. `AGENTS.md`;
2. `MASTER_PROMPT.md` completely;
3. all approved artifacts from earlier stages;
4. the current repository;
5. all relevant files under `.trace/skills/` and `.trace/agents/`.

Inspect actual code and data before making decisions. Do not invent features,
files, libraries, dependencies, architecture, or test results.

Produce the required stage artifact under `artifacts/` only. Do not modify
application code, datasets, manifests, reports, or tests unless the current
stage explicitly authorizes that work.

If an ambiguity, security concern, scope change, or architectural decision is
discovered, stop and ask for human approval. Do not advance to the next stage
automatically.

## Stage order

1. Intent
2. Technical design
3. Implementation plan
4. Test plan
5. Implementation
6. Test execution and fixes
7. Code and security review
8. ML/RAG/copilot evaluation
9. Final validation

## Plugin and skill rules

### Graphify

Use Graphify when available during planning for architecture diagrams,
event-to-finding flows, finding-to-incident flows, ML pipelines, RAG retrieval
flows, investigation graphs, and agent workflow diagrams. Use Mermaid or
Markdown tables when Graphify is unavailable; never add it as a required
dependency.

### Ponytail

Use Ponytail full mode during implementation. Make the smallest complete
change, reuse existing patterns, avoid unnecessary abstractions and
dependencies, preserve validation/error handling/security/accessibility/tests,
and do not broaden scope without approval. Implementation summaries must state
skipped checks and remaining risks. Ponytail is a discipline, not permission to
remove required functionality.

### Unslop

Use Unslop after implementation and before final review when available. It may
identify unnecessary complexity, duplicated logic, unused code/dependencies,
vague names, bloated comments, over-engineering, and hard-to-understand
AI-generated code.

Unslop may not silently change behavior, remove security controls or
validation, weaken error handling, delete tests or audit logging, or remove
apparently unused code without checking callers. Test every accepted Unslop
change afterward. Do not use Unslop to alter ML, RAG, or copilot evaluation
results.

## Testing and status rules

Run focused tests before broad tests. Use only these stage statuses:

```text
PASS
FAIL
BLOCKED
```

Use only these final statuses:

```text
READY FOR INTEGRATION TEST
NOT READY FOR INTEGRATION TEST
BLOCKED - HUMAN DECISION REQUIRED
```

Never claim a command passed unless it actually ran. Use at most three
remediation iterations for a test or review failure; then mark the stage
`BLOCKED` and escalate.
