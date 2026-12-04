---
id: FB-handoff-rewrite-conflicts-recur-in-milestone
title: Handoff reference rewrites of sibling proposals force a manual base merge at most milestone integrations
scope: repo
kind: friction
category: other
target: devkit spec proposal handoff
origin: agent
severity: workaround
recurring: true
status: promoted
created_at: 2026-12-04
---

# [FB-handoff-rewrite-conflicts-recur-in-milestone] Handoff reference rewrites of sibling proposals force a manual base merge at most milestone integrations

Nature: recurring integration cost of a resolved design decision (FB-handoff-rewrite-edits-sibling-draft).

## 1. Friction / Question (friction, question)

- **Context**: A milestone of nine sibling proposals in `local-orchestrated` mode. Planning ran in parallel. Each
  proposal was handed off as its Planning landed, while siblings were still open under `docs/proposals/`.
- **Expectation**: Integrating a Development branch is one `devkit integration integrate` call. A manual base merge is
  needed only for a real content conflict.
- **Actual**: Each handoff commit rewrites the citations in sibling proposals' files on its own `dev-<slug>` branch.
  Meanwhile `main` deletes those siblings at their own handoff or changes them at acceptance. Most integrations then
  stopped with `WORKTREE_MERGE_CONFLICT`. The conflicts were modify/delete or one-line content conflicts on
  `docs/proposals/PROP-*/proposal.md`, and once on a promoted ADR's citation line. None needed a design choice. Every
  one was settled the same way: drop the deleted proposal, take `main`'s version or the already-handed-off ID, then
  run `devkit rules fix`.
- **Workaround (or Interpretation Chosen)**: The Host merged `main` into the task branch and settled each conflict as
  above. It then ran `devkit rules fix`, `devkit sync`, the rules, envelope and affected checks, and integrated again.
- **Suggestion**: Let integration settle these conflicts itself, the way it seeds registered generated artifacts.
  Two cases are mechanical:
  - A proposal file the target deleted at handoff: the deletion wins.
  - A conflict that is only an ID rewrite: take the target side, then rerun the ID rewrite.

  Alternatively, keep the handoff rewrite out of files of proposals that are still open, and let `devkit rules fix`
  repair their citations after integration.

## Evidence

```text
The conflict recurred at least five times across the milestone's integrations and plan acceptances. Examples:
dev-contract-evidence-spec: 3 files under docs/proposals/PROP-*/proposal.md (modify/delete and content)
dev-contract-evidence-platform: 3 modify/delete under docs/proposals/
dev-rule-status-lookup: docs/decisions/<promoted ADR>.md, one line naming
  PROP-/SPEC- IDs on both sides, plus 2 modify/delete under docs/proposals/
Each conflict was resolved without a design choice. Then devkit rules fix
reported fixed=0 or rewrote only IDs.
```

## Resolution

- **Disposition**: SPEC-handoff-conflict-resolution (handed off from PROP-handoff-conflict-resolution, integrated in 01507b814): `devkit spec proposal settle-conflicts` settles ID-only handoff rewrite conflicts in a base merge and lists every conflict holding a real edit (CAP-DLV-proposal-handoff); integration-side settling stays out of scope until the remaining stop costs too much.
