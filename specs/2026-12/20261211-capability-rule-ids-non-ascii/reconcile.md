---
reconcile_id: REC-capability-rule-ids-non-ascii
status: resolved
targets:
  - file: docs/capabilities/documents/CAP-DOCS-document-model.md
    resolution: modified
  - file: docs/capabilities/governance/CAP-GOV-spec-rules.md
    resolution: modified
  - file: docs/decisions/2026-12/20261211-explicit-rule-ids.md
    resolution: modified
  - file: docs/decisions/2026-12/20261203-capability-rule-ids.md
    resolution: modified
formal_docs:
  design: "none: no DESIGN document describes the capability rule parser, rule IDs or the parse memo row; searched docs/designs for rule id, rule slug, bold name and #<slug> with no match"
  domain: "none: rule IDs are a document-model identity of devkit-docs, not a domain concept; no DOMAIN document names rule slugs"
  operations: "none: no OPS document covers rule IDs or the document index memo; the memo format bump is discarded and rebuilt automatically on the next load"
---

# [REC-capability-rule-ids-non-ascii] Reconcile: explicit ASCII IDs for capability rules

## Targets

- `CAP-DOCS-document-model`: scope list names explicit IDs; section 3.1 trace paragraph states that a rule title or
  drafted name resolves to the one rule whose bold name derives the same slug, else the same text, reported by that
  rule's ID (only when that ID names one rule); 3.4 memo rule states format `5` with `declared`; 3.5 rule citations
  rule states that adding, changing or removing an explicit ID changes the ID; 3.6 `#rule-slug`,
  `#computed-on-every-parse`, `#slug-collisions` and `#rule-markers` amended and the new rule
  `CAP-DOCS-document-model#explicit-rule-id` added; section 4.4 library lists `declared` and `effective_rule_slug`.
  Source: `packages/devkit-docs/src/devkit_docs/features/documents/models/{ids,model,rules}.py`,
  `repositories/memo.py`, `services/traces.py`.
- `CAP-GOV-spec-rules`: rule table row and section 3.3a: `#empty-slug` (new message and exact remediation),
  `#malformed-explicit-id` and `#explicit-id-accepted` added; `#shared-slug` unchanged in message. Source:
  `packages/devkit-docs/src/devkit_docs/features/governance/usecases/capability_rule_ids.py`.
- `ADR-explicit-rule-ids` (new) supersedes in part `ADR-capability-rule-ids` (clauses 2, 3 and 7); the earlier ADR
  gains the matching "Superseded in part" pointer and stays `accepted`.

## Derived references

The `RULE-capability-rule-ids` and `RULE-document-reference` guides, the `capability-writing` instruction and the
capability template in the `docs` bundle restate the suffix; `devkit sync` refreshed their managed copies and
`.devkit/installation.json`. The DOCS_RULE_UNRESOLVED and DOCS_RULE_DUPLICATE fix texts and the citation remediation
of `RULE-document-reference` name the explicit ID. The devkit-docs README and `docs/development/reference/` state
no slug algorithm, so they are unchanged.

## Planned direction

No `[planned]` rule or `status: planned` document in the targets is delivered or affected by this change.

## Deferred work and source feedback

None: the change carries no source feedback, and the consumer migration (Non-Goal 5) is the consumer's own work.

## Entrypoints

`CAP-DOCS-document-model` already lists `packages/devkit-docs/src/devkit_docs/features/documents/`;
`CAP-GOV-spec-rules` lists the governance rules; no new doorway file was added.

## Verification

`reconcile-check-01` (reconcile-reviewer) found one P3 on stale source docstrings. The `models/rules.py` module
docstring now names the explicit ID suffix. The `features/evidence/usecases/report.py` `_rules` docstring ("a rule
whose name yields no slug has none") is waived: the file lies outside this unit's declared boundaries and feature
(`evidence`), the docstring is not a Living Spec statement, and its behavior (rules with an empty slug are skipped)
is unchanged and still covers a malformed explicit ID.
