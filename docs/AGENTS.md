# Docs Agent Contract

*Diataxis mode: reference (documentation subtree contract).*

## Scope

This subtree owns the Diataxis documentation set: tutorial (`adopt-repopact.md`),
how-to guides (`guides/`), and explanation (`concepts.md`). The normative reference
is `SPEC.md` at the repository root (governance scope), not here.

## Constraints

- Docs explain and instruct; they do not restate source records. Link to the
  charter, schemas, `SPEC.md`, and decisions rather than copying them (policy 001).
- Each document declares its Diataxis mode in a one-line note at the top.
- No per-page audit inventories. Coverage is declared once in the audit registry.

## Required checks

Run `repopact validate` for documentation changes unless the repository's
successful declared verification profile has already run its equivalent
canonical validation on the same relevant candidate and no relevant inputs have
changed since. Documentation can be a test input, so a docs-only change does not
by itself make prior test evidence reusable. Revalidate after governed ledger or
evidence changes because they change the current repository state.

For user-facing CLI or release guidance, run `python -m unittest discover -s tests -p test_documentation_contract.py -v` and `python scripts/validate_docs.py --root .` when affected. The inventory test is also included in the existing Python suite. Exercise changed executable examples with a matching released package in disposable repositories. Record actual results; a refreshed digest is not proof of correctness.

## Traceability

This scope is registered in `audits/registry.json`. Update that row's review dates
when the documentation set changes materially.
