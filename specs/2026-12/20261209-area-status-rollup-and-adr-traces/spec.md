---
id: SPEC-area-status-rollup-and-adr-traces
title: Computed Area Status Rollup and ADR Outcome Traces
summary: Adds a read-only computed `devkit docs area` rollup and an ADR Decision Outcome trace parser with a non-blocking stale-planned-trace hygiene notice.
status: in-progress
created: 2026-12-09
decomposed_from: PROP-area-status-and-volatile-remarks
related_capabilities:
  - CAP-DOCS-document-lookup
  - CAP-DOCS-document-model
related_usecases: []
workflow: sdd-spec-feature
---

# [SPEC-area-status-rollup-and-adr-traces] Computed Area Status Rollup and ADR Outcome Traces

## 1. Problem Statement & Motivation

Handed off from proposal PROP-area-status-rollup-and-adr-traces on 2026-12-09.
- **Preserved Materials**: `docs/materials/2026-12/20261209-area-status-rollup-and-adr-traces`
- Target Docs Blueprint: `PROP-area-status-rollup-and-adr-traces-target` (Living Spec targets for this plan and reconcile.md)

This spec carries Stages 1 (computed area rollup) and 2 (ADR outcome-trace parsing) of the three-stage design of
2026-12-09. Stage 3 (decoupled volatile remarks) is `PROP-volatile-remarks-store`, the blockers layer
`PROP-area-blockers-overlay` and the viewer view of the rollup `PROP-viewer-area-status-view`; all three depend on this
spec. The Living Spec changes are drafted in `target-docs.md`; the evidence behind every count below is
`MAT-area-status-rollup-and-adr-traces-evidence`. The direction is `ADR-area-rollup`.

### 1.1 Background & Hypothesis

#### 1.1.1 Fragmented area visibility across `devkit docs`

Answering "what is the live status of capability area X?" today needs several `devkit docs` queries joined by hand:

- `devkit docs` has seven read-only commands (`resolve`, `refs`, `list`, `search`, `evidence`, `show`, `supersession`;
  `packages/devkit-docs/src/devkit_docs/cli.py:25-38`); none assembles an area's capabilities, related Living Spec
  documents, decisions, operations guides, open work and blockers.
- `devkit docs show <CAP>` prints `[DOCUMENT_SHOW: ...]` and `[ACTIVE_WORK: ...]`
  (`packages/devkit-docs/src/devkit_docs/features/evidence/cli/show.py:120-145`) without `entrypoints`, rule-status
  counts or cited decisions unless every rule ID is passed.
- `devkit docs list --area <AREA>` (`packages/devkit-docs/src/devkit_docs/features/documents/cli/commands.py:214-350`)
  matches the frontmatter `area` only. ADR, ARCH, OPS, PROP and SPEC documents carry no `area` (0 of 136 ADRs), so
  `list --area` never shows the decisions or operations guides of an area; they relate to it only through references.
- `devkit docs evidence --area <AREA>` already prints per-area rule-status counts (`[EVIDENCE_AREA: ...]`,
  `packages/devkit-docs/src/devkit_docs/features/evidence/cli/commands.py:133-134`) and runs collection only for a
  selection with a scoped source, but reports no non-capability document, decision, active work or blocker.

#### 1.1.2 Unchecked ADR `Decision Outcome` restatement traces

`decision-writing` (source `packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/instructions/decision-writing.md:48-50`)
ends each restated clause with a trace such as ``→ `CAP-<AREA>-<slug>#<rule-slug>` (MUST)`` and names a restating
document that does not exist yet as plain text followed by `(planned)`, to be replaced once it exists. No code parses
these traces. In the 136 ADRs (133 accepted, 3 superseded), 56 clauses of 13 accepted ADRs still carry `(planned)`,
and every one names a capability that is already `active`; in 45 of them every named rule also resolves and is not
`[planned]`. Examples: ``→ CAP-DOCS-document-model `#archive-placement` (planned, MUST)`` in
`ADR-docs-root-archive-placement` and ``CAP-DOCS-contract-evidence (planned) rule "Strict validation" (MUST)`` in
`ADR-warning-contract-validation`.

#### 1.1.3 Core Hypothesis

1. **Derived area rollups**: area status can be computed on demand from the document index, rule status, reference
   edges and parsed outcome traces, with optional evidence and active-work layers, and no committed snapshot.
2. **Parsed outcome traces**: existing ADR traces can be parsed tolerantly and their stale `(planned)` markers
   reported as a non-blocking notice.

