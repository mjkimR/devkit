---
id: sdd-proposal
title: "Proposal (planning-depth proposal: eligibility, review, plan-accept, handoff)"
status: active
schema_version: 1
gates:
  plan-accept: { policies: [ask, auto] }  # direction decision, user or owning policy
# Shared stages must match across workflows (`devkit workflow validate`); returns are this workflow's own.
# No `next` list: devkit's handoff cannot move a unit across layouts; `devkit spec proposal handoff` does.
layout:
  work_dir: docs/proposals
  unit_path: "PROP-{slug}"
  anchor: proposal.md
checks:
  - { name: exception-raised, class: human, description: "a retry cap, tool failure or unresolved semantic conflict was raised" }
  - { name: exception-handled, class: human, description: "the cause of the exception was handled by the user" }
stages:
  - id: intent-proposal
    name: Task scope
    human_gate: false
    entry: []
    # The size gate: `size` absent or exactly S, M or L; an XL draft is decomposed before Planning.
    exit: [anchor-exists, frontmatter(proposal.md size S|M|L|)]
    artifacts: [docs/proposals/PROP-<slug>/proposal.md]
    skills: [spec]
    role: developer
    isolation: none
    returns: []
  - id: spike
    name: Spike (optional)
    optional: true
    human_gate: false
    entry: [anchor-exists]
    exit: []
    artifacts: [docs/proposals/PROP-<slug>/materials/]
    skills: [spec-delegate]
    role: scout
    isolation: preferred
    returns:
      - { to: intent-proposal, when: the goal itself is unclear }
  - id: collect-feedback
    name: Collect feedback
    human_gate: false
    entry: [anchor-exists]
    exit: [envelope-check-pass(feedback swept)]
    artifacts: [feedback/*.md, envelopes/feedback-NN.yaml]
    skills: [spec-feedback]
    role: developer
    isolation: none
    returns: []
  - id: direction-handoff
    name: Plan accept
    human_gate: plan-accept
    entry: [anchor-exists]
    # Asked for a proposal in review, or for an eligible draft once `devkit spec proposal accept --direct` wrote
    # accepted (a direct acceptance); never for a rejected one (01 §4.4, §6.2). A rejection deletes the draft on the
    # base and discards plan-<slug> unmerged; a legacy rejected proposal leaves this exit unmet until it is removed.
    exit: [frontmatter(proposal.md status reviewing|accepted)]
    artifacts: ["proposal.md with status accepted and the recorded gate:plan-accept"]
    skills: [spec]
    role: developer
    isolation: none
    returns:
      - { to: spike, when: the choice needs more evidence }
  - id: handoff
    name: Handoff
    human_gate: false
    entry: [anchor-exists]
    exit: []
    artifacts: [specs/<YYYY-MM>/<YYYYMMDD>-<slug>/ bound to sdd-spec-<task_kind>]
    skills: [spec, spec-next]
    role: developer
    isolation: none
    # No return to direction-handoff: Development never returns to Planning (01 §4.7). A premise of the accepted
    # proposal that no longer holds is a problem, then a close (01 §7.3, §7.4), never a change of the proposal.
    returns: []
  - id: exception
    name: Exception
    exception: true
    human_gate: false
    entry: [exception-raised]
    exit: [exception-handled]
    artifacts: [exception report]
    skills: [spec]
    role: developer
    isolation: none
    returns:
      - { to: handoff, when: "the stage that raised it, after the cause is handled" }
---

# Proposal (`planning-depth` proposal)

The direction must be decided first: options are explored and compared in a proposal bundle `docs/proposals/PROP-<slug>/` (anchor `proposal.md`, created in Backlog with `devkit spec proposal new <slug>`, which binds it to this workflow) before any spec exists. The criterion is what must be decided before implementation, not size. The workflow ends at handoff: `devkit spec proposal handoff <slug>` moves the accepted proposal into a new spec bundle `specs/<YYYY-MM>/<YYYYMMDD>-<slug>/` bound to `sdd-spec-<task_kind>` (the proposal's `task_kind`, `feature` or `bugfix`, confirmed at `plan-accept`), after which that workflow's stages and gates apply. A team review (a PR on the Planning branch with assigned reviewers) is this depth plus PR policy, not a separate workflow.

The frontmatter is the only stage definition (`devkit workflow show --unit <dir>`); `devkit workflow next --unit docs/proposals/PROP-<slug>` names the current stage. This document keeps only the rules the schema cannot express.

| proposal `status` | stage | who changes it |
| --- | --- | --- |
| `draft` | `intent-proposal` | whoever adds the draft, in any activity; an explicit task instruction starts Planning after eligibility checks |
| `reviewing` | `spike`, `collect-feedback`, `direction-handoff` | the executor that starts Planning, on the `plan-<slug>` branch |
| `accepted` | `plan-accept` passed | `devkit spec proposal accept` after the user's acceptance (Host locally, autohub in `cloud-pr`); from `draft` at a direct acceptance in Backlog |
| `rejected` | legacy, never written | a proposal merged as rejected before the rejection procedure below, or by mistake |

- **Planning starts** from an explicitly requested draft without `needs_decompose: true`, on `plan-<slug>`. An `XL` draft keeps the `intent-proposal` size exit unmet (`detail="size=XL"`); read this as "decompose first" (the `spec` skill's `references/backlog.md`, The XL size gate). A draft found to need splitting during Planning returns to Backlog (the `spec` skill's `references/planning.md` step 1).
- **Spike** never becomes the current stage on its own: run it whenever the Planning `activity-effort` requires a `challenger` or `scout` (the `spec` skill's `references/effort.md`; `high` rounds follow its `references/review-loop.md`). The Planning effort (`planning_effort` hint in `proposal.md`) is stated at intake. Its materials go under the proposal's `materials/` and move to `docs/materials/` at handoff. Zero findings is a valid spike result.
- **Handoff** has no exit check: once `plan-accept` holds, `next` reports the unit complete (`[STAGE: - complete=yes]`). Merge the Planning branch (a direct acceptance has none), then run `devkit spec proposal handoff <slug>` as Development's first step on `dev-<slug>` (the `spec` skill's `references/worktree.md` §1).

## Gate rules

- `plan-accept` decides direction and `proposal-handoff` authorizes Development. Everything after handoff belongs to the bound workflow, which retains the proposal acceptance audit record.
- **Open questions** in a run's `worker` envelope hold `plan-accept` and the Planning branch's merge until an `answer` envelope answers each (`[PENDING_QUESTION]`). Asking and recording: the `spec` skill's `references/worker-records.md`.
- **`plan-accept` is the acceptance of the direction** and, when there is a Planning branch, the approval to merge it. Ask and record it for a proposal in review (`status: reviewing`) on its `plan-<slug>` branch, in the Planning's own checkout, or for an eligible draft at a direct acceptance (below); never for a `rejected` one (its Planning has ended). Before requesting it, the Planning executor completes the `spec` skill's `references/planning.md` step 5. The acceptance request shows the proposal's change summary, the decisions made in this Planning, the recommended `dev_effort` for Development, and the effort record: the `activity-effort` of each Planning run (its `worker` envelope, noting any difference from `planning_effort`) and the support-role envelopes present (`challenger`, `scout`, `ux-review`, or none, from `devkit workflow envelope check --unit <dir>`), each `challenger` round with the `reverify` that closes it (`review=` on its line), and each `ux-review` round with its open findings, which the user decides at this gate. When a run's effort required a `challenger` that left no envelope, or a `scout` at `high` that left none, the request names the gap; the user may send the proposal back to `spike`. The gate passes with `devkit spec proposal accept <slug> --by user [--note <text>]`, run after explicit acceptance or owning `plan-accept=auto` delegation (`--by policy`): it writes `status: accepted` and records the gate in one validated step, committed together; never edit the status or the record by hand.
- **Direct acceptance** (Backlog, no Planning; eligibility and procedure: the `spec` skill's `references/backlog.md`, Direct acceptance): the Host records `plan-accept` on the base checkout with `accept --direct`, without `reviewing`. It has no Planning run, no `activity-effort` and no `worker` envelope, and the request shows "Planning: skipped (direct acceptance)" where a Planning acceptance shows its effort record. The handoff carries its note (`PROP-<slug>: <note>`); a bound proposal without its recorded acceptance is refused at handoff (`SPEC_PROPOSAL_ACCEPTANCE_UNRECORDED`).
- **Rejection discards the Planning branch.** Never merge a rejected proposal's `plan-<slug>`, and never write `status: rejected` on the base. The Host or autohub that received the rejection ends Planning without a worker. From the base checkout, while `plan-<slug>` still exists, it writes one Backlog commit on the base that: writes a rejection ADR under `docs/decisions/` only when the rejection is a lasting decision likely to come up again (a direction deliberately not taken), restating the decision and reason and naming the proposal as a deleted document (`~~PROP-<slug>~~`), never a branch commit; copies research still useful into that ADR's evidence or a `docs/materials/` document; moves the open proposal feedback per the `spec` skill's `references/feedback-retirement.md`; applies the prerequisite disposition (the `spec` skill's `references/backlog.md`) to every incoming `depends_on` edge; deletes the base's draft of the proposal directory; and carries the user's decision and its reason in its message, rewritten as one English decision sentence naming `user` as the decider and never as a conversation quote, as every record is. Read branch files with `git show <ref>:<path>`, `<ref>` being `plan-<slug>` or, when only the fetched remote branch exists, `origin/plan-<slug>`. Then close the Planning pull request, delete a pushed remote branch within existing network authorization (or report it left) and run `devkit worktree finish plan-<slug> --discard` from the base checkout when a local branch or worktree exists; a dirty Planning worktree is refused, never forced. Leave the last run's open questions unanswered: their records go with the branch. The rejection report names the commit, the ADR or why none was written, the preservation paths and the discarded branch tip as a recovery point. A draft without a Planning branch takes the same commit without the branch steps. If a step cannot complete (a feedback collision, an unresolved live dependency, an edge the user has not disposed of), write no base commit: commit `status: rejected` with the decision sentence on the unmerged `plan-<slug>` only, report the blocker and finish once it is cleared. A `rejected` proposal on the base is legacy: never resume, accept or start it, never answer its `plan-accept` or set it back to `reviewing`; `devkit rules check -p hygiene` lists it as `SPEC_PROPOSAL_REJECTED_PENDING` until the same procedure removes it, that commit also reverting what the merged Planning branch changed outside the proposal directory (the `feedback-hygiene` playbook).

## Project policy

Read `devkit spec policy` before Planning: `[workflow.stages]` switches stages, and `[tool.spec] worktree` decides whether a `direct`-mode Planning branch runs in its own worktree (`local-orchestrated` always uses one, `cloud-pr` the runner's checkout). `exception` always needs resolution; explicit user authority, worktree and PR policy, external protections and action permissions still apply.

## Planning feedback

Each Planning run records feedback and fresh sweep evidence before its `worker` envelope (the `spec-feedback` skill's `references/sweep.md`, "Planning run coverage"); a direct acceptance sweeps the Host's session (the `spec` skill's `references/backlog.md`, Direct acceptance). A rejection reuses the last run's recorded coverage and starts no sweep or worker; its base commit moves the open feedback. Before deleting a rejected, decomposed or session-reclassified draft's feedback, the Host follows the `spec` skill's `references/feedback-retirement.md`.
