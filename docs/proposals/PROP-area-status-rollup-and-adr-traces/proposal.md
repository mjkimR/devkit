---
id: PROP-area-status-rollup-and-adr-traces
title: Computed Area Status Rollup and ADR Outcome Traces
summary: "Adds a read-only computed `devkit docs area` rollup, an ADR Decision Outcome trace parser with the ADR_TRACE_PLANNED_STALE hygiene notice, and a workflow-neutral devkit.docs.blockers entry point with a devkit-spec provider."
status: reviewing                     # draft | reviewing | accepted
created_at: 2026-12-09
target_area: capabilities/documents/
priority: medium                      # critical | high | medium | low
size: L                               # advisory estimate, gates nothing: S | M | L | XL (dependent waves)
planning_effort: medium               # low | medium | high (hint for Planning)
dev_effort: medium                    # low | medium | high (hint for Development)
boundaries:
  owns:
    - capabilities/documents/
    - capabilities/governance/
    - packages/devkit-docs/src/devkit_docs/
    - packages/devkit-docs/pyproject.toml
    - packages/devkit-spec/src/devkit_spec/
    - packages/devkit-spec/pyproject.toml
    - .devkit/architecture.toml
  excludes:
    - packages/devkit-viewer/         # deferred per ADR-viewer-reduction until CLI --format markdown|json demand is validated
    - docs/decisions/                 # no retroactive edits to existing ADRs; only new ADRs on acceptance
    - docs/capabilities/              # non-document/governance capability areas are out of scope (only documents/ and governance/ are owned)
task_kind: feature                    # feature | bugfix: the spec follows sdd-spec-<task_kind>
decomposed_from: PROP-area-status-and-volatile-remarks
workflow: sdd-proposal
---

# [PROP-area-status-rollup-and-adr-traces] Computed Area Status Rollup and ADR Outcome Traces

This draft carries Stages 1 (computed area rollup) and 2 (ADR outcome-trace parsing and workflow-neutral blockers) of
the three-stage design proposal of 2026-12-09, for owner review before Planning. The user decided in Backlog to split
Stage 3 (decoupled volatile remarks) into its own proposal, `PROP-volatile-remarks-store`, which depends on this one.
Every command flag, schema field, notice code and extension boundary below is open until Planning settles requirements
and records PADRs.

## 1. Background & Hypothesis

### 1.1 Fragmented area visibility across `devkit docs`

Today, answering "what is the live status of capability area X?" requires chaining multiple `devkit docs` queries and
manually joining their results:

- `devkit docs` exposes seven read-only commands (`resolve`, `refs`, `list`, `search`, `evidence`, `show`,
  `supersession` in `packages/devkit-docs/src/devkit_docs/cli.py:25-38`), none of which assembles an area's complete
  live state (capabilities, related Living Spec documents, entrypoints, rule counts, ADRs, operations guides, open
  work, blockers and caveats).
- `devkit docs show <CAP>` returns only `[DOCUMENT_SHOW: ...]` (`id`, `kind`, `status`, `path`, `title`, optional
  `alias`) and `[ACTIVE_WORK: ...]` (`packages/devkit-docs/src/devkit_docs/features/evidence/usecases/show.py:134-150`,
  `packages/devkit-docs/src/devkit_docs/features/evidence/cli/show.py:120-145`). It omits `entrypoints`, rule
  breakdowns, cited decisions and contract tests unless the caller resolves and passes every `<CAP ID>#<slug>` rule ID
  individually.
- `devkit docs list --area <AREA>` (`packages/devkit-docs/src/devkit_docs/features/documents/cli/commands.py:214-350`,
  `--area` at line 217, sentinel formatting at lines 323-339) prints `[DOCUMENT: ...]` rows (plus optional
  `active_work`, `tasks`, proposal/feedback/namespace metadata), omitting `entrypoints`, rule-status counts, and
  related `ADR`, `OPS`, `PROP` and `FB` records linked through references rather than frontmatter `area`.
