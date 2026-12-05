---
id: 0081
title: Prioritize the next independent RepoPact Core release
status: superseded
date: 2026-11-30
supersedes: []
---

# 0081: Prioritize the next independent RepoPact Core release

## Context and authority

Operator-approved release direction, owned by governance-owner with tooling-owner responsible for release engineering and work-coordinator responsible for lifecycle records. This decision establishes the next release priority under WI074 (particularly RPS-012, RPS-015 and RPS-016), Decision 0068 (independent Core/Workbench releases), Decision 0077 (engine semantic compatibility), and the existing verification and release contracts. It authorizes planning, not publication or changes to frozen surfaces.

The last documented stable distribution is 3.1.3. The standalone Core development line is 3.1.4-dev.0 (Python 3.1.4.dev0). WI084 is integrated; WI085 (PR #35) is undergoing final assurance and is not yet integrated. No release-readiness verdict has been established for the new distribution.

## Decision

1. Finish WI085's required assurance and integrate only its accepted exact candidate. Immediately afterward, prioritize a bounded Core release over new engineering initiatives. Limit changes during release preparation to actual release-blocking defects, compatibility, packaging, validation and accurate release documentation. No new feature program, optimization program, governance subsystem or unrelated research is a prerequisite.
2. Release standalone RepoPact Core (the `repopact` package, CLI and matching native engine) independently of Workbench. Preserve previous published releases and tags. Workbench, mobile, unfinished graph work, comparative research and other active work retain their own acceptance criteria and release cadence. Do not make unsupported compatibility, platform, admission-enforcement or empirical claims. A demonstrated defect in shipped functionality remains a release blocker regardless of its originating work item.
3. The provisional target is **3.2.0**, not an authorized final version. Before changing VERSION or the release label, audit compatibility against stable 3.1.3: public CLI, documented APIs, wire protocol (major 1 to 2), package/engine pairing, exact runtime dependency admission, persisted repository records and migration, transaction state, and independent Workbench consumers. Record whether public incompatibilities require a major release instead. Obtain operator approval of the resulting version and migration boundary. Do not treat a package-internal compatibility break as automatically harmless or automatically require a particular version without that audit. Maintain the current distinct development identity until the release version is approved.
4. Meet the existing release profile's complete coverage requirement on Windows, Linux and macOS against the same clean committed release candidate. Aggregate actual per-host readiness, not historical or focused package test results. WSL focused tests are valuable but do not prove full Linux release readiness. Missing macOS access or failed required tests block the normal stable release; do not waive, relabel, or fabricate evidence. Do not change verification policy to make a candidate pass.
5. Construct and verify reproducible wheel/sdist artifacts using the existing release path. Verify source/build/process-image provenance, semantic identity, dependency and artifact inventories, hashes, release metadata, packaged engine/CLI handshake and isolated installs. Exercise representative adoption/bootstrap, upgrade from stable 3.1.3, key mutation/recovery and safe rollback; require resolution of pending transaction state before switching engines, and keep old/new client-engine pairs together. Bound platform and authenticity claims to evidence. Preserve the existing Apache-2.0 distribution identity and historical release assets.
6. Publication requires an explicit operator release authorization after all required gates pass. Verify the actual canonical source destination, PyPI trusted publisher or secure operator-held token path, unused version and tag, and exact artifact hashes. Use the established local-first release mechanism; hosted CI/CD remains opt-in, budget-constrained and separately authorized. Reassess availability no earlier than December 1, 2026; that date is not a publication commitment. Never store credentials in repository evidence. Do not tag, upload, publish or enable hosted workflows as a side effect of planning or artifact preparation.

## Execution order and release gates

| Gate | Acceptance condition | Status at decision |
| --- | --- | --- |
| G1 Integration | WI085 accepted after required local CI and explicit legacy comparator; merged exact source and canonical records verified | Pending |
| G2 Scope and identity | Compatibility audit and approved version, release scope and migration notes; synchronized release identities and generated surfaces | Pending |
| G3 Candidate qualification | Clean candidate passes declared release profile on Windows, Linux and macOS; actual aggregate readiness, conformance, frozen checks and no unresolved release-blocking defects | Pending |
| G4 Artifacts | Controlled reproducible builds, manifest and inventory verification, exact hashes, clean package/resource/engine installation, upgrade and rollback evidence | Pending |
| G5 Publication | Explicit operator authorization, verified publisher and destination, immutable version/tag, publish exactly validated artifacts | Pending |
| G6 Public verification | Download published artifacts, verify SHA-256, clean installation from the public index, version/engine/fixture smoke checks, release notes and distinct next development identity | Pending |

Use the existing WI074 release-independence and reproducibility records as context; register one bounded canonical release work item before release implementation begins, after G1, with the decision and relevant dependencies linked. Do not close historical work or carry unrelated criteria forward as release blockers without an actual shipped-surface defect. Reuse identical successful checks only for unchanged relevant inputs as permitted by AGENTS.md; retain failures and partial evidence, and do not duplicate expensive validation merely to update records.

## Alternatives rejected

- Continue expanding feature scope before releasing: postpones delivery without improving the agreed release boundary.
- Publish Core and Workbench together: contradicts their independent architecture and requires unnecessary unrelated platform work.
- Ship a patch version without examining compatibility: hides material protocol and admission changes.
- Publish after Windows-only or focused Linux testing: fails the existing complete release contract.
- Treat restored hosted runner access as automatic authorization to publish: confuses execution availability with release approval.

## Superseded version decision

[Decision 0082](0082-approve-repopact-core-4-0-0-release-identity-and-migration.md) supersedes the provisional version and approval boundary in this record. Its approval selects 4.0.0 and defines the migration boundary. The G1–G6 qualification and publication gates, scope limits, platform requirements, and publication controls above remain binding.

## Consequences

Release preparation is the next priority after WI085 integration. The release is gate-driven, not calendar-driven. No stable release date, platform pass or publication is claimed here. The release runbook is the operational companion; actual state belongs in canonical work items and linked evidence.
