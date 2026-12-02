# Tooling Alignment Report

## 2026-12-01 WI085 synchronized-child test output

- A preserved Windows full-profile failure isolated the synchronized child
  test helper: it stopped draining stdout after the parent dropped the
  notification receiver, so the resumed child could encounter a closed pipe.
- The helper now continues reading through EOF after a failed notification
  send. The mutation crate passed 73 tests on Windows; the affected test passed
  individually on Debian WSL. This is test-harness behavior only and does not
  change the mutation protocol or transaction guarantees.
- The failed full-profile evidence and raw capture remain recorded. A later
  clean local CI profile passed all declared steps, and the explicit legacy
  comparator passed with complete source-matched provenance; both results are
  linked from WI085. AC-4 remains pending because the validated local head has
  not been published to draft PR #35 under the current no-publication boundary.

## 2026-11-30 WI085 Git environment and capture isolation

- Native Git subprocesses that operate on an explicit repository root no longer
  inherit ambient repository, index, or indexed `GIT_CONFIG_*` overrides.
  System and global Git configuration stays enabled, and environment cleanup is
  scoped to each child process. Adoption and takeover use the same boundary.
- Verification-status fixtures archive only validated capture pairs inside the
  disposable fixture copy, then test historical and live-incomplete state
  separately. Two known failed task-owned captures were retained byte-for-byte
  under `evidence/runs/history/`; no other capture was removed.
- The original malformed-Git repro and exact takeover `post_validate_error` are
  retained in the linked failure evidence. The corrected ordered Python run
  passed 69 focused tests with environment restoration checks; the repository
  crate passed 20 focused tests on Windows and 20 on Debian WSL.

## 2026-11-28 WI085 cursor and storage-boundary correction

- Ordinary recovery now distinguishes a verified completed prefix from the
  immediately issued operation. A `ready(k)` cursor accepts only step *k*;
  `applying(k)` is persisted and read back after pre-write checks, directly
  before its syscall. Rollback checkpoints use the exact forward operation
  index and are verified before reversal. Ambiguous version-1 applying
  after-states remain pending rather than being inferred as owned.
- The private transaction store checks the proposal parent on Unix and
  Windows, fails closed when Git cannot determine whether the exact reserved
  runtime subtree is tracked, and preserves unsafe legacy state. Full Rust
  validation reports tracked content that the repository snapshot deliberately
  excludes. Adopters use an exact ignore entry; no adopter ignore file is
  changed by RepoPact.
- A synchronized three-write fixture measured a 9,822-byte prepared Windows
  journal and a 9,324-byte Linux journal. Their before/projected file snapshots
  totalled 2,270 and 2,182 raw bytes, with 7,552 and 7,142 bytes of encoding
  and metadata overhead. These are fixture observations, not workload
  estimates.

## 2026-10-27 operation-scoped proposal admission

- Baseline reproduction on clean ForgeWireLabs Core commit `e5581a3` found two
  independent failures: the proposal CLI omitted required preflight
  confirmation, and the Python client rejected a valid engine diagnostic
  because protocol severity and nested mutation blocking state use different
  response shapes. A confirmed direct proposal in a disposable Core copy took
  p50 10,041 ms and p95/worst 13,370 ms across ten samples; no per-phase or
  memory telemetry existed. The private Fabric trace and governance dataset
  were not available, so that incident is not claimed as reproduced.
- Proposed work now validates the candidate and global work integrity against
  one immutable snapshot without cloned repository validation passes. Broken
  authority, identity, reference, dependency, sensitive-evidence, and
  scope-integrity findings remain blocking; unrelated work and maintenance
  findings are surfaced as warnings. Full `validate` remains unchanged.
- Proposal writes stage the work item, README, and idempotency receipt in one
  same-volume transaction directory and commit by directory rename while a
  bounded lock serializes ID allocation. Read-only plan/status operations,
  same-key recovery, structured phase counters, post-commit dashboard refresh,
  and client/engine working-set telemetry are covered by the operation suite.
