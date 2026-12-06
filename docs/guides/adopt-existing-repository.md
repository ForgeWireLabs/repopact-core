# Adopt an existing repository

*Diataxis mode: how-to.*

Use published Core 4.0.0 in an isolated Python environment outside the target. If the project already uses RepoPact 3.1.3, follow [migration](../migrations/3.1.3-to-4.0.0.md) instead of adopting again.

## Before changing anything

Identify the canonical checkout, owner, existing planning sources, active contributors, uncommitted changes, nested AGENTS.md files and protected material. Record the baseline Git SHA and create a verified backup outside the checkout. Pause overlapping writers during adoption. Do not erase legacy history or rename the authoritative plan before reconciliation.

```console
repopact --version
repopact adopt --target ./existing-project --dry-run
```

Review proposed paths and conflicts. A dry run is not a successful adoption. Keep existing user-authored contracts and inspect proposed additions; escalate contradictions rather than overwriting rules. When approved:

```console
repopact adopt --target ./existing-project
repopact validate --root ./existing-project
repopact import-plan --root ./existing-project --dry-run
```

Inspect the import report before applying. Imported or reconstructed records can be provisional or inferred; do not manufacture historic acceptance criteria, test evidence or preflight markers. Only retire fully reconciled legacy sources using the separately reviewed takeover workflow. Use `repopact takeover --dry-run` first from the target.

## Tailor the pact

Assign real owners and scopes; record important invariants and frozen boundaries; reconcile nested contracts; select verification profiles that run existing project tests. Add the exact transaction-storage ignore rule `/work/.repopact-transactions/` before staging runtime files; if Git already tracks that path, stop and reconcile it without deleting recovery evidence. See [define governance](define-your-governance.md) and [mutation recovery](mutation-recovery.md).

Run canonical validation, inspect the diff against the recorded baseline, run the configured verification profile and have the appropriate reviewer accept the adoption. Keep historical evidence and its original provenance. Do not infer host enforcement, research release, or CI coverage from adoption.

Continue with [daily work](daily-workflow.md) and [coding agents](coding-agents.md).
