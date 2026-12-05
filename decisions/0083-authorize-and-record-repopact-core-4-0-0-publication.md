---
id: 0083
title: Authorize and record RepoPact Core 4.0.0 publication
status: accepted
date: 2026-12-04
supersedes: []
---

# 0083: Authorize and record RepoPact Core 4.0.0 publication

## Context

Decision 0082 approved the 4.0.0 identity and migration boundary while withholding publication. The WI086 release gates are now complete for one frozen candidate. This decision records the explicit final publication authorization and the exact execution that followed it.

## Decision

1. The only authorized PyPI Trusted Publisher for this release is the GitHub repository `ForgeWireLabs/repopact-core`, workflow `release.yml`, environment `pypi`, using GitHub OIDC. This corrects the historical repository tuple recorded in Decision 0009; no PyPI API token or long-lived publishing credential is used.
2. The stable source is commit `fc7694d6722c79a8a085d6351b342e04b135b646`, tree `62d13e899c98ab3514a926c9f8b15d7f28e36c71`, tagged `v4.0.0`. The tag is protected against update and deletion by repository ruleset `28800782`. The frozen source and qualified artifacts are not rebuilt or replaced.
3. The exact validated Windows, Linux, and macOS wheels and shared sdist were attached to GitHub release `469957668` and published to PyPI 4.0.0 by the manually dispatched workflow run `47470120194`. GitHub Actions was temporarily enabled for that run, then restored to disabled. The temporary `REPOPACT_GITHUB_CD` repository variable was removed. The `pypi` deployment environment remains restricted to `main`; the Trusted Publisher binding remains in place for this workflow.
4. The only exception to Decision 0081's separately-authorized hosted-execution boundary and Decision 0082's prior non-publication state is this one manually dispatched release workflow and the 4.0.0 publication described above. This does not authorize hosted CI/CD for development, later releases, or other repositories.
5. After publication, continuing source uses `VERSION=4.0.0`, `RELEASE_LABEL=4.0.0-dev.1`, and Python package metadata `4.0.0.dev1`, consistent with Decision 0032. The strict compatibility and conformance core remains 4.0.0; the stable tag and its artifact identities remain unchanged. `CITATION.cff` continues to identify the published stable 4.0.0 release.
6. The historical failed setup attempts and the release-event startup failure remain recorded in GitHub Actions. Their diagnostics and the successful final run are linked from the WI086 evidence records. No publication credential is stored in repository evidence.

## Consequences

The public stable release is RepoPact Core 4.0.0. The release and migration documentation now report its published status and link the frozen candidate and verification records. Subsequent development artifacts are distinguishable from the stable package without changing the compatibility core.

This decision supersedes only Decision 0009's incorrect PyPI repository tuple and Decision 0082's earlier statement withholding tag, upload, and publication authorization. All other migration, artifact, and assurance requirements remain in force.
