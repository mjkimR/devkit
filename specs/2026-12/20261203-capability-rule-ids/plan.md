---
id: PLAN-capability-rule-ids
spec: SPEC-capability-rule-ids
---

# Technical Plan: `SPEC-capability-rule-ids` Stable slug IDs for capability rules, addressable by resolve and refs

## 1. Constitution & Invariant Review

None. The design follows `ADR-capability-rule-ids` and `ADR-rule-references` as accepted. `ARCH-05-2-components`:
everything stays in `devkit_docs.features.documents` (grammar, records, parsing, index, memo, lookup use cases and
CLI) and `devkit_docs.features.governance` (both checks) over the existing governance-to-documents edge; no
`feature_dependencies` edge and no `public_modules` entry changes (`models.ids`, `models.model`,
`repositories.index` and `services.rewrite` are already public). `ARCH-08-1-agent-output` and
`CAP-CLI-agent-cli-toolkit`: one `[CAP_RULE: ...]` sentinel per result, one JSON object, two new `UPPER_SNAKE` codes
raised as `AdvisoryError`, exit `2` when a lookup cannot run.

## 2. Architecture Overview & Impact

- Target Area: capabilities/documents/
- Target Docs Blueprint: `PROP-capability-rule-ids-target` (Living Spec targets for this plan and reconcile.md)

| Component | Change |
| --- | --- |
| `features/documents/models/ids.py` | Rule-citation grammar (`CITATION_SOURCE`, `split_citation`), `rule_slug(name)`, `is_rule_slug(value)`, `rule_id(document_id, slug)`; `is_id` and `ID_PATTERN` unchanged. |
| `features/documents/models/model.py` | `Rule` record (`slug`, `name`, `line`, `end_line`); `Reference` gains `rule: str \| None = None` and `rule_end: int \| None = None` (JSON key `rule`); `Document` gains `rules: tuple[Rule, ...] = ()`. |
| `features/documents/models/rules.py` (new) | `capability_rules(text, start, first_line)`: population and extent over the shared scanner (`devkit_agt.features.rules.models.markdown.scan`). |
| `features/documents/models/markdown.py` | `keep_id_spans` also keeps a single-backtick span holding exactly one citation visible. |
| `features/documents/models/parse.py` | Body references also match citations (code span and bracket); capability documents get `rules`. |
| `features/documents/repositories/memo.py` | `FORMAT_VERSION = 2`; the codec stores `rules` and the two reference fields; `CODEC_FIELDS` updated. |
| `features/documents/repositories/index.py` | `rules_named(document, slug)`, `lookup_rule(written)` and `rule_incoming` / `rule_outgoing`. |
| `features/documents/services/rewrite.py` | The bracket conversion spans the whole citation (`rule_end`). |
| `base/errors.py` | `UnresolvedRuleError` (`DOCS_RULE_UNRESOLVED`, input error) and `DuplicateRuleError` (`DOCS_RULE_DUPLICATE`, maintenance). |
| `features/documents/usecases/browse.py`, `cli/commands.py` | `resolve` splits arguments into documents and rules (`[CAP_RULE: ...]`, JSON `rules`); `refs` accepts a rule ID. |
| `features/governance/usecases/capability_rule_ids.py` (new) and bundle asset `rules/capability_rule_ids/` | `RULE-capability-rule-ids`. |
| `features/governance/usecases/document_reference.py` | Fragment checks in documents, steering files and quick references; the bracket fix covers the fragment. |
| Docs bundle | `bundle.toml` registers the new rule in `core`; `capability-writing` and the capability template carry the rule-ID guidance; `devkit sync` projects them. |

No new dependency.

### Planned Boundaries:
- `packages/devkit-docs/src/devkit_docs/`
- `docs/capabilities/`
- `packages/devkit-docs/tests/`
- `docs/proposals/` (placeholder repair only)

### Excluded Boundaries:
- `docs/decisions/`
- `specs/` outside this unit

## 3. Component & Interface Design

```python
# devkit_docs.features.documents.models.ids (public)
CITATION_SOURCE: str          # CAP-<id>#<fragment>, fragment = any run without ` [ ] or newline
def split_citation(value: str) -> tuple[str, str] | None  # (document ID, fragment) of an exact citation
def rule_slug(name: str) -> str                            # "" when the name yields no slug
def is_rule_slug(value: str) -> bool                       # [a-z0-9]+(-[a-z0-9]+)*
def rule_id(document_id: str, slug: str) -> str            # f"{document_id}#{slug}"

