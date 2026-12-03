# 086 — Qualify and publish the next independent RepoPact Core release

The machine-readable [work item](work-item.json) is authoritative for lifecycle and acceptance.

## Intent and scope

Deliver an independently qualified Core release under [Decision 0082](../../../decisions/0082-approve-repopact-core-4-0-0-release-identity-and-migration.md), preserving the qualification gates in [Decision 0081](../../../decisions/0081-prioritize-independent-core-release.md) after WI085. Core CLI, matching engine, packaged resources, install requirements, migration and release verification are in scope. Workbench, new features, unrelated research and hosted execution are not prerequisites. No stable tag or upload before all required evidence and explicit publication authorization.

## Current baseline

- WI085 is completed and integrated via PR #35; release preparation merged through PR #36 at `8028308446dd86377c14aa193172e86cb779256c`.
- The earlier development-identity suite failure, Windows profile timeout/template-count failure, and Linux packaged-engine permission failure remain preserved. Frozen corrected candidate `8e2dd2c721cdb91e370c677765d4adfac83eedd0` (tree `48f6bf6999c8e7984829dbd1c360d3ef7ebd021c`) passed all seven Windows and Linux host checks (559 tests on each host; six Windows and 12 Linux skips), built reproducible platform wheels and the same reproducible sdist, and passed the exact-archive regression on both platforms. Clean installs, upgrade from public 3.1.3, representative mutations, child-process recovery tests, and complete-backup rollback passed on Windows and Linux. See the final platform and migration evidence records.
- Decision 0082 approves 4.0.0 and its migration boundary based on incompatible protocol, exact dependency admission, and transaction-state changes. The stable candidate identity is synchronized but remains unpublished; the latest public stable is 3.1.3.
- See the [compatibility audit](../../../research/core-next-release-compatibility-audit.md) and [runbook](../../../research/release-runbook.md).

## Remaining execution

AC-2: satisfied through Decision 0082, synchronized 4.0.0 identity, migration notes and focused pre-freeze regressions.
AC-3: Windows and Linux profiles pass against the same frozen candidate. Native macOS execution remains unavailable; this criterion stays pending until an authorized native macOS host runs the declared profile.
AC-4: satisfied. Reproducible artifacts, archive identity, installed behavior, 3.1.3 upgrade, representative mutations, child-process recovery, and complete-backup rollback are recorded in `20261203-wi086-final-platform-qualification` and `20261203-wi086-install-migration-recovery-rollback`.
AC-5: publisher readiness remains unverified. The existing readiness record notes that authenticated PyPI Trusted Publisher settings are inaccessible here and the durable publisher record names a historical repository slug. No tag or upload was attempted.
AC-6: pending publication; no public 4.0.0 artifact exists to verify.

The release profile is the comprehensive host gate; do not run a redundant full CI profile first. Use unique candidate- and host-specific external artifact directories; never reuse earlier evidence output paths. Verify full resolved Cargo metadata rather than --no-deps. Real archive attack regressions must use the exact matching candidate's artifacts and build output. Preserve previous failed evidence and use focused regression checks before the version freeze.
