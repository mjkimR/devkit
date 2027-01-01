---
id: UC-route-development-intent
title: Route a Development Request to the Right Workflow
summary: "Routes explicit SDD task instructions by task-kind, planning-depth and activity-effort without intent approval records; adaptive development follows its own guidance without implicit SDD Units. Returning agents verify the existing task and assignment after context loss."
area: delivery
primary_actor: AI coding agent (Host)
supporting_actors:
  - User (instructs the task and confirms unresolved classification)
status: active
entrypoints:
  - packages/devkit-development/src/devkit_spec/bundles/development/bundle/skills/spec/SKILL.md.jinja
  - packages/devkit-dist/src/devkit_dist/features/project/cli.py
created_at: 2026-10-13
capabilities:
  - CAP-DLV-proposal-handoff
  - CAP-DLV-delivery-roles
  - CAP-HARN-agent-guidance
  - CAP-DIST-context-and-playbooks
  - CAP-DIST-working-context
  - CAP-DLV-delivery-workflows
  - CAP-DLV-spec-bundles
  - CAP-DLV-project-policy
  - CAP-WT-task-worktrees
  - CAP-DLV-backlog-and-milestones
---

# [UC-route-development-intent] Route a Development Request to the Right Workflow

## 1. Goal

- **Goal**: The agent puts a development request on exactly one delivery workflow with the user's intent agreed, so
  that work that needs nothing settled stays light, contract changes get a spec, open directions get a proposal, and
  every approval the user owns is asked at the right moment instead of being inferred or skipped.
- **Scope**: the `spec` skill's routing, `devkit spec policy`, `devkit spec new` and the delivery workflow
  definitions of `devkit-development`.
- **Trigger**: The user states a development intent (`/spec <intent>` or any development request).
- **Preconditions**: The Host can identify the project and distinguish a new request from ongoing work.

---

## 2. Main Success Scenario

The main scenario follows a `spec`-depth `feature` request in `direct` mode.

1. The Host resolves the user's explicit SDD request once against the project default for one task
   (`CAP-HARN-agent-guidance#explicit-sdd-intake`). It keeps the task with the active request, checks readiness and
   loads the common constitution with `devkit get-context development`, then reads
   `.devkit/managed/development/context/sdd.md` once per agent context. At intake it runs one bounded
   `devkit playbook search`. No candidate names the requested
   operation, so it continues without a question (`CAP-HARN-agent-guidance`, `ADR-decision-ledger`).
2. The agent verifies the task alongside the project policy (`CAP-DLV-project-policy`).
3. The agent classifies the request on `task-kind`, then `planning-depth` by what must be settled before
   implementation, then the mode and `activity-effort`, and states the classification to the user; a
   behavior-preserving change across several areas takes the same criteria (`CAP-HARN-agent-guidance`).
4. The agent starts the activity branch `dev-<slug>` in the current checkout, as the Git policy allows
   (`CAP-DLV-project-policy`).
5. The agent creates the spec bundle, bound to the workflow of the task kind, with skeleton documents
   (`CAP-DLV-spec-bundles`).
6. The agent states the scope authorized by the user's explicit task instruction (`CAP-DLV-delivery-workflows`).
7. The agent asks the workflow for the next stage and follows the stage, its unmet checks and the skill it names
   (`CAP-DLV-delivery-workflows`).

---

## 3. Extensions

- **2s.** When the user changes a delegated task, the Host redirects affected agents or holds dependent work
  while independent work continues (`CAP-HARN-agent-guidance#affected-assignments`). A delegate checks
  intervening effects before the next affected action. The Host rechecks late reports and conclusions
  retained from closed work before reuse, even without context loss. The Host can record the full
  current direction, retaining applicable constraints, reasons and open questions and rechecking the next action.
  For a task-wide correction, the Host updates affected notes separately where authorized and safe.
  The handoff carries any uncovered work and restrictions.
- **2r.** After context loss reload development guidance. A Host with read access on a distinct bound
  Codex thread can recover notes in the retained checkout before knowing the task ID.
  On a shared or uncertain thread, skip lookup and use the handoff.
  Inspect clipped text and relevant progress. Use the request locator to find independent evidence (`CAP-DIST-working-context`). If lookup fails,
  recover from the handoff. A delegate asks the Host to confirm or reissue the brief.
  Before acting, reload the original approach and role guidance and verify the task, latest request,
  ownership and live state. If evidence is missing, request confirmation and hold dependent work
  (`CAP-HARN-agent-guidance#interrupted-recovery`). Otherwise resume at the verified stage.
