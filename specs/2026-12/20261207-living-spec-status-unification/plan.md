---
id: PLAN-living-spec-status-unification
spec: SPEC-living-spec-status-unification
---

# Technical Plan: `SPEC-living-spec-status-unification` Unify Living Spec frontmatter statuses and terminal handling

## 1. Constitution & Invariant Review

The changed MUSTs are decided by `ADR-living-spec-lifecycle-status` (accepted at handoff), which partially
supersedes `ADR-formal-role-document-identities`, `ADR-ux-screens`, `ADR-planned-direction-placement` (clause 7),
`ADR-review-rule-status` (clause 3) and `ADR-terminal-statuses-are-historical` (rules keep checking terminal
documents). Development adds the five visible partial-supersession pointer lines (`decision-writing`
Supersession); none of those ADRs becomes `superseded`. No other conflict: `devkit-docs` stays workflow-neutral (no
rule reads proposals or specs to decide a status), `RULE-cli-contract` in `devkit_agt` imports no `devkit_docs`
(`ARCH-05-2-components`), and no `feature_dependencies` edge is added (`kinds.py` is read through the existing
`devkit_docs.features.documents` facade by `governance` and `evidence`).

Target Docs Blueprint: `PROP-living-spec-status-unification-target`.

## 2. Architecture Overview & Impact

- **Kind table** (`packages/devkit-docs/src/devkit_docs/features/documents/models/kinds.py`): CAP, UC, UX and ARCH
  rows get `terminal_statuses=frozenset({"retired"})`; all seven Living Spec rows `default_status="planned"`; ARCH
  `format_scope=FormatScope.EVERY_ROOT`. A module tuple `LIVING_SPEC_STATUSES = ("planned", "active", "retired")`
  and a helper `living_status(value) -> str | None` (trimmed, lower-cased string, `None` for a non-string) live in
  the same module and are exported through `devkit_docs.features.documents`, so `spec_format`, the status-aware
  rules and evidence read one definition. `DocumentIndex.is_terminal` compares trimmed and case-insensitively.
  List, search and default evidence already read the table (AC-05), so no code there changes; the `--history` help
  text in `documents/cli/commands.py` names retired Living Spec documents.
- **`RULE-spec-format`** (`governance/usecases/spec_format.py`): the role-only exact status check becomes the Living
  Spec check of every document whose directory or ID prefix maps to a `living_spec` row, with the remediation of
  `CAP-GOV-spec-rules` section 3.5 rule 1. A value whose normalized form is `deprecated`, `planned`, `active` or
  `retired` but not exact is fixable; the fix rewrites only the top-level `status:` line's value (as
  `RULE-spec-lifecycle`'s fix edits one line), keeping a trailing comment. Missing status uses the row's
  `default_status` (already wired). `DEFAULT_STATUS` stays for non-Living-Spec kinds. ARCH directories enter the
  scope through the table (AC-04); the formal role checks stay keyed on `ROLE_KINDS`.
- **Status-aware rules** (`governance/usecases/code_entrypoints.py`, `traceability_link.py`, `ux_links.py`,
  `ux_coverage.py`): each reads `living_status(document.status)`.
  - Entrypoints: for a `planned` document only the existence check is skipped, and `_declares_deleted` returns
    `False`; type and path-contract checks remain.
  - Traceability: `_gaps` drops a pair with a retired end, so check and fix agree.
  - UX links: a helper `_agrees(screen, usecase)` (same normalized status and neither retired) gates the "does not
    cite" report in `_links` and both reports in `_flow`; other reports are unchanged.
  - UX coverage: a use case's step reports are produced only when it is not retired and at least one listing UX
    document agrees with it; row reports unchanged.