## 2. User Stories

- **US-1**: As an agent asking about one capability area, I want one `devkit docs area AREA` call that lists its
  capabilities with rule-status counts, its other documents, the accepted decisions and operations guides tied to it
  and, when asked, evidence counts and active work, so that I stop joining `list`, `evidence` and `refs` by hand.
- **US-2**: As a maintainer of decisions, I want a non-blocking hygiene notice for each Decision Outcome item whose
  `(planned)` or drafted-rule trace names something that has landed, with the replacement trace, so that stale markers
  are found without reading every ADR.

## 3. Non-Goals

1. **Scope Excluded**: committed status snapshots, hand-counted rollups, stored `impl_status` on ADRs and maturity
   badges; area status is always computed on demand.
2. **Scope Excluded**: rewriting existing ADR traces; stale traces are reported, not rewritten. The only existing-ADR
   edit is the partial-supersession pointer in `ADR-active-work-overlay` (written at handoff).
3. **Scope Excluded**: the volatile-remark layer (`--with-remarks`, `AREA_REMARK`, `remarks=`/`drifted=`;
   `PROP-volatile-remarks-store`), the blockers layer (`--blockers`, a `devkit.docs.blockers` group;
   `PROP-area-blockers-overlay`) and the viewer view (`PROP-viewer-area-status-view`); none is reserved or rendered.
4. **Scope Excluded**: `--format markdown`; `area` prints text and JSON only (`ARCH-08-1-agent-output`).
5. **Scope Excluded**: a dependency of devkit-docs on devkit-spec, a branch read in devkit-docs, a new entry-point
   group or a new feature dependency edge (`ARCH-05-2-components`,
   `CAP-DOCS-document-lookup#no-overlay-without-a-provider`).
6. **Scope Excluded**: a blocking gate; the rollup and the notice fail no commit or check.

## 4. Acceptance Criteria & Behavioral Contracts

Fixtures below use the fixture area `a` and plain fixture IDs (CAP-A-x, UC-a-u, ADR-d, OPS-o).

### [AC-01] Area rollup lines

- **Given** a workspace whose area `a` holds capability CAP-A-x (rules **First**, **Second** `[planned]` and
  **Third** `[partial]`, two `entrypoints`) and use case UC-a-u, an accepted ADR-d whose Decision Outcome traces
  CAP-A-x#first, and OPS-o listed in CAP-A-x's `related_operations`
- **When** `devkit docs area a` runs
- **Then** it exits `0` and prints, in order, `[AREA_SUMMARY: a caps=1 active=1 planned=0 rules=3 planned_rules=1
  partial_rules=1 docs=1 adrs=1 ops=1]`, `[AREA_CAP: CAP-A-x status=active rules=3 planned=1 partial=1 linked=-
  unlinked=- entrypoints=2 active_work=-]`, one `[AREA_DOC: UC-a-u kind=usecase status=active active_work=- path=...]`,
  one `[AREA_DECISION: ADR-d status=accepted traces=1 planned_traces=0 stale_traces=0 path=...]` and one
  `[AREA_OPS: OPS-o status=active path=...]`, and writes no file

### [AC-02] Exact, case-insensitive membership

- **Given** documents with `area: A` and `area: a-extra`
- **When** `devkit docs area a` runs
- **Then** the `area: A` documents are reported and no `a-extra` document is

### [AC-03] Unknown area

- **Given** no selected document, historical ones included, carries the area `zz`, and documents carry `a` and `b`
- **When** `devkit docs area zz` runs
- **Then** it exits `2` with `DOCS_AREA_UNKNOWN` on stderr, its `[FIX]` naming `a, b`, and nothing on stdout; an
  area only a historical document carries is known and prints a summary with `caps=0`

### [AC-04] Evidence opt-in

- **Given** the AC-01 workspace and a collection where one test counts for CAP-A-x#first
- **When** `devkit docs area a` runs, then `devkit docs area a --with-evidence`
- **Then** the first run starts no collection and prints `linked=- unlinked=-`; the second runs one collection and
  prints `linked=1 unlinked=0` (the planned and partial rules counted only as planned and partial)

### [AC-05] Related decisions from edges and parsed traces

- **Given** an accepted ADR referencing CAP-A-x in backticks with no trace, an accepted ADR whose only trace writes
  CAP-A-x unbackticked with `(planned)` and a rule title of an existing rule, and a superseded ADR referencing
  CAP-A-x
