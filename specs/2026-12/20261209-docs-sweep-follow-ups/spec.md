---
id: SPEC-docs-sweep-follow-ups
title: Follow-ups from the docs compress sweep
summary: Retargets citations left on pointer lines after the docs compress sweep, aligns runtime advisory texts with the moved rejection procedure and the full rule slug steps, and lets the viewer evidence source run in a fresh worktree.
status: in-progress
created: 2026-12-09
related_capabilities: [CAP-VIEW-repository-viewer]
related_usecases: []
workflow: sdd-spec-feature
---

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

- **US-1**: As an agent following a citation in a use case, domain document, architecture document or package README,
  I want it to name the canonical owner, so that I reach the contract in one hop and read no list copy that drifts.
- **US-2**: As an agent reading a rejection or rule-slug advisory, I want it to name the asset that owns the
  procedure, so that I apply the current, complete procedure.
- **US-3**: As a Development worker in a fresh task worktree without network, I want `devkit docs evidence --strict`
  to collect the viewer source from the primary checkout's frontend dependencies, so that the required check passes
  without a manual symlink and leaves the worktree clean.

## 3. Non-Goals

1. No change to rejection, slug or evidence behavior; only texts, the viewer script's dependency lookup and the
   ignore rule change.
2. `ADR-opt-in-maintenance-history` and maintenance history composition are untouched.

## 4. Acceptance Criteria & Behavioral Contracts

### [AC-01] Citations name the canonical owners
- **Given** `DOMAIN-feedback-lifecycle`, `UC-route-development-intent`, `UC-drive-development-to-integration` and
  `UC-snapshot-bundle-sources` after the change
- **When** `git grep -n -e "CAP-HARN-agent-guidance" docs/domain/delivery/DOMAIN-feedback-lifecycle.md` runs and the use
  case bodies are read
- **Then** it prints only the frontmatter line and the §4.5 playbook citation; the feedback capture policy citations name `CAP-DLV-project-policy`; the Backlog
  actions and milestone order of `UC-route-development-intent` cite `CAP-DLV-backlog-and-milestones`; the final and
  local-orchestrated verification of `UC-drive-development-to-integration` cite `CAP-DLV-delivery-workflows` §4.8;
  provider replacement and override preservation in `UC-snapshot-bundle-sources` cite `CAP-DIST-in-repo-bundles` §7;
  and `uv run --frozen devkit rules check` exits `0`.

### [AC-02] Architecture and README cite the owner instead of copying it
- **Given** `ARCH-05-1-containers`, `ARCH-08-2-resource-taxonomy` and `packages/devkit-docs/README.md` after the change
- **When** they are read
- **Then** the devkit-docs container **Contracts** line lists `CAP-DOCS-docs-bundle` beside `CAP-DOCS-document-model`;
  the Author-Declared Auto-Selection decision names no built-in bundle and cites `CAP-DIST-content-packages` for which
  built-in bundles declare `auto_select`; the README states no instruction or template count and cites
  `CAP-DOCS-docs-bundle` for the bundle's assets.

### [AC-03] Rejection advisories name the rejection reference
- **Given** the accept refusal of a rejected proposal and the two `SPEC_PROPOSAL_IN_PLANNING` Backlog advisories
- **When** `git grep -n "sdd-proposal Gate rules" packages/devkit-spec/src` runs
- **Then** it prints 0 lines, each of the three texts names "the spec skill's references/proposal-rejection.md", and
  `test_backlog_guard.py` asserts that name with its other assertions kept.

### [AC-04] The rule-slug remediation names the Rule IDs steps
- **Given** a document citing `CAP-<area>-<slug>#Bad Name`, a fragment that is not a valid slug
- **When** `RULE-document-reference` reports it
- **Then** the message is unchanged and the remediation names the "Rule IDs" steps of the `capability-writing`
  instruction instead of a partial slug description.

### [AC-05] A task worktree uses the primary checkout's viewer dependencies
- **Given** a linked worktree of a repository whose `packages/devkit-viewer/frontend/node_modules` is absent while the
  primary checkout of that repository has that directory, and `node` on `PATH`
- **When** `bash scripts/viewer.sh contract-index` runs in the worktree with `DEVKIT_CONTRACT_INDEX` set
- **Then** the worktree's `frontend/node_modules` becomes a symbolic link to the primary checkout's directory, the
  action runs with it (exit `0` when collection succeeds), and `git status --porcelain` in the worktree prints 0
  lines because the ignore rule matches the link.

### [AC-06] Without dependencies anywhere the source stays unavailable
- **Given** a worktree whose primary checkout has no `frontend/node_modules` either, or a copy of the script outside
  a Git checkout of its own repository
- **When** `bash scripts/viewer.sh contract-index` runs with `DEVKIT_CONTRACT_INDEX` set
- **Then** it exits `69` naming `node_modules` and `just viewer install`, creates no link and writes no index; the
  other actions keep exit `2` naming `just viewer install`.

### [AC-07] Install never writes through a link
- **Given** a worktree whose `frontend/node_modules` is a link to the primary checkout's directory
- **When** `bash scripts/viewer.sh install` runs
- **Then** the link is removed before `npm ci` runs, so `npm ci` installs into the worktree's own directory and the
  primary checkout's `node_modules` is unchanged.

### [AC-08] Viewer evidence passes in this worktree
- **Given** this `devkit worktree start` checkout without its own frontend dependencies, no network and no manual
  symlink
- **When** `uv run --frozen devkit docs evidence --strict` runs
- **Then** it exits `0` with no `EVIDENCE_SOURCE_UNAVAILABLE` warning, and `git status --porcelain` prints 0 lines
  afterwards.

## 5. Assumptions

1. The primary checkout is the first entry of `git worktree list --porcelain`; the lookup runs only when the script's
   own repository root is the current Git top level and differs from the primary checkout, so a copy of the script
   inside another repository never links that repository's dependencies.
2. The lookup runs for every action except `install` (the dependency check of each action sees the link); Decision 3
   names viewer evidence, and a link created there serves the other actions alike.
3. `install` removes a link before `npm ci` (AC-07): `npm ci` replaces `node_modules`, and through a link it would
   rewrite the primary checkout's dependencies.
4. The prose of `CAP-VIEW-repository-viewer` section 6.1 and `docs/development/reference/viewer.md` describe the
   lookup; the rule `CAP-VIEW-repository-viewer#unavailable-frontend-source` keeps its text, since it still holds
   for dependencies missing after the lookup.

## Source feedback

Scope: every item, direct fix, resolved by this spec when verified.

- `FB-split-follow-up-citations`
- `FB-rejection-runtime-texts-name-gate-rules`
- `FB-rule-slug-remediation-incomplete`
- `FB-evidence-strict-needs-viewer-deps-in-worktree`
