---
id: UC-plan-and-hand-off-a-proposal
aliases:
  - UC-incubate-and-hand-off-a-proposal
title: Plan a Proposal and Hand It Off to a Spec
summary: "An AI coding agent plans an explicitly requested proposal, reviews its committed direction, then accepts or hands it off under independent approval policy while preserving decisions, materials, acceptance evidence and references."
area: delivery
primary_actor: AI coding agent (Host)
supporting_actors:
  - User (instructs Planning, answers Planning questions, gives plan-accept)
  - scout
  - challenger
  - planning-worker (orchestrated mode only)
  - git-operator (reusable lifecycle executor in orchestrated mode)
status: active
entrypoints:
  - packages/devkit-development/src/devkit_spec/features/delivery/usecases/native_plan_accept.py
  - packages/devkit-development/src/devkit_spec/features/delivery/cli/proposals.py
  - packages/devkit-development/src/devkit_spec/features/delivery/usecases/native_handoff.py
  - packages/devkit-development/src/devkit_spec/bundles/development/bundle/skills/spec-review-proposal/SKILL.md
  - packages/devkit-development/src/devkit_spec/features/policy/cli/commands.py
  - packages/devkit-development/src/devkit_spec/bundles/development/bundle/subagents/git-operator.md
created_at: 2026-10-13
capabilities:
  - CAP-HARN-agent-guidance
  - CAP-DLV-proposal-handoff
  - CAP-DLV-delivery-roles
  - CAP-DLV-proposal-planning
  - CAP-DLV-spec-bundles
  - CAP-DLV-delivery-workflows
  - CAP-DLV-proposal-acceptance
  - CAP-DLV-proposal-authoring
---

# [UC-plan-and-hand-off-a-proposal] Plan a Proposal and Hand It Off to a Spec

## 1. Goal

- **Goal**: The agent turns a request whose direction is open into a direction the user accepted on evidence and a
  spec bundle that carries it, so that the delivery that follows starts from a consistent Living Spec instead of
  dangling links to a deleted proposal.
- **Scope**: the `sdd-proposal` workflow, `devkit spec proposal new|padr|check|accept|accept-plan|handoff` (`accept`
  with `--direct` only) and the `spec` skill's Planning and Backlog procedures.
- **Trigger**: The agent classifies a request as `proposal` depth (`UC-route-development-intent`, extension 3b), or
  the user picks a queued draft.
- **Preconditions**: The repository has `devkit-development` installed with the `sdd-proposal` and `sdd-spec-<task_kind>`
  workflows available.

---

## 2. Main Success Scenario

1. The agent creates a draft proposal bound to `sdd-proposal` in Backlog, and states the explicitly requested
   scope and proposed Planning effort at intake (`CAP-DLV-proposal-planning`,
   `CAP-DLV-delivery-workflows`).
2. The agent starts Planning on `plan-<slug>` and sets the proposal in review (`CAP-DLV-delivery-workflows`).
   At each entry the direct Host or Planning worker reads project Steering in full before framing options
   (`CAP-HARN-agent-guidance#sdd-design-reading`). Early evidence gathering can proceed independently.
3. The agent gathers evidence through `scout` and criticism through `challenger` as the Planning effort requires,
   records change-specific formal responsibility/source/maintenance impact in the blueprint, records their returns,
   records qualifying technical choices as PADRs, and writes each rule of a capability or invariant document the
   proposal adds or changes as a rule draft in the blueprint, listing its owner document in the blueprint's `targets`;
   those documents stay untouched until Development (`CAP-DLV-delivery-workflows`, `CAP-DLV-proposal-planning`).
4. The agent puts every open question to the user in one round, folds the answers into the proposal,
   drafting lasting answers in the blueprint and updating applicable PADRs,
   refines the Development effort hint, and records fresh feedback-sweep coverage before each return to the user
   (`CAP-DLV-delivery-workflows`).
5. After the final Planning commit, the agent reviews the proposal, PADRs and envelopes, and presents findings to the user
   (`CAP-DLV-proposal-planning`).
6. The user accepts the direction. For optional notes in the Planning checkout, the Host preserves
   applicable findings and retires stopped bindings with active evidence before composed acceptance
   (`CAP-HARN-agent-guidance#retire-before-removal`). The agent records acceptance and status in one step
   (`CAP-DLV-proposal-planning`).