- **1q.** On deferral the Host saves an unclaimed request and ends before task selection. At pickup the Host resolves the current default or explicit entry once. Adaptive pickup continues through `UC-advance-an-idea`. SDD adoption continues through `UC-plan-and-hand-off-a-proposal`.
- **2q.** After interruption or a lost acknowledgment the Host rereads the publication ref. Resume a match using original evidence even after a default change. On a competing owner report it and stop (`INV-request-ownership`).

- **1a.** The user asks for orientation instead of stating an intent, and no Unit is in progress: the agent filters
  neutral requests and formal drafts by their direct prerequisites on one local base snapshot, ranks the eligible ones by milestone,
  priority and size, recommends one with Planning, a direct acceptance or a session reclassification, and reports
  decomposition (a `needs_decompose` draft, through the `decomposer`) and milestone cleanup as Backlog actions (`CAP-DLV-backlog-and-milestones`); explicit task instructions and milestone
  transitions stay with the user; the use case ends.
- **1b.** The agent skips intake search on continuations, same-task follow-ups, steps in a running playbook,
  messages from other agents, information-only questions and after the user declines playbooks for the conversation.
  A question about an ID grants no execution authority. A rule remediation follows only its prescribed lookup or
  search. On exact invocation, including a declared alias or user-configured exact schedule, the agent retrieves
  the canonical playbook, loads required context, resolves resources from its effective source and checks
  prerequisites before policy verification and classification at steps 2–3. Lookup failure stops this route (`CAP-DIST-context-and-playbooks`).
- **1c.** A candidate's description names the requested operation and its scope fits: the agent names it in one line
  with the provisional classification. Unless the description states that the procedure is read-only, the agent
  waits before creating a Unit, branch or edit. Confirmation invokes the exact procedure through 1b. After
  classification and applicable gates, the agent follows the playbook and the use case ends. On a decline it
  resumes at step 2 and never offers that candidate again in the conversation
  (`CAP-HARN-agent-guidance`, `CAP-DIST-context-and-playbooks`).
- **1d.** An ordinary request inherits `adaptive-dev`: the agent uses the project's adaptive-development guidance and independent document/project checks without creating an implicit SDD Unit or classifying this change into SDD depths. Existing bound history retains its checks; this routing use case ends.
- **1e.** The user explicitly invokes the approach-neutral research entry (`/deep-research`): the invocation is not
  development intake, so the agent runs no playbook search, classifies nothing and creates no Unit; the research
  entry's own skill takes over and work the research later informs starts as ordinary intake
  (`CAP-HARN-agent-guidance`); this routing use case ends.
- **1f.** The Host cannot find devkit-development, the synchronized development and docs assets or a required command,
  workflow, role or template. It identifies the missing prerequisite and how to restore it, then stops before
  the operation. Resume after authorized repair without changing the project default.
- **1g.** On continuation, the Host matches active work and all original task evidence, even for a session
  without a Unit. It resumes the same work without repeating intake. A selector on live work or conflicting
  evidence stops the action until the original choice is recovered.
- **2a.** The effective policy is invalid (a `[tool.spec]` key outside the table, or a main
  boundary policy other than `ask` or `auto`): the system refuses with `SPEC_CONFIG_INVALID`
  (`CAP-DLV-project-policy`); the agent stops policy-dependent work; the use case ends.
- **3a.** The task needs nothing settled before implementation (`session` depth): the agent agrees the intent in the
  conversation and follows the stages of `sdd-session-<task-kind>` itself, writing no Unit, envelope, gate record
  file or reconcile document (`CAP-DLV-delivery-workflows`); the use case ends.
- **3b.** The direction must be decided first (`proposal` depth): the agent creates a draft proposal bound to
  `sdd-proposal` and states the explicitly requested scope and Planning effort in Backlog
  (`CAP-DLV-delivery-workflows`); the use case ends and `UC-plan-and-hand-off-a-proposal` continues.
