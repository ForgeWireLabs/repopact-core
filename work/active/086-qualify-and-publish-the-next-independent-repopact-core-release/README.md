# 086 — Qualify and publish the next independent RepoPact Core release

The machine-readable [work item](work-item.json) is authoritative for lifecycle and acceptance.

## Intent and scope

Deliver an independently qualified Core release under [Decision 0082](../../../decisions/0082-approve-repopact-core-4-0-0-release-identity-and-migration.md), preserving the qualification gates in [Decision 0081](../../../decisions/0081-prioritize-independent-core-release.md) after WI085. Core CLI, matching engine, packaged resources, install requirements, migration and release verification are in scope. Workbench, new features, unrelated research and hosted execution are not prerequisites. No stable tag or upload before all required evidence and explicit publication authorization.

## Current baseline

- WI085 is completed and integrated via PR #35; release preparation merged through PR #36 at `8028308446dd86377c14aa193172e86cb779256c`.
- The earlier development-identity full-suite failure remains preserved. Stable-identity focused archive/verifier, candidate-binding, session and adoption regressions pass using a matching local debug engine; an initial stale installed-engine timeout is preserved separately. Windows candidate `6a0f88e` passed all seven host steps (558 tests; five skipped), built reproducible artifacts, and passed the actual-archive regression. Its full Linux profile passed all seven host steps (558 tests; 12 skipped) but exposed that the trusted temporary engine probe lacked POSIX execute permission. That failed report is retained. The verifier now grants owner-only execute permission after matching the executable digest, and the focused probe passes on Debian; both full profiles must be rerun against the final corrected candidate.
- Decision 0082 approves 4.0.0 and its migration boundary based on incompatible protocol, exact dependency admission, and transaction-state changes. The stable candidate identity is synchronized but remains unpublished; the latest public stable is 3.1.3.
- See the [compatibility audit](../../../research/core-next-release-compatibility-audit.md) and [runbook](../../../research/release-runbook.md).

## Remaining execution

AC-2: satisfied through Decision 0082, synchronized 4.0.0 identity, migration notes and focused pre-freeze regressions.
AC-3: freeze the corrected POSIX-probe candidate; complete host preparation for Windows, Linux and macOS. Native macOS execution remains unavailable here.
AC-4: prove reproducible artifacts, complete archive identity, installed behavior, upgrade/recovery/rollback and immutable artifact retention.  
AC-5: verify publisher authorization and destinations; publish only approved exact artifacts.  
AC-6: verify public installation/hashes and restore the distinct development identity.

The release profile is the comprehensive host gate; do not run a redundant full CI profile first. Use unique candidate- and host-specific external artifact directories; never reuse earlier evidence output paths. Verify full resolved Cargo metadata rather than --no-deps. Real archive attack regressions must use the exact matching candidate's artifacts and build output. Preserve previous failed evidence and use focused regression checks before the version freeze.
