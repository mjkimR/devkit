---
reconcile_id: REC-living-spec-replan-rules
status: resolved
targets:
  - file: docs/capabilities/delivery/CAP-DLV-delivery-workflows.md
    resolution: modified
  - file: docs/capabilities/delivery/CAP-DLV-proposal-planning.md
    resolution: modified
formal_docs:
  design: "none: no design document covers the review-loop count or the moonshot record; the two capability rules own them"
  domain: "none: no domain term is introduced or renamed; re-plan, round and divergence are already used by the rules"
  operations: "none: no operating procedure, command, output or code changes; the change restates landed bundle guidance"
---

# Reconcile: `SPEC-living-spec-replan-rules`

## Reflection

- `CAP-DLV-delivery-workflows#activity-effort-sets-the-review-never-the-floor` (AC-01): the round-count sentence now
  says a re-plan the Host orders after the review criteria changed starts a fresh loop at round 1 under the same
  recovery and fold rules, matching section 4 of the `spec` skill's `references/review-loop.md`. The existing rule was
  reworded, so no rule number shifts. `ADR-review-loop` keeps stating that an answer fold continues the loop; the
  re-plan reset is a separate case it does not address, so the ADR is unchanged.
- `CAP-DLV-proposal-planning#moonshot-record` (AC-02): the rule now defines `<m>` and `<k>` with `references/planning.md`'s
  wording: `<k>` counts every adopted divergence, Planning decisions included, written `<direct>+pending` while raised
  ones are open, and the total is set at the fold, the acceptance or the return for decomposition.
- Planned direction: neither target has a `[planned]` rule or `status: planned` frontmatter this change delivers.
- Entrypoints: both rules already list the guidance file they restate (`references/review-loop.md`,
  `references/planning.md`); no entrypoint changes.
- Use cases, architecture and glossary: unaffected; no flow, structure or term changes.
- Source feedback: none for this spec; the guidance's source feedback was resolved by the spec that landed it.
- Deferred work: none.
