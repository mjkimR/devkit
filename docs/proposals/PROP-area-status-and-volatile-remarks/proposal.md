---
id: PROP-area-status-and-volatile-remarks
title: Area Status Rollup, ADR Outcome Traces and Decoupled Volatile Remarks
summary: "Adds computed area status rollups, parsed ADR outcome traces with workflow-neutral blockers, and decoupled atomic volatile remarks with virtual bulk-scrub editing and code-anchored drift signals."
status: draft                         # draft | reviewing | accepted
created_at: 2026-12-09
target_area: capabilities/documents/
priority: medium                      # critical | high | medium | low
size: L                               # advisory estimate, gates nothing: S | M | L | XL (dependent waves)
planning_effort: high                 # low | medium | high (hint for Planning)
dev_effort: high                      # low | medium | high (hint for Development)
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
workflow: sdd-proposal
---

# [PROP-area-status-and-volatile-remarks] Area Status Rollup, ADR Outcome Traces and Decoupled Volatile Remarks

This draft captures a three-stage design proposal (2026-12-09) for owner review before Planning. Every command flag,
storage path, schema field, notice code and extension boundary below is open until Planning settles requirements and
records PADRs. Stages 1 (computed area rollup), 2 (ADR outcome-trace parsing and workflow-neutral blockers) and 3
(decoupled atomic volatile remarks with virtual scrub editing) have independent verification surfaces and rollback
boundaries; Backlog may keep them as one three-wave proposal (`size: L`) or decompose them into three child proposals
under a new theme milestone without touching `MS-living-spec-status-simplification` (see Q1).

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

- `docs/decisions/2026-12/20261207-docs-root-archive-placement.md:7` is `status: accepted`, yet lines `37-47` still
  carry plain-text `(planned)` on ten clauses even though `docs/capabilities/documents/CAP-DOCS-document-model.md`
  already restates the archive placement rules (`lines 123, 165, 276, 312`).
- `docs/decisions/2026-12/20261207-warning-contract-validation.md:8` is `status: accepted`, yet lines `59-77` still
  carry plain-text `CAP-DOCS-contract-evidence (planned)` on clauses 2–7 even though
  `docs/capabilities/documents/CAP-DOCS-contract-evidence.md` is `status: active` and defines those rules
  (`lines 78-160`).

### 1.3 The distributed vs. centralized volatile-notes dilemma

Teams and agents routinely discover transient, situational facts that do not fit any durable SDD document:
unverified host/environment blind spots ("not tested on Windows or host X"), temporary operational caveats, diagnostic
hints and short-lived cross-cutting warnings. Both naive storage models fail under devkit's workflow invariants:

- **Pure distributed storage** leaves an un-routable SDD residual and creates high human scrub friction:
  - `ADR-dismiss-untriggered-feedback` (`docs/decisions/2026-12/20261204-dismiss-untriggered-feedback.md:43-46`)
    dismisses deferred or unreproduced `FB` items so open feedback stays strictly actionable.
  - `ADR-rule-markers` (`docs/decisions/2026-12/20261204-rule-markers.md:85-87`) restricts `[partial]` to lasting
    limitations stated inside a capability rule, not transient verification blind spots.
  - Because SDD has no home for mutable situational notes, `devkit-adaptive` introduced `.devkit/adaptive-dev.md`
    (`docs/capabilities/delivery/CAP-DLV-adaptive-development.md:127,367`; `docs/steering/glossary.md:60`) to carry
    mutable current context, run/check evidence and uncertainty—an escape hatch unavailable in SDD workspaces.
  - Distributing caveats inside individual `CAP` or `OPS` files pollutes durable contract diffs and forces a human
    doing a periodic status scrub to open and edit dozens of files across an area.
