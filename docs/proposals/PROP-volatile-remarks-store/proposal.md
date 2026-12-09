---
id: PROP-volatile-remarks-store
title: Decoupled Volatile Remarks with Drift Signals and Scrub/Batch Editing
summary: "Stores volatile remarks as atomic non-indexed files with code anchors, raises non-blocking drift, settled-target, promotion and closed-issue notices, and adds devkit docs remarks add/list/scrub/batch plus the area rollup's remark layer."
status: reviewing                     # draft | reviewing | accepted
created_at: 2026-12-09
target_area: capabilities/documents/
priority: medium                      # critical | high | medium | low
size: L                               # advisory estimate, gates nothing: S | M | L | XL (dependent waves)
depends_on: [SPEC-area-status-rollup-and-adr-traces]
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
    - docs/steering/glossary.md
  excludes:
    - packages/devkit-viewer/         # deferred per ADR-viewer-reduction until CLI --format markdown|json demand is validated
    - docs/decisions/                 # no retroactive edits to existing ADRs; only new ADRs on acceptance
    - docs/capabilities/              # non-document/governance capability areas are out of scope (only documents/ and governance/ are owned)
task_kind: feature                    # feature | bugfix: the spec follows sdd-spec-<task_kind>
decomposed_from: PROP-area-status-and-volatile-remarks
workflow: sdd-proposal
---

# [PROP-volatile-remarks-store] Decoupled Volatile Remarks with Drift Signals and Scrub/Batch Editing

This draft carries Stage 3 (decoupled atomic volatile remarks with virtual scrub editing) of the three-stage design
proposal of 2026-12-09, for owner review before Planning. The user decided in Backlog to split Stage 3 into its own
proposal; Stages 1 and 2 (computed area rollup, ADR outcome traces and blockers) are
`SPEC-area-status-rollup-and-adr-traces`, a prerequisite of this proposal because its `devkit docs area` command hosts
the remark layer. Every command flag, storage path, schema field, notice code and extension boundary below is open
until Planning settles requirements and records PADRs.

## 1. Background & Hypothesis

### 1.1 The distributed vs. centralized volatile-notes dilemma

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
    already hold 28 capabilities (`ls -1 docs/capabilities/delivery/CAP-*.md | wc -l`). Parallel `dev-*` branches
    editing one shared area status file cause recurring Git merge conflicts and `devkit spec scope collect`
    (`CAP-COLL-work-scope-registry`) overlap friction.
  - Restricting status-file edits to the base branch breaks atomic code-plus-caveat commits inside a PR or `dev-*`
    branch.
  - A hand-maintained area summary file inevitably duplicates durable status facts that drift out of sync with
    `CAP`/`ADR`/`PROP`/`SPEC` records and collides semantically with `FB` items carrying `severity: workaround`.

### 1.2 Core Hypothesis

Area status visibility and transient operational memory are separate concerns with different update frequencies and
conflict profiles. `SPEC-area-status-rollup-and-adr-traces` derives area status; this proposal adds the transient
memory:

- **Decoupled storage vs. edit topology for volatile remarks**: store each volatile remark as one small atomic file
  outside durable Living Spec documents (eliminating branch merge conflicts and keeping `CAP` diffs clean), anchor it
  to code/doc paths with a `verified_at` commit SHA for `git diff` blast-radius drift detection, and project an entire
  area's remarks into a **virtual single-file `scrub` edit buffer** for humans alongside a deterministic `batch` CLI
  for agents.

## 2. Technical Spike Questions

- **Q1 (Remark storage path, schema and index boundary; parent Q2)**: Where do atomic volatile remark files live (e.g.,
  `<docs-root>/remarks/<area>/<ulid>-<slug>.md` vs. `<docs-root>/_remarks/<area>/...`)? How do they stay outside
  `DocumentIndex` and Living Spec `Kind` (mirroring `docs/steering/` and `quick_references` in
  `packages/devkit-docs/src/devkit_docs/features/governance/usecases/document_reference.py:437-501`) while still
  receiving `RULE-document-reference` backtick-ID validation and alias autofix, and how do registered namespaces
  (`CAP-DOCS-namespaces`) scope them?
- **Q2 (Write-surface boundary in `devkit-docs`; parent Q3)**: `ADR-archive-moves-by-author`
  (`docs/decisions/2026-12/20261207-archive-moves-by-author.md:16,33,45`) keeps the Living Spec document registry
  (`CAP-DOCS-document-lookup`) read-only. Should remark write commands (`add`, `scrub`, `batch`) live in a separate
  feature inside `devkit-docs` (e.g., `devkit_docs.features.remarks`, strictly scoped to volatile remarks and never
  mutating Living Spec files) or in a sibling command group/package?
- **Q3 (Razor line vs. `FB`, `OPS`, `[partial]` and `.devkit/adaptive-dev.md`; parent Q4)**: What exact authoring rule
  keeps AI agents from misrouting items across volatile remark kinds (`caveat`, `unverified`, `diagnostic`,
  `boundary`) versus actionable `FB` (`severity: workaround`), formal `OPS`, lasting `CAP` `[partial]` rules and
  `adaptive-dev`'s `.devkit/adaptive-dev.md`? Specifically, should `FB` remain strictly for actionable defects and
  change requests (`ADR-dismiss-untriggered-feedback`), while volatile remarks hold non-actionable situational caveats
  and unverified blind spots—with an optional `tracked_by` link to an `FB` ID so closing the `FB` raises a remark
  hygiene notice?