- **3c.** The Host's screen finds mixed task kinds or goals that can be verified,
  shipped and rolled back separately: the agent keeps it as one or more draft proposals in Backlog, splitting only on
  the user's decision, optionally lists the drafts in a global or namespace milestone, and
  preserves the origin in `decomposed_from` or `supersedes` through handoff, without an external tracker
  (`CAP-HARN-agent-guidance`); the use case ends. A parser bugfix plus an independent search feature becomes two
  drafts; a four-stage migration with one end state and one rollback boundary stays one proposal estimated `size: XL`
  and goes through ordinary Planning, because `size` is an advisory estimate (`CAP-DLV-proposal-planning`).
- **4a.** The Git policy requires a worktree (`worktree=required`), or under `auto` the checkout holds unrelated
  changes, another task is in flight there, or the user asks: the agent starts `dev-<slug>` in its own task worktree
  and continues there (`CAP-DLV-project-policy`); resumes at step 5.
- **5a.** The checkout is not on `dev-<slug>`: the system refuses with `SPEC_WRONG_BRANCH` and writes nothing
  (`CAP-DLV-spec-bundles`); the agent starts or continues `dev-<slug>`; resumes at step 5.
- **5b.** A document, proposal or bundle already holds the slug: the system refuses with `SPEC_EXISTS` and writes
  nothing (`CAP-DLV-spec-bundles`); the agent chooses another slug; resumes at step 5.
- **5c.** The request is a defect against an agreed contract whose current, expected and preserved behavior must be
  written down: the agent creates the bundle bound to `sdd-spec-bugfix`, which holds only `spec.md`; its `reproduce`
  stage stays open until a reproduction is recorded (`CAP-DLV-spec-bundles`, `CAP-DLV-delivery-workflows`); resumes
  at step 6.
- **6a.** Goal, scope, verification, kind or depth is unresolved: the agent clarifies it with the user before
  dependent work (`CAP-DLV-delivery-workflows`); resumes at step 7 after the answer.
- **6b.** A retired intent approval key is configured: policy inspection warns with SPEC_APPROVAL_KEY_IGNORED and
  omits it from active policy; no intent gate is requested (`CAP-DLV-project-policy`); resumes at step 7.
- **6c.** The user withdraws the task instruction: the agent starts no further work; the use case ends.
- **\*a.** During Development, a `session` task turns out to need a lasting design record, a contract change or a
  Living Spec change, other than the planned direction and the record of a lasting answer that
  `CAP-DLV-delivery-workflows#a-session-has-no-unit-and-no-artifacts` allows: the agent raises
  the depth to `spec` itself under `depth_escalation=auto`, or after the user's confirmation under `ask`, and a worker reports the need as a problem instead (`CAP-HARN-agent-guidance`,
  `CAP-DLV-project-policy`); the agent adds a spec Unit on `dev-<slug>` in the current work environment with no close,
  new slug or new worktree, first starting that branch in the current checkout when it is missing, which carries the
  uncommitted changes over (`CAP-WT-task-worktrees`), and records the agreed intent, depth escalation reason and the work so far in `spec.md`; resumes at
  step 7.

---

## 4. Postconditions

- **Success guarantee**: An SDD task follows exactly one workflow `sdd-<planning-depth>[-<task-kind>]`, named by the
  bound Unit or, for a session, by the agreement in the conversation. The task is authorized only by the explicit
  instruction; no task-intent approval record is created. A deferred request retains its rationale without a task. Formal drafts retain their provenance.
- **Minimal guarantee**: No approval is inferred. A refused `devkit spec new` leaves the workspace unchanged. A policy
  error stops policy-dependent work. A depth is never lowered except through a proposal's handoff or the user's
  decision at pickup.

---

## 5. Acceptance Criteria (Given / When / Then)

### Scenario 1: A contract change becomes a bound spec bundle
- **Covers**: main success scenario
- **Given**: the policy reports `[GIT_POLICY: worktree=auto ...]`, the agent keeps the task in the current checkout
  on `dev-<slug>`, and the request changes a documented contract with a clear direction
- **When**: the agent runs `devkit spec new <slug>`
- **Then**: `specs/<YYYY-MM>/<YYYYMMDD>-<slug>/` holds skeleton-marked `spec.md`, `plan.md` and `tasks.md`,
  `spec.md` is bound to `sdd-spec-feature` with no `kind` field, and the output ends with
  `[NEXT_CMD: uv run devkit workflow next --unit <dir>]`

