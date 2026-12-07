# Envelope round-trip probe (spike question 2)

Run at worktree HEAD `1869839ba` on copies of a completed spec unit and this proposal under the ignored probe path; no production code ran differently from the installed CLI.

## Merged code-review round

Recorded with `devkit workflow envelope review --findings-file` (four merged findings: one P1 reported by two lenses with combined evidence, two distinct failures at the same line kept separate, one contested `recurs:` / `Decision needed:` finding). Lens provenance in a bracketed issue prefix, covered lenses (including a zero-finding lens) in `summary` and `assumptions`. Saved file:

```yaml
kind: review
stage: review-refine
workflow: sdd-spec-feature
segment: 0
created_at: '2026-12-07T05:37:56.581126Z'
status: completed
summary: 'round 1; lenses: contract(3), edge(2), drift(0 findings) covered edf01baf966ea495363aaaa32ba27f372c667c48..1869839ba9f009d4363bbf72b357c2810cfae819'
findings:
- issue: '[lenses: contract, edge] Producer emits code FOO but caller branches on BAR; same failure reported by both lenses'
  evidence: packages/x/a.py:10 (contract lens); packages/x/b.py:22 (edge lens)
  failure_condition: When the producer returns FOO the caller exits 2
  suggested_action: Align the code
  resolution: open
  severity: P1
- issue: '[lens: edge] Missing timeout path at a.py:40 — condition A (None input)'
  evidence: packages/x/a.py:40
  failure_condition: None input raises
  suggested_action: Guard None
  resolution: open
  severity: P2
- issue: '[lens: contract] Same line a.py:40 — condition B (stale cache) distinct failure'
  evidence: packages/x/a.py:40
  failure_condition: Stale cache returns old value
  suggested_action: Invalidate cache
  resolution: open
  severity: P2
- issue: '[lens: contract; contested by edge] recurs: round 1 #2 — Decision needed: keep legacy flag?'
  evidence: 'packages/x/c.py:5 (contract); edge lens disagrees: c.py:9 shows flag unused'
  failure_condition: Removing flag breaks external callers if any
  suggested_action: 'Decision needed: keep or drop the legacy flag'
  resolution: open
  severity: P2
assumptions:
- 'lenses covered: contract+AC+integration; edge+safety+scope+tests; architecture+bundle+agent-output (zero findings)'
checks: {}
diff_scope:
  base: edf01baf966ea495363aaaa32ba27f372c667c48
  head: 1869839ba9f009d4363bbf72b357c2810cfae819
activity_effort: high
```

## Closure by recorded position

- `reverify --from latest --resolve 1 --resolve 3 --waive 2=...` wrote reverify-01 with finding 4 still open; order and text unchanged.
- Repeating `--resolve 1` was refused with `ENVELOPE_FINDING_CLOSED`.
- `reverify --from latest --resolve 4` wrote reverify-02 with zero open findings; `envelope check` reported `blocked: false`.
- `--resolve` without `--from` is refused with `ENVELOPE_FROM_INVALID`, so closure always names the merged round.

## Merged challenger round

`envelope new --kind challenger --stage spike` with a two-lens shared P1 `Decision needed:` finding and a single-lens P2, then `reverify --from envelopes/challenger-01.yaml --resolve 2`: one finding left open (the decision) for `plan-accept`.

## Reconcile

`reverify --from` does not accept a `reconcile-check` (`review-loop.md` "Reconcile finding closure"); a merged reconcile round closes by a new whole-reflection `reconcile-check` that names its predecessor, as today.

## Conclusion

The existing envelope model round-trips a merged round with stable order, lens provenance, disagreement and markers. No Python, schema or CLI change is required; the provenance convention is guidance (issue prefix plus a covered-lenses assumption).
