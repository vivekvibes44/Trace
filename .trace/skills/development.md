 # Implementation-stage workflow

This skill applies only during the `implementation` stage. It may begin only
after the approved `implementation-plan.md` and `test-plan.md` exist under
`artifacts/` and the human approval gate has been passed.

## Workflow

1. Inspect the approved artifacts, relevant source files, callers, tests,
   configuration, and documentation.
2. Confirm the requested scope and list anything explicitly out of scope.
3. Implement the smallest complete change using existing project patterns.
4. Add focused tests for changed behavior and important failure paths.
5. Run focused checks first, including tests, formatting, imports, type checks,
   or builds that are relevant to the change.
6. Record exact commands and outcomes in `artifacts/implementation-summary.md`.
7. Summarize changed files, skipped checks, remaining risks, and the next
   approval gate.

Use Ponytail full mode throughout implementation: reuse code, avoid needless
abstractions and dependencies, preserve validation, error handling, security,
accessibility, and tests, and do not broaden scope without approval.

Do not run review or evaluation work in this stage. Stop at the review gate
after the implementation summary is written. Never claim success unless the
reported checks actually ran.

Graphify may be used only when an implementation diagram materially clarifies
the change; it is optional and must not become a dependency. Unslop belongs
after implementation and before final review, not inside this workflow.
