---
id: ADR-explicit-rule-ids
title: Capability rules may declare an explicit ASCII ID
summary: "For capability rules whose bold names yield no ASCII slug, such as Korean names, we let a rule write an explicit {#id} right after its bold name that sets its ID, to give non-English Living Specs citable rules without changing any derived ID, accepting a one-time edit per such rule."
proposal: SPEC-capability-rule-ids-non-ascii
supersedes: [ADR-capability-rule-ids]
status: accepted
created_at: 2026-12-11
---

# [ADR-explicit-rule-ids] Capability rules may declare an explicit ASCII ID

## 1. Context & Problem Statement

`ADR-capability-rule-ids` derives every rule ID from the bold rule name by folding it to ASCII and dropping every
other character, with no in-text anchor. A Living Spec written in another script gets no IDs: a consumer game whose
capabilities are written in Korean has 391 rules whose names yield an empty slug and 2 whose names keep only digits
and collide, about 393 `RULE-capability-rule-ids` errors. Its only remedy is translating every rule name, so the
consumer parked the rule at `hygiene`, and its rules cannot be cited, resolved, linked to tests or traced. Rule IDs
are consumed by rule citations, `devkit docs resolve`, `refs` and `show`, `RULE-document-reference`, contract test
markers, decision traces, hygiene notices and evidence reports, all through the parsed rule's slug.

## 2. Decision Drivers

- Every existing rule ID stays byte-for-byte the same.
- One ID grammar for every consumer: the plain `[a-z0-9]+(-[a-z0-9]+)*` token that pytest marker strings, citation
  checks, command lines and agents rely on.
- The error tells an agent exactly what to write.
- Lowest recurring cost: an ID should not change whenever a localized name is reworded.

## 3. Considered Options

- **Explicit ASCII ID suffix `{#<id>}` after the bold name** (selected): no derived ID changes and the grammar stays
  ASCII; costs one edit per rule whose name yields no slug, which the error message spells out.
- **Unicode slugs keeping letters of any script**: no edits, but every consumer needs one Unicode normalization (NFC
  versus NFD input, case folding, Hangul decomposition under the current NFKD step, confusable and full-width forms),
  mixed-script names that derive an ASCII slug today (`HP 회복` gives `hp`) change their IDs, and an ID changes with
  every rewording of a localized name.
- **Both**: two grammars for one identity, with the costs of Unicode slugs and no case the explicit ID leaves
  unsolved.
- **Keep the current state**: a non-English Living Spec translates every rule name or gives up rule IDs.

## 4. Decision Outcome

Chosen option: the explicit ASCII ID suffix, because it keeps every derived ID and the one ASCII grammar while giving
any rule a citable ID.

1. A rule's item line may write `{#<id>}` right after the closing `**` of its bold span, with only spaces or tabs
   between; a valid `<id>` replaces the slug derived from the name. → `CAP-DOCS-document-model#explicit-rule-id` (MUST)
2. A malformed `<id>` gives the rule no ID instead of falling back to the derived slug, so the rule never resolves under
   an ID its author did not write. → `CAP-DOCS-document-model#explicit-rule-id` (MUST)
3. `{#...}` anywhere else on the line is rule text, the rule name stays the bold span alone and a marker follows the
   suffix. → `CAP-DOCS-document-model#rule-markers` (MUST)
4. Every consumer of a rule ID uses the resulting slug; a rule title or drafted name in a decision trace still names
   the rule by its bold name and is reported by its ID. → `CAP-DOCS-document-model#explicit-rule-id` (MUST)
5. `RULE-capability-rule-ids` requires an explicit ID only where the name yields no slug, reports a malformed one, and
   counts explicit and derived slugs alike for collisions; each remediation states the exact text to write.
   → `CAP-GOV-spec-rules#empty-slug` (MUST)
6. An explicit ID is the rule's one ID, not an alias: adding, changing or removing it changes the ID as a rename
   does, and a rule whose derived slug is valid and unique needs none.
7. The parse memo stores the declared text, under a new format version.

Supersedes in part `ADR-capability-rule-ids`: Decision Outcome clause 2, the sentence that text after the closing `**`
never changes the slug, clause 3, the sentence that a name yielding an empty slug is invalid, and clause 7, that no
anchor stores rule IDs; an explicit `{#<id>}` suffix right after the bold name now sets the rule's ID.

## 5. Consequences

- **Positive**: a non-English Living Spec gets citable, resolvable and testable rules without translating names, and
  its IDs survive rewording of the names.
- **Positive**: no derived ID changes, so no citation in an existing Living Spec breaks.
- **Negative / Risks**: a rule ID no longer always follows from the name; an agent reads the suffix before deriving
  one, which the `capability-writing` instruction and the error fix texts state.
- **Follow-ups**: none.

## 6. Confirmation

`RULE-capability-rule-ids` and its tests
(`packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/rules/capability_rule_ids/tests/test_rule.py`), the parser
tests in `packages/devkit-docs/tests/unit/features/documents/test_rule_ids.py`, the lookup and trace tests in
`packages/devkit-docs/tests/integration/features/documents/`, and the restating rules of Decision Outcome.