7. The agent integrates the Planning branch under `plan-accept`'s authority, with final verification pending. The
   Host synchronizes the landed runtime in fresh processes, regenerates and commits required artifacts, and runs
   final checks against the saved premerge target SHA. Only passing checks complete Planning delivery
   (`CAP-DLV-delivery-workflows`).
8. With `proposal-handoff` authority, the agent starts `dev-<slug>` and hands the proposal off: the system creates the
   spec bundle bound to `sdd-spec-<task_kind>`, promotes the PADRs to accepted ADRs and writes the "Superseded in
   part by" line into each ADR a PADR's `supersedes` names that is not `superseded`, moves materials and open
   feedback, copies the blueprint including any Intent draft, carries the `plan-accept` record by name, rewrites what pointed into the proposal and
   removes it (`CAP-DLV-proposal-planning`, `CAP-DLV-spec-bundles`).
9. The agent rereads the rewritten references and fixes unresolved links: after the composed handoff, which committed
   its own transaction, in a later Host commit on `dev-<slug>` before a worker starts; after the plain handoff, in
   the commit of its writes. It then follows the spec workflow's next stage (`CAP-DLV-proposal-planning`).

### From acceptance to handoff

This example follows steps 5–9 with both `plan-accept` and `proposal-handoff` set to `ask`.

```mermaid
sequenceDiagram
    actor User
    participant Host
    participant devkit
    Host->>User: 5. Present the review findings
    User-->>Host: 6. Accept the direction
    Host->>devkit: 6–7. Record acceptance and integrate Planning
    devkit-->>Host: 7. Planning landed, checks pending
    Host->>Host: 7. Verify the landed result
    Host->>User: 8. Request a handoff to Development
    User-->>Host: 8. Authorize the handoff
    Host->>devkit: 8. Hand off the proposal
    devkit-->>Host: 8. Spec and rewritten references
    Host->>Host: 9. Check the references
```

---

## 3. Extensions

- **1q.** For a neutral request the Host verifies the published source and continuation before guarded in-place adoption (`CAP-DLV-proposal-authoring`). Continue to step 2 only after publishing the draft. Missing workflow or conflicting evidence stops adoption before mutation.

- **2a.** The draft's direction is settled and nothing needs Planning: on the user's explicit acceptance the agent
  checks eligibility read-only on the base checkout, sweeps the acceptance session and records a direct acceptance,
  with no Planning branch, run, effort or `worker` envelope (`CAP-DLV-proposal-planning`); resumes at step 7.
- **2b.** A direct acceptance fails a condition (`needs_decompose`, `supersedes`, an envelope hold,
  a checkout other than the base): the system refuses with `SPEC_PROPOSAL_NOT_ELIGIBLE`,
  listing every failed condition, and writes nothing (`CAP-DLV-proposal-planning`); resumes at step 2 or the use
  case ends.
- **2c.** At pickup the user decides that a queued draft without PADRs is `session` work.
  For optional Planning notes, the Host preserves applicable findings and open checks, rereads the destination
  and retires stopped bindings while evidence is active (`CAP-HARN-agent-guidance#retire-before-removal`).
  Missing proof holds deletion. The agent deletes the draft in one base commit that preserves
  its open feedback and does the work as a session under a new slug
  (`INV-request-ownership#session-reclassification`). If reclassification discards Planning work, the user's confirmation covers
  that branch too. The agent keeps lasting answers from the branch in Intent before discarding it.
  If the session ends without integration and the user chooses recovery, the agent restores the draft
  while retaining the decisions and their sources (`ADR-delivery-classification`). The use case ends.
- **2d.** Planning finds that the proposal must be split: the run restores the capability and invariant documents its
  blueprint targets to their merge-base content, returns the proposal as a draft marked for decomposition and closes its
  open questions; the agent integrates the return, removes the Planning branch, and Backlog creates the
  child drafts once the proposal check passes on the base (`CAP-DLV-proposal-planning`). A leftover branch
  has no effect on eligibility. The use case ends.
