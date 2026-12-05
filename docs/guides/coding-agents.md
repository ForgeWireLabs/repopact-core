# Integrate coding agents

*Diataxis mode: how-to.*

RepoPact is provider-neutral. It stores durable project intent and authority in versioned records; it is not an agent runtime or sandbox. Use the repository's configured authority model, not a model's assertion of permission.

## Start or resume a session

Give the agent the canonical repository root, applicable work item, exact base, expected package version, permitted paths and stopping conditions. Read root and applicable nested AGENTS.md, then authoritative governance, decisions, work and evidence. Confirm the installed tool with `repopact --version` and use canonical validation when needed. If the optional graph is enabled, check `repopact graph status` and use bounded orientation; inspect the referenced authoritative records before acting.

Example instruction: “Implement the authorized item only. Preserve existing user changes, respect owner scopes and frozen paths. Run the required candidate checks, retain actual evidence, report exact base/head and unresolved risks. Do not self-approve or run separately gated deployment, research or destructive operations.”

## Coordinate multiple agents

Use one owner/coordinator for strategic choices and integration. Assign disjoint declared scopes, explicit dependencies, isolated branches only when concurrent writes justify them, and an independent reviewer for integration. Inspect `governance/owners.json`; the optional disjoint-active-scope rule is only effective if enabled, and is not a filesystem lock. External writers are not automatically coordinated by the engine's mutation lock. Pause overlapping writers during shared-root mutation or recovery. Review merge results, regenerate derived views from authoritative records, and verify the integrated candidate.

## End a session

Review all committed, staged, unstaged and relevant untracked changes against the exact base. The opt-in [self-audit helper](pre-completion-assurance.md) can detect stale self-reports, not the quality of reasoning. Record actual tests, results, limitations, evidence IDs, remaining acceptance criteria and branch/worktree custody. Preserve uncertain mutation keys; see [recovery](mutation-recovery.md). Do not claim a green review grants approval. Prefer continued work in the existing authorized item to repeated orientation and redundant bookkeeping.

An instruction-only agent can ignore instructions; stronger [admission](pre-execution-admission.md) requires a configured and proven host boundary. A local verification pass does not prove remote enforcement.
