---
reconcile_id: REC-promoted-adr-draft-citations
status: resolved
targets:
  - file: docs/decisions/2026-12/20261207-brief-only-moonshot-subagent.md
    resolution: modified
formal_docs:
  design: "none: the change edits two spec-bundle guidance passages and one ADR sentence; no DESIGN document describes spec-sync, payload wording or subagent isolation"
  domain: "none: no entity, relation, record kind or envelope field is added or changed; the feedback status change uses the existing lifecycle"
  operations: "none: no command, setting, refusal or recovery path changes; the sync only refreshes projected copies of the two edited skill files"
---

# Reconcile: `SPEC-promoted-adr-draft-citations`

## Targets

| Target | Change | Source |
| --- | --- | --- |
| `ADR-brief-only-moonshot-subagent` | Wording repair only: the Consequences bullet on context reaching the Claude Code subagent now states that managed-policy instructions still load under `omitClaudeMd`, the git status snapshot reaches the subagent and the user's auto memory never reaches a subagent that is not a fork, citing `MAT-moonshot-live-isolation-probe`. The clause that a Development live check decides the `native` row is kept; Decision Outcome and Confirmation are unchanged. | `MAT-moonshot-live-isolation-probe` (live probe and official memory documentation) |

## Unaffected documents

- `CAP-DLV-proposal-planning#planning-drafts-rule-changes-in-the-blueprint` already states that Development writes
  each delivered draft into its owner document; repairing a promoted ADR's citations of those drafts is a reference
  repair the constitution's Living Spec and Scope section allows without a decision change. The new `spec-sync`
  sub-item and the `spec-delegate` payload item are operational detail under both, like the existing rewording-only
  payload item, which no capability rule states either. No capability rule changes; the independent review
  (`envelopes/review-01.yaml`) confirmed this.
- `CAP-DLV-proposal-handoff` step 4 and step 6 (promotion and the `PROP-` to `SPEC-` rewrite of `proposal:`) hold as
  written; the new guidance relies on them.
- `CAP-DLV-delivery-workflows` rule 9 (Living Spec before `dev-integration`) and the `reconcile.md` target contract
  hold: the guidance lists a repaired ADR as an ordinary `modified` target.
- `.devkit/installation.json` changed only by `devkit sync` (hashes of the two edited skill files); it is not a
  Living Spec document.

## Entrypoints

`devkit spec entrypoints derive` pairs `_Boundary` paths with non-waived targets; the only target is an ADR, which
carries no entrypoints, and the bundle files touched carry only guidance wording. No entrypoint changes.

## Planned direction

The ADR carries no `[planned]` rule or `status: planned` frontmatter, so no marker was removed.

## Source feedback

- `FB-promoted-adr-keeps-draft-citations-after-landing`: `resolved`. Both points the feedback proposed are closed:
  `spec-sync` step 1 directs the citation repair when drafts are written, and the `spec-delegate` payload reference
  directs the Host to admit each promoted ADR citing a rule draft as an exact reference-repair-only write path.
  Verified by `devkit rules check --phase hygiene` on both bundle files, `devkit rules check --ci --base 2bdfc30bc`
  and the independent code review (`envelopes/review-01.yaml`, PASS).

## Deferred work

None.