- **5a.** The user rejects the direction. For optional Planning notes, the Host preserves applicable findings
  and open checks, rereads the destination and retires stopped bindings while evidence is active
  (`CAP-HARN-agent-guidance#retire-before-removal`). Missing proof holds deletion.
  From the base checkout the agent writes one base commit that carries the
  rejection ADR when the rejection is lasting, the Intent record of each answer for later cases and any supporting ADR
  (`CAP-DLV-delivery-workflows#one-recorder-for-a-lasting-answer`), the research still useful, the open feedback and the prerequisite
  disposition, deletes the draft, and states the user's decision and reason as a decision sentence, never a quote,
  in its message. The agent discards the Planning branch unmerged with `devkit worktree finish plan-<slug> --discard`
  (`CAP-DLV-proposal-planning`); the use case ends.
- **5b.** The workflow does not open `plan-accept` (a missing feedback sweep, an envelope hold): the system refuses
  with `SPEC_PROPOSAL_APPROVAL_NOT_READY`, lists the unmet checks and holds, and writes nothing
  (`CAP-DLV-proposal-planning`); resumes at step 4.
- **5c.** The owning base and the prospective source both set `plan-accept` to `auto`: the agent records the
  acceptance by policy, reported as policy, never as the user's consent (`CAP-DLV-proposal-planning`); resumes at
  step 6.
- **6a.** The moved target changed the reviewed proposal directory or conflicts with Planning: acceptance refuses before its first write; the Host resolves and reviews that scope before retry (`CAP-DLV-proposal-planning`); resumes at step 5.
- **7a.** The Host starts Development from the retained base checkout: under `proposal-handoff=ask` it presents the
  accepted plan, the setup and worktree effects and the Development effort defaulting to the `dev_effort` hint, and
  only after the user's conversational approval invokes or delegates `devkit spec proposal handoff <slug> --effort <level>`; under
  `auto` it uses the same command with `--effort` equal to `dev_effort`. In orchestrated mode it reuses
  git-operator with exact job identity/current authority, retains handoff acceptance and returns source link repairs
  to the implementer (`CAP-DLV-delivery-workflows`). A prerequisite that does not hold refuses
  with its own code before any effect (exit `2`): `SPEC_HANDOFF_NOT_READY` (not accepted, needs decomposition or
  Planning incomplete), `SPEC_HANDOFF_BASE_DIRTY`, `SPEC_HANDOFF_WORKTREE_CONFLICT` or `SPEC_PROPOSAL_WRONG_WORKTREE`
  (off the retained base checkout); a base, plan or policy change since its check is `SPEC_HANDOFF_STALE`. When the new worktree no longer holds the reviewed base
  commit or setup changed its files, the command keeps the worktree and reports `status=needs_recovery` with
  `SPEC_HANDOFF_STALE` (exit `1`) for inspection (`CAP-DLV-proposal-planning`); resumes at step 8. A completed handoff
  has committed its transaction once as a direct child of the reviewed base and reports that `commit`; a git-operator
  result carries `checks.worker_input` (`head`, `dirty_paths`), which the Host compares with its own Git observation
  before starting a worker, which starts on that `head` or on the Host's own later link-fix commit
  (`CAP-DLV-delivery-workflows`). When `git commit` refuses the handoff transaction, the
  command reports `status=needs_recovery` with `SPEC_HANDOFF_COMMIT_REFUSED`, the commit output and every dirty path,
  `commit=-` and a next action instead of a next command (exit `1`), and keeps the writes staged; the Host fixes the
  cause in `dev-<slug>` and commits there instead of rerunning (`CAP-DLV-proposal-planning`); resumes at step 9. When
  the commit lands but is not one clean direct child of the reviewed base (a hook left files or rewrote history), the
  command reports `status=needs_recovery` with `SPEC_HANDOFF_STALE`, the landed `commit` and the parents or dirty
  paths, and a next action instead of a next command; the Host repairs `dev-<slug>` in place instead of rerunning
  (`CAP-DLV-proposal-planning`); resumes at step 9.
- **7b.** The proposal is not `accepted`: the system refuses with `SPEC_PROPOSAL_NOT_APPROVED` and writes nothing
  (`CAP-DLV-proposal-planning`); the agent asks the user; resumes at step 5.