- `devkit docs evidence --area <AREA>` (`packages/devkit-docs/src/devkit_docs/features/evidence/cli/commands.py:3-12`)
  summarizes rule-level test links (`[EVIDENCE_AREA: ...]`), but always runs `pytest --collect-only` and reports
  nothing about non-capability Living Spec documents, `entrypoints`, ADRs, active work, blockers or caveats.

### 1.2 Unchecked ADR `Decision Outcome` restatement traces

The decision-writing contract (`.devkit/managed/docs/instructions/decision-writing.md:48-50`, source
`packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/instructions/decision-writing.md:48-50`) specifies that each
restated outcome clause ends with a trace such as ``→ `CAP-<AREA>-<slug>#<rule-slug>` (MUST)`` and uses plain text
followed by `(planned)` when the target document does not exist yet, to be replaced once the target exists.

However, zero Python code parses `→` traces (`rg -n "→" packages/devkit-docs/src/ packages/devkit-spec/src/` finds
only Markdown templates, instructions and one unrelated Unicode test fixture in
`packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/rules/document_summary/tests/test_rule.py:71`). Because
nothing inspects these traces, accepted and implemented ADRs silently retain stale `(planned)` placeholders across the
136 ADRs in `docs/decisions/` (`ls docs/decisions/*/*.md | wc -l`):

- `docs/decisions/2026-12/20261207-docs-root-archive-placement.md:7` is `status: accepted`, yet ten of the clauses at
  lines `37-47` still carry `(planned)` markers, mostly in the form `(planned, MUST)` after an unbackticked ID with a
  backticked slug (such as ``→ CAP-DOCS-document-model `#archive-placement` (planned, MUST)``), even though
  `docs/capabilities/documents/CAP-DOCS-document-model.md` already restates the archive placement rules (`lines
  122-151, 165-166, 270-271, 306-307`).
- `docs/decisions/2026-12/20261207-warning-contract-validation.md:7` is `status: accepted`, yet lines `59-77` still
  carry plain-text `CAP-DOCS-contract-evidence (planned)` on clauses 2–7 even though
  `docs/capabilities/documents/CAP-DOCS-contract-evidence.md` is `status: active` and defines those rules
  (`lines 78-160`).

### 1.3 Core Hypothesis

Area status visibility can be computed rather than maintained, without weakening Living Spec invariants:

1. **100% derived area rollups (`devkit docs area`)**: compute area status on demand from indexed Living Spec
   documents, entrypoints, optional contract evidence, active-work overlays and an optional blocker layer—zero
   committed duplicate summary snapshots.
2. **Parsed ADR `→` outcome traces and workflow-neutral blockers**: parse existing `Decision Outcome` restatement
   traces directly from ADRs (no stored implementation-status frontmatter) and surface open blockers through a
   workflow-neutral `devkit.docs.blockers` entry point implemented by `devkit-spec`.

## 2. Technical Spike Questions

- **Q1 (ADR `→` trace grammar and false-positive tolerance)**: How strictly should the `Decision Outcome` `→` parser
  handle the 136 existing ADRs (varied prose formatting, multi-clause outcomes, legacy ADRs written before
  `decision-writing` traces, multiple traces per clause as in
  `docs/decisions/2026-12/20261207-docs-root-archive-placement.md:43`) so `ADR_TRACE_PLANNED_STALE` stays high-signal
  and non-blocking? Grammar input: the archive-placement clauses at lines 37-47 mostly use `(planned, MUST)` after an
  unbackticked ID with a backticked slug (``CAP-DOCS-document-model `#archive-placement` ``), with a plain `(planned)`
  only at lines 40 and 44, while `20261207-warning-contract-validation.md:59-77` uses ``CAP-DOCS-contract-evidence
  (planned) rule "<rule title>" (MUST)``; neither matches the backticked ``→ `CAP-<AREA>-<slug>#<rule-slug>` (MUST)``
  form the instruction shows.