# devkit_docs.features.documents.models.model
@dataclass(frozen=True, slots=True)
class Rule:
    slug: str; name: str; line: int; end_line: int

# DocumentIndex
def lookup_rule(self, written: str) -> tuple[Document, Rule, str | None]
    # DOCS_ID_UNRESOLVED / DOCS_ID_DUPLICATE for the document part,
    # DOCS_RULE_UNRESOLVED for an invalid or undeclared slug, DOCS_RULE_DUPLICATE for a shared slug
def rule_incoming(self, document: Document, slug: str) -> dict[str, list[Reference]]
def rule_outgoing(self, document: Document, rule: Rule) -> dict[str, list[Reference]]
```

Text and JSON surface (normative for this spec; `CAP-DOCS-document-lookup` receives it at reconcile):

```text
[CAP_RULE: CAP-A-x#some-rule document=CAP-A-x document_status=active path=docs/capabilities/a/CAP-A-x.md line=9 name="Some Rule"]
```

`resolve --format json`: `{"documents": [...], "rules": [{"id", "document", "slug", "name", "path", "line",
"document_status", "alias"}], "errors": [...], "notices": [...]}`. `refs` keeps its page shape; `id` is the canonical
rule ID, and every reference object gains `rule`.

Persisted format, identity derivation and codes introduced, with their owners (`living-spec-writing` fact types):

- Slug derivation and citation grammar: a format consumers author and parse, so a capability interface
  (`CAP-DOCS-document-model` new section 3.6; decision `ADR-capability-rule-ids`).
- Parse memo format version 2 (`rules`, `rule`, `rule_end`): read back only by the implementation; the memo contract
  stays in `CAP-DOCS-document-model` 3.4 (format version named there), no datasheet exists or is added.
- `DOCS_RULE_UNRESOLVED`, `DOCS_RULE_DUPLICATE`: capability error tables of `CAP-DOCS-document-model` 4.3 and
  `CAP-DOCS-document-lookup` 4.5.
- Order: `resolve` keeps argument order across documents and rules; rules of a document keep document order.

Design, domain and operations: unaffected. The only design and domain documents cover the `delivery` and
`distribution` areas (`devkit docs list design domain`), and no operations document routes document lookup; search
keeps indexing rule text lexically (`CAP-DOCS-document-search`, no contract change).

## 4. Storage & State Management

The memo entry of a document grows from nine to ten items (`rules` as `[slug, name, line, end_line]` lists) and each
reference from seven to nine (`rule`, `rule_end`). `FORMAT_VERSION` 2 makes every version-1 memo an envelope mismatch,
discarded silently under the existing memo-silence rule; the fingerprint changes anyway with the module sources.

## 5. Error Handling & Edge Cases

- An empty or invalid fragment is still a citation: lookups fail with `DOCS_RULE_UNRESOLVED`, the reference check
  reports it; `RULE-capability-rule-ids` reports a name yielding an empty slug.
- A rule citation whose document part does not resolve keeps today's document errors only (no second rule error).
- `refs --direction out` on a rule uses body references whose line is within the extent; frontmatter fields are
  never inside a rule.
- Historical files and materials: the fragment is not checked (stale citations stop resolving silently).

## 6. Verification & Test Plan

- Unit: `packages/devkit-docs/tests/unit/features/documents/test_rule_ids.py` (slug, grammar, population, extent,
  citations, masking) and `test_memo.py` (codec fields and round trip with rules).
- Integration: `packages/devkit-docs/tests/integration/features/documents/test_rule_lookup.py` (index lookup, resolve
  and refs text and JSON, both codes, exit codes) and `test_memo_index.py` (version 1 discarded).
- Rule tests: `bundles/docs/bundle/rules/capability_rule_ids/tests/test_rule.py` and new cases in
  `rules/document_reference/tests/test_rule.py` (fragment checks, bracket fix convergence with an alias).
- Repository: `uv run devkit rules check` (no violations), `uv run devkit sync --check`, `just lint-check`,
  `just check`, `just test-affected --base 0f775a779` (across `devkit-spec` and `devkit-adaptive` consumers), and
  `uv run devkit rules check --ci --base 0f775a779`.
- Before/after: `uv run devkit docs resolve 'CAP-DOCS-document-lookup#workspace'` fails with `DOCS_ID_UNRESOLVED` at
  the base (recorded in the Planning evidence) and prints `[CAP_RULE: ...]` at the head; the head rule count over
  `docs/capabilities/` is compared with the Planning measurement (650).