- `conformance/operations/work-proposal.md` documents the adversarial matrix;
  `scripts/benchmark_work_propose.py` measures only disposable copies. The
  actual ForgeWire-scale p95 target remains pending until its governed dataset
  and host conditions can be measured.

## 2026-10-22 WI047 structural documentation freshness

- Added opt-in versioned source-to-documentation mappings with exact contained
  paths, deterministic reviewed hashes, canonical Rust validation, Python
  compatibility checks, and read-only doctor warnings.
- `repopact documentation snapshot <id>` returns current digests only; baseline
  advancement stays a human review action. Generated mappings identify risks
  without claiming semantic accuracy or running arbitrary generators.
- Added neutral and ForgeWire-shaped conformance examples, stale manual and
  generated-output negatives, path containment checks, an adopter template,
  normative SPEC guidance, and a Diataxis how-to guide.

## 2026-09-13 WI037 adopter-boundary reconciliation

- `governance/adopters.json` now describes the five-adopter fleet at the public
  RepoPact 3.0.2 boundary. Moto is a package adopter with a declared
  repository-owned local extension, not a vendored core or checksum overlay.
- `fleet_verify.py` now verifies that a declared package local extension exists
  at the immutable public default head and proves canonical-first invocation of
  the namespaced RepoPact CLI. The contract is adopter-neutral and does not
  encode Moto-specific rules.
- Legacy vendored contract support remains in the verifier for historical or
  separately declared adopters; WI037 no longer declares Moto against obsolete
  upstream scripts.

## 2026-09-10 canonical Rust engine cutover

- WI056 makes the Rust engine the canonical authority for the proven repository,
  validation, dashboard, graph, analysis, and typed work-item mutation surfaces.
- `repopact` remains the Python compatibility CLI. `validate`, `dashboard`, and
  typed work-item commands cross the versioned local JSON engine boundary;
  `validate_repo.py` remains an explicit comparator and retained workflows keep
  their documented Python authority.
- Maturin `bin` packaging installs the platform-native `repopact-engine` beside
  the Python package. WI050 admission/guard/enforcement remains protected and
  Python-owned.

## 2026-09-25 WI074 semantic-authority and admission review

- Re-audited packaged CLI and direct Python module entry points against WI056's
  surface-scoped authority map. `validate_repo.main`, dashboard generation,
  direct `new work-item`, graph queries, and typed work mutations route through
  the versioned Rust engine; the Python validator/generator remain explicit
  comparator and test-fixture utilities only.
- Retained `init`, `adopt`, `import-plan`, `doctor`, and `takeover` are Python
  workflow adapters as WI056 specifies. Mutating paths check the required
  engine operations before the first write, use Rust for final repository
  validation and dashboard projection, and fail closed if the engine is
  missing, incompatible, or returns inconsistent results. `takeover` validates
  before archiving or deleting any source.
- Generic decision/policy template authoring remains the explicit Python-owned
  exception recorded in WI056; public entry points require canonical engine
  capability for dashboard projection and validate the completed repository
  through Rust. No generic file-write or arbitrary patch operation was added.
- WI050 admission, approval, guard, enforcement, IPC, platform, and protected
  operator authority remains its separately governed Python/protected-provider
  subsystem (WI056 PCC-017), not a Rust-engine fallback. Its evidence continues
  to distinguish pre-action authorization from OS-enforced Linux Landlock
  confinement.
- Regression coverage rejects malformed/inconsistent engine validation and
  mutation results, missing required capabilities, Python fallback, and
  `takeover` side effects when canonical validation is unavailable. The current
  Linux WSL kernel's Landlock ABI/probe is recorded separately from the
  historical WI050 native Linux/Windows service matrices.

## 2026-09-03 WI050 opt-in provider boundary

- `admission.evaluate_action` checks the adopter-owned policy before guard or
  lease state: no policy and `enabled=false` are valid standalone modes with
  `instruction-only`/`enforcement_required=false`; enabled policy remains
  fail-closed when registration or required provider coverage is absent.
