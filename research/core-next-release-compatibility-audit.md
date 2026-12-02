# Next Core release: compatibility and preparation audit

**Disposition:** source review complete for the inspected inputs; installed compatibility and release qualification pending.  
**Authority:** [Decision 0081](../decisions/0081-prioritize-independent-core-release.md), [Decision 0068](../decisions/0068-wi074-adr-a-release-topology-and-packaging.md), WI074.  
**Stable comparison:** [v3.1.3](https://github.com/JeremyShows/repopact/tree/v3.1.3), tree `974d7ba96c2593db1bf8328647d4002063b6c91b`.  
**Original inspected development candidate:** [PR35 source](https://github.com/ForgeWireLabs/repopact-core/tree/ad538bc9cba102a8c76238132260a24a24cc91b7), tree `ab3c6e5ff717b8530a133d199a230cc8994bf80b`. WI085 assurance was pending at that review point. The bounded post-integration delta is recorded below; this source review is not native release evidence.

## Compatibility findings

| Surface | Stable 3.1.3 | Inspected candidate | Disposition |
| --- | --- | --- | --- |
| Python distribution / CLI | repopact, Python >=3.11, Apache-2.0 | Same identity and stated Python floor; standalone Core | Preserve |
| CLI parser names in repopact/cli.py | 37 literal add_parser occurrences | 44; no old literal parser name removed | Additive at name level only; options, exit codes and semantics need smoke tests |
| Packaged record schemas | 17 JSON files | All 17 identical blobs; one new documentation-mappings schema | Additive schema inventory; not proof all old records validate |
| Canonical fixture manifest | 37 cases, 26 rules | All 37 case entries unchanged, six additional cases, 27 rules | Existing corpus preserved; 82 of 83 historical fixture files byte-identical, only fixture README changed; execute both stable and new oracle checks |
| Machine engine protocol | 1; one request read through EOF | 2; newline-framed persistent session with admission, no downgrade | **Breaking wire change** for independent v1 clients |
| Runtime dependencies | jsonschema>=4.20, optional cryptography>=43 | Exact installed dependency admission for mandatory and enforcement groups | **Breaking environment constraint**; packaging resolver consistency must be verified |
| Private runtime paths | No ordinary recovery journal contract | Reserved work/.repopact-transactions subtree, private root-local lock and journal, tracked-path refusal | New migration requirement; older clients do not honor the new shared lock or journal |
| Workbench | Separate native consumer | Current Workbench main `414a4a78091796735a1b97b03fd8c3cf1c105f30` pins eight Core crates at immutable `1c1f32ae619e8135227acfa87393696ff608951c` in Cargo.toml | Do not advance its pin or claim compatibility with new Core. Independent release remains viable; shared repository concurrent-write compatibility is not established |

Sources: stable and candidate pyproject.toml, repopact/cli.py, repopact/engine_client.py, rust/crates/repopact-protocol/src/lib.rs, packaged schema trees, conformance/manifest.json and fixture trees, [Workbench Cargo.toml at reviewed commit](https://github.com/ForgeWireLabs/repopact-workbench/blob/414a4a78091796735a1b97b03fd8c3cf1c105f30/Cargo.toml). Counts are static source inventory, not test counts.

## Version recommendation — operator decision outstanding

Recommend **4.0.0**, rather than 3.2.0 or 3.1.4. SPEC §8 mandates a major increment for backward-incompatible schema or §4 rule changes. Existing schema bytes and fixture entries are preserved; however, source review confirms an incompatible externally observable machine protocol, stricter installed-environment admission, and a new validation rejection for tracked content at the reserved runtime path. The latter must be assessed explicitly against the previous repository contract. A major product release communicates these changes without pretending the record format has been wholesale replaced. Do not change any version file until the operator accepts the compatibility/version decision; 3.2.0 remains the provisional target recorded in Decision 0081 until then.

## Release-blocking packaging consistency finding — correction prepared

The candidate's wheel metadata input advertises broad requirements (`jsonschema>=4.20`, conditional `typing-extensions>=4.4.0`, optional `cryptography>=43`). But runtime admission checks the exact versions of the complete selected lock group. An ordinary pip resolver is permitted to choose versions that runtime admission rejects, including transitive dependencies. A successful install does not guarantee a usable CLI. This mismatch is source-confirmed; a fresh public-index install has not been attempted.

PR #36 adds exact package requirement mirrors of the existing reviewed lock, preserves applicable Python/platform markers, and adds drift regressions without changing the runtime lock or admission. The source correction is in place. It remains release-blocking until the actual candidate wheel and sdist pass clean install, `pip check`, canonical operation, and supported enforcement-extra qualification; test both compatible and intentionally mismatched environments. Check available artifacts for declared Python versions/platforms before publishing. No new runtime dependency or lock refresh unless evidence requires it. This is a packaging repair, not feature development.

## Upgrade and rollback acceptance

Use a disposable copy of an actual stable 3.1.3 governed repo and a fresh adopter fixture, not only a fresh development bootstrap. Capture governed bytes and Git status before upgrading. Confirm no unresolved transaction, quiesce all old/new writers (including Workbench), inspect and preserve any existing proposal anchor, and add the exact anchored runtime ignore rule before staging. Never auto-untrack or delete governed content. Prove new package+engine installation, version and admission, canonical validation, dashboard, representative work creation/edit/transition, process-interruption recovery, stable-key status/replay, and no duplicate mutation. Exercise rollback to the complete stable package/engine pair only after explicit resolution of any pending journal and a verified backup. Preserve private receipts and do not claim older tools can interpret newer recovery state. Record actual old-validator behavior on newly created records; if rollback requires record changes or restoration, document the exact boundary. Do not claim a universal downgrade guarantee.

## Release preparation sequence (after G1)

1. Pin integrated main. Register the one bounded release work item and link Decision 0081 and relevant WI074 criteria. Obtain final version approval and resolve the packaging consistency finding.
2. Synchronize VERSION, stable/prerelease label, pyproject metadata, conformance suite_version, SPEC, CONFORMANCE.md, CITATION.cff, README release references and public migration notes; regenerate semantic manifests, affected documentation snapshots and dashboard through existing canonical paths. In the inspected candidate, CITATION still says 3.1.3.dev1 and CONFORMANCE.md states 3.1.3; these are release-preparation reconciliation points, not evidence of a new release. Preserve historical citations and immutable artifacts.
3. Freeze one clean release commit. Windows, Linux and macOS host builds use the same commit, existing declared release profile (including locked cargo metadata), and explicit matching engine. Aggregate actual readiness using release_local; no missing platform substituted with a focused test. Use existing caches without weakening clean-source reproducibility. Run install/upgrade/rollback and conformance checks against actual artifacts. Package inventory, executable hashes, semantic identity and artifact SHA-256 must match the controlled release build.
4. Verify repository destination and PyPI publisher authorization; historical publisher names refer to the previous monorepo. The current Core pyproject already names ForgeWireLabs/repopact-core. Check the proposed stable version/tag is unused, secure credential path exists, and operator authorizes publication. Reassess hosted execution availability as required by Decision 0081; local build/publication remains possible using the existing verified artifact path and secure external operator credentials, but does not waive complete platform coverage.
5. Publish exact validated artifacts only, verify public download hashes and clean install, then record independent Core/Workbench compatibility limits and the next development identity.

## Current unresolved gates

- G1 source integration is verified: PR #35's accepted head `770e6dce055ed320d14a83537e9d7c87126f2922` was merged to `main` at `cef2cd89b834e966045b72f3e748d54d24720f9c`, tree `3caf211054fa106bf02c35d8dfa47f7b370412c7`. The Windows local CI profile passed on `9a5cca2bacb6e792b9d0b1ff796ea3915066db65`, and the explicit legacy comparator passed on `5d02bd13480089ff3aed43fb26c553efdafc7857`. Diffs from both tested commits to `770e6d` contain only evidence, lifecycle, dashboard, documentation and audit-record changes; canonical validation was rerun after closeout. The linked records preserve their actual tested revisions.
- Final version and migration-boundary approval remain pending. The source review recommends 4.0.0 for operator consideration; it does not authorize changing the current development identity.
- Complete release-profile qualification and reproducible stable artifacts are still required on Windows, Linux, and macOS against one frozen release candidate. Existing Windows CI and Linux focused tests do not establish that gate.
- Clean artifact install/upgrade/rollback evidence, canonical destination and secure publisher verification, and exact unused release tag/version remain pending.
- The public PyPI index still reports 3.1.3 as latest and has no 3.1.4 release. No upload, tag, publication, or hosted execution was performed by this source audit. No broad Workbench closure is required for the independent Core release.

## 2026-12-02 post-G1 source reconciliation

PR #35's exact accepted source head `770e6dce055ed320d14a83537e9d7c87126f2922` (tree `3caf211054fa106bf02c35d8dfa47f7b370412c7`) is integrated through merge commit `cef2cd89b834e966045b72f3e748d54d24720f9c`. The final local CI profile and separate legacy comparator are recorded by `20261201-wi085-final-clean-ci` and `20261201-wi085-final-legacy-python-comparator`; earlier failed assurance records remain preserved.

The bounded source delta from the original PR35 review candidate adds root-bound Git environment isolation for adoption, takeover and native repository probes, plus a child-test output-drain correction. It does not change the product version, `pyproject.toml` dependency metadata, engine wire protocol or public CLI parser inventory. The existing compatibility findings about protocol v2, exact runtime admission, and the reserved ordinary-mutation journal remain applicable. This reconciliation reuses the prior stable-vs-candidate review and does not substitute for actual packaged install, upgrade, rollback or cross-platform release evidence.

The PR #36 packaging correction mirrors exact lock constraints in install metadata and adds conditional-extra/drift regressions; it leaves the runtime lock and admission unchanged. This is release preparation under WI074 and Decision 0081. A bounded post-G1 release work item is registered as WI086. Canonical semantic identity, documentation mappings and the dashboard have been reconciled for the integrated source. Focused package tests and actual wheel/sdist installation qualification are required before the metadata finding can close; no final version or release candidate has been approved or frozen.
