# 086 — Qualify and publish the next independent RepoPact Core release

The machine-readable [work item](work-item.json) is authoritative for lifecycle and acceptance.

## Frozen release

RepoPact Core 4.0.0 was qualified against frozen source commit `fc7694d6722c79a8a085d6351b342e04b135b646` (tree `62d13e899c98ab3514a926c9f8b15d7f28e36c71`). The exact release tag is `v4.0.0`; the tag is protected from update and deletion. The qualified Windows, Linux, and accepted macOS distributions were published unchanged. The source tag and distribution bytes were not rebuilt for publication.

## Acceptance and evidence

- AC-1: satisfied. Post-publication semantic identity, documentation mappings, generated SPEC, and dashboard were regenerated and the final repository state was validated.
- AC-2: satisfied through the compatibility review, approved 4.0.0 identity, and migration boundary in Decisions 0082 and 0083.
- AC-3: satisfied. The declared Windows, Linux, and macOS release profiles passed against the same frozen candidate; final aggregation recorded 3/3 host readiness. The explicit legacy Python comparator and complete provenance passed.
- AC-4: satisfied. Reproducible wheel and sdist inventories, packaged engine, exact dependency metadata, clean install, 3.1.3 upgrade, representative mutation, interrupted-transaction recovery, and safe complete-backup rollback passed within the recorded platform scope.
- AC-5: satisfied. The exact four distributions were published to PyPI through one manually dispatched GitHub OIDC workflow. GitHub Actions was restored to disabled, the temporary repository variable was removed, and the stable tag is protected. Failed setup attempts and an empty release-event startup failure remain linked in the evidence.
- AC-6: satisfied. Public PyPI downloads matched each accepted hash and size; a clean Windows environment installed `repopact==4.0.0` and passed version/help smoke checks. Main now uses `VERSION=4.0.0`, `RELEASE_LABEL=4.0.0-dev.1`, and package metadata `4.0.0.dev1`.

## Historical failures retained

No historical assurance failures were rewritten. The record keeps the earlier Windows profile timeouts, template inventory failure, Linux packaged-engine permission failure, macOS first attempt, publication workflow setup/API failures, and the release-event startup failure. The successful later runs supersede none of those records; they establish the final result alongside them. The post-publication local validation timeout and the attempt to reuse a stable CLI against the development identity are preserved in separate evidence records. A matching local engine was built solely for canonical snapshots/dashboard generation and the final repository check.

## Linked final evidence

- [Final three-platform release qualification](../../../evidence/runs/20261204-wi086-final-release-qualification.json)
- [Publication attempts, including failures](../../../evidence/runs/20261204-wi086-trusted-publishing-failed-attempts.json)
- [Public artifact hashes, clean install, and publisher cleanup](../../../evidence/runs/20261204-wi086-publication-and-verification.json)
- [Preserved post-publication validation timeout](../../../evidence/runs/20261204-wi086-post-publication-validation-engine-timeout.json)
- [Preserved stable/development CLI mismatch and recovery](../../../evidence/runs/20261204-wi086-post-publication-tooling-mismatch.json)
- [Preserved first final-validation diagnostics](../../../evidence/runs/20261204-wi086-postpublication-validation-mapping-gaps.json)
- [Post-publication identity, generated records, and final validation](../../../evidence/runs/20261204-wi086-post-publication-source-and-records-validated.json)
