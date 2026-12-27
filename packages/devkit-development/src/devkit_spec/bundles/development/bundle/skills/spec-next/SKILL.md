---
name: spec-next
description: Recommends one next engineering step from repository, spec, proposal and feedback state. Use when the user asks what's next, where they left off or what to work on, or resumes after a break.
---

# spec-next: Engineering Workflow Navigator

Run only the read-only diagnosis commands below and in the applicable references.
Report the recommended action, including any workflow instructions, and wait for user approval.

Orientation selects no approach. Before acting on an approved recommendation, follow the `spec` skill's task resolution.
For live work, recover the original evidence and verify the continuation, even when a Unit and branch match.
For a separate new request, use ordinary intake unless the user explicitly selects an approach.

## Diagnosis

Use live checkout results for diagnosis only. If idle, start [next-work selection](references/next-work.md)
with a fresh snapshot of the local base before listing candidates.

1. `git status -s`, `devkit worktree status` and `devkit worktree status --stale`: report uncommitted changes, the
   checkout kind (feature branch, task worktree, base), leftovers (`devkit worktree finish <branch>`) and stale
   branches with their resume or discard path (`spec` skill's `references/branches.md` §4). Never remove or resume
   one unasked.
2. Read `shared-backlog` from `devkit get-context docs` and build its joined report with
   `devkit docs list proposal spec --all-namespaces -n 0`. Apply requested state and milestone filters after joining
   the anchors. Include unassigned requests and preserve formal overlays. Report unavailable sources and conflicts.
3. Add `--history` for former IDs, returned attempts, completed work and legacy rejected proposals.
   For formal specs report pending tasks and reconciliation. Confirm integration on the base
   (`git branch -a --merged <base>`) or through the merged PR.
4. `devkit docs list feedback --status open --where severity=critical --all-namespaces`, and the open count without `--where`.
5. Run `devkit workflow next --unit <dir>` only for identified SDD Units the user or steps 2–3 name. Recommend each `[NEXT_SKILL]` with the
   `[UNMET]` evidence and report any `[FIX]` or `[ACTION]`. For other lines or advisories, read
   [workflow signals](references/workflow-signals.md).

## Recommendation

- Critical open feedback: recommend a feedback hygiene pass first (the user invokes `/devkit-playbook` or names
  `development/feedback-hygiene` when the project has one), then the stage recommendation. Other open feedback gets one line.
- Count a reviewing/accepted proposal, incomplete SDD spec or active or paused Adaptive workspace as in progress.
- Exclude neutral requests, idle formal drafts and returned attempts from work in progress. A branch name alone is insufficient.

| State | Recommend |
| :--- | :--- |
| Adaptive `active` or `paused` | Continue with original task evidence under Adaptive guidance. If evidence is missing, recover it before resuming. Skip SDD stages. |
| Unit with a `[STAGE]` | Its `[NEXT_SKILL]`. In a multi-skill stage, `spec-specify`, `spec-plan` or `spec-tasks` for the first of `spec.md`, `plan.md`, `tasks.md` an unmet check names. `[NEXT_SKILL: -]`: implement the next unchecked task within its `_Boundary:` and run its tests |
| Proposal `accepted`, `[STAGE: - complete=yes]` | After the landed checks, `devkit spec proposal handoff <slug> --effort low\|medium\|high` from the base checkout ([`spec-review-proposal`](../spec-review-proposal/SKILL.md) steps 5-6), then in the same change the [post-handoff link check](references/post-handoff.md) |
| Proposal `reviewing` | Its `[STAGE]` row. Where its `[NEXT_SKILL]` leaves the Planning work open, review the hypothesis; for the gap the review names, add research to `materials/`, draft a PADR (`devkit spec proposal padr <slug> "<title>" --slug <decision-slug>`) or delegate a spike to `scout`/`challenger` (`spec-delegate`) |
| Proposal `rejected` (legacy) | The [rejection procedure](../spec/references/proposal-rejection.md) the `SPEC_PROPOSAL_REJECTED_PENDING` `[FIX]` names; never back to `reviewing` |
| Nothing in progress, including when only queued drafts remain | [next-work selection](references/next-work.md) |

## Completion

- The reply names one next step with its evidence (`[UNMET]` lines, Git state, list output), after any critical
  feedback pass, and ends by waiting for the user's instruction.