## 3. Proposed Design & Impact

### 3.1 Stage 1: Computed Area Rollup CLI

Add a read-only `devkit docs area <AREA>` command that computes a single coherent view of a capability area on demand
from `DocumentIndex` without storing generated summaries in `docs/`.

**Command interface sketch:**

```text
devkit docs area <AREA>
  [--with-evidence]          # opt-in pytest --collect-only rule link breakdown (skipped by default for speed)
  [--active-work]            # opt-in active-work overlay via devkit.docs.active_work
  [--blockers]               # opt-in blocker rollup via devkit.docs.blockers (Stage 2)
  [--namespace <name> | --all-namespaces]
  [--format text|json|markdown]
```

**Sentinel and output sketch (`--format text`, default):**

- `[AREA_SUMMARY: <area> caps=<n> active=<n> planned=<n> retired=<n> rules=<n> planned_rules=<n> partial_rules=<n> adrs=<n> ops=<n> blockers=<n|->]`
- `[AREA_CAP: <CAP ID> status=<status> rules=<n> planned=<n> partial=<n> linked=<n|-> unlinked=<n|-> entrypoints=<n> active_work=<ids|->]`
- `[AREA_DOC: <DOC ID> kind=<usecase|ux|architecture|design|domain|operations> status=<status> path=<path>]`
- `[AREA_DECISION: <ADR ID> status=<status> traces=<n> planned_traces=<n> path=<path>]`
- Optional `[AREA_BLOCKER: ...]` (Stage 2) lines when requested.
- `--format json` emits one structured JSON object (`ARCH-08-1-agent-output`) containing the same computed sections and
  `notices`.
- `--format markdown` renders a clean read-only Markdown report to stdout for human inspection or pasting into reviews
  without writing a committed snapshot file.

Default invocation runs purely on the indexed documents in milliseconds (no pytest invocation and no Git branch scan
unless `--with-evidence` or `--active-work` is requested).

### 3.2 Stage 2: ADR Outcome Trace Parser & Blocker Provider

#### ADR `→` outcome-trace parser

Extend `devkit_docs.features.documents` with a pure parser for `Decision Outcome` clauses following
`decision-writing` (`packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/instructions/decision-writing.md:48-50`):

- Extract each clause's restatement trace target(s): backticked IDs (`CAP-...`, `CAP-...#<slug>`, `ARCH-...`, etc.),
  RFC 2119 keyword when present (`MUST`, `SHOULD`, `MAY`), and plain-text `(planned)` markers.
- Keep `ADR` frontmatter unchanged (no stored `impl_status` field). Effective trace status is computed on demand from
  whether the target document/rule currently resolves in `DocumentIndex` and its lifecycle/rule status.
- Surface non-blocking hygiene notice `ADR_TRACE_PLANNED_STALE` (via `devkit.hygiene` in `devkit_docs` or
  `devkit_spec`) when an `accepted` (non-superseded) ADR still carries a plain-text `(planned)` trace whose named
  document or rule already exists and is `active` in `DocumentIndex`.

#### Workflow-neutral `devkit.docs.blockers` extension point

Following `ADR-active-work-overlay` (`docs/decisions/2026-12/20261207-active-work-overlay.md:53-64`), `devkit-docs`
defines a workflow-neutral entry-point group `devkit.docs.blockers` so `devkit-docs` never imports `devkit-spec`
(`ARCH-04-1-ecosystem-boundaries`, `ARCH-05-2-components`):

- Provider contract returns typed blocker items (`id`, `kind`, `severity`, `targets`, `summary`, `source_ref`) plus
  any skipped sources, with failure isolation (`DOCS_OVERLAY_FAILED`) and partial-result notices.
- `devkit-spec` registers a `devkit.docs.blockers` provider that aggregates open blocking work targeting an area's
  documents (e.g., open `FB` items by severity, proposals with unresolved `depends_on`, and specs/proposals flagged
  blocked in workflow state) without changing `devkit-docs` into a workflow-aware package.