- **Pure centralized storage** (such as one committed `docs/status/<area>.md` file per area) fails under parallel SDD
  delivery:
  - `.devkit/config.toml:52` sets `[tool.spec] worktree = "required"` (and `CAP-DLV-project-policy` line 76 requires
    isolated task worktrees in `local-orchestrated` mode). Hot capability areas such as `docs/capabilities/delivery/`
    already hold 27 capabilities (`ls -1 docs/capabilities/delivery/CAP-*.md | wc -l`). Parallel `dev-*` branches
    editing one shared area status file cause recurring Git merge conflicts and `devkit spec scope collect`
    (`CAP-COLL-work-scope-registry`) overlap friction.
  - Restricting status-file edits to the base branch breaks atomic code-plus-caveat commits inside a PR or `dev-*`
    branch.
  - A hand-maintained area summary file inevitably duplicates durable status facts that drift out of sync with
    `CAP`/`ADR`/`PROP`/`SPEC` records and collides semantically with `FB` items carrying `severity: workaround`.

### 1.4 Core Hypothesis

Area status visibility and transient operational memory are separate concerns with different update frequencies and
conflict profiles. Combining three mechanisms solves both without weakening Living Spec invariants:

1. **100% derived area rollups (`devkit docs area`)**: compute area status on demand from indexed Living Spec
   documents, entrypoints, optional contract evidence, active-work overlays and optional blocker/remark layers—zero
   committed duplicate summary snapshots.
2. **Parsed ADR `→` outcome traces and workflow-neutral blockers**: parse existing `Decision Outcome` restatement
   traces directly from ADRs (no stored implementation-status frontmatter) and surface open blockers through a
   workflow-neutral `devkit.docs.blockers` entry point implemented by `devkit-spec`.
3. **Decoupled storage vs. edit topology for volatile remarks**: store each volatile remark as one small atomic file
   outside durable Living Spec documents (eliminating branch merge conflicts and keeping `CAP` diffs clean), anchor it
   to code/doc paths with a `verified_at` commit SHA for `git diff` blast-radius drift detection, and project an entire
   area's remarks into a **virtual single-file `scrub` edit buffer** for humans alongside a deterministic `batch` CLI
   for agents.

## 2. Technical Spike Questions

- **Q1 (Scope bundling vs. milestone decomposition)**: Should Stages 1, 2 and 3 ship as one multi-wave spec (`size: L`)
  or decompose in Backlog into three independently verifiable child proposals (Stage 1 area rollup, Stage 2 ADR traces
  and blockers, Stage 3 volatile remarks and scrub CLI) under a new theme milestone, leaving
  `MS-living-spec-status-simplification` untouched?
- **Q2 (Remark storage path, schema and index boundary)**: Where do atomic volatile remark files live (e.g.,
  `<docs-root>/remarks/<area>/<ulid>-<slug>.md` vs. `<docs-root>/_remarks/<area>/...`)? How do they stay outside
  `DocumentIndex` and Living Spec `Kind` (mirroring `docs/steering/` and `quick_references` in
  `packages/devkit-docs/src/devkit_docs/features/governance/usecases/document_reference.py:437-501`) while still
  receiving `RULE-document-reference` backtick-ID validation and alias autofix, and how do registered namespaces
  (`CAP-DOCS-namespaces`) scope them?
- **Q3 (Write-surface boundary in `devkit-docs`)**: `ADR-archive-moves-by-author`
  (`docs/decisions/2026-12/20261207-archive-moves-by-author.md:16,33,45`) keeps the Living Spec document registry
  (`CAP-DOCS-document-lookup`) read-only. Should remark write commands (`add`, `scrub`, `batch`) live in a separate
  feature inside `devkit-docs` (e.g., `devkit_docs.features.remarks`, strictly scoped to volatile remarks and never
  mutating Living Spec files) or in a sibling command group/package?
- **Q4 (Razor line vs. `FB`, `OPS`, `[partial]` and `.devkit/adaptive-dev.md`)**: What exact authoring rule keeps AI
  agents from misrouting items across volatile remark kinds (`caveat`, `unverified`, `diagnostic`, `boundary`) versus
  actionable `FB` (`severity: workaround`), formal `OPS`, lasting `CAP` `[partial]` rules and `adaptive-dev`'s
  `.devkit/adaptive-dev.md`? Specifically, should `FB` remain strictly for actionable defects and change requests
  (`ADR-dismiss-untriggered-feedback`), while volatile remarks hold non-actionable situational caveats and unverified
  blind spots—with an optional `tracked_by` link to an `FB` ID so closing the `FB` raises a remark hygiene notice?
