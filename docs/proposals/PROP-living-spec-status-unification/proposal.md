---
id: PROP-living-spec-status-unification
title: Unify Living Spec frontmatter statuses and terminal handling
summary: "Unify Living Spec frontmatter lifecycle/readiness statuses (planned | active | retired, spike on draft) and retired terminal handling across all seven Living Spec kinds, enforce them in RULE-spec-format, and keep execution-workflow statuses restricted to work documents."
status: reviewing                     # draft | reviewing | accepted
created_at: 2026-12-05
target_area: capabilities/documents/
priority: high                        # critical | high | medium | low
size: M                               # S | M | L | XL (XL: would need two or more specs or task kinds; decompose before Planning)
planning_effort: medium               # low | medium | high (hint for Planning)
dev_effort: medium                    # low | medium | high (hint for Development)
milestone: MS-living-spec-status-simplification
boundaries:
  owns:
    - docs/capabilities/documents/CAP-DOCS-document-model.md
    - docs/capabilities/documents/CAP-DOCS-contract-evidence.md
    - docs/capabilities/documents/CAP-DOCS-document-lookup.md
    - docs/capabilities/traceability/CAP-TRACE-code-entrypoints.md
    - docs/capabilities/governance/CAP-GOV-spec-rules.md
    - docs/capabilities/viewer/CAP-VIEW-repository-viewer.md
    - docs/capabilities/delivery/CAP-DLV-release-handbook.md
    - docs/ux/viewer/UX-browse-formal-documents.md
    - docs/usecases/documents/UC-find-the-right-documents.md
    - docs/development/reference/rules.md
    - docs/decisions/
    - packages/devkit-docs/src/devkit_docs/features/documents/
    - packages/devkit-docs/src/devkit_docs/features/governance/
    - packages/devkit-docs/src/devkit_docs/features/evidence/
    - packages/devkit-docs/src/devkit_docs/bundles/docs/
    - packages/devkit-docs/README.md
    - packages/devkit-docs/tests/
    - packages/devkit-spec/tests/
    - packages/devkit-viewer/
    - packages/devkit/src/devkit_agt/features/rules/services/builtins/cli_contract/
    - packages/devkit/tests/
    - scripts/handbook.py
    - tools/devkit-dev/
  excludes:
    - specs/
task_kind: feature                    # feature | bugfix: the spec follows sdd-spec-<task_kind>
decomposed_from: PROP-living-spec-status-simplification
workflow: sdd-proposal
---

# [PROP-living-spec-status-unification] Unify Living Spec frontmatter statuses and terminal handling

## 1. Background & Hypothesis

Under the current document model (`CAP-DOCS-document-model`), Living Spec frontmatter `status` values are inconsistent
and partially unvalidated:

- Capability frontmatter `status` is unvalidated by `RULE-spec-format`, and `deprecated` is absent from
  `Kind.terminal_statuses` in `kinds.py`, so retired capabilities remain visible in default `devkit docs list`,
  search, and `devkit docs evidence` reports while lacking status-aware exemptions in governance lint and release
  handbook checks.
- Living Spec kinds (`CAP`, `UC`, `ARCH`, `UX`, `DESIGN`, `DOMAIN`, `OPS`) do not share a single validated
  lifecycle/readiness status enum (`planned | active | retired`, optionally `draft`), and `ARCH` has an inconsistent
  `FormatScope` relative to other Living Spec kinds.
- Status ownership is blurred across document layers: Living Spec documents own lifecycle/readiness statuses
  (`planned | active | retired`, optionally `draft`), whereas work documents (`MS`, `PROP`, `SPEC`) exclusively own
  execution-workflow statuses (`SPEC`: `draft | planned | in-progress | completed`; `PROP`: `draft | reviewing | accepted`;
  `MS`: `planned | active | done | dropped`).

**Hypothesis**: Standardizing all seven Living Spec kinds on one validated lifecycle/readiness frontmatter `status`
vocabulary (`planned | active | retired`, spike on `draft`), populating `Kind.terminal_statuses` with `retired` to hide
retired documents from default `devkit docs list`, search, and evidence while keeping terminal documents lint-checked
with explicit `retired`/`planned` exemptions (`ADR-terminal-statuses-are-historical`), and keeping execution-workflow
statuses strictly on work documents resolves lifecycle contradictions cleanly, supports Doc-first chained design, and
aligns `devkit-viewer` status display.

## 2. Technical Spike Questions

- **Q1 (Living Spec status enum, defaults & evidence inheritance)**:
  - Standardize all seven Living Spec kinds (`CAP`, `UC`, `ARCH`, `UX`, `DESIGN`, `DOMAIN`, `OPS`) on
    `planned | active | retired`: should `draft` also be kept as a fourth value (`draft | planned | active | retired`)
    or folded into `planned`, and how should `KindDefinition.default_status` in `kinds.py` and `DEFAULT_STATUS` in
    `spec_format.py` align?
  - Settle that unmarked rules inside a `status: planned` capability inherit effective status `planned` in
    `devkit docs evidence` (`CAP-DOCS-contract-evidence`).
