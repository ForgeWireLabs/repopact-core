# Adopt RepoPact

*Diataxis mode: tutorial (learning-oriented). Follow it top to bottom once.*

By the end you will have a RepoPact-governed repository with one work item, one concrete verification evidence record, and a passing validator.

This tutorial targets published stable RepoPact Core 4.0.0. For an existing repository see [adoption](guides/adopt-existing-repository.md); for an upgrade see [migration](migrations/3.1.3-to-4.0.0.md). You do **not** need to clone the RepoPact source repository into the project you are governing.

## 1. Install RepoPact

```powershell
python -m venv .repopact-venv
.\.repopact-venv\Scripts\Activate.ps1
python -m pip install repopact==4.0.0
repopact --version
python -m pip check
```

Create the environment outside the target repository. On macOS or Linux, activate it with `source .repopact-venv/bin/activate`, then run the same install and checks. If activation is unavailable, use the environment's explicit executable paths throughout, including after changing directories. Expect `repopact 4.0.0`; initialization and validation exercise the matched native engine. Python 3.11+ is required.

## 2. Bootstrap a governed repository

```powershell
repopact init --target ./my-project
cd ./my-project
```

Initialization validates the seeded repository before it returns. You now have a valid governed repository with a root contract, governance records, lifecycle directories, packaged-schema references, and a minimal local-first verification contract.

RepoPact tooling remains installed in the Python environment; the governed repository does not vendor a second copy of the implementation.

Bootstrap also adds the exact `/work/.repopact-transactions/` rule to the new repository's `.gitignore` before the canonical dashboard writer creates its private recovery lock. This keeps `git add -A` from recording runtime state. When adopting an existing repository, RepoPact preserves its `.gitignore` and prints this scoped rule if it is missing; add it before staging or committing RepoPact's runtime files. An ignore rule does not remove paths that Git already tracks.

## 3. Make the governance yours

Open `governance/invariants.json` and inspect the seeded invariant. Add or revise an invariant that matters for your project: a guarantee you do not want silently weakened.

Inspect `governance/frozen-surface.json` and identify a path or symbol that should require explicit operator review before it changes.

The goal is not to add ceremony for its own sake. The governance records should describe boundaries that actually matter to the repository. Step 4 validates these edits together with the filled work item before implementation begins.

## 4. Capture work before implementation

```powershell
repopact new work-item "Wire up the health check"
```

RepoPact creates an active work-item directory under `work/active/` and stamps the required preflight marker showing that the work was recorded before implementation began.

Open its `work-item.json` and replace the starter acceptance criterion with one that can actually be checked. Use the sibling `README.md` for intent, context, tradeoffs, and implementation narrative.

After filling the acceptance criterion, run `repopact validate` once before implementation. This check covers both the governance edits above and the active work item.

## 5. Do the work and run repository-defined verification

Make the implementation change, then run the repository's default verification
profile. A newly initialized repository uses the `governance` profile, which
runs canonical RepoPact validation. Other repositories may define profiles such
as `quick`, `ci`, or `release` in `governance/verification.json`; use a profile
that exists in the repository you are checking. When you want the candidate run
saved as work-item evidence, include `--evidence-work-item NNN` on this first
invocation:

```powershell
repopact verify --evidence-work-item NNN
```

A passing verification run is evidence about the checks that actually executed
on this host. It does not automatically complete the work item or grant
authority. Replace `NNN` with the work-item id RepoPact created.

Use the evidence flag on the first candidate run; there is no need to run an
unrecorded pass and repeat it just to create evidence. A successful,
evidence-bearing declared profile satisfies its identical checks for the same
relevant candidate while the command, arguments, configuration, policy,
dependencies, toolchain, platform, and other relevant inputs remain unchanged.
Link the resulting evidence to the acceptance criterion it supports.

RepoPact writes an immutable concrete evidence record under `evidence/runs/` and refreshes derived state as part of the write. If evidence recording cannot complete safely, it fails closed rather than leaving a partial record.

The command prints the generated evidence path, for example
`evidence/runs/<generated-id>-verify-governance.json`; use the ID in that
record when linking the criterion. IDs are unique to each run.

## 6. Link evidence to the acceptance criterion

Open the generated evidence record and copy its evidence id into the acceptance criterion's `evidence` list. Set the criterion state to `satisfied` only when that evidence actually supports the criterion.

If the verification profile does not prove the criterion you wrote, record or create the evidence that does. RepoPact does not treat a generic passing test run as proof of an unrelated claim.

Then run:

```powershell
repopact validate
```

## 7. Complete the work

When every acceptance criterion is satisfied with appropriate linked evidence, resolve any enabled documentation-impact requirement and obtain the applicable review/approval. Then:

1. move the work-item directory from `work/active/` to `work/completed/`;
2. set its machine-readable `status` to `completed`;
3. regenerate the dashboard;
4. validate the repository.

```powershell
repopact dashboard
repopact validate
```

The validator now confirms that the represented work is complete with evidence rather than merely because a worker said "done."

## What you just exercised

You used the core RepoPact loop:

```text
intent -> scoped authority -> work item -> implementation -> evidence -> audit/history
```

You also crossed several boundaries that RepoPact keeps deliberately separate:

- the work item represented implementation authority within the actual authorization and configured governance;
- the verification run produced evidence;
- the evidence did not complete the work item by itself;
- the lifecycle transition happened only after the acceptance criterion was evidence-closed.

## Next

- [Documentation map](README.md) — choose the path for using, understanding, integrating, or developing RepoPact.
- [Concepts](concepts.md) — understand authority, provenance, derived state, and enforcement classes.
- [Define your governance](guides/define-your-governance.md) — shape roles, invariants, and frozen surfaces for a real team.
- [Local-first verification and release](guides/local-ci-cd.md) — verification profiles, evidence recording, release operations, and hosted adapters.
- [`SPEC.md`](../SPEC.md) — normative reference.
