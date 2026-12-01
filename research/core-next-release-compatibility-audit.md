# Next Core release: compatibility and preparation audit

**Disposition:** source review complete for the inspected inputs; installed compatibility and release qualification pending.  
**Authority:** [Decision 0081](../decisions/0081-prioritize-independent-core-release.md), [Decision 0068](../decisions/0068-wi074-adr-a-release-topology-and-packaging.md), WI074.  
**Stable comparison:** [v3.1.3](https://github.com/JeremyShows/repopact/tree/v3.1.3), tree `974d7ba96c2593db1bf8328647d4002063b6c91b`.  
**Inspected development candidate:** [PR35 source](https://github.com/ForgeWireLabs/repopact-core/tree/ad538bc9cba102a8c76238132260a24a24cc91b7), tree `ab3c6e5ff717b8530a133d199a230cc8994bf80b`. WI085 assurance is still pending. Repeat the source delta review against the eventual integrated candidate; do not reuse this report as native execution evidence.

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

## Release-blocking packaging consistency finding

The candidate's wheel metadata input advertises broad requirements (`jsonschema>=4.20`, conditional `typing-extensions>=4.4.0`, optional `cryptography>=43`). But runtime admission checks the exact versions of the complete selected lock group. An ordinary pip resolver is permitted to choose versions that runtime admission rejects, including transitive dependencies. A successful install does not guarantee a usable CLI. This mismatch is source-confirmed; a fresh public-index install has not been attempted.

Before freezing the release source, align declared install requirements with the existing reviewed lock (including applicable platform/Python markers and both dependency groups) or establish an equally reliable resolver-compatible installation contract. Preferred narrow repair: derive/check PEP 508 exact group requirements from the existing lock and declaration, ensuring the wheel and sdist publish matching requirements rather than creating a second independent pin authority. Do not loosen runtime admission to conceal the discrepancy. Prove default `pip install` of the actual candidate wheel in a clean environment, `pip check`, successful canonical operation, and the enforcement extra where supported; test both compatible and intentionally mismatched environments. Check available artifacts for the declared Python versions/platforms before publishing. No new runtime dependency or lock refresh unless the evidence requires it. This is release-blocking repair, not feature development.

## Upgrade and rollback acceptance

Use a disposable copy of an actual stable 3.1.3 governed repo and a fresh adopter fixture, not only a fresh development bootstrap. Capture governed bytes and Git status before upgrading. Confirm no unresolved transaction, quiesce all old/new writers (including Workbench), inspect and preserve any existing proposal anchor, and add the exact anchored runtime ignore rule before staging. Never auto-untrack or delete governed content. Prove new package+engine installation, version and admission, canonical validation, dashboard, representative work creation/edit/transition, process-interruption recovery, stable-key status/replay, and no duplicate mutation. Exercise rollback to the complete stable package/engine pair only after explicit resolution of any pending journal and a verified backup. Preserve private receipts and do not claim older tools can interpret newer recovery state. Record actual old-validator behavior on newly created records; if rollback requires record changes or restoration, document the exact boundary. Do not claim a universal downgrade guarantee.

## Release preparation sequence (after G1)

1. Pin integrated main. Register the one bounded release work item and link Decision 0081 and relevant WI074 criteria. Obtain final version approval and resolve the packaging consistency finding.
2. Synchronize VERSION, stable/prerelease label, pyproject metadata, conformance suite_version, SPEC, CONFORMANCE.md, CITATION.cff, README release references and public migration notes; regenerate semantic manifests, affected documentation snapshots and dashboard through existing canonical paths. In the inspected candidate, CITATION still says 3.1.3.dev1 and CONFORMANCE.md states 3.1.3; these are release-preparation reconciliation points, not evidence of a new release. Preserve historical citations and immutable artifacts.
3. Freeze one clean release commit. Windows, Linux and macOS host builds use the same commit, existing declared release profile (including locked cargo metadata), and explicit matching engine. Aggregate actual readiness using release_local; no missing platform substituted with a focused test. Use existing caches without weakening clean-source reproducibility. Run install/upgrade/rollback and conformance checks against actual artifacts. Package inventory, executable hashes, semantic identity and artifact SHA-256 must match the controlled release build.
4. Verify repository destination and PyPI publisher authorization; historical publisher names refer to the previous monorepo. The current Core pyproject already names ForgeWireLabs/repopact-core. Check the proposed stable version/tag is unused, secure credential path exists, and operator authorizes publication. Reassess hosted execution availability as required by Decision 0081; local build/publication remains possible using the existing verified artifact path and secure external operator credentials, but does not waive complete platform coverage.
5. Publish exact validated artifacts only, verify public download hashes and clean install, then record independent Core/Workbench compatibility limits and the next development identity.

## Current unresolved gates

- WI085 exact-source CI and integration remain pending.
- Final version authorization and packaged dependency admission consistency remain pending.
- Full release-profile qualification and reproducible builds for this release commit are not yet available on any of the required platforms. Windows and WSL development checks are not release artifacts. macOS host access and hosted availability are unverified.
- PyPI publisher configuration, unused final version/tag, current public index state, and release authorization are not verified.
- No build, install, upload, tag, publication, or hosted execution was performed by this source audit. No broad Workbench or research work is required to close these Core release gates.

## Parallel packaging preparation — draft implementation

The release branch now contains exact dependency metadata mirrors, the root requirements mirror, conditional-extra archive metadata comparison, and regression tests. The lock and runtime admission are unchanged. This is preparation under WI074 and Decision 0081; no release version or candidate freeze has been authorized. Reconcile against integrated WI085, register the bounded release work item, regenerate canonical semantic identity and documentation snapshots, and run the focused tests and real artifact checks before claiming this finding closed. No native build or installed-package validation is claimed.