### Scenario 2: Orientation recommends actionable queued work
- **Covers**: 1a
- **Given**: queued drafts exist and no Unit is in progress
- **When**: `spec-next` orients the agent
- **Then**: it recommends an eligible draft in the milestone, priority and size order of `CAP-DLV-backlog-and-milestones`,
  reports decomposition or milestone cleanup as Backlog actions, and leaves explicit task instructions and milestone transitions
  to the user

### Scenario 2a: A continuation runs no playbook search
- **Covers**: 1b
- **Given**: a Unit is in progress and the user asks to continue it
- **When**: the agent enters the `spec` skill
- **Then**: it runs no `devkit playbook search` and offers no playbook

### Scenario 2b: A matching playbook is offered in one line
- **Covers**: 1c
- **Given**: the user asks to triage the open feedback files, and the synchronized `feedback-hygiene` playbook's
  description names that operation
- **When**: the agent takes in the request
- **Then**: it names `feedback-hygiene` in one line with its classification statement, runs nothing before the user
  confirms, and offers no candidate the user declined earlier in the conversation

### Scenario 2c: An explicit research invocation is not intake
- **Covers**: 1e
- **Given**: an SDD repository with `development:core` and `deep-research:core` selected
- **When**: the user invokes `/deep-research compare directions for X`
- **Then**: the agent runs no `devkit playbook search`, states no classification, and creates no proposal, spec bundle,
  gate record or envelope

### Scenario 3: An invalid main boundary policy stops routing
- **Covers**: 2a
- **Given**: `.devkit/config.toml` sets `[workflow.approvals] plan-accept = "off"`
- **When**: the agent runs `devkit spec policy`
- **Then**: the command fails with `SPEC_CONFIG_INVALID`, and the agent starts no policy-dependent work

### Scenario 4: A session task leaves no records
- **Covers**: 3a
- **Given**: a request with nothing to decide before implementation and no contract impact
- **When**: the agent classifies it as `session` and agrees the intent in the conversation
- **Then**: it follows the stages of `devkit workflow show sdd-session-<task-kind>`, and no Unit, envelope, gate record
  file or reconcile document is created

### Scenario 5: An open direction starts as a draft proposal
- **Covers**: 3b
- **Given**: a request whose direction must be decided before implementation
- **When**: the agent runs `devkit spec proposal new <slug>`
- **Then**: `docs/work/proposals/PROP-<slug>/proposal.md` exists with `status: draft`, bound to `sdd-proposal`, and the
  output ends with `[NEXT_CMD: uv run devkit workflow next --unit docs/work/proposals/PROP-<slug>]`

### Scenario 6: Queued requests retain repository provenance
- **Covers**: 3c
- **Given**: a formal draft must be decomposed
- **When**: the agent follows Backlog
- **Then**: it creates draft proposals, optionally lists their IDs in a global or namespace milestone, and preserves
  `decomposed_from` and `supersedes` through handoff without requiring an external tracker

### Scenario 7: A required worktree hosts the task
- **Covers**: 4a
- **Given**: the policy reports `[GIT_POLICY: worktree=required ...]` for a `spec`-depth task
- **When**: the agent starts the activity branch with `devkit worktree start dev-<slug>`
- **Then**: the branch runs in its own task worktree, and the spec bundle is created there

### Scenario 8: Spec creation refuses another branch
- **Covers**: 5a
- **Given**: a Git checkout on a branch other than `dev-<slug>`
- **When**: the agent runs `devkit spec new <slug>`
- **Then**: the command exits `2` with `SPEC_WRONG_BRANCH`, whose `[FIX]` starts or continues `dev-<slug>`, and
  nothing is written

### Scenario 9: Spec creation refuses a taken slug
- **Covers**: 5b
- **Given**: a document declares `PROP-<slug>`
- **When**: the agent runs `devkit spec new <slug>`
- **Then**: the command exits `2` with `SPEC_EXISTS`, `[TARGET]` lists the document, and nothing is written

### Scenario 10: A defect with a spec takes the spec bugfix workflow
- **Covers**: 5c
- **Given**: an observed behavior contradicts an existing contract and its current, expected and preserved behavior
  must be written down
- **When**: the agent runs `devkit spec new <slug> --task-kind bugfix`
- **Then**: the bundle holds only `spec.md`, bound to `sdd-spec-bugfix`, and the `reproduce` stage stays open until a
  `red` envelope records `checks.reproduced`

