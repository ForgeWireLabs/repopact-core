# Maintain accurate, versioned documentation

*Diataxis mode: how-to.*

Current user instructions target the published stable 4.0.0 package. Core main is post-release development; the frozen source tag retains historical pre-publication statements. Decision 0083 and the published artifacts establish release status. Never move a tag to repair prose.

## Review and test

Compare current documentation with the frozen release parser and actual installed CLI help. Keep the command inventory complete, distinguish supported commands from experimental assurance and host-dependent capability, and preserve prior release/history claims as history. For a change to behavior, update the corresponding prose and exercise relevant examples on disposable repositories. Capture version, matching engine, commands, outcomes and limitations.

Run relative-link checks with `python scripts/validate_docs.py --root .`, the documentation inventory tests, and canonical repository validation. Review source-to-documentation digests only after content review; a matching digest does not prove accuracy. Refresh affected mappings with `repopact documentation snapshot MAPPING_ID` and apply its output through the governed record workflow. Do not hand-edit generated dashboards or claim unrun tests passed.

## Versioned portal

Use repository Markdown as the single maintained content source. A future generated portal should offer stable and development navigation, full-text search, copyable commands, accessible pages, version labels and direct links to release and conformance evidence. Preserve links and assets, avoid copying the normative specification into parallel prose, and exclude private research and runtime evidence. Use a deterministic build, offline link checks, search/navigation smoke checks and a reviewed preview before a separate production deployment decision. No domain, hosting, framework or deployment is implied by this guide.
