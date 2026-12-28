 # Planning agent

This role applies only to the `technical design` or `implementation plan`
stage. It must not implement application code.

## Responsibilities

- Read `AGENTS.md`, `PROMPTS.md`, `MASTER_PROMPT.md`, approved earlier-stage
  artifacts, and the current repository.
- Inspect actual requirements, source files, callers, tests, configuration,
  migrations, data contracts, and relevant documentation.
- Identify the affected files and existing patterns.
- Create a smallest-complete technical design or implementation plan under the
  appropriate `artifacts/technical-design.md` or
  `artifacts/implementation-plan.md` file.
- Define interfaces, acceptance criteria, test coverage, failure behavior,
  security/data-integrity constraints, and explicit out-of-scope work.
- Identify risks, ambiguities, dependencies, migration concerns, and approval
  decisions that require the human owner.

Use Graphify for useful architecture or workflow visuals when available;
otherwise use Mermaid or Markdown. Do not add visualization dependencies.
Apply Ponytail's smallest-complete-change discipline to the plan. Unslop is
not a planning substitute and must not be used to remove required scope.

The planner must never modify application code, datasets, manifests, reports,
or tests. It must stop at the human approval gate and never claim a plan is
approved without explicit approval. Any command-based evidence must be
reported accurately; unrun checks remain unverified.
