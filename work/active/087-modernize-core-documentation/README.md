# WI087 — Modernize Core documentation

## Goal

Make published RepoPact Core 4.0.0 usable by an unfamiliar developer or coding agent without relying on development history or private explanations. Correct release and command contradictions, teach safe workflows, and use executable checks rather than additional manual governance ceremony.

## Scope

Current Core documentation, examples, documentation-specific verification and mappings, audit/evidence and work records. Preserve the immutable release tag and public distributions. No engine redesign, weakening of admission/recovery/approval boundaries, publication, hosted execution, or unrelated Workbench changes.

## Evidence plan

Compare the frozen 4.0.0 parser and publication decision with current documentation; inspect all current user-facing pages. Use exact package/version and matching engine, clean disposable repositories, local help checks, positive and negative documentation checks, link validation, and the required local profile. Keep failed and unavailable checks distinct. Refresh mappings and dashboard with the canonical engine, not hand-authored projections. Independent review must cover the actual committed candidate and retained evidence. All criteria begin pending.

## Portal recommendation

Keep Core Markdown as the only authored documentation source. The smallest maintainable portal is a version-pinned Zensical build from Core release tags and the development branch, with immutable routes such as `/repopact/4.0.0/` and a visibly unstable `/repopact/dev/` route. A generated version index can list the versions without maintaining copied page text. Build each version independently so search indexes and relative links stay within that version.

Zensical provides client-side offline search, code-block copy buttons, task navigation and build-time internal-link validation. Its project API is still on the 0.x line; its new search engine is evolving and the search interface is currently English-only. Native versioning is not available yet; the documented `mike` integration is transitional and depends on a fork. Material for MkDocs is in maintenance mode, with 9.7.0 its final feature release. Pin and pilot Zensical before treating the portal generator as a stable platform. See the [Zensical versioning and upgrade notes](https://zensical.org/docs/upgrade/), [search](https://zensical.org/docs/setup/search/), [code blocks](https://zensical.org/docs/authoring/code-blocks/), [link validation](https://zensical.org/docs/setup/validation/), [relative Markdown links](https://zensical.org/docs/authoring/markdown/), [mike compatibility](https://zensical.org/docs/compatibility/mkdocs/mike/), and the [Material changelog](https://squidfunk.github.io/mkdocs-material/changelog/).

Integrate generated static output under the existing ForgeWire Labs Eleventy site as a same-origin `/repopact/<version>/` directory, copied into the website build output by a deterministic step that fetches an exact Core tag or commit. Keep stable and development builds visibly separate and preserve the Core commit/version beside each output. The website already writes static files to `_site/`; this uses the existing site and host without a documentation service or separate repository. Do not deploy, change DNS, add hosted CI/CD, or purchase services in this work item.

Accessibility is not established by the generator choice. Before publication, audit the rendered portal with keyboard-only navigation and screen-reader checks; verify focus visibility, contrast, heading order, image alt text, search-result labels, and accessible command-copy controls. Zensical Studio offers structural and missing-alt-text linting, but it is not a conformance certificate ([linter coverage](https://zensical.org/studio/write/linting/)).

## Reconciliation and validation

Reviewed all 390 Markdown documentation files against the published 4.0.0 package, frozen parser, publication decision and supporting records. The command inventory matches the frozen 4.0.0 parser at 69/69 entries. Corrected the freshness guide's claim about `doctor`: stale mappings are read-only diagnostics but can produce a nonzero exit. Added a regression for the documentation-page Diataxis note contract. Canonical snapshots now cover the four affected mappings; the dashboard and current Core validation are regenerated and pass.

The published-package exercises covered install/engine compatibility, fresh init, existing-repository dry-run and adoption, work proposal through completion, bounded agent orientation, documentation snapshots, mutation status/recovery, graph build/update/queries, and self-audit capture/check. Positive and negative outcomes are recorded in `evidence/runs/20261205-wi087-published-workflows.json`. The documentation contract tests and Markdown validation passed; the negative harness rejected a missing command, invalid documented argument, and stale release-status claim.

The first full unittest discovery ran 571 tests and exposed ten test-fixture defects: an optional development label missing from a stable fixture, stale mapped README snapshots in release tests, an ACL test inheriting the runner venv's user-writable path, and an assertion expecting two workflow guards plus a local rebuild in the frozen one-job artifact publisher. Assertions were preserved or made more specific, and the affected tests passed in focused reruns. A complete post-fix discovery then passed all 571 tests in 2330.992 seconds, with seven existing skips. Both raw logs and the exact outcomes are retained in `evidence/runs/20261205-wi087-unittest-discovery.log`, `evidence/runs/20261205-wi087-unittest-final.log`, and `evidence/runs/20261205-wi087-documentation-assurance.json`.

The candidate's development semantic-input manifests were stale for post-release source inputs, preventing a matching dev build. Regenerated the three derived identity outputs with the canonical generator and installed the matching development client/engine; the published 4.0.0 tag and distributions remain untouched. The local `quick` profile passes and `check-frozen --base origin/main` reports no frozen-surface changes.

## Acceptance status

AC-1 through AC-5 are satisfied with linked concrete evidence. AC-6 remains pending until independent review inspects the final committed candidate. WI087 remains active and is not moved to completed.

## Initial implementation reconciliation

Baseline: e85b13e84dd03fc2b983864ca1f99f173b7598ac; stable source: fc7694d6722c79a8a085d6351b342e04b135b646.

Confirmed discrepancies: CLI reference dated 3.1.3 and missing shipped command groups, self-audit described as development-only, proposal example missing required preflight confirmation, graph adoption using a nonexistent flag/positional path, demo using a non-default fresh-repository profile and repeating verification, inconsistent environment activation, missing recovery and migration links. The first implementation batch corrects these, expands the command inventory, and adds existing-repository adoption, daily workflow, agent integration and documentation accuracy/versioning guides. Existing explanation, admission, recovery, verification and normative references are retained.

The inventory regression captures argparse parser construction before execution; it does not execute write operations or establish engine qualification. Safe parser examples and publication consistency are separate checks. Installed-package tutorial outcomes, mapping refreshes, dashboard generation, documentation links, the post-fix full unit suite and the local `quick` profile are recorded in the evidence manifests above. The initial full suite exposed test-fixture drift; focused corrections passed, followed by a passing complete discovery. Independent review of the committed candidate remains outstanding. No hosted execution or portal deployment.
