---
id: PLAN-docs-sweep-follow-ups
spec: SPEC-docs-sweep-follow-ups
---

# Technical Plan: `SPEC-docs-sweep-follow-ups` Follow-ups from the docs compress sweep

## 1. Constitution & Invariant Review

None. Citations, advisory texts and one script's dependency lookup change; no architectural `MUST` or accepted
decision changes. The two architecture edits are the Host's Tier A grant (a container contract list entry and a
citation replacing a list copy). No bundle asset changes, so `devkit sync` writes nothing.

## 2. Architecture Overview & Impact

- Target Area: `docs/domain/delivery/DOMAIN-feedback-lifecycle.md`, three use case bodies, `ARCH-05-1-containers`,
  `ARCH-08-2-resource-taxonomy`, `packages/devkit-docs/README.md`, the advisory texts of
  `devkit_spec.features.proposals.usecases.accept` and `.backlog`, the remediation text of
  `devkit_docs.features.governance.usecases.document_reference`, `scripts/viewer.sh`, `.gitignore`, the prose of
  `CAP-VIEW-repository-viewer` section 6.1 and `docs/development/reference/viewer.md`, and the tests pinning them.
- No code path, flag, error code or schema changes. Sequential tasks: the change is small and the files are disjoint,
  so no wave graph.

## 3. Component Breakdown & Interface Contracts

1. **Citations** (AC-01, AC-02): retarget each citation named in `FB-split-follow-up-citations` in place; the use
   case frontmatter keeps its `capabilities` list (the sweep already set it). `DOMAIN-feedback-lifecycle` adds
   `CAP-DLV-project-policy` to `related_capabilities` and keeps `CAP-HARN-agent-guidance` for its §4.5 playbook
   citation.
2. **Advisory texts** (AC-03, AC-04): replace "(sdd-proposal Gate rules)" with "(the spec skill's
   references/proposal-rejection.md)", the wording `hygiene.py` already uses; the remediation becomes "Cite the rule as
   <CAP ID>#<slug>, its bold name turned into a slug by the Rule IDs steps of the capability-writing instruction".
3. **Viewer dependency lookup** (AC-05 to AC-07): before the dependency checks, an action other than `install` with
   no `node_modules` (directory or link) links it to `<primary>/packages/devkit-viewer/frontend/node_modules` when
   that directory exists, where `<primary>` is the first `git worktree list --porcelain` entry, the current Git top
   level is the script's repository root and differs from `<primary>`. Any Git failure skips the lookup, so the
   existing exits `2` and `69` stay. `install` removes a link before `npm ci`. `.gitignore` drops the trailing `/` of
   the `node_modules` rule so the link is ignored.

## 4. Verification & Test Plan

- AC-03: `packages/devkit-spec/tests/integration/features/proposals/test_backlog_guard.py` asserts the reference
  name; `test_proposal_accept.py` keeps its assertion.
- AC-04: a `RULE-document-reference` run on a fixture with an invalid slug, recorded in the reconcile.
- AC-05 to AC-07: `packages/devkit/tests/integration/package/test_viewer_script.py` gains tests on a temporary
  repository with a linked worktree, a fake `node` and a fake `npm`; existing tests stay.
- AC-01, AC-02, AC-08: `devkit rules check`, `rules check --ci --base e6f0cac36`, the `git grep` checks of the
  criteria and `uv run --frozen devkit docs evidence --strict` in this worktree, then `git status --porcelain`.
- Final: `just lint-check`, `just check`, `devkit sync --check`, `devkit generated check`,
  `just test-affected --base e6f0cac36`, `bash -n scripts/viewer.sh`, `git diff --check`.