- `repopact.enforcement.EnforcementProvider` is the generic health,
  discovery, authorization, check, delegation, and revoke contract. Adapters
  and providers report separate classes and the resolver computes their
  non-widening intersection. `NativeGuardClient` implements the contract but
  is not its definition; external providers are covered by a fixture without
  built-in guard classes.
- Package metadata keeps `jsonschema` as the base dependency and moves
  cryptography to the optional `enforcement` (and `dev`) extras. No frozen
  schema was changed; `minimum_enforcement` and `failure_mode` retain their
  existing structure while the resolver ensures degraded mode cannot satisfy
  an unmet explicit minimum.

## 2026-09-03 WI050 admission architecture review

- Reviewed validate_repo.py, check_frozen_surface.py, init_repo.py,
  adopt_repo.py, doctor.py, and the CLI against the f2c80b7/WI049
  first-write bypass.
- Current validation and frozen checks remain deterministic repository
  backstops; check-frozen --ack is a caller assertion and is not operator
  proof in the accepted WI050 design.
- Decision 0038 selects a protected guard plus vendor-neutral adapter SPI for
  a later implementation pass. No tooling/runtime behavior or frozen path was
  changed in this architecture phase.

## 2026-09-03 deterministic evidence timestamp chronology

- `validate_repo.validate_evidence` retains ISO-8601 validation for all runs and
  applies the explicit `timestamp_basis: "git-recording"` rule against the first
  recording commit plus a five-minute clock/write tolerance.
- Naive timestamps are UTC; aware timestamps normalize to UTC. Git-free,
  exported, and uncommitted records retain structural validation without a
  fabricated history comparison, preserving deterministic behavior and legacy
  evidence history.
- Regression coverage proves far-future rejection, tolerance/offset/naive and
  historical acceptance, malformed input rejection, Git-free behavior, and
  repeated validation that cannot heal through passage of time. Decision 0037
  records the alternatives and the WI049 reconciliation boundary.

## 2026-09-02 structural worktree-aware contract discovery

- `repo_model.iter_contracts` now prunes same-repository linked worktrees using
  both Git's porcelain worktree registry and embedded `.git` files pointing into
  the primary `.git/worktrees` directory.
- The literal `worktrees` entry in `IGNORED_PARTS` remains as a compatibility
  fallback for stale/orphaned conventional scratch trees with no usable metadata.
- Independent nested repositories with `.git/` directories remain discoverable;
  exported trees and Git-unavailable environments retain deterministic fallback
  behavior.
- Regression coverage includes Windows paths with spaces, real conventional and
  non-conventional linked worktrees, stale linked metadata, nested repositories,
  negative controls, and worktree cleanup.

## 2026-09-02 source_of_truth resolution semantics

- `doctor._dead_source_of_truth` now resolves every path token relative to the
  declaring record's directory, matching decision 0016 and `takeover.py`'s
  preserved leading `../` behavior.
- Bare names are deliberately record-relative; a coincident root-level file
  cannot make a missing sibling target appear healthy.
- Regression coverage exercises nested `../` targets, valid and invalid bare
  targets, root coincidence, and the non-destructive `doctor --fix` contract.

## 2026-09-02 stable source/artifact identity reconciliation

- `validate_repo` now recognizes the exact matching stable tag as a valid
  unlabeled release tree and rejects later package/runtime source at the same
  `VERSION` unless a valid VERSION-pinned `RELEASE_LABEL` is present.
- `package_version` gives labeled development builds deterministic PEP 440
  metadata while preserving the strict `VERSION` adopter compatibility core.
- `release-build` uses the derived artifact identity for wheel/sdist names and
  still performs its independent-export and structural package checks.
- Regression tests cover exact-tag acceptance, unlabeled post-tag rejection,
  labeled development acceptance, and deterministic metadata mapping.

## 2026-07-26 RepoPact 3.0 release boundary