### 3.3 Explicit Non-Goals

- **No committed duplicate status snapshots**: no generated `docs/status/<area>.md` files committed to Git; area
  rollups are always computed on demand.
- **No hand-counted rollups**: no manually maintained capability/rule/ADR counters in Markdown frontmatter or bodies.
- **No stored `impl_status` on ADRs**: ADR implementation state is derived from parsed `→` traces against
  `DocumentIndex`, never persisted as a manual frontmatter status.
- **No overclaiming maturity badges**: no hand-authored labels claiming unverified runtime maturity (such as
  "working", "server-only" or "mock" status tags).
- **No `devkit-viewer` tab in this proposal**: viewer integration is deferred under `ADR-viewer-reduction`
  (`docs/decisions/2026-12/20261208-viewer-reduction.md:86-87`) until recurring demand exceeds CLI
  `--format markdown|json` output.
- **No reverse dependency from `devkit-docs` on `devkit-spec`**: `devkit-docs` stays workflow-neutral
  (`ARCH-04-1-ecosystem-boundaries`, `ARCH-05-2-components`); SDD-specific blockers and hygiene providers plug in via
  entry points.
- **No volatile-remark layer**: `devkit docs area --with-remarks`, `AREA_REMARK` lines and the `remarks=`/`drifted=`
  fields of `AREA_SUMMARY` are owned by `PROP-volatile-remarks-store`; this proposal neither reserves nor renders them.

### 3.4 Architecture & Package Impact

- **`.devkit/architecture.toml` (`lines 92-133`)**:
  - `devkit_docs`: add Stage 1 rollup use cases in `features/documents` or `features/evidence` (or a new `features/area`
    feature depending on `documents` and `evidence`); add Stage 2 ADR trace parser in `features/documents` and
    `devkit.docs.blockers` extension loader.
  - `devkit_spec`: implement `devkit.docs.blockers` provider inside an existing feature (`scope` or `proposals`) and
    any SDD-side hygiene checks in `features/governance`, keeping `devkit_docs` independent of `devkit_spec`.
- **Entry points (`packages/devkit-docs/pyproject.toml:19-39`, `packages/devkit-spec/pyproject.toml:21-54`)**:
  - Define `devkit.docs.blockers` consumption in `devkit-docs` and register `spec` provider in
    `packages/devkit-spec/pyproject.toml`.
  - Register a `devkit.hygiene` extension for `ADR_TRACE_PLANNED_STALE`.
- **Living Spec & ADR impact**:
  - Update `CAP-DOCS-document-lookup` (area rollup command and `devkit.docs.blockers` extension point),
    `CAP-DOCS-document-model` (ADR outcome-trace parsing), `CAP-DOCS-namespaces` (namespace scoping for `area`) and
    `CAP-GOV-spec-rules` (`ADR_TRACE_PLANNED_STALE` hygiene notice contract).

## 4. Lifecycle & Retirement Criteria

- **On Acceptance (`plan-accept`)**: recorded with `devkit spec proposal accept area-status-rollup-and-adr-traces --by
  user` (after Planning, or `--direct` on the base if eligible), handed off to a spec bundle on
  `dev-area-status-rollup-and-adr-traces`. The proposal is deleted on handoff and its PADRs become accepted ADRs in
  `docs/decisions/`.
- **On Rejection**: no worker runs and `status: rejected` is never written on the base. One base commit deletes this
  proposal while keeping any lasting rejection ADR, research materials and prerequisite dispositions, recording the
  user's decision and reason as a decision sentence in the commit message; any `plan-area-status-rollup-and-adr-traces`
  branch is discarded unmerged via `devkit worktree finish plan-area-status-rollup-and-adr-traces --discard`. A
  rejection leaves `PROP-volatile-remarks-store` with an unresolved prerequisite to dispose of in the same commit.
