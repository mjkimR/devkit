---
id: PROP-handoff-conflict-resolution
title: Settle handoff reference-rewrite conflicts at integration without a manual base merge
summary: Handoff rewrites of sibling proposals' citations force a manual base merge at most integrations of a multi-proposal milestone; give the Host a mechanical resolution so these conflicts need no hand work.
status: reviewing                     # draft | reviewing | accepted
created_at: 2026-12-04
target_area: capabilities/delivery/
priority: medium                       # critical | high | medium | low
size: M                               # S | M | L | XL (XL: would need two or more specs or task kinds; decompose before Planning)
planning_effort: medium               # low | medium | high (hint for Planning)
dev_effort: medium                    # low | medium | high (hint for Development)
boundaries:
  owns:
    - capabilities/delivery/
  excludes:
    - docs/decisions/
task_kind: feature                    # feature | bugfix: the spec follows sdd-spec-<task_kind>
workflow: sdd-proposal
---

# [PROP-handoff-conflict-resolution] Settle handoff reference-rewrite conflicts at integration without a manual base merge

## 1. Background & Hypothesis

Source feedback: FB-handoff-rewrite-conflicts-recur-in-milestone.

Each handoff commit rewrites citations in sibling proposals on its own `dev-<slug>` branch. The base then deletes or
changes those siblings at their own handoff or acceptance, so integration stops with `WORKTREE_MERGE_CONFLICT` on
`docs/proposals/PROP-*/proposal.md` (modify/delete or one-line ID conflicts), and once on a promoted ADR's citation
line. In one milestone of nine sibling proposals this happened at least five times; none needed a design choice. The
manual procedure in `CAP-DLV-proposal-handoff` (take the base version, then `devkit rules fix`) settles each one. It does
not occur in ordinary single-proposal work.

Hypothesis: the smallest sufficient response is a Host procedure (a playbook or script) that applies the documented
resolution mechanically, with no change to integration or handoff.

## 2. Technical Spike Questions
<!-- Define key uncertainties and technical questions to answer -->
- **Q1**: Which response does Planning choose? The user prefers the smallest alternative first:
  - a Host playbook or script that merges the base, drops proposal files the base deleted, takes the base side of
    ID-only conflicts and runs `devkit rules fix` and `devkit sync`;
  - option A: integration settles these conflict classes itself, as it seeds registered generated artifacts;
  - option B: handoff leaves open sibling proposals untouched. This reverses the decision kept in
    FB-handoff-rewrite-edits-sibling-draft (a skipped `depends_on` dangles once the dev branch lands) and is not
    recommended.
- **Q2**: How does any mechanical resolution tell an ID-only conflict from a real content conflict, especially under
  `docs/decisions/`, so it never settles a conflict that needs a design choice?

## 3. Proposed Design & Impact
<!-- Describe expected architectural design, CLI commands, and structural impact -->

## 4. Lifecycle & Retirement Criteria
<!--
- Preliminary decisions: devkit spec proposal padr handoff-conflict-resolution "<title>" --summary "<Y-statement: For <context>, we <decision>, to <quality>, accepting <downside>.>" records a PADR in decisions/.
- Research: collect benchmarks and references in materials/ (created with its first file).
- On acceptance (plan-accept): devkit spec proposal accept handoff-conflict-resolution --by user records gate:plan-accept and status:
  accepted, then the Planning branch is merged; an eligible draft may instead be accepted with --direct on the base,
  without Planning. Development starts with devkit spec proposal handoff handoff-conflict-resolution.
- On rejection: no worker runs and status: rejected is never written on the base. One base commit deletes this
  proposal and keeps what is still useful (the rejection ADR when the rejection is lasting, research, open feedback,
  the prerequisite disposition), with the user's decision and reason as a decision sentence in its message (no quote);
  then devkit worktree finish plan-handoff-conflict-resolution --discard deletes the Planning branch unmerged.
-->
