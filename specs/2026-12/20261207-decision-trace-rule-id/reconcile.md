---
reconcile_id: REC-decision-trace-rule-id
status: resolved
targets: []
formal_docs:
  design: "none: the change edits one example line of the docs bundle's decision-writing instruction and the trace scaffold of its decision template; no DESIGN document describes ADR authoring guidance"
  domain: "none: no entity, relation, record kind or citation format is added; the rule ID form <CAP ID>#<slug> already exists and is owned by capability-writing"
  operations: "none: no command, setting, refusal or recovery path changes; the sync only refreshes projected copies of the two edited bundle files"
---

# Reconcile: `SPEC-decision-trace-rule-id`

## Targets

No Living Spec document changes. The change is two passages of docs bundle guidance (the `decision-writing`
restatement-trace example and the decision template's trace scaffold) and the test that pins them.

## Unaffected documents

- `CAP-HARN-agent-guidance` describes the `decision-writing` instruction's trace as "`→ <ID> <section or rule>
  (<keyword>)`". A rule ID `CAP-<AREA>-<slug>#<rule-slug>` is an `<ID>`, and an architecture section citation still
  uses the section, so the summary stays true; it names no rule number.
- No capability under `docs/capabilities/documents/` restates the trace example or the decision template scaffold
  (`rg 'decision-writing|section or rule' docs/capabilities/documents` finds none), so none carries the defect.
- Existing ADRs that cite a capability rule by number in their traces are left as written (`SPEC-decision-trace-rule-id`
  Non-Goal 1).
- `.devkit/installation.json` changed only by `devkit sync` (hashes of the two edited bundle files); it is not a
  Living Spec document.

## Entrypoints

There are no reconcile targets, so `devkit spec entrypoints derive` pairs no document with the touched paths. No
entrypoint changes.

## Planned direction

No target document exists, so no `[planned]` rule or `status: planned` frontmatter was inspected or changed.

## Source feedback

- `FB-decision-trace-example-cites-rule-number`: `resolved`. The example trace now cites
  `CAP-<AREA>-<slug>#<rule-slug>`, and the decision template, which had the same defect, follows it. Verified by
  `packages/devkit-spec/tests/integration/bundles/spec/test_writing_guidance.py`, `just test-affected --base
  f35befc09`, `devkit rules check --phase hygiene` on both bundle files, `devkit sync --check` and the self-review
  (`envelopes/review-01.yaml`, PASS).

## Deferred work

None.