- Decision 0029's package/CLI boundary is released as the approved major version,
  rather than remaining an unreleased source change under the immutable public
  2.3.0 artifact.
- `release-build` constructs artifacts twice from independent exports of the
  committed tree and structurally rejects stale flat modules even if
  `top_level.txt` is misleading.
- Adopter-manifest validation checks declaration structure and local overlay
  integrity; remote version currency remains the fleet verifier's responsibility,
  so package publication and ecosystem rollout are genuinely separate phases.
- The declared development extra installs pytest, Maturin, and twine while the
  required repository suite remains standard-library unittest.

## 2026-07-26 semantic freshness and ledger reconciliation

- Audit registry deadlines now block validation after expiry even if the
  dashboard was regenerated; source review, not projection refresh, is required.
- Upstream research metadata registers every top-level claim document under a
  dated, maximum-30-day review contract. Missing documents and expired contracts
  have regression coverage.
- `repopact new` stamps upstream work items against
  `repopact/schemas/work-item.schema.json` after the package-resource move while
  retaining the conventional root `schemas/` URI in adopter repositories.
- WI 020–022 preserve partial evidence criterion by criterion without converting
  missing launch, benchmark, statistical, or real-model proof into completion.

## 2026-07-26 package-resource seed closure

- Canonical schemas and templates live inside the `repopact` package and ship
  through setuptools package data; the deprecated `data-files` install surface
  is removed.
- `init`, `adopt`, `doctor`, validation, record stamping, conformance, and fleet
  verification resolve packaged resources through `importlib.resources`, while
  adopter repositories retain their conventional root `schemas/` and
  `templates/` copies.
- The protected schema surface moved from `schemas/**` to
  `repopact/schemas/**` with explicit operator approval for WI-036 AC-2.

## 2026-07-26 single-package execution and ownership closure

- The distribution exposes one top-level package, `repopact`; all internal modules use
  package-relative imports and the console script remains the supported interface.
- Seeded repositories contain governed state but no vendored tooling. The installed
  package executes validation, generation, and record-stamping (decision 0029).
- RepoPact enables exact Git-tracked path ownership in `governance/owners.json`.
  Deterministic diagnostics reject both unowned paths and overlapping ownership,
  while adopters can opt into the checkout-relative rule after mapping their tree.
- Test copies exclude virtual environments and build caches, schema validators
  are reused by content, and exported trees skip unnecessary Git probes. These
  remove the dominant local suite-time cost while preserving isolated repository
  state per test.

## 2026-07-22 canonical research metadata and trace repair

- `research/metadata.json` is the machine source for lifecycle states, PactBench task
  count, study/hypothesis mappings, threat identifiers, and the proposed-state trace.
- `validate_research.py` cross-checks repeated human-authored facts without generating
  or token-substituting semantic research claims.
- The normal repository gate activates this check only for the upstream research record,
  so adopters are not required to carry RepoPact's paper metadata.
- Mutation tests reject duplicate/missing threats, a four-state figure, stale task count,
  stale hypothesis range, and pre-2.0 provenance wording.

## 2026-07-18 complete conformance rule coverage

- The conformance manifest now inventories every repository-tree rule named by the
  SPEC and machine-enforced invariants covered by the reference validator.
- Coverage is bidirectional: omitted-rule and unknown-rule mappings fail before
  conformance execution, and repository tests reject undeclared fixture directories.
- Reject fixtures must produce exactly one intended reference violation. The runner
  reports unexpected secondary diagnostics deterministically and fails the case.
- Added provenance acceptance/rejection, lifecycle identity, semantic version,
  schema validity, orphan work, disjoint scope, and missing/stale dashboard cases.

## 2026-07-18 deterministic adopter fleet verification

- Added a versioned, schema-validated public adopter manifest covering exact PyPI
  pins and vendored consumers as distinct contracts.
- `repopact fleet-verify` resolves each declared public default branch, reads its
  version marker at the resolved commit, and fails closed on stale or unreachable
  state while reporting unregistered local candidates separately.