- **Q2 (Terminal handling, status-aware lint & migration)**: How should existing `deprecated` Living Spec documents
  migrate to `retired`, how does `retired` in `Kind.terminal_statuses` hide historical documents from default
  `devkit docs list`, search, and `devkit docs evidence`, and what explicit `retired`/`planned` exemptions are needed
  while keeping terminal documents lint-checked in `RULE-code-entrypoints`, `RULE-traceability-link`, `RULE-ux-links`,
  `RULE-ux-coverage`, `RULE-cli-contract` (via `devkit_agt` frontmatter inspection without importing `devkit_docs`), and
  `scripts/handbook.py` (`CAP-DLV-release-handbook`)?
- **Q3 (`ARCH` `FormatScope` & ADR updates)**: What `FormatScope` should `ARCH` use in `RULE-spec-format`
  (`CAP-GOV-spec-rules`), and what amendments or supersessions are needed for `ADR-terminal-statuses-are-historical`,
  `ADR-formal-role-document-identities`, `ADR-ux-screens`, and `ADR-planned-direction-placement` (clause 7)?

## 3. Proposed Design & Impact

- **Unified Living Spec status enum, defaults & ownership boundary**: Standardize frontmatter `status` across all seven
  Living Spec kinds (`CAP`, `UC`, `ARCH`, `UX`, `DESIGN`, `DOMAIN`, `OPS`) on `planned | active | retired` (with Q1
  settling whether `draft` stays or folds into `planned`) and align `KindDefinition.default_status` in `kinds.py` and
  `DEFAULT_STATUS` in `spec_format.py` (`CAP-DOCS-document-model`). Keep execution-workflow statuses strictly on work
  documents (`SPEC`: `draft | planned | in-progress | completed`; `PROP`: `draft | reviewing | accepted`; `MS`:
  `planned | active | done | dropped`).
- **Consistent `retired` terminal handling & `planned` rule inheritance**: Populate `Kind.terminal_statuses` with
  `retired` across Living Spec kinds so retired documents are hidden from default `devkit docs list`, search, and
  evidence. In `packages/devkit-docs/src/devkit_docs/features/evidence/` (`CAP-DOCS-contract-evidence`), make unmarked
  rules inside a `status: planned` capability inherit effective status `planned`.
- **Format validation & status-aware lint / handbook exemptions**: Enforce the unified status enum and settled `ARCH`
  `FormatScope` in `RULE-spec-format` (`CAP-GOV-spec-rules`, `packages/devkit-docs/src/devkit_docs/features/governance/`).
  Keep terminal documents lint-checked while adding explicit `retired`/`planned` exemptions to `RULE-code-entrypoints`,
  `RULE-traceability-link`, `RULE-ux-links`, `RULE-ux-coverage`, `RULE-cli-contract` (skipping `status: planned`
  documents via `devkit_agt` frontmatter inspection only, with no `devkit_docs` import), and `scripts/handbook.py`
  (exempting `retired` and `planned` `CAP`/`UC` documents per `CAP-DLV-release-handbook`), plus updating
  `docs/development/reference/rules.md` and `tools/devkit-dev/`.
- **Wave 1 `docs` bundle alignment, templates & ADRs**: Align `AGENTS.md` guidance, `living-spec-writing.md`, and
  templates (including `ux.md` and `packages/devkit-spec/tests/`) under `packages/devkit-docs/src/devkit_docs/bundles/docs/`
  to permit `status: planned` Living Spec documents while keeping `active` non-`CAP` document bodies (`UC`, `ARCH`,
  `DESIGN`, `DOMAIN`, `OPS`, `UX`) strictly current-state-only (future non-`CAP` designs use new `status: planned` peer
  documents or `PROP`/`SPEC` artifacts). Record superseding/amending ADRs under `docs/decisions/` for
  `ADR-terminal-statuses-are-historical`, `ADR-formal-role-document-identities`, `ADR-ux-screens`, and
  `ADR-planned-direction-placement` (clause 7).
- **Viewer status display**: Align `devkit-viewer` (`CAP-VIEW-repository-viewer`, `UX-browse-formal-documents`,
  `packages/devkit-viewer/`) status labels and filters across all seven Living Spec kinds (`KnowledgeViews.svelte`,
  `ChapterSection.svelte`, `KnowledgeSidebar.svelte`, `FrontmatterHeader.svelte`, and rebuilt static assets).

### Non-Goals

- **Scope Excluded**: Redesigning the `devkit-viewer` UI beyond keeping its status labels and filters consistent with
  the unified Living Spec status model.
- **Scope Excluded**: Changing contract evidence link-presence tokens (`PROP-opt-in-contract-evidence`), retiring
  `[review]` markers, decoupling `[planned]` markers from work IDs (`PROP-decouple-planned-rule-markers`), or deleting
  existing ADRs / rewriting historical `specs/`.

### Planning decisions

Decision: `PADR-living-spec-lifecycle-status`. Planned rules and the non-rule changes: `target-docs.md`. Evidence:
`materials/status-handling-inventory.md`.

