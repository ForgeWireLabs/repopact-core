# RepoPact Core 4.0.0 CLI reference

*Diataxis mode: reference (searchable command summary).*

The stable Core package installs the `repopact` command and a matching native
`repopact-engine`. The canonical engine owns migrated semantic validation and
typed operations. Python provides the CLI dispatcher, compatibility surfaces,
and retained workflows; it does not silently replace a missing or incompatible
engine. See [Install and build the engine](guides/packaging-and-engine.md).

## Find exact command syntax

The command surface evolves with releases. To see exact options for the package
you installed, run:

```console
repopact --version
repopact --help
repopact COMMAND --help
```

The table describes the published stable 4.0.0 parser at the frozen release
source, not development-only commands from main. See the [release notes](releases/4.0.0.md)
and [publication decision](../decisions/0083-authorize-and-record-repopact-core-4-0-0-publication.md).
Use leaf help (for example `repopact graph status --help`) for delegated groups.
Representative options are shown; help is authoritative for full argument syntax.

| Command | Purpose | Main options or next step |
| --- | --- | --- |
| `init` | Create a governed repository | `--target PATH`; optional `--admission --key-file PATH` |
| `adopt` | Plan or apply adoption to an existing repository | `--target PATH`, `--dry-run`; optional admission setup |
| `import-plan` | Import existing plan items into `work/` | `--root PATH`, `--dry-run`, optionally `--issues` |
| `doctor` | Diagnose drift and optionally apply safe repairs | `--root PATH`, `--fix` |
| `takeover` | Retire fully imported legacy planning sources | `--root PATH`, `--dry-run`; `--delete` is Git-guarded and can fall back to archive |
| `validate` | Run canonical repository validation | `--root PATH` |
| `dashboard` | Regenerate the derived dashboard | `--root PATH` |
| `spec` | Regenerate derived `SPEC.md` blocks | `--root PATH` |
| `new` | Stamp a work item, decision, or policy | `KIND TITLE`, `--root PATH`; work-item `--status` |
| `check-frozen` | Report frozen-surface changes in a diff range | `--root PATH`, `--base REF`, and `--ack` only after explicit human approval |
| `fleet-verify` | Verify declared public adopters | `--root PATH`, `--manifest PATH`, repeated `--discover-root PATH`, `--json` |
| `release-closeout` | Check release publication and adopter rollout evidence | `--root PATH`, `--manifest PATH`, `--discover-root PATH`, `--package-evidence PATH`, `--json` |
| `release-build` | Build and structurally verify local release artifacts | Required `--outdir PATH`; optional `--root PATH`, `--revision REF` |
| `verify` | Run a repository-defined local profile | `PROFILE` from `governance/verification.json` (new repos default to `governance`); see [verification and release](guides/local-ci-cd.md) |
| `self-audit` | Experimental, opt-in candidate-bound self-review freshness | [Guide](guides/pre-completion-assurance.md) |
| `documentation` | Inspect source/documentation mapping digests | `snapshot MAPPING_ID` |
| `release` | Verify, build, inspect, publish, and aggregate readiness | See [verification and release](guides/local-ci-cd.md); publishing is a separate explicit operation |
| `graph` | Inspect/build/verify the optional Repository Orientation Graph | See [the graph guide](repository-orientation-graph.md) |
| `admission` | Set up and inspect opt-in pre-execution admission | See [pre-execution admission](guides/pre-execution-admission.md) |
| `guard` | Install or inspect a protected host guard | Requires the platform-specific operator prerequisites and approval described in the admission guide |
| `work` | Proposal and ordinary mutation operations | See grouped reference below; proposals do not grant implementation authority |
| `assurance` | Print a read-only assurance mapping snapshot | `snapshot`; see the assurance and governance records |
| `approval` | Create, inspect, approve, or deny operator requests | Interactive signing is an explicit operator action; see the admission guide |

## Grouped command reference

Every named subcommand in the stable parser is listed below. Use leaf help for
the complete argument contract. A command being available does not grant
authority to run it or establish that a host supports a particular capability.