- Vendored parity is checksum-backed: exact files must remain byte-identical and
  declared overlays must reconstruct the adopter bytes from an immutable upstream
  revision. A version marker alone cannot pass.
- `repopact release-closeout` reports package publication and ecosystem rollout as
  separate phases and succeeds only when both have evidence.

## 2026-06-29 proposed lifecycle state (025)

- Added `proposed` to the shared lifecycle model as candidate work that does not
  grant implementation authority.
- Validator accepts structurally valid proposed work items but rejects active or
  completed work that depends on proposed work.
- Bootstrap and CLI record-stamping now create/use `work/proposed/`; conformance
  covers the new lifecycle rule.

## 2026-06-15 adoption surface and hardening (003)

- Records are now validated against `schemas/*.json` via `jsonschema` (decision
  0003); the validator retains cross-record semantic checks. Finding 001 closed.
- Added: audit-finding validation, spec-version check, dependency-cycle detection,
  symbol-level frozen-surface enforcement.
- Added bootstrap (`init_repo.py`) and record-stamping (`new.py`) tooling plus
  `templates/`, making RepoPact installable into a new repository.

## 2026-06-15 governance primitives (002)

- Validator enforces invariants, frozen-surface structure, role/scope references,
  decision and policy front matter, and registry-driven contract coverage.
- Mandatory per-contract `_audit` triples relaxed; an `_audit/` companion is
  validated for completeness only when present (INV-7, policy 001).
- Optional disjoint-active-scope check, off by default.

## 2026-06-14 bootstrap

- The validator is read-only and reports deterministic path-scoped errors.
- Dashboard generation writes only `audits/reports/dashboard.md`.
- Lifecycle-blocking rules have unit-test coverage.

## 2026-07-18 deterministic dashboard enforcement

- `validate_repo.py` compares the committed dashboard with a fresh canonical render
  and rejects missing or stale output.
- The generator no longer embeds its run date, so output stays byte-stable until a
  displayed source value or audit-cadence state changes.
- Bootstrap, adoption, record stamping, plan import, takeover, conformance
  materialization, and doctor repair refresh the derived dashboard as part of their
  governed mutation path.
- Regression tests cover missing/stale rejection, stable rendering, doctor repair,
  and command compatibility.

## 2026-09-03 WI050 implementation pass

- Added the six approved admission schemas only; existing frozen schemas,
  invariants, charter, and workflows remain unchanged.
- Added the vendor-neutral canonical policy core, Ed25519 approval receipts,
  external registration/trust pin, short leases, revocation and delegation
  subset checks, plus fail-closed guard and truthful adapter/platform SPI.
- CLI, validator, doctor, SPEC, guide, tests, and audit inventory now expose the
  opt-in admission plane. Reference adapters are pre-action gates and do not
  claim arbitrary process or filesystem confinement.

## 2026-09-03 WI050 protected enforcement substrate phase

- Replaced the caller-controlled `protected_storage` assertion with a
  backend-owned `BackendAttestation` carrying integrity, service identity,
  protected-state, host-configuration, path, and process facts.
- Added the Windows `RepoPactGuard` installation/status/register/uninstall
  contract, protected runtime/state locations, LocalSystem SCM service host,
  authenticated AF_PIPE protocol, and conservative ACL/interpreter checks.
- Added Linux system-service and macOS launch-daemon backend contracts plus the
  cross-platform `run_admission_platform_conformance` harness. Testing-only
  attestations are explicitly marked and excluded from production proof.
- Current Windows token is non-elevated, so native installation and tamper E2E
  are pending operator elevation; the backend reports `not-covered` and the
  enforced path fails closed rather than using a fake service.

## 2026-09-03 WI050 protected-service correction review

- The prior substrate's ordinary lease dictionary was a client-forgeable
  authority representation. `LeaseStore` now mints opaque high-entropy tokens,
  keeps canonical lease records in the guard process, and invalidates all live
  capabilities on restart; `issue_lease` is retained only as a reference policy
  helper and is not accepted over production IPC.
