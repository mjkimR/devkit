---
id: PROP-area-status-rollup-and-adr-traces
title: Computed Area Status Rollup and ADR Outcome Traces
summary: "Adds a read-only computed `devkit docs area` rollup and an ADR Decision Outcome trace parser with a non-blocking stale-planned-trace hygiene notice."
status: reviewing                     # draft | reviewing | accepted
created_at: 2026-12-09
target_area: capabilities/documents/
priority: medium                      # critical | high | medium | low
size: M                               # advisory estimate, gates nothing: S | M | L | XL (dependent waves)
planning_effort: medium               # low | medium | high (hint for Planning)
dev_effort: medium                    # low | medium | high (hint for Development)
boundaries:
  owns:
    - capabilities/documents/
    - capabilities/governance/
    - architecture/ARCH-05-2-components.md
    - decisions/2026-12/20261207-active-work-overlay.md   # the partial-supersession pointer line only
    - packages/devkit-docs/src/devkit_docs/
    - packages/devkit-docs/tests/
    - packages/devkit-docs/README.md
    - packages/devkit-docs/pyproject.toml
    - .devkit/architecture.toml
  excludes:
    - packages/devkit-viewer/         # the viewer area-status view is PROP-viewer-area-status-view
task_kind: feature                    # feature | bugfix: the spec follows sdd-spec-<task_kind>
decomposed_from: PROP-area-status-and-volatile-remarks
workflow: sdd-proposal
---

# [PROP-area-status-rollup-and-adr-traces] Computed Area Status Rollup and ADR Outcome Traces

This proposal carries Stages 1 (computed area rollup) and 2 (ADR outcome-trace parsing) of the three-stage design
proposal of 2026-12-09. The user decided in Backlog to split Stage 3 (decoupled volatile remarks) into its own
proposal, `PROP-volatile-remarks-store`, which depends on this one. In Planning the user deferred the blockers layer
to `PROP-area-blockers-overlay` and the viewer view of the rollup to `PROP-viewer-area-status-view`, both follow-up
drafts that depend on this one. The Living Spec changes are
drafted in `target-docs.md`; the evidence behind every count below is
`MAT-area-status-rollup-and-adr-traces-evidence` in `materials/`.

## 1. Background & Hypothesis

### 1.1 Fragmented area visibility across `devkit docs`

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

### 1.2 Unchecked ADR `Decision Outcome` restatement traces

`decision-writing` (source `packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/instructions/decision-writing.md:48-50`)
ends each restated clause with a trace such as ``→ `CAP-<AREA>-<slug>#<rule-slug>` (MUST)`` and names a restating
document that does not exist yet as plain text followed by `(planned)`, to be replaced once it exists. No code parses
these traces. In the 136 ADRs (133 accepted, 3 superseded), 56 clauses of 13 accepted ADRs still carry `(planned)`,
and every one names a capability that is already `active`; in 45 of them every named rule also resolves and is not
`[planned]`. Examples: ``→ CAP-DOCS-document-model `#archive-placement` (planned, MUST)`` in
`ADR-docs-root-archive-placement` and ``CAP-DOCS-contract-evidence (planned) rule "Strict validation" (MUST)`` in
`ADR-warning-contract-validation`.

### 1.3 Core Hypothesis

1. **Derived area rollups**: area status can be computed on demand from the document index, rule status, reference
   edges and parsed outcome traces, with optional evidence and active-work layers, and no committed snapshot.
2. **Parsed outcome traces**: existing ADR traces can be parsed tolerantly and their stale `(planned)` markers
   reported as a non-blocking notice.

## 2. Technical Spike Questions

- **Q1 (trace grammar and false positives)**, answered: ADR arrows take five shapes (fully backticked `ID#slug` 143,
  unbackticked ID with a backticked `#slug` 14, ID with `rule "<title>"` 39, backticked ID with a section or no
  fragment 235, plain ID 6), with up to several targets per clause and `(planned)` or `(planned, <KEYWORD>)`. Eight
  arrows in Decision Outcome are prose ("Host → lead → child"). The parser accepts every shape but counts a trace only
  when an ID-shaped token follows `→`. The notice fires on a clause naming rules only when every rule it names
  resolves, by slug or by bold rule name, to a rule that is not planned (45 of 56), and on a clause naming only a
  document when that document exists and is not planned (1 of 56); it fires on 46 and spares the 10 clauses whose rule
  title names no existing rule. A purely document-level check would fire on all 56.

## 3. Proposed Design & Impact

### 3.1 Stage 1: Computed Area Rollup CLI

