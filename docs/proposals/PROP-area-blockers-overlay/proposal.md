---
id: PROP-area-blockers-overlay
title: Area Blockers Overlay for devkit docs area
summary: Adds a workflow-neutral devkit.docs.blockers entry-point group and a devkit-spec provider so devkit docs area can report open blockers of an area's documents.
status: draft                         # draft | reviewing | accepted
created_at: 2026-12-09
target_area: capabilities/documents/
priority: medium                      # critical | high | medium | low
size: M                               # advisory estimate, gates nothing: S | M | L | XL (dependent waves)
depends_on: [PROP-area-status-rollup-and-adr-traces]
planning_effort: medium               # low | medium | high (hint for Planning)
dev_effort: medium                    # low | medium | high (hint for Development)
boundaries:
  owns:
    - capabilities/documents/
    - capabilities/delivery/CAP-DLV-proposal-planning.md
    - architecture/ARCH-04-1-ecosystem-boundaries.md
    - architecture/ARCH-05-2-components.md
    - packages/devkit-docs/src/devkit_docs/
    - packages/devkit-docs/tests/
    - packages/devkit-spec/src/devkit_spec/
    - packages/devkit-spec/tests/
    - packages/devkit-spec/pyproject.toml
  excludes:
    - docs/decisions/
    - packages/devkit-viewer/
task_kind: feature                    # feature | bugfix: the spec follows sdd-spec-<task_kind>
workflow: sdd-proposal
---

# [PROP-area-blockers-overlay] Area Blockers Overlay for devkit docs area

The user deferred the blockers layer of `PROP-area-status-rollup-and-adr-traces` to this draft during its Planning:
that proposal ships `devkit docs area` without `--blockers` and changes no architecture document or delivery
capability for blockers. This draft keeps the evidence and the open source choice for a later Planning. Every flag,
group name, source and rule below is open until that Planning settles it.

## 1. Background & Hypothesis

### 1.1 Blockers are delivery state outside devkit-docs

An area rollup that shows what blocks its documents (open feedback that blocks, work waiting on unfinished
prerequisites, units holding a problem or a pending question) would save an agent from reading envelopes and
dependency lists by hand. That state belongs to devkit-spec. devkit-docs must not import devkit-spec
(`ARCH-05-2-components`) and reads no work status or branch itself
(`CAP-DOCS-document-lookup#no-overlay-without-a-provider`); delivery state reaches `devkit docs` only through the
`devkit.docs.status_overlay` and `devkit.docs.active_work` entry-point groups (`ADR-active-work-overlay`).

### 1.2 Evidence from the Planning of `PROP-area-status-rollup-and-adr-traces`

- **Index-only sources see nothing useful.** Reading only the current checkout's document index cannot see proposals
  under Planning: the base shows them as `draft`, and their `target-docs.md` exists only on `plan-*` branches. On
  `main` when the evidence was taken, no open feedback had severity `critical` or `blocked`, and the only
  `depends_on` sat on a draft proposal, so an index-only provider would report `blockers=0` for every area.
- **Useful sources need the active-work branch pass.** Workflow problems and pending questions live in envelopes on
  branch tips and need the per-unit Git tree reads the devkit-spec active-work provider already performs within its
  time budget (`CAP-DLV-proposal-planning#active-work-sources`, `CAP-DLV-proposal-planning#bounded-discovery`,
  `CAP-DLV-spec-bundles#active-spec-units`). An unresolved `depends_on` of an open proposal is computed nowhere today;
  it is checked only at handoff.
- **Extending active work changes existing output.** A blocker kind or field on active-work items would change the
  output and filter semantics of `devkit docs show` and `devkit docs list --active-work`
  (`CAP-DOCS-document-lookup#list-opt-in`); a text field through `devkit.docs.status_overlay` is untyped and paid on
  every `list` call, the option `ADR-active-work-overlay` already rejected for work.
- **A third group touches the architecture text.** `ARCH-04-1-ecosystem-boundaries` (package table) and
  `ARCH-05-2-components` (entry-point group list and the workflow-neutral paragraph) name only the two existing
  `devkit.docs.*` groups, and the `DOCS_OVERLAY_FAILED` text names only those two.

### 1.3 Hypothesis

A typed `devkit.docs.blockers` entry-point group, called only by `devkit docs area --blockers`, with a devkit-spec
provider beside the active-work provider, can surface an area's blockers without devkit-docs importing devkit-spec and
without changing `show` or `list` output.

## 2. Technical Spike Questions

- **Q1 (sources)**: which sources the provider reads:
  - **b, branch pass**: reuse the active-work branch pass and report proposals and specs under way whose `depends_on`
    names unfinished work, units holding an unresolved problem or pending question, and open `critical` or `blocked`
    feedback in a bundle under way, each on that unit's target paths;
  - **c, index-only**: accepted proposals with an unfinished `depends_on` and `critical` or `blocked` feedback in live
    bundles, read from the current checkout's index only; it reported nothing on `main` when the evidence was taken.
- **Q2 (targets)**: how a feedback item in a spec bundle, a completed bundle or the global feedback directory maps to
  an area's documents, and how an unresolved `depends_on` is defined.
- **Q3 (consumers)**: whether any command besides `area` needs blockers.

## 3. Proposed Design & Impact

Starting point from the deferred design, open to Planning:

- devkit-docs defines `devkit.docs.blockers`; each provider returns typed items (`id`, `kind`, `severity`, one-line
  `summary`, `source` reference, workspace-relative document `paths`) and skipped sources with reasons, called as
  `provider(root, documents)` in entry-point name order.
- `devkit docs area --blockers` alone calls it: `AREA_BLOCKER` lines (one per blocker and area document it targets),
  a `blockers=` count in `AREA_SUMMARY` and a `blockers` JSON key; without the flag, no provider runs and the summary
  shows `blockers=-`.
- A blocker attaches to a document only on an exact path match; a blocker ID several providers report is kept once.
  With no provider registered the overlay is empty and adds no notice.
- A failed provider is left out with a `DOCS_OVERLAY_FAILED` warning; skipped sources add a `DOCS_BLOCKERS_PARTIAL`
  notice. Computing blockers writes nothing, fetches nothing and moves no Git ref.
- devkit-spec registers the provider in `devkit_spec.features.scope`, beside the active-work provider; its sources
  are rules in `CAP-DLV-proposal-planning` after `CAP-DLV-proposal-planning#bounded-discovery`.
- `ARCH-04-1-ecosystem-boundaries` and `ARCH-05-2-components` name the third `devkit.docs.*` group.

Considered alternatives to carry into Planning: a `blocker` kind on active-work items, a text field through
`devkit.docs.status_overlay`, and keeping blockers out of devkit-docs entirely.

## 4. Lifecycle & Retirement Criteria

- **On Acceptance (`plan-accept`)**: recorded with `devkit spec proposal accept area-blockers-overlay --by user`;
  Development starts with `devkit spec proposal handoff area-blockers-overlay` after
  `PROP-area-status-rollup-and-adr-traces` lands the `area` command.
- **On Rejection**: one base commit deletes this proposal, recording the user's decision and reason as a decision
  sentence; `devkit worktree finish plan-area-blockers-overlay --discard` deletes any Planning branch unmerged.