- **7c.** The proposal says `accepted` without its recorded `plan-accept`: the system refuses with
  `SPEC_PROPOSAL_ACCEPTANCE_UNRECORDED` and writes nothing; without a `worker` envelope the user's acceptance is
  repaired with a direct acceptance on the base, with one the user decides on reverting the Planning merge
  (`CAP-DLV-proposal-planning`); the use case ends.
- **7d.** The checkout is not on `dev-<slug>`: the system refuses with `SPEC_PROPOSAL_WRONG_WORKTREE` before reading or
  writing (`CAP-DLV-proposal-planning`); the agent starts or continues `dev-<slug>`; resumes at step 7.
- **7e.** The proposal's `task_kind` is `bugfix`: the spec bundle holds only `spec.md`, bound to `sdd-spec-bugfix`,
  with the target area and boundaries in its carried notes (`CAP-DLV-proposal-planning`, `CAP-DLV-spec-bundles`);
  resumes at step 8.
- **7f.** A write fails during the handoff: the system rolls back what it wrote and moved, keeps the proposal and
  reports `SPEC_PROPOSAL_HANDOFF_FAILED` (`CAP-DLV-proposal-planning`); resumes at step 7.
- **7g.** The base moved since Planning and the prospective Git merge and proposal scope checks pass: the composed acceptance
  lands it with no merge into `plan-<slug>`, the landed merge having the moved base as first and the acceptance commit
  as second parent, and its result carries `target_sha` (the merged base), `landed_sha` and `verification=pending` (`CAP-DLV-proposal-planning`); resumes at step 8.
- **8a.** A sibling draft in its own Planning cites the handed-off proposal: the handoff rewrites its `depends_on` and
  references; when the sibling's Planning merges first and merging the base into `dev-<slug>` conflicts in
  `docs/work/proposals/PROP-<other>/`, the Host takes the base version and runs `devkit rules fix` on it
  (`CAP-DLV-proposal-planning`); resumes at step 9.

- **7h.** Composed acceptance lands: it returns pending verification and an unstarted handoff continuation. The Host synchronizes the landed runtime, runs final checks, then invokes handoff in a fresh process with unchanged authorized scope and effort (`CAP-DLV-proposal-planning`); resumes at step 7.

## 4. Postconditions

- **Success guarantee**: A Planning proposal is reviewed at its final committed source before its acceptance. One spec bundle `SPEC-<slug>` replaces the proposal and is bound to `sdd-spec-<task_kind>`.
  Its PADRs are accepted ADRs, its materials and settled feedback live under `docs/reference/materials/`, its open feedback
  sits in the spec with unchanged IDs, statuses and observation dates, and its `plan-accept` record
  is carried by name. Live references name the spec and the ADRs. After a direct acceptance the same holds without a
  Planning run.
- **Minimal guarantee**: Approval is never inferred. A refused acceptance or handoff prerequisite writes nothing, a
  failed handoff write rolls back and keeps the proposal for a rerun, and a refused handoff commit keeps the
  handoff's writes staged and uncommitted in `dev-<slug>`. A rejected or deleted proposal keeps its open feedback
  until it is preserved in the month-level backlog.

---

## 5. Acceptance Criteria (Given / When / Then)

### An unexpected project goal shapes the first option

- **Covers**: main success scenario
- **Given**: the last project topic calls for keyboard access
- **When**: the direct Host or Planning worker starts comparing checkout designs
- **Then**: the first option already accounts for keyboard access, including when planning for a package.

### Scenario 1: An accepted proposal is handed off
- **Covers**: main success scenario
- **Given**: a proposal bundle with `status: accepted` and its recorded `gate:plan-accept`, one PADR and a non-empty
  `materials/`, in a checkout on `dev-<slug>`
- **When**: the agent runs `devkit spec proposal handoff <slug>`
- **Then**: `specs/<YYYY-MM>/<YYYYMMDD>-<slug>/` exists with `spec.md` bound to `sdd-spec-feature`, the PADR is an
  accepted ADR under `docs/direction/decisions/<YYYY-MM>/`, the materials are under `docs/reference/materials/<YYYY-MM>/<YYYYMMDD>-<slug>/`,
  the proposal directory is gone, and the output lists `[PROMOTED_ADR: ...]`, `[MATERIALS: ...]` and
  `[NEXT_CMD: uv run devkit workflow next --unit <dir>]`