- **When** `devkit docs area a` runs
- **Then** the first prints `traces=0`, the second `traces=1 planned_traces=0 stale_traces=1`, and the superseded ADR
  is not printed

### [AC-06] Related operations guides

- **Given** OPS-o listed in an area document's `related_operations`, OPS-p referencing CAP-A-x in its body and OPS-q
  related to neither
- **When** `devkit docs area a` runs
- **Then** `AREA_OPS` lines name OPS-o and OPS-p, by ID, and not OPS-q

### [AC-07] Active work opt-in

- **Given** an active-work provider attaching SPEC-b to CAP-A-x
- **When** `devkit docs area a` runs, then `devkit docs area a --active-work`
- **Then** the first calls no provider and prints `active_work=-`; the second prints `active_work=SPEC-b`; a provider
  that fails adds `DOCS_OVERLAY_FAILED` (exit `0`, `1` under `--strict`), and skipped sources add
  `DOCS_ACTIVE_WORK_PARTIAL` (exit `0` also under `--strict`)

### [AC-08] JSON output

- **Given** the AC-01 workspace
- **When** `devkit docs area a --format json` runs
- **Then** stdout is one object with exactly the keys `area`, `summary`, `capabilities`, `documents`, `decisions`,
  `operations` and `notices`; `linked`, `unlinked` and `active_work` are `null` without their options

### [AC-09] Namespace selection

- **Given** a registered namespace `pkg` whose docs root holds an area-`a` capability CAP-A-p
- **When** `devkit docs area a --namespace global` runs, then `--all-namespaces`, then both options together
- **Then** the first leaves CAP-A-p out, the second reports it, and the third exits `2` with `ARGUMENT_INVALID`

### [AC-10] Outcome trace parsing

- **Given** a decision whose Decision Outcome items use the five trace shapes (backticked `ID#slug`; an ID with
  backticked `#slug` fragments; `rule "<title>"` / `rules "<a>" and "<b>"`; `the **<name>** draft(s)`; an ID with
  section text), `(planned)` and `(planned, MUST)` markers, a prose arrow and an arrow outside Decision Outcome
- **When** `outcome_traces(text)` reads it
- **Then** each traced item yields its targets, fragments, titles, drafted names, section text, keyword and planned
  flag; the prose arrow, the arrow outside Decision Outcome and arrows in fenced code yield no trace

### [AC-11] Trace state

- **Given** traces against an index
- **When** `trace_state` computes them
- **Then** an unmarked trace is `restated`; a marked or drafted trace is `stale` when every rule it names resolves to
  a rule that is not planned, or, naming no rule, when its document exists, is current and is not `status: planned`;
  otherwise `planned` (a rule title matching no rule, a `[planned]` rule, a planned capability, a missing document,
  a `RULE-*` target)

### [AC-12] Stale trace hygiene notice

- **Given** an accepted ADR with one stale and one planned Decision Outcome item and a superseded ADR with a stale
  item
- **When** a whole-workspace `devkit rules check -p hygiene` runs
- **Then** exactly one `DOCS_ADR_TRACE_PLANNED_STALE` notice is printed, targeting the accepted ADR's item line, its
  `[FIX]` naming the backticked replacement trace, and the exit code is `0` also under `--strict`

## 5. Carried Proposal Notes

### 5.1 Technical spike (Q1, answered in Planning)

ADR arrows take five shapes (fully backticked `ID#slug` 143, unbackticked ID with a backticked `#slug` 14, ID with
`rule "<title>"` 39, backticked ID with a section or no fragment 235, plain ID 6). Eight arrows in Decision Outcome are
prose. The notice fires on 46 of the 56 planned clauses and spares the 10 whose rule title names no existing rule; a
purely document-level check would fire on all 56.

### 5.2 Planning decisions kept

Rollup in the `evidence` feature with no new edge; exact area match; decisions and guides related through edges and
parsed traces, superseded ADRs left out; firm-grade staleness; `[FIX]` with the backticked replacement trace;
owner-prefixed code `DOCS_ADR_TRACE_PLANNED_STALE` (`NOTICE`); existing stale traces stay; text and JSON only;
`area --active-work` supersedes clause 5 of `ADR-active-work-overlay` in part; no `retired=` count; draft-cited
traces read as planned until the named rule exists and is not planned.

## 6. Source feedback

- `FB-arch-hook-row-omits-hygiene-providers` (repo): out of scope here; stays open.
- `FB-decision-trace-for-drafted-rule-unspecified` (repo): the parser reads the draft-cited form; the instruction
  change it suggests is outside this spec's write scope; stays open.