A read-only `devkit docs area <AREA>` computes one view of a capability area from the document index on each call and
writes nothing. Options: `--with-evidence` (linked and unlinked rule counts from the evidence sources; no source runs
without it), `--active-work` (the `devkit.docs.active_work` overlay on the area's documents),
`--namespace NAME | --all-namespaces` and `--format text|json`.

Text output (`ARCH-08-1-agent-output`), one sentinel per line:

- `[AREA_SUMMARY: <area> caps=<n> active=<n> planned=<n> rules=<n> planned_rules=<n> partial_rules=<n> docs=<n> adrs=<n> ops=<n>]`
- `[AREA_CAP: <CAP ID> status=<status> rules=<n> planned=<n> partial=<n> linked=<n|-> unlinked=<n|-> entrypoints=<n> active_work=<ids|->]`
- `[AREA_DOC: <ID> kind=<kind> status=<status> active_work=<ids|-> path=<path>]` for the area's other documents (use case, UX,
  design, domain).
- `[AREA_DECISION: <ADR ID> status=<status> traces=<n> planned_traces=<n> stale_traces=<n> path=<path>]`, counting only
  the decision's traces into the area.
- `[AREA_OPS: <OPS ID> status=<status> path=<path>]`

`--format json` prints one object with the same sections and `notices`. The exact field set is drafted in
`target-docs.md`.

### 3.2 Stage 2: ADR Outcome Trace Parser

A pure parser in `devkit_docs.features.documents` reads the Decision Outcome list items of each decision and returns,
per clause, its targets (document ID, optional rule slug, section text or quoted rule titles), its RFC 2119 keyword
when present and whether it is marked `(planned)`. ADR frontmatter is unchanged; a trace's effective state is computed
from the index: `restated` (an unmarked trace to an existing document or rule), `planned` (marked `(planned)` or citing
a drafted rule by name, and its target not yet present or still planned) or `stale` (marked or draft-cited, and every
rule it names resolves to a rule that is not planned or, when it names no rule, the document it names exists and is
not planned).

A `devkit.hygiene` extension registered by devkit-docs reports one `DOCS_ADR_TRACE_PLANNED_STALE` notice per stale
clause of an accepted ADR in a whole-workspace `devkit rules check -p hygiene`, its `[FIX]` naming the backticked trace
that replaces the marker. It never changes the exit code beyond what the hygiene phase already allows.

### 3.3 Explicit Non-Goals

- **No committed status snapshots** and **no hand-counted rollups**: area status is always computed on demand.
- **No stored `impl_status` on ADRs** and **no rewrite of existing ADR traces**: stale traces are reported, not
  rewritten; the only existing-ADR edit is the partial-supersession pointer in `ADR-active-work-overlay`.
- **No maturity badges**: no hand-authored labels claiming unverified runtime maturity.
- **No `devkit-viewer` view**: the viewer area-status view consuming `devkit docs area --format json` is the
  follow-up draft `PROP-viewer-area-status-view`.
- **No blockers layer**: `area --blockers` and a `devkit.docs.blockers` entry-point group are the follow-up draft
  `PROP-area-blockers-overlay`; this proposal changes no architecture document or delivery capability for them.
- **No reverse dependency from devkit-docs on devkit-spec** (`ARCH-04-1-ecosystem-boundaries`, `ARCH-05-2-components`).
- **No volatile-remark layer**: `devkit docs area --with-remarks`, `AREA_REMARK` lines and the `remarks=`/`drifted=`
  fields of `AREA_SUMMARY` are owned by `PROP-volatile-remarks-store`; this proposal neither reserves nor renders them.
- **No blocking gate**: the rollup and the trace notice fail no commit or check; `area` exits non-zero only
  for an input error, and a failed provider is a warning under the existing `--strict` convention.

### 3.4 Architecture & Package Impact

- **devkit-docs**: the trace parser in `features/documents`; the rollup use case and CLI in
  `features/evidence`, which already depends on `documents` and `governance` and owns rule status, so no
  `feature_dependencies` edge is added; the hygiene extension in `features/governance`.
- **devkit-spec**: unchanged.
- **Entry points**: `devkit.hygiene` (`docs-adr-traces`) in `packages/devkit-docs/pyproject.toml`.
- **Architecture**: `ARCH-05-2-components` names `devkit docs area --active-work` among the commands active work
  reaches; no new entry-point group.

### 3.5 Planning decisions

1. **Rollup in the evidence feature**: rule status lives in `devkit_docs.features.evidence`, which depends on
   `documents`; placing the rollup there avoids a new feature and edge (`.devkit/architecture.toml:97-116`).
