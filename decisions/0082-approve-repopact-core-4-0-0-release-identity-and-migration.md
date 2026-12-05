---
id: 0082
title: Approve RepoPact Core 4.0.0 release identity and migration boundary
status: accepted
date: 2026-12-02
supersedes: [0081]
---

# 0082: Approve RepoPact Core 4.0.0 release identity and migration boundary

## Context

The 3.1.3 compatibility review found an incompatible engine wire protocol, stricter exact runtime dependency admission, and a new reserved transaction-state boundary. These externally observable changes require a major release identity. Decision 0081 established the independent Core release scope and required qualification gates; this decision resolves its provisional version and migration approval only.

## Decision

1. The next independent RepoPact Core release identity is **4.0.0**. Use `VERSION=4.0.0`; omit `RELEASE_LABEL` for the stable identity so Python package metadata resolves to `4.0.0`. Synchronize conformance and citation identities with 4.0.0. A candidate identity is not a publication claim.
2. RepoPact 4.0.0 speaks engine protocol v2. It is not wire-compatible with 3.1.3 protocol-v1 clients or engines. Only a matched RepoPact 4.0.0 client and native engine pair is supported.
3. Admission requires the exact declared runtime pins. Core: `attrs==26.1.0`, `jsonschema==4.26.0`, `jsonschema-specifications==2025.9.1`, `referencing==0.37.0`, `rpds-py==2026.9.1`, and `typing-extensions==4.16.0` when Python is below 3.13. The optional `enforcement` extra adds `cffi==2.1.1` outside PyPy, `cryptography==50.0.2`, and `pycparser==3.12` on the declared non-PyPy implementation. Python 3.11 or newer is required.
4. Before switching engines, stop all older writers, including Workbench and unattended jobs. Do not allow concurrent cross-version writers. Preserve a complete repository backup and all transaction journals and receipts. Confirm old processes have exited before installing the matched 4.0.0 pair. Use 4.0.0 mutation status and conservative recovery to resolve pending 4.0.0 transactions before any downgrade.
5. 3.1.3 does not understand protocol v2 or the 4.0.0 ordinary-mutation journal. A downgrade is not guaranteed. Safe recovery is limited to restoring a complete quiescent pre-upgrade backup, including transaction storage and receipts, together with the matched 3.1.3 client/engine pair. Do not restore only an executable or discard unresolved transaction state.
6. All other scope, evidence, platform, artifact and publication controls in Decision 0081 remain in force. This version approval waives no gate. No tag, upload, merge, or public release is authorized by this decision.

## Consequences

Release source and public migration notes must distinguish the 4.0.0 qualification candidate from the latest published stable 3.1.3 distribution. A release can proceed only after complete Windows, Linux and macOS qualification, reproducible artifact verification, installation and migration checks, and explicit final publication authorization.
