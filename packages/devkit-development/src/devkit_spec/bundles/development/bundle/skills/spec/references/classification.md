# Classification, Backlog and inline Planning

The axes and workflows are in the SDD context (`.devkit/managed/development/context/sdd.md`); this adds the criteria and how each depth starts.

## 1. Classify (Backlog)

- `bugfix` only for a defect against an agreed contract.
- Classify a behavior-preserving change across several areas, including a work item from findings the user agreed after a review, by the ordinary `task-kind` (`feature`, or `bugfix` for a defect) and depth criteria; a multi-area refactor is normally `spec` depth with waves (`spec-orchestrate`).
- `task-kind` stays provisional until `plan-accept` or the spec Unit's creation.
- Large but clear work is `spec`; small work with an open direction is `proposal`.
- Choose `activity-effort` per later activity ([effort](effort.md)), preserving explicit user choices and required review.
- For neutral pickup under SDD, use proposal depth and [adopt in place](proposals-catalog.md#sdd-adoption) before Planning or direct acceptance.
- Run formal Backlog in `direct` mode per [repository Backlog](backlog.md). Commit the requested draft before starting Planning from the base HEAD and create no intent approval record.
- Decompose a request with independently delivered outcomes into drafts first; one proposal hands off to one spec.
- Record an incidental follow-up as feedback by default. On an explicit decision to defer it, use [neutral capture](backlog.md#neutral-requests).
- To change a depth or end Development without a merge, read [depth changes and close](depth-and-close.md).

## 2. Inline Planning (`session`, `spec`) and the problem rule

- `spec`: start `dev-<slug>` and the Unit per [worktree](worktree.md) §1, or with `--no-worktree` per [branches](branches.md) §2; state the agreed intent and commit. That committed state is Development's input; a worker continues the branch ([branches](branches.md) §3).
- `session`: agree the intent in the conversation and follow `.devkit/managed/development/workflows/sdd-session-<task_kind>.md` for its mode, branch and completion.
- Keep one Unit when its outcome can be implemented and verified together; sequence shared contracts and conflicting files, parallelize independent scopes.
- Inside the agreed goal, scope and contract, take the recommended option and record it.
- Only a problem unsolvable without changing the agreement stops the work: a worker records it and you resolve it per [worker records](worker-records.md) §3; a scope change needs the user and a close.
- If the work addresses named feedback, follow [source feedback](source-feedback.md).
- Before direct-spec intake or explicit proposal pickup, run the direct unit prerequisite procedure in [next work](../../spec-next/references/next-work.md).
