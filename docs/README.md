# RepoPact documentation

*Diataxis mode: explanation (orientation and documentation map).*

RepoPact is repository-native governance for durable human-agent software engineering. The repository carries the project state that must survive a session change: intent, authority, work state, decisions, invariants, provenance, evidence, and known drift.

**Stable release: [RepoPact Core 4.0.0](releases/4.0.0.md).** Upgrading from 3.1.3? Read the [migration guide](migrations/3.1.3-to-4.0.0.md). The frozen tag contains historical pre-publication prose; [Decision 0083](../decisions/0083-authorize-and-record-repopact-core-4-0-0-publication.md) records the actual stable publication. Install the published package rather than the development checkout.

Choose the path that matches what you are trying to do.

## Use RepoPact

Start here if you want to govern a repository rather than develop RepoPact itself.

- [Adopt RepoPact](adopt-repopact.md) — end-to-end first use on the stable package.
- [Adopt an existing repository](guides/adopt-existing-repository.md) — preserve history and tailor the pact.
- [Everyday workflows](guides/daily-workflow.md) — work, evidence, completion and resumption.
- [Work-item walkthrough](work-item-walkthrough.md) — proposal to completed change.
- [Coding agents](guides/coding-agents.md) — bounded scope, handoffs, coordination and review.
- [CLI reference](cli-reference.md) — supported top-level commands, common arguments, and command groups.
- [Troubleshooting](troubleshooting.md) — diagnose installation, validation, evidence, and drift failures.
- [Ordinary mutation recovery](guides/mutation-recovery.md) — preserve keys, inspect interrupted work and recover safely.
- [Governance recovery](guides/governance-recovery.md) — classify a rejection, invalid state, runtime failure, timeout, or derived-state inconsistency and recover safely.
- [Check documentation links locally](guides/validate-documentation.md) — repeatable relative-link, heading, asset, and cross-repository checks.
- [Define your governance](guides/define-your-governance.md) — roles, scopes, invariants, and frozen surfaces.
- [Author records](guides/author-records.md) — work items, evidence, decisions, and policies.
- [Check documentation freshness](guides/documentation-freshness.md) — opt-in source/documentation mappings, drift review, and generated-output freshness boundaries.
- [Local-first verification and release](guides/local-ci-cd.md) — repository-defined verification, evidence recording, release build/inspection, and optional hosted adapters.
- [Experimental pre-completion self-audit](guides/pre-completion-assurance.md) — WI079 candidate-bound self-report freshness, opt-in checks, and assurance limits.

## Understand RepoPact

Start here if you want the model and its boundaries before operating it.

- [Concepts](concepts.md) — authority, invariants, lifecycle, provenance, derived state, and enforcement classes.
- [`SPEC.md`](../SPEC.md) — normative repository model and machine-enforced rules.
- [Conformance](../CONFORMANCE.md) — implementation-independent acceptance/rejection contract.
- [Repository Orientation Graph](repository-orientation-graph.md) — optional derived orientation state and its authority boundary.
- [Charter](../governance/charter.md) — project principles and non-goals.

## Integrate RepoPact

Start here if another tool, agent host, IDE, execution system, or repository service needs to participate in the pact.

- [Pre-execution admission](guides/pre-execution-admission.md) — optional admission, guard, adapter, and confinement model.
- [CI integration](guides/ci-integration.md) — hosted checks as adapters rather than authority.
- [GitHub App setup](https://github.com/ForgeWireLabs/repopact-workbench/blob/main/docs/guides/github-app-setup.md) and [GitHub snapshot import](https://github.com/ForgeWireLabs/repopact-workbench/blob/main/docs/guides/github-snapshot-import.md) — Workbench-owned GitHub integration guides. Core owns the shared semantic contract and package; Workbench owns this application's GitHub authorization and repository-acquisition flows. These guides are maintained in Workbench rather than copied into Core.
- [Install and build the engine](guides/packaging-and-engine.md) — canonical Rust engine packaging and compatibility boundary.
- [Extend the validator](guides/extend-the-validator.md) — boundaries for retained Python surfaces and canonical Rust semantics.

RepoPact does not require a particular model provider, coding agent, editor, CI vendor, or runtime. Those systems integrate with RepoPact; they do not become RepoPact's source of truth.

## Maintain documentation

- [Documentation accuracy and versioning](guides/documentation-accuracy.md) — inventory checks, executable examples, release status and portal readiness.

## Develop RepoPact

Start here if you are changing RepoPact itself.

1. Read the root [`AGENTS.md`](../AGENTS.md) and the deepest applicable nested contract.
2. Use the [`work/`](../work/) ledger to capture intent before implementation.
3. Treat [`SPEC.md`](../SPEC.md), schemas, decisions, and governance records as the normative sources for their respective concerns.
4. Run the required validation and conformance checks before claiming completion.
5. Preserve the distinction between the canonical Rust semantic engine and retained Python compatibility/comparator surfaces.

See [CONTRIBUTING.md](../CONTRIBUTING.md) for contribution mechanics.

## What is authoritative?

RepoPact deliberately separates source records from projections.

Authoritative project state lives in records such as `governance/`, `work/`, `decisions/`, and `evidence/`, plus source code and explicitly governed configuration. The dashboard, Repository Orientation Graph, Workbench views, generated specification blocks, and other indexes are derived views. They may accelerate orientation and operation, but they do not acquire authority merely because they are easier to query.

If a derived view conflicts with its source records, the view is stale or wrong and must be rebuilt or reconciled.

## Enforcement is a ladder, not a boolean

RepoPact uses explicit assurance classes rather than treating every integration as equivalent:

- **instruction-only** — durable rules and state exist, but no pre-execution host boundary is claimed;
- **session-start** — an integration gates creation/start of a covered session or child process;
- **pre-action** — a covered mutation is checked before its callback/action begins;
- **sandbox/process-enforced** — a real operating-system boundary constrains the launched process tree for the capability being claimed.

Higher classes do not make lower classes false, and lower classes must never be described as if they provide stronger confinement. The portable reference baseline for optional admission remains `pre-action`; stronger process/path confinement is provider- and platform-dependent. See [Pre-execution admission](guides/pre-execution-admission.md) and decision [`0060`](../decisions/0060-optional-sandbox-process-enforced-reference-confinement.md).

## Release and development boundaries

The repository can contain active work that is newer or broader than the stable package contract. Public documentation should identify whether a statement refers to:

- the current stable package;
- implementation present on `main`;
- an integration-dependent reference guarantee;
- active, deferred, or proposed work; or
- research infrastructure/results.

Do not infer production availability, cross-platform proof, or benchmark results merely from code existing in the repository.
