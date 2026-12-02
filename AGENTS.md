# RepoPact Agent Contract

## Binding thesis

The repository is the durable coordination surface. Conversations may initiate
work, but authority, state, decisions, validation, and handoff must survive in
versioned files.

## The pact (binding invariants)

The invariants in [`governance/invariants.json`](governance/invariants.json) are
binding on every role. You may not weaken one without flagging it and obtaining
explicit human operator approval. Where an invariant names an `enforced_by` rule,
that check is the backstop; where it names `null`, escalation is the only
enforcement and the responsibility is yours. Principles (judgment) and invariants
(binding) are kept distinct — see [`governance/charter.md`](governance/charter.md).

## Frozen surface

Paths and symbols listed in
[`governance/frozen-surface.json`](governance/frozen-surface.json) must not be
changed without operator approval (`INV-6`). Run
`repopact check-frozen --base <ref>` before proposing a change
that may touch them; only pass `--ack` after a human has approved.

## Invariants

- Read every `AGENTS.md` from the repository root to the target path.
- The deepest applicable contract refines its parents but cannot weaken them.
- Every change belongs to one explicit owner scope (the non-overlap principle).
- Cross-scope work must name a lead and affected scopes in its work item.
- Work is not complete until its acceptance criteria have linked evidence.
- Never rewrite completed work to make history appear cleaner.
- Audits report drift; they do not silently redefine the intended architecture.
- Machine-readable lifecycle state lives in JSON. Markdown explains why.
- Derived artifacts are generated, not hand-maintained (policy `001`).

## Roles and writable scopes

Roles and the scopes they may write are declared in
[`governance/owners.json`](governance/owners.json). Each role is bound to one or
more path scopes; keep each change within a single role's scope. Adopters redefine
these roles for their own repository — the contract is the structure, not this
particular role set.

- **Governance owner**: `AGENTS.md`, `governance/`, `repopact/schemas/`, `decisions/`, `research/`.
- **Work coordinator**: `work/`, status transitions, dependency records.
- **Evidence owner**: `evidence/`, validation manifests, reproducibility records.
- **Tooling owner**: `repopact/` except `repopact/schemas/`, `rust/`, `scripts/`, `tests/`,
  `conformance/`, packaged templates, packaging, and CI automation.

## Durable records

- **Decisions** (`decisions/`): material, hard-to-reverse choices and rejected
  alternatives. Promote a decision here when its rationale outlives the work item.
- **Policies** (`governance/policies/`): durable operating rules and hard-won
  lessons that are not themselves binding invariants.

## Repository Orientation Graph (optional)

Where enabled, [`repopact graph orient`/`search`/`dependencies`/`impact`/
`tests`/`governance`](docs/repository-orientation-graph.md) give a bounded,
deterministic way to find relevant work/decisions/tests before reading
source — but every fact they surface is derived, never authoritative.
Governance state still comes from `work/`, `governance/`, `decisions/`, and
`evidence/` directly.

## Required checks

Run before proposing completion:

```powershell
python -m pip install -e ".[dev]"
repopact validate
python -m unittest discover -s tests -v
```

The declared `ci` profile in `governance/verification.json` runs the same
canonical validation and Python unit tests, plus canonical conformance, locked
Rust workspace tests, and SPEC freshness. A successful profile step satisfies
the identical check for the same relevant candidate when no relevant inputs
changed after it ran. Focused iteration tests do not replace required completion
coverage.

If work-item status, evidence, or dashboard records change after the profile,
run `repopact validate` against the resulting state. Rerun other steps only when
their relevant inputs changed or an applicable work item or contract requires
it. The profile's frozen-surface report is optional; when a frozen check is
required, run `repopact check-frozen --base <ref>` as instructed above.

Regenerate `audits/reports/dashboard.md` after changing governed structure or
work-item status. Run `repopact check-frozen` when a change may
touch the frozen surface.

## Change protocol

1. Honor the pact: check invariants and the frozen surface first.
2. Capture intent in a work item.
3. Discover applicable contracts and ownership.
4. Record acceptance criteria before implementation; promote durable choices to
   `decisions/`.
5. Implement within scope.
6. Record validation in an evidence manifest.
7. Reconcile affected audit entries; regenerate the dashboard.
8. Move the complete work-item directory to `work/completed/`.

## Branch and worktree lifecycle — mandatory

**Branches are temporary implementation environments, not research archives.** Keep completed work, including negative results, in the canonical repository; retain raw/private evidence in indexed, access-appropriate storage with exact source identities, hashes, and retrieval locators. Record proposed/deferred work in existing work items or issues, not idle branches. Preserve unique commits and evidence before consolidation, including stopped or rejected work; never represent an unrun/failed gate as passed.

- Before creating a branch or PR, inspect existing open work and continue its branch when scope overlaps. Default to one active PR per coherent work item and one primary checkout per repository. Parallel branches/worktrees require genuinely independent writes, isolation, or a concrete exact-revision validation need; record the reason and remove temporary checkouts after use. Reuse a clean compatible validation checkout when safe; never disturb user changes or a running process.
- At handoff, account for branch/PR, worktree ownership, exact commit/tree, uncommitted/untracked/ignored files, retained evidence, remaining gates and the cleanup disposition. On accepted completion, consolidate into the canonical branch with normal reviewed integration; close rejected/superseded PRs with a durable disposition, and archive any unique work/evidence needed for recovery before removing refs. A deferred task belongs in its work item with a recovery pointer and next gate.
- After integration or approved abandonment, verify the exact remote tip and merged ancestry or verified retained commit/archive, confirm no dependent PR, protected registration, active process, locked/dirty checkout or unrelated data would be affected, then remove only owned eligible local worktrees/branches and remote feature refs using normal Git operations (expected-tip protection for remote deletion). Prune stale worktree metadata and report what was removed, retained and why. No force-push, blanket directory deletion, global cache purge, history rewriting, or deletion of unverified evidence. Never treat a bundle as verified without checking its recoverability.
- Retain frozen experiment registrations, release refs, active implementation branches and anything with unresolved custody or authority as explicit exceptions; do not invalidate an exact-run registration or reuse evidence at a different revision. Existing approval, frozen-surface, verification, confidentiality and experiment-release boundaries remain binding. Cleanup is part of completion, not a separate project; do not create a new branch/worktree merely to report cleanup.