- **Q5 (Virtual scrub buffer grammar and safe round-trip compilation)**: What delimiter and directive syntax
  (`[keep]`, `[resolve: <reason>]`, `[renew]`, `[promote]`, plus inline body edits) guarantees lossless round-trip
  compilation back to atomic remark files without corrupting files on partial, malformed or aborted edits? Under
  no-silent-data-loss rules, what should `[resolve: <reason>]` perform—file deletion with rationale emitted for the
  commit message, move to a local archive folder, or configurable retention?
- **Q6 (Blast-radius drift detection cost and shallow-clone fallback)**: How does
  `git diff <verified_at>..HEAD -- <anchors>` (or a content digest comparison fallback) scale across workspaces with
  50–300+ capabilities? What bounded timeout and partial-result sentinel should apply (mirroring
  `ADR-active-work-overlay`'s 5-second budget and `DOCS_ACTIVE_WORK_PARTIAL` at
  `docs/decisions/2026-12/20261207-active-work-overlay.md:60-62,81-83`), and how should drift checks degrade in shallow
  clones, missing commits or dirty working trees?
- **Q7 (ADR `→` trace grammar and false-positive tolerance)**: How strictly should the `Decision Outcome` `→` parser
  handle the 136 existing ADRs (varied prose formatting, multi-clause outcomes, legacy ADRs written before
  `decision-writing` traces, multiple traces per clause as in
  `docs/decisions/2026-12/20261207-docs-root-archive-placement.md:43`) so `ADR_TRACE_PLANNED_STALE` stays high-signal
  and non-blocking?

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
  [--with-remarks]           # opt-in volatile remarks + drift state (Stage 3)
  [--namespace <name> | --all-namespaces]
  [--format text|json|markdown]
```

**Sentinel and output sketch (`--format text`, default):**

- `[AREA_SUMMARY: <area> caps=<n> active=<n> planned=<n> retired=<n> rules=<n> planned_rules=<n> partial_rules=<n> adrs=<n> ops=<n> blockers=<n|-> remarks=<n|-> drifted=<n|->]`
- `[AREA_CAP: <CAP ID> status=<status> rules=<n> planned=<n> partial=<n> linked=<n|-> unlinked=<n|-> entrypoints=<n> active_work=<ids|->]`
- `[AREA_DOC: <DOC ID> kind=<usecase|ux|architecture|design|domain|operations> status=<status> path=<path>]`
- `[AREA_DECISION: <ADR ID> status=<status> traces=<n> planned_traces=<n> path=<path>]`
- Optional `[AREA_BLOCKER: ...]` (Stage 2) and `[AREA_REMARK: ...]` (Stage 3) lines when requested.
- `--format json` emits one structured JSON object (`ARCH-08-1-agent-output`) containing the same computed sections and
  `notices`.
- `--format markdown` renders a clean read-only Markdown report to stdout for human inspection or pasting into reviews
  without writing a committed snapshot file.

Default invocation runs purely on the indexed documents in milliseconds (no pytest invocation and no Git branch scan
unless `--with-evidence`, `--active-work` or `--with-remarks` drift checks are requested).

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

### 3.3 Stage 3: Decoupled Volatile Remarks Store, Blast-Radius Drift & Virtual Scrub / Batch CLI

#### Atomic 1-item-1-file storage

Store each volatile remark as one small Markdown file outside the indexed Living Spec directories (candidate layout
under spike Q2: `<docs-root>/remarks/<area>/<ulid>-<slug>.md`), carrying no document `id:` so it never enters
`DocumentIndex` or Living Spec `Kind`:

```yaml
---
targets:
  - CAP-DOCS-contract-evidence#validation-at-collection
kind: unverified                      # caveat | unverified | diagnostic | boundary
anchors:
  - packages/devkit-docs/src/devkit_docs/adapters/pytest_plugin.py