- `NativeGuardClient` is the production adapter seam for health, discovery,
  authorization, checks, revocation, and delegation. It never reads ProgramData
  state and fails closed on unavailable/spoofed IPC. Service-side delegation
  mints child tokens only after strict-subset validation.
- Windows IPC now has an explicit SDDL DACL and verifies the server PID against
  SCM plus LocalSystem service configuration. Client lease binding is derived
  from the pipe peer (PID, process-start identity, SID where available, and
  transport), not caller-provided session or PID fields.
- The SCM image is machine-wide and contains only the protected state root;
  adoption-id registration directories support multiple repositories and
  linked-worktree common-dir resolution. `guard install --preflight` performs
  all possible checks without mutation, and installation stages/rolls back its
  exact root/service artifacts on failure.
- Native destructive proof remains intentionally unrun. AC-14, AC-15, AC-16,
  and AC-18 remain pending until elevated installation and real cross-process,
  multi-repository, and three-OS evidence exist.

## 2026-09-03 WI050 interpreter trust-chain correction review

- Windows guard installation accepts an explicit `--interpreter`; omitted
  selection is still recorded as the canonical `sys.executable` candidate and
  receives identical validation. The selected canonical path is persisted in
  the install manifest and exact SCM command.
- Preflight executes that candidate with Python `-I` and hostile Python
  environment variables, performs Ed25519 verification, and records actual
  cryptography/native module origins. The service command uses the same
  isolated mode and the protected installed runtime path.
- Every required origin and its parent chain is rejected when it is in a
  checkout, `.venv`, known user-writable root (including user site, AppData,
  TEMP, and Downloads), reparse hierarchy, or broad-user-writable ACL. A
  dependency failure is non-mutating and leaves `mutations=[]`.
- Native installation remains unperformed; AC-14, AC-15, AC-16, and AC-18
  remain pending, and Linux/macOS proof remains reserved for their machines.

## 2026-09-15 WI050 closeout tranche

- Authorization requests now enforce each selected profile's
  `max_duration_seconds` at request construction. A caller-supplied later
  expiry cannot widen the profile's lease ceiling.
- Windows attestation now requires the SCM service PID, LocalSystem identity,
  configured executable, live process image, protected runtime/state parent
  chains, digest, and ACL checks to agree. Named-pipe client verification also
  rejects a server whose live image does not match its SCM configuration or
  whose executable path is not host-protected.
- Added the provider-neutral Unix listener/service host and made the Unix
  client verify a root-owned, non-world-writable endpoint plus kernel-reported
  server peer credentials. The listener refuses to replace a pre-existing
  endpoint. This is an implementation boundary, not native Linux evidence.
- The platform conformance runner now executes real process-shaped Python,
  shell, PowerShell/`cmd` where available, nested-CWD, child-process, and
  direct-callback denial cases through the explicit testing backend. It records
  before/after sentinel hashes and labels the result `pre-action`; no
  process/path confinement claim is derived from this matrix.
- The live host has no elevated Windows service, ProgramData installation, or
  WSL2/Linux environment. AC-15, AC-16, and AC-18 therefore remain pending;
  AC-14 is reconciled by the fresh closeout evidence after the implementation
  and product-surface audit.

## 2026-09-15 WI050 optional Landlock confinement implementation

- Added the Linux-only `repopact-confinement` crate and `repopact-sandbox`
  launcher. The launcher is a consumer of protected guard authority: it sends
  the signed request/receipt over its own Unix transport peer, validates the
  guard-derived metadata, compiles a non-broadening path ceiling, sanitizes
  inherited descriptors, sets `no_new_privs`, applies Landlock, and only then
  executes explicit argv.
- The minimum advertised contract is Landlock ABI 3 with all RepoPact
  mutation rights, including ABI-2 `REFER` and ABI-3 `TRUNCATE`. Unsupported
  ABI, unavailable/disabled Landlock, ruleset or restriction errors,
  unrepresentable roots, or invalid guard authority fail before target start.
