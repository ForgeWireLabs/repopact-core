# Guide: Install and build the RepoPact engine

*Diataxis mode: how-to (task-oriented).*

RepoPact wheels contain the Python compatibility package and a platform-native
`repopact-engine` executable. A wheel install is therefore compiler-free, while
an sdist build is a source build that requires Rust and Maturin.

## Install a wheel

```powershell
python -m venv .venv
.venv\Scripts\python -m pip install repopact==4.0.0
.venv\Scripts\python -m pip check
.venv\Scripts\repopact --version
.venv\Scripts\repopact --help
```

Use Python 3.11 or newer. Published 4.0.0 wheels cover Windows x64, Linux x86_64 (manylinux 2.39), and macOS arm64; other platforms may require a source build and separate validation. See [release notes](../releases/4.0.0.md).

The compatibility client only trusts `repopact-engine` beside the active
Python environment's scripts directory. `REPOPACT_ENGINE` is an explicit
development override and is still handshake- and version-checked. It selects
an executable path; it does not bypass compatibility checks or fall back to a
Python validator when the engine is missing or incompatible.

## Compatibility identity and migration

The engine reports separate protocol, product-version, and semantic-contract
identities. Conformance evidence also records the exact executable image and
SHA-256. Image lookup uses the host-native API: Windows process-image queries,
Linux `/proc/<pid>/exe`, and Darwin `libproc` `proc_pidpath`. A denied or
unavailable lookup, a missing or truncated path, or an image that cannot be
read leaves provenance incomplete. The configured executable is hashed before
launch, the observed process image at launch, and the image again after the
run; complete provenance requires matching paths, file identities, and
digests. A wrapper or interpreter image therefore stays incomplete when it
differs from the selected engine. These claims answer different questions; a
semantic identity or file digest alone does not prove that executable bytes
came from a trusted publisher.
See [Decision 0077](../../decisions/0077-engine-semantic-compatibility-identity.md)
for the input closure, versioning, and limits.

The reference conformance run reports the WI079 Python self-audit corpus
separately from the canonical Rust validator cases and WI050 admission vectors.
Release verification builds the engine from the candidate before conformance
and stores process-image provenance outside the checkout, preserving a clean
candidate while binding the evidence to the matching engine revision. The
process-image provenance identifies the Rust engine, not an independent
self-audit reviewer. WI079 reference-vector outcomes attest structural
instruction-only behavior, not protected completion or release authorization.

At the 4.0.0 release boundary, the client starts one matched native engine,
checks its identities and required capabilities, admits that same process,
then sends operations to it. A missing, legacy, stale, malformed, or mismatched
identity stops an operation before dispatch. Setting `REPOPACT_ENGINE` does
not bypass this admission. The 4.0.0 release is published and is the latest
public stable. The continuing source checkout uses the distinct development
package identity `4.0.0.dev1`; the stable tag remains frozen. Follow the
[3.1.3 to 4.0.0 migration guide](../migrations/3.1.3-to-4.0.0.md) when
coordinating clients and repository writers.

Once an operation request write is attempted, a timeout, interruption,
transport failure, malformed response, or mismatched response poisons the
session. The client terminates and reaps its owned process and does not retry
or replay the request. The operation may already have taken effect, so callers
must treat the result as unknown and inspect repository state before deciding
what to do next. A keyboard interrupt remains a cancellation signal and carries
the uncertain-outcome detail; it is not converted into a success or retried.

For ordinary typed work-item mutations, keep the printed `--mutation-key`,
inspect it with `repopact work mutation-status --request-key <key>`, and use
the keyed steps in [ordinary mutation recovery](mutation-recovery.md): explicitly
recover a `pending` transaction, or use the same request key to finish journal
cleanup when a `terminal` receipt remains. Preserve `recovery_required` state
for inspection; `unknown` is not proof the request never ran. Do not blindly
retry or switch to a new key. Proposal requests continue to use their separate
`--idempotency-key` and proposal-status receipt.

The `dashboard` command also checks the canonical result, not only the engine
transport envelope. If a pending transaction blocks the write, it reports the
engine's diagnostic and exits nonzero; recover or resolve the reported state
before retrying.

This session contract uses engine protocol major 2. Major 1 used one JSON
request per process and read stdin through EOF; major 2 uses newline-framed
requests in one persistent process for handshake, admission, and operations.
The framing and process-lifecycle change is incompatible even though both
versions use JSON objects, so the client does not negotiate or downgrade. A
legacy v1 executable may wait for EOF and time out before it can return a
version mismatch; the client sends no operation before successful v2 admission.
Keep stable 3.1.3 and its v1 engine together when rolling back.

