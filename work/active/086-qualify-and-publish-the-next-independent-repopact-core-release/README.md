# 086 — Qualify and publish the next independent RepoPact Core release

The machine-readable [work item](work-item.json) is authoritative for lifecycle and acceptance.

## Intent and scope

Deliver an independently qualified Core release under [Decision 0081](../../../decisions/0081-prioritize-independent-core-release.md) after WI085. Core CLI, matching engine, packaged resources, install requirements, migration and release verification are in scope. Workbench, new features, unrelated research and hosted execution are not prerequisites. No stable tag or upload before all required evidence and explicit publication authorization.

## Current baseline

- WI085 is completed and integrated via PR #35; release preparation merged through PR #36 at `8028308446dd86377c14aa193172e86cb779256c`.
- Windows development archives, installs and focused corrected regressions are evidenced, but the required earlier aggregate suite failed. No complete stable release profile exists.
- The original source audit recommends 4.0.0 because of incompatible protocol and environment changes. Final version and migration approval remain pending. Retain the development identity until approved.
- See the [compatibility audit](../../../research/core-next-release-compatibility-audit.md) and [runbook](../../../research/release-runbook.md).

## Remaining execution

AC-2: confirm version and migration boundary; reconcile identities and migration documentation.  
AC-3: freeze one clean candidate; complete host preparation for Windows, Linux and macOS.  
AC-4: prove reproducible artifacts, complete archive identity, installed behavior, upgrade/recovery/rollback and immutable artifact retention.  
AC-5: verify publisher authorization and destinations; publish only approved exact artifacts.  
AC-6: verify public installation/hashes and restore the distinct development identity.

The release profile is the comprehensive host gate; do not run a redundant full CI profile first. Use unique candidate- and host-specific external artifact directories; never reuse earlier evidence output paths. Verify full resolved Cargo metadata rather than --no-deps. Real archive attack regressions must use the exact matching candidate's artifacts and build output. Preserve previous failed evidence and use focused regression checks before the version freeze.