- Added `LandlockConfinementProvider` and `LandlockSandboxAdapter` as an
  opt-in capability composition. Ordinary `NativeGuardClient` plus
  `PreActionAdapter` remains `pre-action`; sandbox capability requires a
  protected helper and its native mutation probe. Lease revalidation uses a
  read/orientation guard check while the helper supplies the actual kernel
  boundary, so a weak guard cannot be mistaken for process confinement.
- The implementation is portable-tested and Windows-compiled in this
  checkout, but no Linux kernel is available here (`wsl.exe` reports WSL is not
  installed). AC-16 remains pending until the required Debian/ext4 native
  adversarial matrix proves the full process-tree boundary. AC-18 remains
  pending for the independent Windows/Linux/macOS native reference proofs.

## 2026-09-16 WI050 Linux-native Landlock proof reconciliation

- The prior unavailable-host note remains historical evidence and is not
  rewritten. A Linux-native Debian 13/WSL2 ext4 checkout was subsequently used
  with the installed dependencies and a root-owned systemd guard.
- The protected service was corrected to expose repositories read-only under
  systemd `ProtectHome=read-only`; Unix dispatch errors now return a versioned
  fail-closed response before connection close. The Rust launcher root-walk
  regression and Python IPC regression are covered by tests.
- Evidence run `20260916-050-linux-landlock-native-proof` records Landlock ABI
  7, the root-owned helper hash, a 44/44 native matrix, six positive
  executions, OS-boundary denials, nested/linked-worktree and symlink escapes,
  inherited-FD closure, request-integrity rejection, expiry, revocation,
  authority drift, and service-loss/detached-descendant termination. AC-16 is
  satisfied for the Linux reference path;
  AC-18 remains pending for independent native Windows and macOS proofs.
## 2026-10-24 closed Maturin archive verification

- The release build now checks complete sdist and wheel membership against
  committed source, explicit Maturin packaging rules, and the reachable Cargo
  release dependency closure. Unsafe paths, archive links, installation hooks,
  unlisted metadata, and unexpected executables fail closed.
- The package verifier hashes both wheel executables against the local Cargo
  release outputs before running the bounded identity handshake. Version,
  protocol, semantic identity, and source revision are anchored to the
  controlled source/build context. This proves local build-output agreement;
  it is not a publisher signature or an executable sandbox.
- Maturin builds the wheel from a pruned sdist workspace. The release workflow
  now passes `--release --locked`, preventing Cargo from pruning unrelated
  lock entries and ensuring the wheel embeds the same release-profile
  executables whose digests the verifier anchors before its handshake.

## 2026-10-27 focused proposal merge-readiness review

- Proposal and ordinary RepoPact mutations now share a bounded in-process and
  cross-process repository lock. Work-item plans include lifecycle inventory
  facts, proposals recheck their read set after staging and before directory
  rename, and a concurrent non-proposal mutation with a stale ID allocation is
  rejected after the proposal publishes.
- Receipt status follows items across lifecycle directories. Matching receipt
  corruption, duplicate keys, missing/mismatched item records, and malformed
  JSON whose key cannot be identified fail closed; valid unrelated-key receipts
  do not block lookup. An absent receipt remains ambiguous after a prior
  unknown outcome and requires ledger/history inspection before retry.
- Staged item, README, and receipt files receive `sync_all()` before the
  same-volume directory rename. This establishes atomic visibility during
  normal operation, not power-loss persistence; neither parent-directory sync
  nor an explicit Windows write-through request is present.
- Decision 0078 is accepted for the Core contract now stated normatively in
  `SPEC.md`. WI077 remains open for its actual Fabric reproduction and
  ForgeWire-scale measurements; the Core benchmark does not satisfy those
  acceptance criteria.

## 2026-11-27 preimage observation consistency follow-up

