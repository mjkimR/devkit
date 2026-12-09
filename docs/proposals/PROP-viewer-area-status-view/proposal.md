---
id: PROP-viewer-area-status-view
title: Viewer Area Status View
summary: Adds a devkit-viewer view that renders a capability area's computed status from devkit docs area --format json, for the owner's recurring area-status reading task.
status: reviewing                      # draft | reviewing | accepted
created_at: 2026-12-09
target_area: capabilities/viewer/
priority: medium                      # critical | high | medium | low
size: M                               # advisory estimate, gates nothing: S | M | L | XL (dependent waves)
depends_on: [SPEC-area-status-rollup-and-adr-traces]
planning_effort: medium               # low | medium | high (hint for Planning)
dev_effort: medium                    # low | medium | high (hint for Development)
boundaries:
  owns:
    - capabilities/viewer/
    - packages/devkit-viewer/
  excludes:
    - packages/devkit-docs/           # the area rollup and its JSON contract are owned by PROP-area-status-rollup-and-adr-traces
task_kind: feature                    # feature | bugfix: the spec follows sdd-spec-<task_kind>
workflow: sdd-proposal
---

# [PROP-viewer-area-status-view] Viewer Area Status View

The owner wants a capability area's status shown in the repository viewer. The user decided during the Planning of
`SPEC-area-status-rollup-and-adr-traces` to keep the viewer out of that proposal and to carry the view here. Every
route, layout and refresh behavior below is open until Planning settles it.

## 1. Background & Hypothesis

### 1.1 Reconsideration trigger met

`ADR-viewer-reduction` removed several viewer views and set one follow-up condition: reconsider a removed view only
when the owner reports a recurring reading task that Files, `devkit docs` and the kept views do not serve. The area
view is a new view, not a removed one; the user decided to treat that condition as met for it, because the owner
reports reading an area's live status (its capabilities and rule status, related documents, decisions and operations
guides) as a recurring task. The kept views list documents by kind or lifecycle, not by area, and the
`devkit docs area` command `SPEC-area-status-rollup-and-adr-traces` adds serves agents in a terminal, not a reader in
the viewer.

### 1.2 Hypothesis

A viewer view can render the object `devkit docs area <AREA> --format json` prints without computing any status itself,
so the viewer and the CLI never disagree and the viewer gains no new Git reads.

## 2. Technical Spike Questions

- **Q1 (data path)**: whether the viewer backend calls the `devkit_docs` use case in process or runs the command
  (devkit-viewer does not depend on devkit-docs today), and how the JSON contract of
  `SPEC-area-status-rollup-and-adr-traces` is pinned against drift.
- **Q2 (opt-in layers)**: which of `--with-evidence` and `--active-work` the view requests, given their cost (test
  collection, branch reads). `--active-work` reads branch tips, which `CAP-VIEW-repository-viewer` forbids for a
  content request (no content request starts Git), so it stays out unless Planning changes that rule.
- **Q3 (screens)**: entry from the existing views and the area list; drafted as screens before code.

## 3. Proposed Design & Impact

Open to Planning. Expected: one view in `packages/devkit-viewer/` consuming the area JSON, rules in
`CAP-VIEW-repository-viewer`, and a decision recording that this view meets the `ADR-viewer-reduction` follow-up
condition. No change to `devkit docs area` itself.

## 4. Lifecycle & Retirement Criteria

- **On Acceptance (`plan-accept`)**: recorded with `devkit spec proposal accept viewer-area-status-view --by user`;
  Development starts with `devkit spec proposal handoff viewer-area-status-view` after
  `SPEC-area-status-rollup-and-adr-traces` lands the `area` command.
- **On Rejection**: one base commit deletes this proposal, recording the user's decision and reason as a decision
  sentence; `devkit worktree finish plan-viewer-area-status-view --discard` deletes any Planning branch unmerged.