| Command | Purpose / key arguments |
| --- | --- |
| `work propose` | `TITLE --confirm-preflight`; optional `--idempotency-key KEY --json`; no implementation authority |
| `work plan` | `TITLE --confirm-preflight`; optional `--idempotency-key KEY`; read-only |
| `work proposal-status` | `KEY`; read-only receipt lookup |
| `work amend-proposal` | `WORK_ITEM TITLE`; amend proposal title only |
| `work mutation-status` | Optional `--request-key KEY`; read-only recovery state |
| `work mutation-recover` | `--request-key KEY`; explicit recovery, see [guide](guides/mutation-recovery.md) |
| `documentation snapshot` | `MAPPING_ID`; current byte digests, not a semantic correctness verdict |
| `assurance snapshot` | `MAPPING_ID`; read-only assurance snapshot |
| `verify status` | `--root PATH --json`; optional `--release-evidence PATH...`; local status |
| `self-audit capture` | `--base REF --root PATH`; incomplete report template |
| `self-audit check` | `--report FILE --root PATH`; structural freshness only |
| `release verify` | `--root PATH --json`; release profile |
| `release build` | `--outdir PATH --revision REF`; verified local build |
| `release inspect` | `--dist PATH`; inspect manifest and hashes |
| `release publish` | `--dist PATH`; `--dry-run`; actual publication requires explicit authorization |
| `release readiness` | `--evidence PATH...`; aggregate host readiness |
| `graph status` | Capability and freshness |
| `graph build` | Build or rebuild graph |
| `graph verify` | Read-only structural verification |
| `graph update` | Incremental update with safe rebuild fallback |
| `graph disable` | Disable and remove derived graph |
| `graph reconcile-merge` | Regenerate derived graph after authoritative conflicts are resolved |
| `graph resolve` | Resolve typed target |
| `graph search` | Bounded indexed search |
| `graph context` | Bounded facts around target |
| `graph neighbors` | Adjacent facts |
| `graph path` | Bounded path between targets |
| `graph dependencies` | Direct/transitive dependencies |
| `graph dependents` | Reverse dependencies |
| `graph impact` | Structural impact, not behavioral proof |
| `graph tests` | Known test targets |
| `graph governance` | Informational governance facts |
| `graph orient` | Compact orientation and inspect-first list |
| `admission setup` | Explicit registration and operator trust |
| `admission status` | Safe admission health |
| `admission begin` | Create canonical authorization request |
| `admission revoke` | Operator-controlled revocation |
| `guard install` | Protected guard installation; `--preflight` for diagnostics |
| `guard status` | Backend attestation |
| `guard register` | Register repository with installed guard |
| `guard uninstall` | Operator-controlled removal |
| `approval request` | Create authorization request |
| `approval approve` | Interactive operator signing |
| `approval pending` | Safe pending metadata |
| `approval show` | Inspect request or receipt |
| `approval deny` | Decline without receipt |

The experimental self-audit helper ships in stable 4.0.0, but remains opt-in
and instruction-only. It does not independently approve or complete work.
Verification exit codes are 0 pass, 1 required-step failure, 2 incomplete/error;
self-audit uses 0 structurally current, 1 unresolved blocking finding, 2 invalid,
stale or incomplete. See the [self-audit guide](guides/pre-completion-assurance.md)
and [verification guide](guides/local-ci-cd.md) for limitations.

## Common options

- `--root PATH` points repository-scoped commands at a repository other than
  the current directory.
- `--target PATH` is required by `init` and `adopt` and names the repository
  being created or adopted.
- `--dry-run` previews supported adoption/import/takeover operations where
  offered; it does not create evidence that the plan was applied.
- `--json` requests machine-readable output only where the command exposes
  that option.
- `--version` prints the installed package version. Compare it with the
  engine/version handshake if an engine mismatch is reported.

## First-use sequence

For a new repository:

```console
python -m pip install repopact==4.0.0
repopact init --target ./my-project
cd ./my-project
repopact validate
```

For an existing repository, preview adoption first:

```console
repopact adopt --target ./existing-project --dry-run
```

Review the proposed paths before running the same command without `--dry-run`.
Continue with the [adoption tutorial](adopt-repopact.md), then use
[author-records](guides/author-records.md) and
[local verification](guides/local-ci-cd.md).

## Safety notes

- `validate`, `--help`, and ordinary `verify` runs do not grant approval or
  complete work by themselves.
- `dashboard` and generated `SPEC.md` sections are projections; regenerate them
  from authoritative records rather than editing derived sections manually.
- `dashboard` uses the canonical engine response and exits nonzero with its
  diagnostic when a pending transaction or tracked private runtime path blocks
  the write.
- `check-frozen --ack` is not a substitute for human approval. Use it only
  after approval is recorded as required by the repository contract.
- `release publish`, admission signing, guard installation, and destructive
  takeover operations cross explicit operator boundaries. Read the linked
  workflow before invoking them.