- The same three checked passes now retain complete `Preimages` roots and
  entries and require the middle capture to equal both boundary observations.
  This rejects A/A-B/B-A/A file reads and middle-only empty directories that a
  root `PathState` digest does not represent.
- Regression coverage includes those negative cases and a stable-file positive
  case. No fourth traversal, public `PathState` change, or new recovery claim is
  introduced.

## 2026-11-26 mutation data-preservation repair

- Ordinary typed mutations now capture complete preimages under the existing
  repository lock. File reads are checked twice, directory enumeration and
  entry/type errors are propagated, and symlink/reparse or unsupported paths
  fail before writes. Preimage capture also checks that observed target state
  remained stable across the capture.
- Failed operations unwind in reverse order only when the live state still
  matches that operation's projected after-state. Newly created files are
  removed individually; created directories are removed only when empty;
  moved trees are renamed back only when their full observed contents still
  match. External drift or uncertain partial I/O is left intact and reported
  as `mutation.rollback-failed` with recovery required.
- Regression tests cover external drift before operation zero, external edits
  to transaction-written targets, failed preimage enumeration, symlink escape
  sentinels, exact write rollback, and exact transition-subtree rollback.
  Decision0040 still governs the contract: this does not add durable journals
  or process-death/power-loss recovery, and it does not claim safety from every
  uncooperative writer racing inside a filesystem operation.

## 2026-11-30 release packaging preparation

- Prepared exact package requirement mirrors of the existing runtime lock and
  group declarations, with drift regression coverage; no lock or admission
  change. Conditional extra metadata now retains the existing platform marker
  and the extra predicate in a single conjunctive expression.
- Draft source only: canonical identity/documentation snapshots and real
  Maturin artifacts require regeneration and qualification after WI085 integration.
## 2026-11-27 ordinary mutation process-interruption recovery

- Decision 0080 adds one bounded `ordinary-v1` journal and immutable terminal
  receipts beneath the working root. Typed ordinary create/edit/transition
  mutations persist exact WI084 preimages, ordered operations, projected states,
  and integrity digests before their first governed write. Stable request keys
  distinguish replay from changed-intent conflict.
- `work.mutation-status` is read-only. Recovery is a separate explicit
  operation that reverses only a full live state matching the before-state or
  one complete authorized operation prefix. Corrupt, linked, copied-root,
  externally edited, or otherwise ambiguous state is preserved and blocks
  cooperating mutations.
- Proposals retain their existing receipts/staging cleanup while sharing the
  same working-root lock. The overlapping dashboard writer uses that lock and
  refuses pending recovery. Graph and evidence writers remain outside the lock
  because their paths are disjoint. Uncoordinated external writers must pause.
- Synchronized child-process termination tests cover prepared/write,
  validation, receipt, and rollback boundaries. The proof is process-level for
  a trusted local principal; it is not a power-loss guarantee or a defense
  against same-principal tampering.

## 2026-11-28 bootstrap and dashboard integration correction

- Greenfield bootstrap now adds the exact `/work/.repopact-transactions/`
  exclusion before the canonical dashboard operation creates its private
  lock. Existing ignore-file bytes and unrelated rules are preserved.
- Brownfield adoption remains non-destructive and reports the exact rule to
  add before staging or committing. Already-tracked runtime paths still block;
  the adapter does not untrack them.
- The Python dashboard wrapper and CLI now reject Rust domain-level failure
  responses, preserve their diagnostics, and return nonzero instead of treating
  an `ok: true` envelope as a successful write. Focused regressions exercise
  the pending-transaction diagnostic and actual tracked-runtime guard.
- The original partial WI085 CI capture remains incomplete and preserved. The
  takeover defect reproduced and now passes its focused regression. The named
  adoption test passed on the pinned candidate; its earlier generic wrapper
  error had no captured raw engine response. The wrapper now preserves actual
  domain diagnostics, covered with pending-state and tracked-state failures.
  No full profile is claimed by this correction batch.
