# WI087 — Modernize Core documentation

## Goal

Make published RepoPact Core 4.0.0 usable by an unfamiliar developer or coding agent without relying on development history or private explanations. Correct release and command contradictions, teach safe workflows, and use executable checks rather than additional manual governance ceremony.

## Scope

Current Core documentation, examples, documentation-specific verification and mappings, audit/evidence and work records. Preserve the immutable release tag and public distributions. No engine redesign, weakening of admission/recovery/approval boundaries, publication, hosted execution, or unrelated Workbench changes.

## Evidence plan

Compare the frozen 4.0.0 parser and publication decision with current documentation; inspect all current user-facing pages. Use exact package/version and matching engine, clean disposable repositories, local help checks, positive and negative documentation checks, link validation, and the required local profile. Keep failed and unavailable checks distinct. Refresh mappings and dashboard with the canonical engine, not hand-authored projections. Independent review must cover the actual committed candidate and retained evidence. All criteria begin pending.

## Portal

Design a single-source, versioned documentation presentation with stable/development separation and search. Hosting, DNS and production deployment are not part of this source candidate.

## Initial implementation reconciliation

Baseline: e85b13e84dd03fc2b983864ca1f99f173b7598ac; stable source: fc7694d6722c79a8a085d6351b342e04b135b646.

Confirmed discrepancies: CLI reference dated 3.1.3 and missing shipped command groups, self-audit described as development-only, proposal example missing required preflight confirmation, graph adoption using a nonexistent flag/positional path, demo using a non-default fresh-repository profile and repeating verification, inconsistent environment activation, missing recovery and migration links. The first implementation batch corrects these, expands the command inventory, and adds existing-repository adoption, daily workflow, agent integration and documentation accuracy/versioning guides. Existing explanation, admission, recovery, verification and normative references are retained.

The inventory regression captures argparse parser construction before execution; it does not execute write operations or establish engine qualification. Safe parser examples and publication consistency are separate checks. Representative end-to-end installed-package tutorials, canonical mapping snapshots, dashboard generation, link/heading validation, complete local profile and independent acceptance remain pending. Do not treat this draft as validated or close any criteria before evidence exists. No hosted execution or portal deployment.