### Scenario 11: An unresolved task scope waits for clarification
- **Covers**: 6a
- **Given**: a task instruction leaves verification unresolved
- **When**: the agent prepares work
- **Then**: it clarifies verification before dependent work, without creating an intent approval record

### Scenario 12: A retired intent setting is ignored visibly
- **Covers**: 6b
- **Given**: configured plan-intent is ask, auto or off
- **When**: the agent runs `devkit spec policy`
- **Then**: output omits the retired gate and returns SPEC_APPROVAL_KEY_IGNORED with removal advice

### Scenario 13: A withdrawn instruction stops further work
- **Covers**: 6c
- **Given**: an instructed task has not begun implementation
- **When**: the user withdraws the instruction
- **Then**: the agent starts no Development stage and creates no intent-decline record

### Scenario 14: A session that needs a contract change is raised to `spec`
- **Covers**: \*a
- **Given**: a `session` task turns out to need a contract change or a Living Spec change during Development, beyond the
  separate commit recording a lasting answer in Intent with any required ADR and changing no current rule or ADR decision, and the policy reports
  `[ROUTING_POLICY: depth_escalation=auto]`
- **When**: the agent raises its depth
- **Then**: it adds a spec Unit with `devkit spec new <slug>` on `dev-<slug>` in the current work environment (first
  starting that branch with `devkit worktree start dev-<slug> --no-worktree`, which carries the uncommitted changes,
  when it does not exist yet), records the agreed intent and the work so far, and continues from the workflow's
  next stage, keeping the changes made so far

### Scenario 15: An explicit API change alongside ordinary work
- **Covers**: 1, 1d, 1g
- **Given** a project with an Adaptive default and ready SDD assets
- **When** the user starts an API change with `/spec`, resumes it and starts a separate ordinary request
- **Then** the API change retains its SDD checks and approvals, and the separate request uses Adaptive checks
  without an SDD Unit

### Continue after a change or context loss

| Covers | Given | When | Then |
| --- | --- | --- | --- |
| 2s | A release was judged ready from a local test | The user withdraws permission and a passing report arrives late | The Host holds publication and the readiness claim, keeping only the independently verified test result. |
| 2s | The Host works without notes | The Host reissues a verified review-only brief | The agent inspects the diff before considering earlier work. |
| 2r | A reader missed the message and forgot its assignment | The Host reissues the latest brief | The reader checks the changed file without writing. |
| 2s | The Host has a local-only review constraint | The user also reserves staging | The next reminder includes both limits and the revised check. |
| 2r | The Host saved progress when binding from a temporary worktree | The temporary worktree is gone | The retained checkout still offers the next check and access to full progress. |
| 2r | A Host has several pages of notes | The relevant instruction is clipped | The Host inspects that row, confirms the original request, and checks all remaining decisions before resuming. |
| 2s | Two notes are affected and only one can be updated safely | The Host saves the correction | The second note remains stale and the handoff preserves the uncovered restriction. |
| 2r | A Host forgot the task | The Host runs bare refresh | The reminder gives the corrected check without other threads’ data. |
| 2r | The Host has only a reminder | The original evidence cannot be recovered | The Host requests confirmation and holds the work. |
| 2r | A delegate loses context during review | The Host confirms a changed scope | The delegate rechecks the affected files before continuing. |
| 2r | An edit followed the last save | The Host compares the handoff and files | The Host preserves the edit and holds a retry with an uncertain effect. |
| 2r | A fresh checkout has only the project handoff | The Host verifies the original task and finds an unmerged file missing | The Host identifies the next check and waits for the source before running it. |

### Scenario 16: Recover a pickup race
- **Covers**: 1q, 2q
- **Given**: one clone selects Adaptive by default and another explicitly selects SDD
- **When**: the Adaptive pickup publishes first but loses its acknowledgment
- **Then**: the first clone recovers the same task after a default change and the competing clone leaves the published workspace intact

### Scenario: One explicit task leaves the project default intact

- **Given** a project with `development:core` and docs selected,
- **When** a developer starts a new `/spec` task under Adaptive or a new `/adaptive-dev` task under SDD,
- **Then** the task follows the explicit entry. A subsequent ordinary request follows the project default.
  Resuming the earlier task still uses its original evidence.
- **Covers**: task choice and continuation under `CAP-DIST-sync-and-transactions`.
