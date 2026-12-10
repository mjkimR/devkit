---
id: FB-spec-next-handoff-row-and-planning-worker-questions
title: spec-next's handoff row and the planning-worker description predate the acceptance-sequence owner and Host answers
scope: repo
kind: change-request
category: instruction-conflict
target: packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec-next/SKILL.md
origin: agent
severity: workaround
recurring: false
status: resolved
created_at: 2026-12-10
---

# [FB-spec-next-handoff-row-and-planning-worker-questions] spec-next's handoff row and the planning-worker description predate the acceptance-sequence owner and Host answers

## 2. Suggestion / Change Request (suggestion, change-request)

- **Current Procedure**: after `SPEC-host-proactive-guidance`, `spec-review-proposal` owns the acceptance, landing and
  handoff sequence (handoff from the base checkout after the landed checks) and the Host answers worker questions its
  authority settles. Two passages outside that spec's measured set still state the older form: the `spec-next` skill's
  row for an accepted proposal starts `dev-<slug>` and runs the handoff "there" without the landed checks, and the
  `planning-worker` description says it "asks the user's questions".
- **Proposed Procedure**: point the `spec-next` row at the `spec-review-proposal` sequence (or state the base-checkout
  handoff after the landed checks), and reword the `planning-worker` description to "collects its questions in one
  round for the Host".
- **Expected Benefit**: a Host starting from `spec-next` follows the same sequence as the owner.
- **Cost & Risk**: two lines of bundle text and any guidance test pinning them.
- **Attempted**: left unchanged in `SPEC-host-proactive-guidance` by its Non-Goal 4; raised as review-01 finding 5.

## Evidence

```text
skills/spec-next/SKILL.md:35  | Proposal `accepted`, `[STAGE: - complete=yes]` | `devkit worktree start dev-<slug>` ..., `devkit spec proposal handoff <slug>` there, ...
subagents/planning-worker.md:4  description: Reviews the proposal, asks the user's questions in one round, folds the answers and commits.
```

## Disposition

- **Disposition**: the `spec-next` row now runs the handoff from the base checkout after the landed checks and links the `spec-review-proposal` sequence; the `planning-worker` description says it collects its questions in one round for the Host.
