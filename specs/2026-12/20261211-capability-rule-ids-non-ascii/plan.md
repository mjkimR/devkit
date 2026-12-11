---
id: PLAN-capability-rule-ids-non-ascii
spec: SPEC-capability-rule-ids-non-ascii
---

# [PLAN-capability-rule-ids-non-ascii] Explicit ASCII IDs for capability rules with non-ASCII names

## 1. Constitution & Invariant Review

`ADR-capability-rule-ids` decided that rule IDs are purely computed from the bold name with no in-text anchor
(Decision Outcome clause 7), that a name yielding an empty slug is invalid (clause 3) and that a collision is fixed by
renaming (clause 6); it weighed and rejected an explicit `{#slug}` anchor on every rule (option B) because of the
authoring cost for English names. This change keeps option A for every rule that derives a valid slug and adds an
optional explicit ID for the names option A cannot serve, so a new decision supersedes those clauses in part:
ADR-explicit-rule-ids (written in this change, `supersedes: [ADR-capability-rule-ids]`, the earlier ADR stays
`accepted` with a "Superseded in part by" line). Clause 8 (no rule aliases) holds: an explicit ID is the rule's one
ID.

`CAP-DOCS-document-model` section 3.6 (`#rule-slug`, `#computed-on-every-parse`, `#slug-collisions`,
`#rule-markers`) and `CAP-GOV-spec-rules` section 3.3a change with the behavior; both are updated in this change. No
`docs/architecture/`, design, domain or operations document states the rule ID grammar (searched for `rule id`,
`rule slug`, `bold name` and `#<slug>`: no match), so they are unaffected.

## 2. Architecture Overview & Impact

All code changes stay in `devkit-docs`, feature `documents` and its governance rule; no new dependency or feature
edge.

- `devkit_docs.features.documents.models.model.Rule`: new field `declared: str | None = None`, the text inside the
  rule's `{#...}` suffix as written (`None` without a suffix). `slug` stays the one fragment every consumer compares:
  the declared ID when it is a valid slug, `""` when a suffix is present but malformed, else the derived
  `rule_slug(name)`.
- `devkit_docs.features.documents.models.rules`: after the bold span, on the masked item line, read the explicit-ID
  suffix `[ \t]*\{#([^}\n]*)\}`. The marker is then read after the suffix. A `{#...}` after a colon, inside a code
  span or anywhere else on the line is rule text.
- `devkit_docs.features.documents.models.ids`: `rule_slug` and `is_rule_slug` stay as they are. A new
  `effective_rule_slug(name, declared)` returns the fragment above, so the parser and the trace resolver share one
  definition.
- `devkit_docs.features.documents.repositories.memo`: encode and decode the new field (a seven-item rule list) and
  bump `FORMAT_VERSION` to 5, so a memo of format 4 is discarded and rebuilt.
- `devkit_docs.features.documents.services.traces`: a quoted rule title or drafted name resolves to the one rule
  whose bold name derives the same non-empty slug, or, when the written name derives none, whose bold name equals it;
  the landed rule is reported by its ID (`rule.slug`). Fragments keep resolving by `rule.slug`.
- `devkit_docs.features.governance.usecases.capability_rule_ids`: three reports (below).

Consumers that already compare `rule.slug` need no change and pick up explicit IDs through it: index rule lookup and
`rule_incoming` (`repositories/index.py`), `RULE-document-reference` fragment checks, contract marker validation and
evidence reports (`features/evidence`), `devkit docs show` rule payloads, and the `devkit-spec` hygiene notices
(`hygiene.py`), which name a rule by `rule_id(document.id, rule.slug)`.

## 3. Component & Interface Design

Rule line grammar (normative, restated in `CAP-DOCS-document-model` section 3.6):

```text
N. **<name>**[ws]{#<id>}[:][ws][<marker>] <rule text>
<id> := [a-z0-9]+(-[a-z0-9]+)*            (otherwise the suffix is malformed)
slug := <id> if the suffix is present and valid; "" if present and malformed; else rule_slug(<name>)
```

`RULE-capability-rule-ids` reports, at the rule's line, all non-fixable errors:

| Case | Message | Remediation |
| --- | --- | --- |
| Malformed suffix | `explicit rule ID '{#<declared>}' is not a valid slug ([a-z0-9] words joined by '-')` | `Write the explicit ID in lower-case ASCII letters and digits joined by single '-', for example {#<suggestion>}`; the suggestion is `rule_slug(declared)`, else `rule_slug(name)`, else `<id>` |
| No suffix, empty derived slug | `rule name '<name>' yields no ASCII slug for a rule ID` | `Add an explicit ASCII ID right after the bold name: **<name>** {#<id>}, the ID lower-case ASCII letters and digits joined by single '-' and unique in the document (for example {#damage-formula}); cite the rule as <CAP ID>#<id>` |
| Shared slug | `rule ID <CAP ID>#<slug> is shared with the rule at line <n>` (unchanged) | `Rename one of the rules, or give one an explicit ID with {#<id>} right after its bold name, so each rule ID of the document is unique; then update the citations of the changed rule's old ID` |

The empty-slug message changes from `yields no slug` to `yields no ASCII slug`; it is a diagnostic text, not a
parsed interface, and the capability restates it.

### Chosen details and reasons

- **Suffix after the bold span, before the colon**: the ID sits beside the name it stands for, so the agent edits
  one place; the marker keeps its position relative to the rule header, and the name stays the bold span alone.
- **Allowed on any rule**: an English rule may pin its ID too, for example to disambiguate a shared slug without a
  rename. Not required anywhere a derived slug is valid and unique, so no existing document changes.
- **Malformed suffix yields no ID** rather than falling back to the derived slug: a fallback would resolve the rule
  under an ID the author did not intend while the error stands.
- **Trace names resolve by name, not by ID**: `the **<name>** draft` names a rule by its bold name, which an explicit
  ID no longer derives; matching by derived name slug keeps every current trace result for names that have one.

## 4. Storage & State Management

The parse memo (`.devkit/transient/docs/document-index.json`) stores rules as lists; it gains the `declared` item and
format 5. The fingerprint already covers the parser source, and the version bump makes the format change explicit.

## 5. Error Handling & Edge Cases

- Explicit ID equal to the derived slug: valid, no report.
- Explicit ID equal to another rule's derived slug: shared-slug report at both.
- `{#}` (empty) or `{# x }`: malformed suffix.
- A second `{#...}` or one after the colon: rule text.
- Rule citations, `devkit docs resolve CAP-X#<fragment>` and markers keep the ASCII fragment grammar, so a citation
  written with a Korean name fragment stays `DOCS_RULE_UNRESOLVED` with its current message.

## 6. Verification & Test Plan

- Unit: `packages/devkit-docs/tests/unit/features/documents/test_rule_ids.py` (suffix grammar, marker after suffix,
  derived slugs unchanged, mixed-script name), `test_memo.py` (round trip of `declared`, format 5),
  `test_traces.py` or `tests/integration/features/documents/test_trace_state.py` (a draft named by a Korean bold name
  resolves to the explicit ID).
- Integration: `packages/devkit-docs/tests/integration/features/documents/test_rule_lookup.py` (lookup and incoming
  citations of an explicit ID).
- Rule tests: `packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/rules/capability_rule_ids/tests/test_rule.py`
  (three messages and remediations) and the `document_reference` rule tests for a citation of an explicit ID.
- Repository: lint, `just check`, `just test-affected`, `devkit rules check`, `devkit sync --check`,
  `git diff --check`.