2. **Exact area match**: `area` selects documents whose frontmatter `area` equals the argument (case-insensitive), not
   the substring match of `list --area`; an unknown area fails with `DOCS_AREA_UNKNOWN` and lists the known areas.
3. **Related decisions and guides from edges**: an ADR relates to the area when a reference edge or a parsed outcome
   trace targets an area document or one of its rules; an OPS document when an area document lists it in
   `related_operations` or it references an area document. Superseded ADRs are left out. Parsed traces matter because
   an unbackticked ID is no reference edge (moonshot design A, adopted).
4. **Staleness**: a planned clause naming rules is stale only when every named rule resolves and is not planned
   (moonshot graded staleness, adopted as the firm grade only); a planned clause naming no rule is stale when the
   document it names exists and is not planned, the case `decision-writing` defines (q4, by user). A clause whose
   rule title matches no rule stays planned.
5. **Fix hint**: the notice's `[FIX]` gives the backticked replacement trace (moonshot suggested edit, adopted).
6. **Owner-prefixed code**: the notice q4 keeps is `DOCS_ADR_TRACE_PLANNED_STALE` (owner prefix convention),
   severity `NOTICE`.
7. **Existing stale traces stay**: `docs/decisions/` remains excluded; after the notice lands, a session task may repair
   the reported traces as reference repairs.
8. **No `--format markdown`**: `area` prints text and JSON only, like every other `devkit docs` command and as
   `ARCH-08-1-agent-output` defines (q3, by user).
9. **Boundaries**: `ARCH-05-2-components` (the active-work line) and the devkit-docs test tree are owned, and the
   blanket `docs/capabilities/` exclude was dropped; with blockers deferred, `ARCH-04-1-ecosystem-boundaries`,
   `CAP-DLV-proposal-planning` and the devkit-spec trees are not owned.
10. **Active work in the rollup supersedes in part**: `area --active-work` changes clause 5 of `ADR-active-work-overlay`
   (active work computed only by `show` and `list --active-work`), so `PADR-area-rollup` supersedes that clause in
   part. The earlier ADR stays `accepted` and gains the pointer line `decision-writing` requires, the only edit to an
   existing ADR, so the blanket `docs/decisions/` exclude was replaced by owning that file.
11. **No `retired=` count**: the rollup reads current documents only, so a retired count would always be `0`.
12. **Draft-cited traces**: PADR traces use the "`<CAP ID>` the **Name** draft" form that `spec-sync` rewrites on
   landing, and the parser reads that form as planned until the named rule exists and is not planned.
13. **Wave order**: the `area` command and the trace parser land in the first wave, so `PROP-volatile-remarks-store`
   does not wait on the hygiene work.
14. **Blockers deferred** (q1, by user): the blockers-extension-point PADR was withdrawn, and the `area --blockers`
   option, the `AREA_BLOCKER` line, the `blockers=` field and the blocker rule drafts were removed. The evidence
   (index-only sources report nothing; useful sources need the active-work branch pass) and the open source options
   moved to the follow-up draft `PROP-area-blockers-overlay`.
15. **Rule-blocked moonshot alternatives** (q2, by user): `ARCH-05-2-components` (entry-point groups, not executables
   on PATH) and `CAP-DOCS-document-lookup#no-overlay-without-a-provider` (no branch reads in devkit-docs) are kept.
16. **Viewer view as a follow-up** (by user): `packages/devkit-viewer/` stays excluded; the viewer area-status view
   that consumes `devkit docs area --format json` is the follow-up draft `PROP-viewer-area-status-view`, which cites
   the owner's request as meeting the `ADR-viewer-reduction` follow-up condition.

## 4. Lifecycle & Retirement Criteria

- **On Acceptance (`plan-accept`)**: recorded with `devkit spec proposal accept area-status-rollup-and-adr-traces --by
  user`, handed off to a spec bundle on `dev-area-status-rollup-and-adr-traces`. The proposal is deleted on handoff and
  its PADRs become accepted ADRs in `docs/decisions/`.
- **On Rejection**: no worker runs and `status: rejected` is never written on the base. One base commit deletes this
  proposal while keeping any lasting rejection ADR, research materials and prerequisite dispositions, recording the
  user's decision and reason as a decision sentence in the commit message; the `plan-area-status-rollup-and-adr-traces`
  branch is discarded unmerged via `devkit worktree finish plan-area-status-rollup-and-adr-traces --discard`. A
  rejection leaves `PROP-volatile-remarks-store`, `PROP-area-blockers-overlay` and `PROP-viewer-area-status-view` with
  an unresolved prerequisite to dispose of in the same commit.