- **Q4 (Virtual scrub buffer grammar and safe round-trip compilation; parent Q5)**: What delimiter and directive syntax
  (`[keep]`, `[resolve: <reason>]`, `[renew]`, `[promote]`, plus inline body edits) guarantees lossless round-trip
  compilation back to atomic remark files without corrupting files on partial, malformed or aborted edits? Under
  no-silent-data-loss rules, what should `[resolve: <reason>]` perform—file deletion with rationale emitted for the
  commit message, move to a local archive folder, or configurable retention?
- **Q5 (Blast-radius drift detection cost and shallow-clone fallback; parent Q6)**: How does
  `git diff <verified_at>..HEAD -- <anchors>` (or a content digest comparison fallback) scale across workspaces with
  50–300+ capabilities? What bounded timeout and partial-result sentinel should apply (mirroring
  `ADR-active-work-overlay`'s 5-second budget and `DOCS_ACTIVE_WORK_PARTIAL` at
  `docs/decisions/2026-12/20261207-active-work-overlay.md:60-62,81-83`), and how should drift checks degrade in shallow
  clones, missing commits or dirty working trees?

## 3. Proposed Design & Impact

### 3.1 Area rollup remark layer

Extend the `devkit docs area <AREA>` command that `SPEC-area-status-rollup-and-adr-traces` adds with the remark layer:

```text
devkit docs area <AREA>
  [--with-remarks]           # opt-in volatile remarks + drift state (Stage 3)
```

- `[AREA_SUMMARY: ...]` gains `remarks=<n|-> drifted=<n|->`.
- Optional `[AREA_REMARK: ...]` (Stage 3) lines when requested.
- A default invocation runs no Git drift check unless `--with-remarks` drift checks are requested.

### 3.2 Decoupled Volatile Remarks Store, Blast-Radius Drift & Virtual Scrub / Batch CLI

#### Atomic 1-item-1-file storage

Store each volatile remark as one small Markdown file outside the indexed Living Spec directories (candidate layout
under spike Q1: `<docs-root>/remarks/<area>/<ulid>-<slug>.md`), carrying no document `id:` so it never enters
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
  (bounded by a time budget with graceful fallback in shallow clones or missing commits, per Q5).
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

### 3.3 Explicit Non-Goals

- **No blind auto-deletion of remarks**: a target capability flipping status or an anchor file changing raises a
  non-blocking drift notice; remarks are resolved only by explicit human or agent action.
- **No `devkit-viewer` tab in this proposal**: viewer integration is deferred under `ADR-viewer-reduction`
  (`docs/decisions/2026-12/20261208-viewer-reduction.md:86-87`) until recurring demand exceeds CLI
  `--format markdown|json` output.
- **No reverse dependency from `devkit-docs` on `devkit-spec`**: `devkit-docs` stays workflow-neutral
  (`ARCH-04-1-ecosystem-boundaries`, `ARCH-05-2-components`); SDD-specific hygiene providers plug in via entry points.
- **No area rollup, trace parser or blockers**: the `devkit docs area` command, the ADR trace parser and
  `devkit.docs.blockers` are owned by `SPEC-area-status-rollup-and-adr-traces`; this proposal adds only the remark
  layer of `devkit docs area`.

### 3.4 Architecture & Package Impact

- **`.devkit/architecture.toml` (`lines 92-133`)**:
  - `devkit_docs`: add `features/remarks` (depending on `devkit_dist.features.project` and
    `devkit_docs.features.documents`) if Q2 places remarks inside `devkit-docs`, plus the edge from the area rollup
    feature to it.
  - `devkit_spec`: any SDD-side remark hygiene checks (such as `REMARK_ISSUE_CLOSED` against `FB` and `SPEC` status)
    in `features/governance`, keeping `devkit_docs` independent of `devkit_spec`.
- **Entry points (`packages/devkit-docs/pyproject.toml:19-39`, `packages/devkit-spec/pyproject.toml:21-54`)**:
  - Register `devkit.hygiene` extension(s) for the `REMARK_DRIFTED`, `REMARK_TARGET_SETTLED`,
    `REMARK_PROMOTION_CANDIDATE` and `REMARK_ISSUE_CLOSED` notices.
- **Living Spec & ADR impact**:
  - Update `CAP-DOCS-document-model` (non-indexed remark boundary), `CAP-DOCS-namespaces` (namespace scoping for
    remarks) and `CAP-GOV-spec-rules` (`RULE-document-reference` coverage of remark files and remark hygiene notice
    contracts).
  - Place the remark write surface in `CAP-DOCS-document-lookup` or a new capability, per Q2.
  - Evaluate partial supersession or refinement of `ADR-archive-moves-by-author` if Q2 adds the remark-only write
    surface under `devkit docs remarks` while preserving read-only Living Spec lookup.
  - Update `docs/steering/glossary.md` if Planning adopts "Volatile remark" as a formal ubiquitous term.
  - Keep the §3.2 distinction from `MS-living-spec-status-simplification` Non-goals explicit in the capability text.

## 4. Lifecycle & Retirement Criteria

- **On Acceptance (`plan-accept`)**: recorded with `devkit spec proposal accept volatile-remarks-store --by user` (after
  Planning, or `--direct` on the base if eligible), handed off to a spec bundle on `dev-volatile-remarks-store` once
  `SPEC-area-status-rollup-and-adr-traces` is resolved. The proposal is deleted on handoff and its PADRs become accepted
  ADRs in `docs/decisions/`.
- **On Rejection**: no worker runs and `status: rejected` is never written on the base. One base commit deletes this
  proposal while keeping any lasting rejection ADR, research materials and prerequisite dispositions, recording the
  user's decision and reason as a decision sentence in the commit message; any `plan-volatile-remarks-store` branch is
  discarded unmerged via `devkit worktree finish plan-volatile-remarks-store --discard`.
