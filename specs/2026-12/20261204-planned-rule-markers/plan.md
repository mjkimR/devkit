---
id: PLAN-planned-rule-markers
spec: SPEC-planned-rule-markers
---

# Technical Plan: `SPEC-planned-rule-markers` In-text planned and partial rule markers with relaxed living-spec guidance

## 1. Constitution & Invariant Review

None. The design follows `ADR-rule-markers` and `ADR-planned-direction-placement` as accepted and builds on
`ADR-capability-rule-ids` and `ADR-rule-references`. No new feature edge: the parser stays in
`devkit_docs.features.documents`, `RULE-document-reference` in `devkit_docs.features.governance` already imports it,
the hygiene extension in `devkit_spec.features.governance` already depends on `devkit_docs.features.documents`, and
worker inspection already imports `devkit_docs.base.layout`. `ARCH-08-1-agent-output` and
`CAP-ADV-agent-advisory-protocol` hold: three new stable `NOTICE` codes, no exit code change.

## 2. Architecture Overview & Impact

- Target Area: capabilities/documents/
- Target Docs Blueprint: `PROP-planned-rule-markers-target` (Living Spec targets for this plan and reconcile.md)

| Component | Change | AC |
| --- | --- | --- |
| `devkit_docs.features.documents.models.rules` | Reads the marker on each rule item line from the masked line (`visible_lines`), right after the closing `**` of the bold span; returns the rules and the work ID span of each valid `planned` marker. | AC-01, AC-02 |
| `devkit_docs.features.documents.models.model` | `Rule` gains `marker`, `work`, `malformed` (defaults null, null, false); `Reference` gains `marker` (default null) and its `to_dict` the `marker` key. | AC-01, AC-03 |
| `devkit_docs.features.documents.models.parse` | A capability's marker work IDs become body references with `marker="planned"`, merged into the body references in offset order. | AC-03 |
| `devkit_docs.features.documents.repositories.memo` | `FORMAT_VERSION` 3; a reference is ten items, a rule seven. | AC-03 |
| `devkit_docs.features.governance.usecases.document_reference` | `_reference` returns without a report for a marker reference; `fix` is unchanged, so alias and handed-off markers are rewritten. | AC-04 |
| `devkit_spec.features.governance.usecases.hygiene` | `planned_rules(root)`: the `spec-planned-rules` extension. | AC-05 |
| `devkit_spec.base.errors` | `PlannedWithoutWorkNotice`, `PlannedWorkEndedNotice`, `PartialMalformedNotice` (`NOTICE`). | AC-05 |
| `packages/devkit-spec/pyproject.toml` | Entry point `spec-planned-rules` in `devkit.hygiene`. | AC-05 |
| `devkit_spec.features.worker.usecases.inputs.derive_scope` | Proposal units add each `target-docs.md` `targets` file whose `unnamespaced(path)` starts with `docs/capabilities/`, source `planned-rules`. | AC-06 |
| `devkit_spec.features.proposals.usecases.scaffold._target_docs` | Intro sentence and §1 placeholder of blueprint §4. | AC-07 |
| Docs bundle (`AGENTS.md`, `living-spec-writing`, `capability-writing`, `templates/capability.md`, `rules/document_reference/guide.md`) | Blueprint §5 items 1-4; the rule guide states that marker references are never reported. | AC-04, AC-08 |
| Spec bundle (`AGENTS.md.jinja`, `planning.md`, `proposals-catalog.md`, `backlog.md.jinja`, `depth-and-close.md`, `spec-delegate` `payload.md`, `spec-sync`, `planning-worker.md.jinja`) | Blueprint §5 items 5-13. | AC-08 |
| Living Spec | Blueprint §1 and §2 targets and the ad-hoc wording inventory. | AC-09 |

## 3. Component & Interface Design

Marker grammar (`ADR-rule-markers` 1-4), applied to the masked text after the bold span's closing `**` on a rule
item line only:

```text
marker   := sep "[" keyword rest "]"   (not followed by ":"; masking already blanks a link label)
sep      := ":"? [ \t]+
keyword  := "planned" | "partial"      (followed by "]", ":" or whitespace)
planned  valid when rest matches  ":" [ \t]* <ID> [ \t]*  with is_id(<ID>) → work = <ID>
partial  valid when rest is blank
otherwise malformed: marker = keyword, work = null, malformed = true
an unclosed bracket ("[planned PROP-x" with no "]") is malformed too
```

