# Everyday RepoPact workflows

*Diataxis mode: how-to.*

Use the matched published 4.0.0 client/engine pair. Start with the applicable AGENTS.md, authorized work item, relevant decisions and actual repository state. A passing dashboard is not authority.

## Make a bounded change

If implementation is not authorized, create a proposal:

```console
repopact work plan "Add input validation" --confirm-preflight
repopact work propose "Add input validation" --confirm-preflight
```

Planning is optional read-only diagnostics. Preserve the printed idempotency key for uncertain outcomes; consult [governance recovery](governance-recovery.md). If explicitly authorized to create active work, use `repopact new work-item "Add input validation"` instead. Do not create both records for the same task. Fill scope, acceptance criteria, dependencies and rationale before implementation; validate. An accepted proposal is transitioned by governed record edits or a supported typed client, not a nonexistent general transition CLI.

Implement only the declared scope. Run the smallest useful focused checks during iteration. On the first intended candidate verification run, record evidence in the same invocation:

```console
repopact verify --evidence-work-item NNN
```

Replace NNN with the actual item ID. The default profile is repository-specific; required checks cannot be waived simply because a task is small. Link evidence to the criterion it actually supports. Reuse matching evidence only when relevant inputs and candidate identity remain valid; do not run an identical test just to attach evidence, or equate generic green status with proof of a different claim.

## Complete and hand off

Resolve documentation impact where enabled, obtain applicable independent review and frozen-surface approval, and transition the complete directory and JSON status together. Regenerate the dashboard and validate. Preserve failed attempts and link corrective evidence separately. For a detailed example see [work-item walkthrough](../work-item-walkthrough.md).

A handoff identifies exact revision, item, scope, acceptance state, evidence paths, outstanding checks, pending mutation keys, and owned branch/worktree disposition. Resume from those records rather than repeating unaffected work. If an operation was interrupted, first inspect [mutation recovery](mutation-recovery.md).

A decision captures durable rationale; a policy captures a continuing rule. Keep routine changes in the existing work item rather than inventing additional policies, worktrees or approval layers.