### Scenario 2: The proposal's approvals carry by name
- **Covers**: main success scenario
- **Given**: an accepted proposal whose unit recorded `gate:plan-accept` by the user
- **When**: the agent hands it off
- **Then**: the spec holds only the acceptance request as a decision record with note `PROP-<slug>: <the record's note>`
  (`PROP-<slug>` when the record has none), reported as `[CARRIED_GATE: ...]`; no intent approval record is carried,
  and `plan-accept` satisfies no spec stage

### Scenario 3: References into the proposal follow it
- **Covers**: main success scenario
- **Given**: a use case that cites the proposal by ID and links its `proposal.md`
- **When**: the handoff completes
- **Then**: the ID now names the spec and the link points at `spec.md`, each reported as a `[REWRITTEN: ...]` line,
  and a `SPEC_PROPOSAL_REFS_REWRITTEN` notice asks the agent to reread the rewritten sentences

### Scenario 4: Planning observations follow the outcome
- **Covers**: main success scenario
- **Given**: a proposal with open and settled feedback, captured inside its own write boundary
- **When**: Planning returns to the user and the proposal is later handed off
- **Then**: each enabled run sweep has fresh recorded coverage, open feedback enters the spec with unchanged IDs,
  statuses and observation dates, settled feedback is preserved as material, and Development supplies its own sweep

### Scenario 5: A settled draft is accepted directly
- **Covers**: 2a
- **Given**: an explicitly requested draft with neither `needs_decompose` nor `supersedes`, no
  envelope hold, a swept acceptance session, in the base checkout on its base branch