The strict client checks the installed Python core dependencies against the
exact lock shipped in the package before engine admission. Package install
requirements mirror the exact core and enforcement group pins and markers in
that reviewed lock, including transitive dependencies. The development extra
also includes the exact enforcement group. A source regression test rejects
metadata drift; the archive verifier checks wheel and sdist dependency metadata.
Use a clean virtual environment to avoid conflicts with other packages. A mismatch stops
the operation. Protected admission and signing workflows also check the
separately locked enforcement dependencies before they write or sign records.

When moving to the strict boundary, install the matching Core package and its
colocated engine together. For development overrides, use an engine built from
the same source revision and semantic inputs as the Python package. If a
compatibility error appears, reinstall that same compatible package/engine
pair to repair the environment; this does not roll back repository state.

Cargo also embeds the checkout's Git source revision. Its build script removes
inherited `GIT_*` overrides before discovery, then tracks the existing `HEAD`,
active branch ref, and `packed-refs` file when present. It also watches the
nearest existing directory for the active ref so Cargo notices packed-to-loose
and loose-to-packed transitions. This refreshes provenance after a branch
advance even when no Rust source file changed, without registering an absent
`packed-refs` path as a build input.

Git subprocesses that inspect an explicit repository root also discard inherited
repository and index redirects plus indexed process-local `GIT_CONFIG_*`
overrides. The cleanup applies only to each child process. System and global
Git configuration remains active, including `safe.directory`, and the caller's
environment is unchanged.

## Build from source

Use a supported Rust toolchain with Cargo and Maturin 1.15 or newer but below
2.0. The repository's current proof was run with Rust/Cargo 1.98.0 and Maturin
1.15.0:

```powershell
python -m pip install "maturin>=1.15,<2"
# Verify the locked workspace before Maturin's source-export build. Keep the
# Cargo lockfile fixed while Maturin builds the wheel from the pruned sdist.
cargo metadata --format-version 1 --locked --manifest-path rust/Cargo.toml
python -m maturin build --sdist --release --locked --out dist
python -m pip install dist\repopact-*.tar.gz
```

Cargo dependencies must be available in the local cache or fetched from the
network. `--release --locked` builds optimized binaries without allowing Cargo
to rewrite the lockfile while Maturin builds the wheel from its pruned sdist.
Source builds are not compiler-free; the resulting wheel can be installed
without Rust.

The release build verifies the complete sdist and wheel inventories against
the committed source, the explicit Maturin include policy, and the resolved
Cargo build dependency closure. It rejects unlisted files, unsafe or
ambiguous paths, links, installation hooks, unexpected executables, and
unexpected wheel metadata. Every accepted file is checked against source or
the deterministic packaging rule; wheel `RECORD` is checked for complete
membership and per-file hashes.

Before the verifier launches the packaged engine for its bounded, non-mutating
protocol handshake, it hashes both wheel executables and compares them with
the corresponding local Cargo release outputs from the same controlled
Maturin build. Product version is derived from the trusted source `VERSION`,
`RELEASE_LABEL`, and `pyproject.toml`; sdist and wheel metadata, protocol
major, semantic identity, and the engine's embedded source revision must
agree. The verifier is for locally built artifacts in a trusted build
environment. These checks establish closed packaging and build-output
agreement, not an external signature, publisher authenticity, or a sandbox
for arbitrary downloaded executables.

## Reinstall, switch revisions, and roll back repository state

These are different operations:

- **Repair the same release environment:** reinstall the same compatible
  RepoPact package/engine pair. This repairs executable files only; it does not
  reverse or convert repository records or transaction state.
- **Switch a development revision:** use a matching Python package and engine
  built from the same source revision and semantic inputs. Only switch between
  revisions whose repository and transaction formats are compatible. Keep a
  complete backup and inspect outstanding mutation status before switching.
- **Roll back across 3.1.3 and 4.0.0:** reinstalling 3.1.3 alone is not a safe
  repository rollback. Follow the [3.1.3 to 4.0.0 migration guide](../migrations/3.1.3-to-4.0.0.md): stop every writer, preserve the current 4.0.0 state for diagnosis, and restore the complete verified pre-upgrade backup with its transaction state and receipts, together with the matching 3.1.3 client/engine pair. Do not delete the transaction directory or let an older writer use 4.0.0 state.

The migration guide is authoritative for that major-version boundary. WI050
admission/guard operations remain on their existing protected Python/provider
path.
