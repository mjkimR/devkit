---
id: FB-decision-trace-example-cites-rule-number
title: The decision-writing trace example cites a capability rule by number, which capability-writing forbids
scope: repo
kind: change-request
category: instruction-conflict
target: packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/instructions/decision-writing.md
origin: agent
severity: noise
recurring: false
status: resolved
created_at: 2026-12-07
---

# [FB-decision-trace-example-cites-rule-number] The decision-writing trace example cites a capability rule by number, which capability-writing forbids

## 2. Suggestion / Change Request (suggestion, change-request)

- **Current Procedure**: The `decision-writing` instruction's Decision Outcome Clauses section shows the restatement
  trace as "→ `CAP-<AREA>-<slug>` rule 3 (MUST)". The `capability-writing` instruction says to cite a rule as
  `<CAP ID>#<slug>`, never by its number, and the `spec-sync` guidance now repairs a promoted ADR's draft citations
  into rule IDs.
- **Proposed Procedure**: Change the example trace to the rule-ID form ("→ `CAP-<AREA>-<slug>#exports-use-utf-8`
  (MUST)") so ADR authors follow one citation form.
- **Expected Benefit**: ADR traces resolve through `devkit docs refs` and do not go stale when a sibling spec
  renumbers the capability's rules.
- **Cost & Risk**: One example line in a bundle instruction and a sync; any test that pins the example text.
- **Attempted**: Not attempted; the `devkit-docs` bundle was outside this spec's write scope. Noticed by the
  independent code review of `SPEC-promoted-adr-draft-citations`.

## Evidence

```text
decision-writing.md:49: rule that holds it and the keyword that document uses: "Exports write UTF-8. → `CAP-<AREA>-<slug>` rule 3 (MUST)."
capability-writing.md:60: - Cite a rule as `` `<CAP ID>#<slug>` `` in a code span, never by its number.
```

## Disposition

Resolved by `SPEC-decision-trace-rule-id`. The `decision-writing` example trace now reads "→
`CAP-<AREA>-<slug>#<rule-slug>` (MUST)", and the decision template's trace scaffold and comment, which had the same
defect through their `<section or rule>` placeholder, now name the rule ID, never its number. Verified by
`packages/devkit-spec/tests/integration/bundles/spec/test_writing_guidance.py` (asserts both rule-ID forms and no
"rule <n>" citation in the instruction), `just test-affected --base f35befc09`, `devkit rules check --phase hygiene`
on both bundle files and `devkit sync --check`.