- **When**: after the user's explicit acceptance the agent runs `devkit spec proposal accept <slug> --by user --direct
  --note "<reason>"`
- **Then**: `proposal.md` says `status: accepted`, `gate:plan-accept` is recorded with the note `direct acceptance,
  Planning skipped: <reason>; task_kind <kind> confirmed`, and the output is one `[ACCEPTED: ... form=direct ...]`
  line

### Scenario 6: An ineligible draft is not accepted directly
- **Covers**: 2b
- **Given**: a draft that carries `needs_decompose: true` or `supersedes`
- **When**: the agent runs `devkit spec proposal accept <slug> --by user --direct --note "<reason>"`
- **Then**: the command exits `2` with `SPEC_PROPOSAL_NOT_ELIGIBLE` listing each failed condition as a `blocking:` or
  `pending:` detail, and writes nothing

### Scenario 7: Deletion without handoff preserves open work
- **Covers**: 2c, 2d, 5a
- **Given**: rejected or decomposed proposal feedback, or a queued draft the user decided to do as a `session` task at
  pickup
- **When**: the Host deletes the original proposal
- **Then**: open feedback is preserved once in the month-level backlog with retrievable historical context and valid
  current references; invalid input, collisions or unresolved live dependencies prevent deletion

### Scenario 8: Backlog checks the draft even when a Planning branch exists
- **Covers**: 2d
- **Given**: a draft whose `plan-<slug>` branch exists locally or as a fetched remote branch
- **When**: the agent runs `devkit spec proposal check <slug>` before splitting it
- **Then**: an unchanged, eligible draft passes. If the source changes before splitting, reread it and reconsider the split.

### Scenario 9: A rejected proposal never reaches the base
- **Covers**: 5a
- **Given**: a proposal in review on its `plan-<slug>` branch whose direction the user rejects
- **When**: the agent follows the rejection
- **Then**: one base commit deletes the draft and carries what is kept, `plan-<slug>` is discarded with
  `devkit worktree finish plan-<slug> --discard` without being merged, and no `status: rejected` appears on the base

### Scenario 10: An unopened acceptance gate refuses the acceptance
- **Covers**: 5b
- **Given**: a proposal in review on `plan-<slug>` whose `collect-feedback` sweep is missing
- **When**: the agent runs `devkit spec proposal accept-plan <slug> --by user --mode accept_only` from the base checkout
- **Then**: the command exits `2` with `SPEC_PROPOSAL_APPROVAL_NOT_READY`, `[DETAIL]` lists the unmet checks and
  holds, and nothing is written: `proposal.md` stays `reviewing` and no `gate:plan-accept` record exists

### Scenario 11: Policy accepts the direction
- **Covers**: 5c
- **Given**: the owning base and the proposal's branch both set `[workflow.approvals] plan-accept = "auto"`
- **When**: the agent runs `devkit spec proposal accept-plan <slug> --by policy --mode accept_only` from the base
  checkout
- **Then**: the proposal is `accepted` with `gate:plan-accept` recorded by `policy`, and the report names the policy,
  never a user approval

### Scenario 12: Host-authorized CLI handoff starts Development with a chosen effort
- **Covers**: 7a
- **Given**: an accepted proposal on a clean base checkout under `proposal-handoff=ask`
- **When**: the Host presents the findings and setup/worktree effects, receives the user's conversational approval, then
  runs `devkit spec proposal handoff <slug> --effort high`
- **Then**: `dev-<slug>` and its worktree exist, the handoff ran there and committed its transaction once as a direct
  child of the reviewed base, the worktree is clean, and the result returns `status=handed_off` with effort `high`
  and `commit` equal to the worktree HEAD; without the user's decision, the Host does not invoke the command

### Scenario 13: Approval is never inferred
- **Covers**: 7b
- **Given**: a proposal with `status: draft` or `reviewing`: `plan-accept` was not given
- **When**: the agent runs `devkit spec proposal handoff <slug>`
- **Then**: the command exits `2` with `SPEC_PROPOSAL_NOT_APPROVED`, whose `[FIX]` names `devkit spec proposal
  accept-plan` after Planning or `devkit spec proposal accept --direct` for an eligible draft, and writes nothing

### Scenario 14: An unrecorded acceptance is refused
- **Covers**: 7c
- **Given**: a proposal bound to `sdd-proposal` that says `accepted` without its recorded `gate:plan-accept`
- **When**: the agent runs `devkit spec proposal handoff <slug>`
- **Then**: the command exits `2` with `SPEC_PROPOSAL_ACCEPTANCE_UNRECORDED` and writes nothing

### Scenario 15: Handoff refuses another branch
- **Covers**: 7d
- **Given**: an accepted proposal in a checkout on its base branch
- **When**: the agent runs `devkit spec proposal handoff <slug>`
- **Then**: the command exits `2` with `SPEC_PROPOSAL_WRONG_WORKTREE`, whose `[FIX]` starts or continues `dev-<slug>`,
  and nothing is read or written

### Scenario 16: A defect proposal hands off to the bugfix workflow
- **Covers**: 7e
- **Given**: a proposal created with `--task-kind bugfix` and accepted
- **When**: the agent hands it off
- **Then**: the spec bundle holds only `spec.md`, bound to `sdd-spec-bugfix`, and the proposal's target area and
  boundaries appear in its `### Target Area & Boundaries` notes

### Scenario 17: A failed handoff write keeps the proposal
- **Covers**: 7f
- **Given**: an accepted proposal whose materials move fails partway (for example, a read-only destination
  directory)
- **When**: the agent runs `devkit spec proposal handoff <slug>`
- **Then**: the command exits `2` with `SPEC_PROPOSAL_HANDOFF_FAILED`, what was written is removed, what was moved is
  moved back, and the proposal stays for a rerun

### Scenario 18: Proposal review briefing can be viewed before acceptance
- **Covers**: main success scenario, step 5
- **Given**: a Planning proposal ready for `plan-accept`
- **When**: the agent or user runs `devkit spec proposal report <slug>`
- **Then**: the briefing template is rendered for that source SHA without requiring shared artifact publication

### Scenario 19: Orchestrated mode reuses git-operator for handoff
- **Covers**: 7a
- **Given**: an accepted proposal and a git-operator already used for preparation in this conversation/repository
- **When**: the Host supplies exact current handoff authority, refs and effects
- **Then**: that identity executes the guarded handoff and reports the observed Unit/worktree and checks, while the
  Host retains the decision and validates the result

### Scenario 20: Lost operator identity grants no remembered authority
- **Covers**: 7a
- **Given**: a later handoff job whose previous git-operator identity is unavailable
- **When**: the Host starts a fresh operator
- **Then**: it reconstructs current CLI/Git state and requires current job authority before mutation; missing
  authority preserves resources and returns needs_input to the Host