- **Evidence** (`evidence/services/status.py`, `usecases/report.py`, `usecases/show.py`): `rule_status(rule, tests,
  *, planned_document=False)` returns `planned` first when `planned_document`; `review_tested` takes the same flag
  so a planned capability yields no `RULE_REVIEW_TESTED`. `RuleEvidence` gains `planned_document: bool = False`
  (set from the capability's status at construction) and `RuleLookup` derives it from `document.status`. The
  reported `marker` is unchanged. Token names stay `implemented`/`unverified` (spec non-goal 1).
- **`RULE-cli-contract`** (`devkit_agt/.../cli_contract/rule.py`): before extracting citations, `_skipped(ctx, rel)`
  reads `ctx.cache.get_frontmatter(rel)`; `FrontmatterError` or a non-mapping/non-string status means checked, a
  trimmed lower-cased `planned` or `retired` means skipped. No kind knowledge, no `devkit_docs` import.
- **Release handbook** (`scripts/handbook.py` `collect_status`): the gap condition becomes "status, trimmed and
  lower-cased, is neither `planned` nor `retired`".
- **Viewer** (`packages/devkit-viewer/frontend/`): `KnowledgeViews.svelte` hides `retired` (normalized) for every
  Living Spec prefix (`CAP|UC|UX|ARCH|DESIGN|DOMAIN|OPS`) while Include retired is off; `ChapterSection.svelte`
  shows the status for every Living Spec entry; `KnowledgeSidebar.svelte` labels retired entries of every kind;
  `FrontmatterHeader.svelte` adds `status-planned`, `status-active` and `status-retired` badge styles. The built
  static assets are rebuilt with `just viewer build`. The viewer backend holds no status logic and is unchanged.
- **`docs` bundle** (`packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/`): templates and the architecture
  seed write `status: planned  # planned | active | retired`; the constitution, `living-spec-writing`,
  `capability-writing` and the kind writing instructions follow the target blueprint; rule guides of
  `spec_format`, `code_entrypoints`, `traceability_link`, `ux_links` and `ux_coverage` state the vocabulary and
  exemptions. `devkit sync` projects the changed bundle sources into `.devkit/managed/`.
- **Living Spec** (`spec-sync`): lands the planned rules and the non-rule edits of
  `PROP-living-spec-status-unification-target` in the capability, use case, UX and reference documents listed in
  the boundaries.

Design, domain and operations impact: unaffected. This repository holds `DESIGN-*`, `DOMAIN-*` and `OPS-*`
documents, all `active` (status inventory in the preserved materials); none states the status vocabulary or the
liveness exemptions, whose owners are `CAP-DOCS-document-model` and `CAP-GOV-spec-rules`.

## 3. Component & Interface Design

```python
# devkit_docs.features.documents.models.kinds
LIVING_SPEC_STATUSES: tuple[str, ...] = ("planned", "active", "retired")
PLANNED, ACTIVE, RETIRED = LIVING_SPEC_STATUSES  # exported as LIVING_PLANNED / LIVING_RETIRED aliases where names clash

def living_status(value: object) -> str | None:
    """``value`` trimmed and lower-cased when it is a string, else ``None``."""

# devkit_docs.features.evidence.services.status
def rule_status(rule: Rule, tests: Sequence[EvidenceTest] | None, *, planned_document: bool = False) -> str | None: ...
```

`RULE-spec-format` messages: `Living Spec status 'draft' is not planned | active | retired` with remediation `Set
status to planned when the behavior or structure is not built yet, or active when it is built (planned | active |
retired)` for `draft`/`proposed`, and `Set status to one of planned | active | retired` (plus the fix command when
fixable) otherwise.

## 5. Error Handling & Edge Cases

- A non-string or blank status keeps today's "must be a string"/"missing" reports; the Living Spec check then adds
  nothing (no double report). Status-aware rules treat a non-string status as no status (never planned or retired).
- The legacy fix refuses (leaves the file) when no top-level `status:` line with a plain or quoted scalar can be
  rewritten; the report stays.
- A Living Spec document found only through its ID prefix outside a Living Spec directory (role documents appended by
  `_scope`) gets the same vocabulary check.

## 6. Verification & Test Plan

- Rule-local tests: `uv run pytest packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/rules/{spec_format,code_entrypoints,traceability_link,ux_links,ux_coverage}/tests`
  (AC-01..AC-04, AC-07, AC-09..AC-11; the UX fixtures that paired `draft` UX documents with `active` use cases move
  to matching statuses).
- Kind table and terminal history: `uv run pytest packages/devkit-docs/tests/unit/features/documents/test_kinds.py packages/devkit-docs/tests/integration/features/documents/test_terminal_history.py packages/devkit-docs/tests/integration/features/governance/test_kind_table.py`
  (AC-03, AC-05).
- Evidence: `uv run pytest packages/devkit-docs/tests/unit/features/evidence/test_status.py packages/devkit-docs/tests/integration/features/evidence`
  (AC-06).
- CLI contract: `uv run pytest packages/devkit/src/devkit_agt/features/rules/services/builtins/cli_contract/tests`
  (AC-08).
- Handbook: `uv run pytest tools/devkit-dev/tests/integration/test_handbook_script.py` (AC-12).
- Viewer: `just viewer lint && just viewer check && just viewer test && just viewer build` (AC-13).
- Templates and guidance: `uv run pytest packages/devkit-spec/tests/integration/bundles/spec/test_ux_guidance.py`
  and the docs bundle template tests (AC-14).
- Repository: `uv run devkit rules check docs/architecture` (AC-04), `uv run devkit rules check` on the unit and the
  touched docs, lint, type checks and `just test-affected`. No before/after measurement applies (behavioral
  contract change; the target blueprint records that none is needed).