- **Q1**: pending the user's answer on `draft` (worker question q1); the planned rules and the PADR are written for
  the recommended option, `draft` folded into `planned`, with `planned` as the default status of every Living Spec
  kind (`kinds.py` rows and the `RULE-spec-format` fix read the kind table's `default_status`; the module constant
  `DEFAULT_STATUS` stays for non-Living-Spec kinds). Every rule of a `planned` capability gets the planned status,
  whatever its marker, not only unmarked rules: a planned document states nothing built, so a `[partial]` or
  `[review]` marker inside it must not report a current status (`CAP-DOCS-contract-evidence` rule 8; partial
  supersession of `ADR-review-rule-status` clause 3). Status-aware behavior compares trimmed and case-insensitively.
- **Q2**: no repository Living Spec document carries a legacy value (all 122 are `active`), so migration is a
  consumer concern. Pending the user's answer (worker question q2), the rules are written for the recommended
  option: the fix rewrites only `deprecated` to `retired` and case variants to lower case; `draft` and `proposed`
  are reported with a remediation naming `planned` (unbuilt) or `active` (built), because those were unchecked
  defaults that built documents may carry (challenger-01 finding 2). `retired` joins `terminal_statuses` of CAP, UC,
  UX and ARCH; list, search and default evidence already read the table. Exemptions follow one principle: a status
  lifts only a check whose correction would rewrite the narrative of a non-active document or state unbuilt behavior
  as current; navigation metadata and reference checks stay (partial supersession of
  `ADR-terminal-statuses-are-historical`'s "rules keep checking terminal documents").
  - `RULE-code-entrypoints`: `planned` lifts existence and snapshot deletion; `retired` keeps them (entrypoints are
    metadata `devkit docs list --file` reads; `CAP-TRACE-code-entrypoints` already requires removing obsolete ones).
  - `RULE-cli-contract`: `planned` and `retired` Markdown files are skipped, read from frontmatter through the rule
    cache with no `devkit_docs` import and no kind knowledge; malformed frontmatter or a non-string status means the
    file is checked.
  - `RULE-traceability-link`: a link with a retired end needs no reverse link; planned documents keep reciprocity.
  - `RULE-ux-links` and `RULE-ux-coverage`: between a UX document and a use case of different statuses, or with a
    retired end, only step citation, terminal, reachability and step coverage are lifted; reference and structural
    checks stay.
  - `scripts/handbook.py`: `planned` and `retired` capabilities and use cases are no gaps.
- **Placement of planned documents**: pending the user's answer (worker question q3), written for the recommended
  option: a work unit keeps drafts of new non-capability documents in `target-docs.md` or `spec.md` as
  `ADR-planned-direction-placement` and `ADR-ux-screens` decide; a `status: planned` document in `docs/` comes from
  Doc-first authoring outside a work unit, whose permission is `PROP-decouple-planned-rule-markers`'s. The
  current-state rule for `active` non-capability bodies is guidance in `living-spec-writing`, not a capability rule,
  since no check can verify it.
- **Q3**: ARCH takes `FormatScope.EVERY_ROOT`, which `CAP-DOCS-namespaces` section 3.4 already states and all 14
  architecture documents already satisfy; it gets the frontmatter and status checks, not the formal role checks
  (`ARCH-08-2-resource-taxonomy` has an unquoted summary). One PADR supersedes in part
  `ADR-formal-role-document-identities`, `ADR-ux-screens`, `ADR-planned-direction-placement` (clause 7),
  `ADR-review-rule-status` (clause 3) and `ADR-terminal-statuses-are-historical` (rules keep checking terminal
  documents); adding the four kinds to the terminal table is that ADR's own follow-up.
- **Boundaries**: added `CAP-DOCS-document-lookup` (its formal-role retirement paragraph and `--history` bullet),
  `CAP-TRACE-code-entrypoints` (the owner of the entrypoint liveness rule), `UC-find-the-right-documents` (extension
  1f) and `packages/devkit-docs/README.md` (its role status sentence).
- **Siblings**: no `depends_on`; compatibility with `PROP-opt-in-contract-evidence`,
  `PROP-decouple-planned-rule-markers`, `PROP-active-work-cli-overlay` and `PROP-external-evidence-source-scoping`
  is in `target-docs.md`.

## 4. Lifecycle & Retirement Criteria

- Preliminary decisions: `devkit spec proposal padr living-spec-status-unification "<title>" --summary "<Y-statement>"`
  records a PADR in `decisions/`.
- On acceptance (`plan-accept`): `devkit spec proposal accept living-spec-status-unification --by user` records
  `gate:plan-accept` and `status: accepted`, then the Planning branch is merged; an eligible draft may instead be
  accepted with `--direct` on the base. Development starts with
  `devkit spec proposal handoff living-spec-status-unification`.
- On rejection: one base commit deletes this proposal and keeps lasting rejection ADRs, research, open feedback, and
  prerequisite dispositions with the user's decision and reason in the commit message; then
  `devkit worktree finish plan-living-spec-status-unification --discard` deletes the Planning branch unmerged.