### Scenario 21: A refused handoff commit keeps the writes for the Host
- **Covers**: 7a
- **Given**: an accepted proposal on a clean base checkout and a commit gate that refuses the handoff commit
- **When**: the Host runs `devkit spec proposal handoff <slug> --effort low`
- **Then**: the command exits `1` with `[HANDOFF_STOPPED: ... commit=-]`, `[NEXT_ACTION: ...]` and no `[NEXT_CMD: ...]`,
  `SPEC_HANDOFF_COMMIT_REFUSED` carries the gate output and every dirty path, and `dev-<slug>` keeps the writes
  staged on the reviewed base head

### Scenario 22: git-operator reports worker input from Git
- **Covers**: 7a
- **Given**: a `handoff` or `prepare-worktree` job whose worktree has dirty paths after a zero-exit CLI result
- **When**: git-operator returns
- **Then**: `checks.worker_input` lists them with the observed `head`, each is a `remaining_effects` entry, the role
  status is `needs_input`, and the Host compares them with its own Git observation before starting a worker

### Scenario 23: A sibling conflict takes the base version
- **Covers**: 8a
- **Given**: a sibling draft whose `depends_on` the handoff rewrote, and its Planning merged into the base first
- **When**: merging the base into `dev-<slug>` conflicts in `docs/work/proposals/PROP-<other>/`
- **Then**: the Host takes the base version and `devkit rules fix` rewrites its citations to `SPEC-<slug>`

### Scenario 24: A moved base is accepted without a base merge
- **Covers**: 7g
- **Given**: a proposal in review on `plan-<slug>` with Planning complete, and a base that moved with an unrelated
  change since `plan-<slug>` branched
- **When**: the agent runs `devkit spec proposal accept-plan <slug> --by user --mode accept_only`
- **Then**: the command exits `0` with `[ACCEPTED: PROP-<slug> status=accepted ...]` naming `target_sha` (the moved
  base), `landed_sha` (the new base HEAD) and `verification`; the acceptance commit's only parent is the reviewed
  `plan-<slug>` HEAD, and the landed merge has the moved base as first and the acceptance commit as second parent

### Scenario 25: Changed proposal scope is refused before acceptance
- **Covers**: 6a
- **Given**: a moved target changed the reviewed proposal directory
- **When**: the Host runs the composed acceptance (`devkit spec proposal accept-plan`)
- **Then**: it refuses with SPEC_PROPOSAL_APPROVAL_NOT_READY before the acceptance commit and leaves Planning available for review

### Scenario 26: Acceptance yields before fresh handoff
- **Covers**: 7h
- **Given**: accepted mode accept_and_handoff with authorized scope and selected effort
- **When**: the Planning merge lands
- **Then**: verification is pending and handoff is not_started; after synchronization and passing final checks, the Host invokes the fresh handoff command with retained authority and effort

### Scenario 27: An XL draft is planned like any other
- **Covers**: main success scenario, steps 1–2; 2d
- **Given**: a draft estimated `size: XL` (four dependent waves of one serial migration) without `needs_decompose`,
  and another draft that a Planning return marked `needs_decompose: true`
- **When**: the agent runs `devkit workflow next` for each and starts Planning on the first
- **Then**: the XL draft passes `intent-proposal`, attaches on `plan-<slug>` and may be accepted directly, because
  `size` is an advisory estimate that gates nothing; the returned draft reaches `collect-feedback` for its sweep and
  stays refused at attach, plan-accept, handoff and direct acceptance until Backlog splits it
  (`CAP-DLV-proposal-planning`)

### Change-specific formal impact

- **Given** a multi-role state/diagnostic change or a mechanism-only change,
- **When** the agent prepares the target blueprint and reviews the source-specific direction,
- **Then** affected formal owners and maintenance are selected; bounded unaffected reasons leave other roles unchanged.
- **Covers**: main success scenario, steps 3–5 (`CAP-DLV-proposal-planning`).

### Scenario 28: Adopt an exact request
- **Covers**: 1q
- **Given**: a committed queued request and matching SDD task exist
- **When**: the agent adopts it with an explicit task kind
- **Then**: the published bound draft preserves request text and pickup evidence, with ordinary approval gates intact