```python
@dataclass(frozen=True, slots=True)
class Rule:
    slug: str
    name: str
    line: int
    end_line: int
    marker: str | None = None  # "planned", "partial" or None
    work: str | None = None  # the planned marker's document ID as written, None otherwise
    malformed: bool = False  # the bracket at the marker position does not match the grammar

def capability_rules(text, *, start=0, first_line=1) -> tuple[Rule, ...]  # unchanged signature
def rules_with_markers(text, *, start=0, first_line=1) -> tuple[tuple[Rule, ...], tuple[MarkerSpan, ...]]
```

`MarkerSpan` holds the work ID, its line, column and start and end offsets in the text; `parse_document` turns each
into `Reference(target=work, field="body", ..., marker="planned")`.

Hygiene (`ADR-rule-markers` 8): `planned_rules(root) -> list[AdvisoryError] | None`; `None` without the spec bundle
(as `rejected_proposals`). It loads `DocumentIndex.load(root)` once, walks capability documents' rules in path and
line order and returns:

| Code | Trigger | Message |
| --- | --- | --- |
| `SPEC_PLANNED_WITHOUT_WORK` | `planned` with `work` null, or `work` not starting with `PROP-` or `SPEC-` | `<CAP ID>#<slug> is planned without a proposal or spec` |
| `SPEC_PLANNED_WORK_ENDED` | `work` resolves (`DocumentIndex.canonical`; a missing PROP-slug falls back to SPEC-slug) to a `rejected` proposal or a `completed` spec, or to nothing | `<CAP ID>#<slug> is planned for <work>, which <is rejected / is completed / does not exist>` |
| `SPEC_PARTIAL_MALFORMED` | `partial` with `malformed` true | `<CAP ID>#<slug> has a partial marker with an argument` |

Each carries `target_files=["<path>:<line>"]` and a deterministic `fix`. A rule with an empty slug is named
`<CAP ID>` with its line. The extension never writes files.

## 4. Storage & State Management

The parse memo (`ADR-document-system`) is the only persisted format touched: version 3 adds the
rule's `marker`, `work`, `malformed` and the reference's `marker`. A memo of version 2 is discarded and rebuilt
silently (`CAP-DOCS-document-model` 3.4 rule 5). Owner of the format: `CAP-DOCS-document-model`.

## 5. Error Handling & Edge Cases

- A planned work ID that is not a document ID (for example lower-case) leaves `work` null and `malformed` true; no
  reference is added, so `RULE-document-reference` sees nothing.
- A valid ID of another prefix (an ADR) is a marker reference and yields `SPEC_PLANNED_WITHOUT_WORK`.
- A marker reference to a missing document is never a `RULE-document-reference` violation; the hygiene notice
  reports it. Other checks of body references are unaffected (they filter by field).
- Unreadable or malformed documents are already left out of the index, so the extension sees none of them.

Design, domain and operations: unaffected. `DESIGN-proposal-handoff` copies `target-docs.md` and rewrites body
references through the existing ID rewrite, which now includes marker references with no change of its own; no
domain document defines capability rules; no operations document routes rule hygiene and the extension never fails
a run (blueprint §3).

## 6. Verification & Test Plan

- Unit: `packages/devkit-docs/tests/unit/features/documents/test_rule_markers.py` (AC-01, AC-02, AC-03 references),
  `test_memo.py` round trip (AC-03).
- Integration: `packages/devkit-docs/tests/integration/features/documents/` refs JSON `marker` (AC-03); the rule's
  own tests under `bundles/docs/bundle/rules/document_reference/tests/` (AC-04);
  `packages/devkit-spec/tests/integration/features/governance/test_hygiene.py` (AC-05, including the CLI run with
  exit `0`); `test_worker_inspect.py` (AC-06); `test_proposal_scaffold.py` (AC-07); `test_proposal_handoff.py`
  marker rewrite (AC-03).
- Guidance (AC-08): review against blueprint §5 and `uv run devkit sync --check`.
- Living Spec (AC-09): `uv run devkit rules check --ci --base 6147e6683`.
- Gates: ruff and pyright on devkit-docs and devkit-spec, `just test-affected --base 6147e6683`, `git diff --check`.
