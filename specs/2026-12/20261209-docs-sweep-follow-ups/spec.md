---
id: SPEC-docs-sweep-follow-ups
title: Follow-ups from the docs compress sweep
summary: Retargets citations left on pointer lines after the docs compress sweep, aligns runtime advisory texts with the moved rejection procedure and the full rule slug steps, and lets the viewer evidence source run in a fresh worktree.
status: planned
created: 2026-12-09
related_capabilities: []
related_usecases: []
workflow: sdd-spec-feature
---
<!-- devkit:skeleton -->

# [SPEC-docs-sweep-follow-ups] Follow-ups from the docs compress sweep

## 1. Problem Statement & Motivation

`SPEC-docs-compress-sweep` landed (main fdf58d33a) and recorded four open repository feedback items outside its write
scope, under `specs/2026-12/20261209-docs-compress-sweep/feedback/`. Each names its evidence, reproduction and
proposed change:

- `FB-split-follow-up-citations`: `DOMAIN-feedback-lifecycle`, three use case bodies, `ARCH-05-1-containers`,
  `packages/devkit-docs/README.md` counts and the `auto_select` list copy in `ARCH-08-2-resource-taxonomy` still cite
  pointer lines or copy a list instead of the canonical owner.
- `FB-rejection-runtime-texts-name-gate-rules`: advisory texts in `proposals/usecases/accept.py` and `backlog.py`
  still send the reader to the `sdd-proposal` Gate rules instead of the `spec` skill's
  `references/proposal-rejection.md`.
- `FB-rule-slug-remediation-incomplete`: the `RULE-document-reference` remediation states a partial rule slug
  algorithm.
- `FB-evidence-strict-needs-viewer-deps-in-worktree`: `devkit docs evidence --strict` fails in a fresh
  `devkit worktree start` checkout because the viewer source (`scripts/viewer.sh`) finds no
  `packages/devkit-viewer/frontend/node_modules`; a symlink to the base checkout's directory works but shows as
  untracked because the ignore rule matches only a directory.

### Decisions (Do not re-ask; decided by: user, "proceed with the follow-ups")

1. Apply each feedback item's proposed procedure; resolve each item with a Disposition when done.
2. Rejection texts and the slug remediation name the owning asset (`references/proposal-rejection.md`; the
   `capability-writing` Rule IDs steps) rather than restating it; pinning tests move with the text and keep their
   assertions.
3. Viewer evidence in a worktree: with no network, when the checkout lacks frontend dependencies and the primary
   checkout of the same repository has them, the viewer script uses them (for example by linking), and the ignore rule
   also covers a symlinked `node_modules`. Without dependencies anywhere it keeps exiting 69 (unavailable). No
   `npm` install is added to `devkit worktree start`.

## 2. User Stories

- **US-1**: As a developer/agent, I want to implement Follow-ups from the docs compress sweep so that system capabilities are extended.

## 3. Non-Goals

1. No change to rejection, slug or evidence behavior; only texts, the viewer script's dependency lookup and the
   ignore rule change.
2. `ADR-opt-in-maintenance-history` and maintenance history composition are untouched.

## 4. Acceptance Criteria & Behavioral Contracts

### [AC-01] <scenario>
- **Given** <precondition>
- **When** <action>
- **Then** <expected result>
