# Envelope round-trip probe (spike question 2)

Run with the installed CLI at worktree HEAD `ccbb1f80d` on a copy of a completed spec unit (`SPEC-spec-wave-execution`) and of this proposal under the ignored probe path. This is the second run; it uses the adopted convention after `challenger-01` finding 2 (the first run put a bracketed lens prefix before `recurs:`).

## Convention exercised

- Lens tags on each `evidence` item, `(lens: <name>)`; never an `issue` prefix.
- `recurs:` at the start of `issue`; `Decision needed:` at the start of `suggested_action`.
- Covered lenses, a zero-finding lens included, in `assumptions`, each mapped to the role items it covered.

## Merged code-review round

One P1 reported by two lenses with combined evidence, two distinct failures at one line kept separate, and a contested recurring P1 with a decision:

```yaml
kind: review
stage: review-refine
workflow: sdd-spec-feature
segment: 0
created_at: '2026-12-07T05:46:09.721525Z'
status: completed
summary: round 2; three code lenses at 1869839ba9f009d4363bbf72b357c2810cfae819..ccbb1f80d65fc2ac20c2854a813e172a6b6291db
findings:
- issue: Producer emits code FOO but caller branches on BAR
  evidence: 'packages/x/a.py:10 (lens: contract); packages/x/b.py:22 (lens: edge)'
  failure_condition: When the producer returns FOO the caller exits 2
  suggested_action: Align the code
  resolution: open
  severity: P1
- issue: Missing None guard at a.py:40
  evidence: 'packages/x/a.py:40 (lens: edge)'
  failure_condition: None input raises
  suggested_action: Guard None
  resolution: open
  severity: P2
- issue: Stale cache at a.py:40 returns an old value
  evidence: 'packages/x/a.py:40 (lens: contract)'
  failure_condition: Stale cache returns old value
  suggested_action: Invalidate cache
  resolution: open
  severity: P2
- issue: 'recurs: round 1 #2 — legacy flag still removed without a caller check; contested'
  evidence: 'packages/x/c.py:5 (lens: contract); packages/x/c.py:9 shows the flag unused (lens: edge, contesting)'
  failure_condition: Removing the flag breaks external callers if any
  suggested_action: 'Decision needed: keep or drop the legacy flag'
  resolution: open
  severity: P1
assumptions:
- 'lenses: contract = spec-review Steps 1-2 (AC and contract tracing); edge = Step 3 (failures, safety, scope, test integrity); drift = Step 4 (0 findings)'
checks: {}
diff_scope:
  base: 1869839ba9f009d4363bbf72b357c2810cfae819
  head: ccbb1f80d65fc2ac20c2854a813e172a6b6291db
activity_effort: high
```

## Closure by recorded position

- `reverify --from latest --resolve 1 --resolve 3 --waive 2=...` wrote reverify-01 with finding 4 open; order and text unchanged.
- Repeating `--resolve 1` was refused with `ENVELOPE_FINDING_CLOSED`.
- `reverify --from latest --resolve 4` wrote reverify-02 with zero open findings; `envelope check` reported `blocked: false`.
- `--resolve` without `--from` is refused with `ENVELOPE_FROM_INVALID` (first run), so closure always names the merged round.

## Merged challenger round (first run)

`envelope new --kind challenger --stage spike` with a two-lens P1 `Decision needed:` finding and a single-lens P2, then `reverify --from envelopes/challenger-01.yaml --resolve 2`: the decision finding stayed open for `plan-accept`. The lens-tag placement does not affect this path.

## Reconcile

`reverify --from` does not accept a `reconcile-check` (`review-loop.md` "Reconcile finding closure"); a merged reconcile round closes by a new whole-reflection `reconcile-check` naming its predecessor, as today.

## Conclusion

The existing envelope model round-trips a merged round with stable order, lens provenance, disagreement and markers in their rule-15 positions. No code parses lens tags or markers (`rg` over `packages/*/src`), so the convention is guidance. No Python, schema or CLI change is required.