verified_at: 4a1b2c3d4e5f             # commit SHA when remark was last verified against anchors
valid_while: "pytest-xdist worker warning deduplication is not implemented"  # optional condition
tracked_by: null                      # optional FB-<slug> or PROP-<slug> ID (validated by RULE-document-reference)
renewals: 0                           # incremented on explicit [renew]; surfaces promotion candidates
---
Under pytest-xdist, each worker emits its own `ContractMarkerWarning` copy; behavior on Windows runners has not been
verified yet.
```

Because each remark is its own ULID-prefixed file, parallel `dev-*` worktrees adding or updating remarks in hot areas
such as `docs/capabilities/delivery/` touch disjoint files, preventing Git merge conflicts and keeping durable `CAP`
and `OPS` diffs free of transient notes.

**Distinction from `MS-living-spec-status-simplification` Non-goals:**
`MS-living-spec-status-simplification` (`docs/roadmap/MS-living-spec-status-simplification.md:69-70`) excludes
"storing test-run results or per-rule verification SHAs in the repository." A volatile remark's `verified_at` SHA is
neither a test-run artifact nor a verification badge on a capability rule; it is solely a code-change drift baseline
on an ephemeral remark outside durable Living Spec files so tooling can ask whether anchored files changed since the
remark was written.

#### Blast-radius drift detection & non-blocking hygiene notices

When evaluating remarks (`devkit docs remarks list`, `devkit docs area --with-remarks`, or `devkit rules check -p hygiene`),
compute deterministic, non-blocking signals without ever silently mutating or deleting files:

- `REMARK_DRIFTED`: `git diff --quiet <verified_at>..HEAD -- <anchors>` detects changes to at least one anchored path
  (bounded by a time budget with graceful fallback in shallow clones or missing commits, per Q6).
- `REMARK_TARGET_SETTLED`: a remark's target capability/rule changed status (e.g., `planned` → `active` or `retired`),
  prompting human/agent review instead of blind deletion.
- `REMARK_PROMOTION_CANDIDATE`: `renewals` exceeds a configured threshold (e.g., `>= 3`), suggesting the caveat is
  lasting and should be promoted into a capability rule (`[partial]`), `OPS` document or `FB`.
- `REMARK_ISSUE_CLOSED`: optional `tracked_by` references a terminal `FB` (`resolved`, `promoted`, `dismissed`,
  `forwarded`) or completed `SPEC`, signaling the remark likely needs confirmation or resolution.

#### Decoupled edit topology: human `scrub` buffer & agent `batch` CLI

```text
devkit docs remarks add --area <AREA> --kind <kind> --target <ID>... --anchor <path>... [--tracked-by <ID>] [--body <text>]
devkit docs remarks list [--area <AREA>] [--drifted] [--kind <kind>] [--format text|json]
devkit docs remarks scrub <AREA> [--drifted] [--editor <cmd>] [--dry-run]
devkit docs remarks batch --input <file|-> [--dry-run] [--format text|json]
```

- **Human bulk review (`scrub`)**: compiles all matching atomic files for `<AREA>` into one temporary virtual Markdown
  buffer opened in `$VISUAL` / `$EDITOR`, showing each remark's metadata, drift diff summary and action directive. On
  editor close, the compiler validates the buffer strictly before touching any file and compiles edits back atomically
  to the underlying per-item files:

```markdown
<!-- REMARK 01JFA8X2K9M0-xdist-windows-unverified (DRIFTED: 1 anchor changed since 4a1b2c3d) -->
<!-- targets: CAP-DOCS-contract-evidence#validation-at-collection | kind: unverified | renewals: 1 -->
<!-- action: [keep] | [renew] | [resolve: <reason>] | [promote: CAP|OPS|FB] -->
[renew]
Under pytest-xdist, each worker emits its own `ContractMarkerWarning` copy; behavior on Windows runners has not been
verified yet.
```

- **Agent deterministic updates (`batch`)**: accepts structured JSON operations (`add`, `renew`, `update`, `resolve`)
  so AI agents never depend on interactive editors and receive structured per-item sentinels (`[REMARK_UPDATED: ...]`,
  `[REMARK_RESOLVED: ...]`) plus advisory errors on invalid targets or anchors.

### 3.4 Explicit Non-Goals

- **No committed duplicate status snapshots**: no generated `docs/status/<area>.md` files committed to Git; area
  rollups are always computed on demand.
- **No hand-counted rollups**: no manually maintained capability/rule/ADR counters in Markdown frontmatter or bodies.
- **No stored `impl_status` on ADRs**: ADR implementation state is derived from parsed `→` traces against
  `DocumentIndex`, never persisted as a manual frontmatter status.
- **No overclaiming maturity badges**: no hand-authored labels claiming unverified runtime maturity (such as
  "working", "server-only" or "mock" status tags).
- **No blind auto-deletion of remarks**: a target capability flipping status or an anchor file changing raises a
  non-blocking drift notice; remarks are resolved only by explicit human or agent action.
- **No `devkit-viewer` tab in this proposal**: viewer integration is deferred under `ADR-viewer-reduction`
  (`docs/decisions/2026-12/20261208-viewer-reduction.md:86-87`) until recurring demand exceeds CLI
  `--format markdown|json` output.
- **No reverse dependency from `devkit-docs` on `devkit-spec`**: `devkit-docs` stays workflow-neutral
  (`ARCH-04-1-ecosystem-boundaries`, `ARCH-05-2-components`); SDD-specific blockers and hygiene providers plug in via
  entry points.

### 3.5 Architecture & Package Impact

- **`.devkit/architecture.toml` (`lines 92-133`)**:
  - `devkit_docs`: add Stage 1 rollup use cases in `features/documents` or `features/evidence` (or a new `features/area`
    feature depending on `documents` and `evidence`); add Stage 2 ADR trace parser in `features/documents` and
    `devkit.docs.blockers` extension loader; add Stage 3 `features/remarks` (depending on `devkit_dist.features.project`
    and `devkit_docs.features.documents`) if Q3 places remarks inside `devkit-docs`.
  - `devkit_spec`: implement `devkit.docs.blockers` provider inside an existing feature (`scope` or `proposals`) and
    any SDD-side hygiene checks in `features/governance`, keeping `devkit_docs` independent of `devkit_spec`.
- **Entry points (`packages/devkit-docs/pyproject.toml:19-39`, `packages/devkit-spec/pyproject.toml:21-54`)**:
  - Define `devkit.docs.blockers` consumption in `devkit-docs` and register `spec` provider in
    `packages/devkit-spec/pyproject.toml`.
  - Register `devkit.hygiene` extension(s) for `ADR_TRACE_PLANNED_STALE` and remark drift/promotion/closed-issue
    notices.
- **Living Spec & ADR impact**:
  - Update `CAP-DOCS-document-lookup` (area rollup command and `devkit.docs.blockers` extension point),
    `CAP-DOCS-document-model` (ADR outcome-trace parsing and non-indexed remark boundary), `CAP-DOCS-namespaces`
    (namespace scoping for `area` and remarks) and `CAP-GOV-spec-rules` (`RULE-document-reference` coverage of remark
    files and hygiene notice contracts).
  - Evaluate partial supersession or refinement of `ADR-archive-moves-by-author` if Q3 adds the remark-only write
    surface under `devkit docs remarks` while preserving read-only Living Spec lookup.
  - Update `docs/steering/glossary.md` if Planning adopts "Volatile remark" as a formal ubiquitous term.

## 4. Lifecycle & Retirement Criteria

- **On Acceptance (`plan-accept`)**: recorded with `devkit spec proposal accept area-status-and-volatile-remarks --by user`
  (after Planning, or `--direct` on the base if eligible), handed off to a spec bundle on `dev-area-status-and-volatile-remarks`
  (or decomposed into child proposals if Backlog splits Stages 1–3 per Q1). The proposal is deleted on handoff and its
  PADRs become accepted ADRs in `docs/decisions/`.
- **On Rejection**: no worker runs and `status: rejected` is never written on the base. One base commit deletes this
  proposal while keeping any lasting rejection ADR, research materials and prerequisite dispositions, recording the
  user's decision and reason as a decision sentence in the commit message; any `plan-area-status-and-volatile-remarks`
  branch is discarded unmerged via `devkit worktree finish plan-area-status-and-volatile-remarks --discard`.

