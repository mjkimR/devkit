---
reconcile_id: REC-parallel-review-fanout
status: resolved
targets:
  - file: docs/capabilities/delivery/CAP-DLV-delivery-workflows.md
    resolution: modified
  - file: docs/capabilities/delivery/CAP-DLV-delivery-roles.md
    resolution: modified
formal_docs:
  design: "none: no DESIGN document owns review dispatch; the procedure owners are the spec bundle's review-loop.md section 6, spec-delegate SKILL.md and payload.md, and the reviewer and worker contracts changed in this diff"
  domain: "none: a lens is a question inside an existing role assignment; Unit, stage, round and envelope identities are unchanged and the diff adds no persisted format, identity or ordering"
  operations: "none: no OPS runbook covers review recovery; the incomplete-pass, retry and fallback statements live in CAP-DLV-delivery-workflows rule 25 and review-loop.md section 6"
---

# Reconcile: `SPEC-parallel-review-fanout`

## Targets

| Target | Change | Source |
| --- | --- | --- |
| `CAP-DLV-delivery-workflows` | New rule 25 `CAP-DLV-delivery-workflows#lens-fan-out-within-one-review-pass`, the `PROP-parallel-review-fanout-target` draft written as a current rule (no `[planned]` marker), appended after rule 24; evidence line names the new guidance test | `skills/spec/references/review-loop.md` section 6, `skills/spec-delegate/references/payload.md` (Lens leaves), `skills/spec/references/effort.md.jinja`, `skills/spec-review/SKILL.md`, `skills/spec-sync/SKILL.md` |
| `CAP-DLV-delivery-roles` | New rule 7 `CAP-DLV-delivery-roles#read-only-lens-batch`; §4.1 `code-reviewer` row admits the lens subdirectory; the paragraph after the implementer host table names lens leaves | `skills/spec-delegate/SKILL.md` steps 2 and 4, `subagents/code-reviewer.md`, `reconcile-reviewer.md`, `challenger.md`, `development-worker.md.jinja`, `planning-worker.md.jinja` |

The review-01 P3 fix (a lens rerun gets a fresh probe subdirectory, never the failed attempt's) refines guidance under
rule 7's "its own lens subdirectory ... which no sibling reads"; the rule's statement still holds, so no capability
text changes for it.

## Unaffected owners

- `CAP-DLV-delivery-workflows` rule 15 is byte-identical to the base: the new rule states how several leaves satisfy
  "one pass" and "a fresh reviewer" together (`docs/materials/2026-12/20261207-parallel-review-fanout/rule-clause-inventory.md`).
- `ADR-review-loop`: fresh lens leaves on the round's range meet its decision; no envelope kind, field or count changes.
- `CAP-DLV-proposal-planning`: no rule names the `challenger`; a merged `challenger-NN` is an ordinary round.
- `ARCH-04-delivery-strategy`: principles 2 and 4 already cover read-only returns and depth Host → activity worker →
  leaf.
- `CAP-DLV-workflow-envelopes`: the Planning probe wrote, reread and closed merged rounds through the existing CLI
  (`docs/materials/2026-12/20261207-parallel-review-fanout/envelope-roundtrip-probe.md`); this unit's own
  `review-01` is a merged two-lens round closed by `reverify-01`. No Python, schema or CLI change.
- Use cases: none lists review dispatch among its steps; `related_usecases` stays empty.
- Glossary: "lens" is a bundle-guidance term inside a role assignment, not a domain term of the Living Spec.

## Planned direction

Neither target holds a `[planned]` rule or `status: planned` frontmatter; the rule drafts came from the unit's
`target-docs.md` and were written as current rules.

## Entrypoints

`devkit spec entrypoints derive` offered 19 new pairs for the two capabilities: the changed skill directories, the
reviewer and worker contracts and the bundle test directory. None is applied: they are agent guidance assets and
tests, not code doorways, and `CAP-DLV-delivery-roles` already declares `development-worker.md.jinja`; the rules'
`Evidence:` lines name the guidance test instead.

## Deferred work and source feedback

No deferred work: every AC is delivered. The proposal carried no source feedback IDs.
