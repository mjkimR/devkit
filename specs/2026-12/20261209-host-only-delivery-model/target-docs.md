---
id: PROP-host-only-delivery-model-target
title: Target Living Spec Structure for PROP-host-only-delivery-model
status: draft
proposal: SPEC-host-only-delivery-model
created_at: 2026-12-09
targets:
  - file: docs/architecture/ARCH-04-delivery-strategy.md
  - file: docs/architecture/ARCH-04-1-ecosystem-boundaries.md
  - file: docs/architecture/ARCH-04-2-delivery-policy.md
  - file: docs/capabilities/harness/CAP-HARN-agent-guidance.md
  - file: docs/capabilities/delivery/CAP-DLV-project-policy.md
  - file: docs/capabilities/delivery/CAP-DLV-delivery-roles.md
  - file: docs/capabilities/delivery/CAP-DLV-delivery-workflows.md
  - file: docs/capabilities/delivery/CAP-DLV-performance-pass.md
  - file: docs/capabilities/delivery/CAP-DLV-backlog-and-milestones.md
  - file: docs/capabilities/delivery/CAP-DLV-proposal-acceptance.md
  - file: docs/capabilities/delivery/CAP-DLV-review-refactor.md
  - file: docs/capabilities/delivery/CAP-DLV-workflow-definitions.md
  - file: docs/capabilities/distribution/CAP-DIST-agent-projections.md
  - file: docs/capabilities/distribution/CAP-DIST-content-packages.md
  - file: docs/capabilities/distribution/CAP-DIST-sync-and-transactions.md
  - file: docs/capabilities/distribution/CAP-DIST-manifest-spec.md
  - file: docs/capabilities/distribution/CAP-DIST-context-and-playbooks.md
  - file: docs/capabilities/distribution/CAP-DIST-workspace-ownership.md
  - file: docs/steering/glossary.md
  - file: docs/decisions/2026-10/20261022-configuration-language-and-rendering.md
  - file: docs/development/reference/distribution.md
  - file: docs/decisions/2026-11/20261102-orchestration-workers.md
  - file: docs/decisions/2026-10/20261022-proposal-acceptance.md
  - file: docs/decisions/2026-11/20261102-delivery-classification.md
  - file: docs/decisions/2026-11/20261110-verification-execution-ownership.md
  - file: docs/decisions/2026-11/20261102-mcp-runtime-and-shared-artifacts.md
  - file: docs/usecases/governance/UC-review-and-refactor-accumulated-slop.md
  - file: docs/usecases/governance/UC-speed-up-selected-slow-operations.md
  - file: docs/capabilities/delivery/CAP-DLV-proposal-planning.md
  - file: docs/capabilities/delivery/CAP-DLV-proposal-handoff.md
  - file: docs/usecases/delivery/UC-plan-and-hand-off-a-proposal.md
  - file: docs/decisions/2026-11/20261102-retire-native-approval-and-moved-ownership-clauses.md
  - file: docs/capabilities/integration/CAP-INT-mcp-services.md
  - file: docs/capabilities/worktree/CAP-WT-task-worktrees.md
  - file: docs/usecases/delivery/UC-drive-development-to-integration.md
  - file: docs/decisions/2026-11/20261102-local-and-pull-request-integration.md
  - file: docs/decisions/2026-11/20261102-test-selection-and-ci.md
  - file: docs/decisions/2026-12/20261207-spec-worktree-orchestrator.md
  - file: docs/decisions/2026-11/20261102-delivery-approval-and-lifecycle-authority.md
  - file: docs/development/ci-cd.md
---

# [Blueprint] PROP-host-only-delivery-model: Target Living Spec Structure

Planning turns 2 and 3 write the targets of the settled scope (`proposal.md` section 7): Phase 1 (retire `cloud-pr`,
the Cloud Agent and runner text, with the `ARCH-04-1-ecosystem-boundaries` correction), Phase 1b (remove the render
dimension), Phase 2 (fold plain `accept` into `accept-plan`, answer q1 a in historical Git `f5b7f8a2d297fc2aff72636da96b9c8823d544b8:docs/proposals/PROP-host-only-delivery-model/envelopes/answer-02.yaml`, section 5) and
the mode rename `local-orchestrated` to `orchestrated` (answer q2 b, section 6). Line numbers are at HEAD `ec554604f`
(turn 2) or `6419f1dea` (turn 3); cite rules by name, not number. Every draft below uses the new mode name.

## 1. System Capabilities Plan (docs/capabilities/)

### `CAP-HARN-agent-guidance`

4. **Host-mode classification**: Replaces **Classification**. WHILE the approach is SDD, the `spec` skill MUST classify work on `task-kind`, then `planning-depth`, then per activity
   the mode and `activity-effort`, after reading `devkit spec policy`, propose the classification for the user to
   state at intake (for `proposal` depth, scaffolding `planning_effort` and provisional `dev_effort` hints on
   `proposal.md`, refining `dev_effort` before `plan-accept`, and using `dev_effort` from `handoff` as the default
   Development start hint while recording confirmed run effort only on `worker-NN.yaml` envelopes), and drive the one
   workflow `sdd-<planning-depth>[-<task-kind>]` (`CAP-DLV-delivery-workflows`). `planning-depth` follows what must be
   settled before implementation, not size.
   Unit depths write `spec.md`, `plan.md` and `tasks.md` before production code; a `session` task writes no Unit,
   envelope, gate record file or reconcile document. The Host raises the depth on its own judgment (`[tool.spec]
   depth_escalation = "ask"`: after the user's confirmation), never lowers it except through a proposal's handoff or,
   on the user's explicit decision at pickup, the session reclassification of a queued draft
   (`ADR-delivery-classification`), and a `session` → `spec` raise keeps
   the work by adding a spec Unit; Development never returns to Planning, and a wrong direction is a close (depth
   escalation, supersede or abandon) under a new slug. The mode is chosen per activity: `direct` by default,
   `orchestrated` only on the user's instruction. Explicit user instructions take precedence.

Only the last sentence changes (`cloud-pr` dropped, `local-orchestrated` renamed `orchestrated`); on landing the rule keeps the name **Classification**, so its
rule ID stays.

### `CAP-DLV-project-policy`

6. **Host-mode Git policy levels**: Replaces **Git policy levels**. `[tool.spec] worktree` applies to `direct` mode only (`orchestrated` always runs each
   worker in a worktree): `"required"` runs every `spec` and `proposal`
   activity on its activity branch in a separate worktree; `session` depth is never required to. `"auto"` leaves the choice to the agent: a worktree when the
   checkout holds changes unrelated to the task (the user's uncommitted work must stay put), another task is in flight
   in the checkout, or the user asks; otherwise the current checkout, on the activity branch started with
   `devkit worktree start <branch> --no-worktree`.
   Switching branches in that checkout changes the branch seen by every session using its directory; another
   session can commit to the checked-out task branch. The direct user coordinates shared sessions and may choose
   a separate worktree for a session task. The orchestrated-mode Host coordinates workers, which still run
   in their own worktrees.
   `pull_request = "required"` integrates every task, `session` depth included, through a pull request (local
   integration, `IntegrationService.prepare`, is refused with `WORKTREE_PR_POLICY`); `"auto"` uses one when the task needs platform review or CI, the base branch refuses
   direct pushes, or the user asks, otherwise a local merge. The integration path does not choose the worktree: a task integrating
   through a pull request may run on its branch in the current checkout. Each `auto` choice and its reason are reported in the final change report's
   assumptions; an explicit user request naming the checkout or the integration path overrides the policy for that
   task only, recorded there too.

Only "`cloud-pr` uses the runner's checkout" is dropped and the mode name changes; on landing the rule keeps the name **Git policy levels**. Non-rule edit in "Feedback capture policy"
(line 262): "starts no new worker/Cloud Agent" becomes "starts no new worker".

### `CAP-DLV-performance-pass`

1. **Confirmed entry**: Replaces **Entry**. The playbook MUST run only when the user invoked or confirmed it; invocation, a scheduled trigger naming it and a clean measurement MUST NOT authorize a change, and IF the run is unattended, THEN it MUST stop at the decision round with nothing applied.

On landing the rule keeps the name **Entry**; "an external runner naming it" becomes "a scheduled trigger naming it"; the unattended boundary stays.
The Out-of-scope bullet "a scheduler or trigger (external runners, `ADR-playbook-retrieval`)" drops "external
runners".

### Non-rule capability edits

- `CAP-DLV-delivery-roles` §4.1.2 (lines 245-246): drop "Local and cloud share these obligations;" and "promises no
  Hub invocation or"; keep "optional inspect promises no automatic semantic ownership enforcement".
- `CAP-DLV-delivery-workflows` §2 Non-Goals, "Scope Excluded: a runner" (lines 55-57): becomes "Scope Excluded:
  runner evaluation. The executor declares `lint-ci-clean` and `merged` with `--given` and integrates each unit
  through the integration procedure; `class: runner` checks are declared, never evaluated." No new Host obligation
  is added. The "Planning runner" wording of `CAP-DLV-proposal-planning` (the Planning
  executor) is unrelated and stays.
- `CAP-DLV-workflow-definitions` check-class table (line 143): the `runner` row's evaluator "an external runner (CI);
  declared only" becomes "the executor; declared only".
- `CAP-DLV-review-refactor` Out of scope (line 35): drop "external runners" as in `CAP-DLV-performance-pass`.
- `CAP-DLV-backlog-and-milestones` (line 43): drop the "autohub dependency" wording from the Backlog routing line.
- `CAP-DLV-proposal-acceptance` (lines 53, 156): the "`cloud-pr` route (autohub)" labels go with the plain form
  (section 5).

### Render removal (`ADR-remove-execution-render-dimension`; prose, no numbered rule changes)

- `CAP-DIST-content-packages` §1 paragraph **Execution-aware bundle text** (lines 68-71): removed.
- `CAP-DIST-sync-and-transactions`:
  - receipt field bullet (line 97): becomes "`execution_environment`: no longer written; a receipt that carries it
    with `local` or `cloud` is read and the value ignored. It is the one key the strict reader tolerates beyond the
    current schema.";
  - strict reader paragraph (line 107): "unknown keys" gains "other than the tolerated `execution_environment`";
  - "Checkout-local configuration and execution" (lines 572-606): drop `[execution] environment` from the accepted
    local keys and `execution` from the shared keys (a present `[execution]` table becomes
    `CONFIG_LOCAL_KEY_FORBIDDEN` or `CONFIG_INVALID` like any unknown key); drop `execution_environment` from the
    `config show` object and `resolve_execution_environment`; drop "Cloud means interactive approval is
    unavailable ..."; drop the `sync --cloud`/`--local` paragraph, `--no-save --cloud` and the local-cloud-local round
    trip; keep `--no-save` for shared selection; retitle the section "Checkout-local configuration";
  - "Personal rendering and evidence": drop "Both use the same selected execution environment, so this dimension
    cannot bypass personal-output restrictions."; the `local-render.json` paragraph (line 617) binds the digest to
    the canonical receipt digest, effective bundle variables and presentation preferences only, and drops "Context
    validates this digest using the canonical receipt mode ..." and "personal evidence requiring that mode is stale
    until sync".
- `CAP-DIST-manifest-spec` (line 265): templates receive only the resolved `vars` mapping; drop the reserved
  `execution.environment` sentences and "Projectless planning uses `local`".
- `CAP-DIST-workspace-ownership`: the `local-render.json` tree comment (line 37) drops "render mode"; line 263 drops
  "Canonical execution mode is not a personal preference: ordinary sync may rewrite tracked managed/projection files
  when switching local/cloud." and "The receipt records actual render mode; no-save rendering MUST leave persisted
  runtime settings unchanged."
- `CAP-DLV-proposal-acceptance` (line 177): "environment" leaves the list of what the invocation binds.
- `docs/steering/glossary.md` (line 58): "excludes clone-local execution environment and publication authority"
  becomes "excludes publication authority".
- `CAP-DIST-agent-projections` (line 51): "render with resolved bundle variables and the canonical execution
  environment" becomes "render with resolved bundle variables".
- `CAP-DIST-context-and-playbooks` (line 103): drop the recorded render mode paragraph; context validates rendered
  bytes against the receipt without a render mode.
- `CAP-DLV-delivery-workflows` (lines 563-564): the "Rendered local/cloud" regression-test pointer becomes
  "Rendered guidance".

## 2. Use Cases Plan (docs/usecases/)

- `UC-review-and-refactor-accumulated-slop` (line 132) and `UC-speed-up-selected-slow-operations` (line 144): keep
  the "unattended run stops at the decision round" step; drop external-runner wording only.
- `UC-plan-and-hand-off-a-proposal`: the plain `accept` fold (section 5) and the mode rename (section 6).
- `UC-drive-development-to-integration`: the mode rename (section 6).

## 3. Architecture & Decision Impact (docs/architecture/ & docs/decisions/)

### Architecture (statement owner of the mode taxonomy and ecosystem boundaries)

- `ARCH-04-delivery-strategy`: Planning and Development rows (lines 54-55) and the Execution Mode node (line 75) name
  `direct · orchestrated` only.
- `ARCH-04-2-delivery-policy`: §1 principle 2 (line 22) lists `direct` and `orchestrated`; the flowchart edge `local-orchestrated` (line 59) becomes `orchestrated`; the worktree
  flowchart drops the `cloud-pr` branch (line 60); §4 drops the "Mode is cloud-pr?" decision (lines 85-87) so
  integration goes to the `pull_request` policy directly.
- `ARCH-04-1-ecosystem-boundaries` (correctness repair included in every scope):
  - summary and §1: autohub stays only as a sibling consumer that pins wheels and runs `devkit sync --locked`,
    `devkit run`, `devkit rules check` and `devkit.advisory` (runtime pinning point 2 stays); drop "cloud execution
    layer" and the `AH` node's "cloud execution & ops" label;
  - §2 autohub row (line 69): drop the PR runner dispatch and conversational approval role;
  - §3 Shared Data Contracts: remove the autohub Role column, including the false claims that autohub parses PR head
    envelopes (line 77) and blocks merging on problem envelopes (line 80);
  - §4: remove the Cloud Agent actor (line 96) and the `cloud-pr` column of the role-to-actor mapping (lines
    116-123);
  - §5: remove the `autohub` column (lines 129-134, including the web UI cards and approval webhooks row);
  - §6: drop "Cloud runner dispatch" from the Proposal handoff row (line 144).
  Source identity: historical Git `f5b7f8a2d297fc2aff72636da96b9c8823d544b8:docs/proposals/PROP-host-only-delivery-model/envelopes/scout-04.yaml` (autohub does not run devkit at runtime) and the settled answer that
  devkit does not support autohub's headless runs (historical Git `f5b7f8a2d297fc2aff72636da96b9c8823d544b8:docs/proposals/PROP-host-only-delivery-model/envelopes/answer-01.yaml`). Verification: no row of the document
  names autohub as a delivery actor; `devkit rules check` passes.

### Decisions

- New ADR from `ADR-retire-host-less-topology`; it supersedes `ADR-orchestration-workers` and
  `ADR-proposal-acceptance` in part (clauses in the PADR).
- New ADR from `ADR-remove-execution-render-dimension`; it supersedes `ADR-configuration-language-and-rendering` in
  part (the Execution-aware rendering clauses named in the PADR).
- Development adds the "Superseded in part by" pointer line to each superseded ADR.
- `ADR-verification-execution-ownership` (line 58): the local/cloud routing test pointer becomes a local-only
  guidance pointer (reference repair).
- `ADR-retire-native-approval-and-moved-ownership-clauses` (line 66): "then `devkit spec proposal accept`" becomes
  "then `devkit spec proposal accept-plan`, or `accept --direct` for a direct acceptance" (reference repair: the
  decision, conversational authority before the CLI, is unchanged). `ADR-discard-rejected-planning` line 90 stays true
  (both remaining forms refuse a rejected proposal).
- In-place wording repairs (no decision change): `ADR-proposal-acceptance` context line 35 ("shared by the local Host
  and autohub" becomes "shared by every Host route"); `ADR-delivery-classification` line 186 ("Workers and Cloud
  Agents never do it" becomes "Workers never do it"); `ADR-mcp-runtime-and-shared-artifacts` cloud wording at lines
  144-145, 170 and 215 is historical context and gets a one-line note naming the new ADR instead of a rewrite. The
  mode rename in ADR text is a name repair (section 6).
- Unchanged: `CAP-DLV-test-management` rule 14 ("Cloud example", consumer CI without a Host) and its
  `ADR-verification-execution-ownership` mapping.

## 4. Development Conventions & Governance (docs/development/ & .devkit/)

- `docs/development/reference/distribution.md` (lines 61, 87, 108, 342-345): drop the execution environment, the
  flags and the `[execution]` key.
- Outside `docs/` (named for Development, no Living Spec target): `guides/INSTALL_GUIDE.md` "Cloud setup" (lines
  242-246) is removed and its links in `guides/install/new-repository.md:93` and
  `guides/install/existing-repository.md:226` are dropped (a cloud Host session follows the ordinary setup);
  `packages/devkit-dist/src/devkit_dist/bundles/devkit/bundle/instructions/consumption.md:42` drops the
  `execution` table sentence.

## 5. Plain `accept` fold (Phase 2, answer q1 a)

`accept-plan` is the single Planning acceptance route; `devkit spec proposal accept` keeps only its `--direct` forms
(Backlog direct acceptance and the repair of an accepted proposal without a gate record). The `--direct` flag stays
required, so every existing `accept ... --direct` command and fix text stays valid; `accept` without `--direct` is
refused with the existing `SPEC_PROPOSAL_ACCEPT_REFUSED`, whose `[FIX]` names `accept-plan` for a proposal in review and
`--direct` for a draft. The shared `AcceptProposalUseCase` keeps its `planning` form because `accept-plan` calls it
(`native_plan_accept.py:266`); only the CLI path into it goes. Source: historical Git `f5b7f8a2d297fc2aff72636da96b9c8823d544b8:docs/proposals/PROP-host-only-delivery-model/envelopes/scout-09.yaml`.

### `CAP-DLV-proposal-planning`

Non-rule edit, overview (lines 31-33): the command list becomes `devkit spec proposal new|padr|accept|accept-plan|handoff|prune|check`,
and "`accept` is the one writer of an acceptance, after Planning or directly for an eligible draft in Backlog" becomes
"One acceptance writer records every acceptance: `accept-plan` reaches it after Planning, and `accept --direct` for an
eligible draft in Backlog".

2. **Recorded explicit approval**: Replaces **Approval is explicit and recorded**. Handoff MUST require `status: accepted`, which `accept-plan` (after Planning) or `accept --direct` (an eligible draft) writes once the
   user gave `plan-accept` or owning policy delegated it. Anything else is `SPEC_PROPOSAL_NOT_APPROVED` (`INTERACTION`: stop and ask the user; its
   `[FIX]` names `devkit spec proposal accept-plan` after Planning and `accept --direct` for an eligible draft). A bundle bound to `sdd-proposal` MUST also have its effective accepted
   `gate:plan-accept` record (the rule of
   `CAP-DLV-proposal-planning#workflow-records-stay-behind-acceptance-carries-by-name` that carries it); without it the
   handoff refuses before writing (`SPEC_PROPOSAL_ACCEPTANCE_UNRECORDED`, `INTERACTION`: never record an acceptance
   unasked; without a `worker` envelope the user's acceptance is repaired with `accept --direct` on the base, with one
   the user decides on
   reverting the Planning merge). A single-file or unbound proposal, which carries no gate record, and one bound to
   another workflow keep the status-only rule. A proposal marked `needs_decompose: true` is split in Backlog, never
   handed off (`SPEC_PROPOSAL_NEEDS_DECOMPOSE`), and one proposal hands off to exactly one spec.

On landing the rule keeps the name **Approval is explicit and recorded**, so its rule ID stays; only the writer names and the `[FIX]` change.

14. **One acceptance writer**: Replaces **One writer of an acceptance**. One acceptance writer records the user's acceptance in one step, after the user's explicit
    acceptance (`--by user`) or validated owning policy delegation (`--by policy`). Its form follows from the
    route and the status: `planning` for a proposal in review on its `plan-<slug>`, on the CLI reached only through
    `devkit spec proposal accept-plan` (the writer itself refuses another branch with `SPEC_PROPOSAL_WRONG_WORKTREE`); `direct` with
    `accept --direct` for an eligible draft; `repair` with `accept --direct` for an `accepted` proposal without an
    effective `gate:plan-accept`. `accept` without `--direct`, and every other combination, a `rejected`, single-file or
    unbound proposal included, is `SPEC_PROPOSAL_ACCEPT_REFUSED`; for a proposal in review its `[FIX]` names
    `accept-plan`. A direct acceptance and a repair MUST hold every
    condition of `ADR-proposal-acceptance` the tool checks, all reported at once
    (`SPEC_PROPOSAL_NOT_ELIGIBLE`, one `blocking:` detail each): no
    `needs_decompose: true`, no `supersedes`, no local or fetched `plan-<slug>`, `task_kind` `feature` or `bugfix`
    (absent: `feature`), no envelope hold, and the base checkout: the main worktree on a branch that is not `plan-*`
    or `dev-*` and, when `origin/HEAD` resolves, is its target (outside Git not checked). `size` is not a condition,
    as `ADR-proposal-acceptance` states. A repair also refuses a
    proposal with a `worker` envelope (Planning ran). `--note` (required with `--direct`) is the eligibility reason;
    the record's note becomes `direct acceptance, Planning skipped: <reason>; task_kind <kind> confirmed`. The
    writer writes `status: accepted` (not for a repair; only the value changes) and records `gate:plan-accept`
    through devkit's `record_answer`, so the workflow decides whether `collect-feedback` passed, is switched off or is
    skipped by policy; when the gate does not open it restores `proposal.md` byte-for-byte and reports the unmet
    checks and hold reasons (`SPEC_PROPOSAL_GATE_NOT_OPEN`). `accept --check` runs every eligibility check and writes
    nothing; no intent prerequisite or pending-intent condition exists. `accept` never commits, merges or hands off,
    and Backlog commits a direct acceptance on the base; `accept-plan` composes the acceptance, its commit, the
    Planning merge and an optional handoff (`CAP-DLV-proposal-acceptance` §4.5).

On landing the rule keeps the name **One writer of an acceptance**, so its rule ID stays.

### `CAP-DLV-delivery-workflows`

5. **Policy-aware decision boundaries**: Replaces **Decision boundaries and authority**. `plan-accept`, `proposal-handoff`, and `dev-integration` independently permit
   `ask` or `auto`, default `ask`. User decisions are explicit; policy delegation is reported as policy, never fabricated
   user consent. `accept-plan --by user|policy` and `accept --direct --by user|policy` record acceptance and status together; `policy` requires the retained
   base's `plan-accept=auto` policy. Planning merge is an acceptance effect, not Development result acceptance. Under
   `ask`, the Host may combine acceptance and handoff in one conversation, then invokes the CLI. Verified local effects still obey readiness, exact report,
   SHA, worktree and cleanup guards; publication and host permissions remain separate.
   `workflow return` voids the stage and later decision records and envelopes. Policy delegation never disables checks.

On landing the rule keeps the name **Decision boundaries and authority**. Besides the writer names, "environment" leaves
the guard list with Phase 1b, as in the `CAP-DLV-proposal-acceptance` line 177 edit of section 1.

Non-rule edits:

- §4.3 gate list (lines 432-434): "A `plan-accept` acceptance is `devkit spec proposal accept <slug> --by user`
  (`--direct` for a direct acceptance)" becomes "A `plan-accept` acceptance is `devkit spec proposal accept-plan <slug>
  --by user --mode accept_only|accept_and_handoff` after Planning, or `accept <slug> --by user --direct --note
  <reason>` for a direct acceptance"; the Phase 1 runner clause "where a runner binds `gate:dev-integration` to PR
  state, the PR ready state answers it" goes.
- §4.7 command table (line 519): the `accept` row becomes `devkit spec proposal accept <slug> --by user|policy --direct
  --note <reason> [--check]`, "Record a direct acceptance of an eligible draft, or repair an accepted proposal without
  its record, on the base (`CAP-DLV-proposal-planning`)"; "The basic form records it on the `cloud-pr` route." goes.

### `CAP-DLV-proposal-acceptance` (non-rule)

- §4.1 example block (line 53): the plain `accept` line goes.
- §4.1 option table (lines 60-63): `--note` and `--check` keep their meaning; `--direct` becomes "Required for
  `accept`: accept an eligible draft on the base checkout, or repair ...". The paragraph after it (lines 67-68) adds
  "`accept` without `--direct` is `SPEC_PROPOSAL_ACCEPT_REFUSED`, its `[FIX]` naming `accept-plan` for a proposal in
  review"; "no shim keeps the earlier composed form" stays.
- §4.2 output (line 80): `accept` prints `form=direct|repair`; `accept-plan` reports the acceptance in its composed
  output as today.
- Error table: `SPEC_PROPOSAL_ACCEPT_REFUSED` (line 107) reads "`accept`: no `--direct`, or the status does not allow
  the form (a proposal in review, an accepted proposal whose record exists, a legacy rejected one), or the proposal is
  single-file or unbound"; `SPEC_PROPOSAL_GATE_NOT_OPEN` (line 109) names `accept --direct` only (`accept-plan`
  refuses an unopened gate earlier with `SPEC_PROPOSAL_APPROVAL_NOT_READY`); `SPEC_PROPOSAL_WRONG_WORKTREE` (line 110)
  reads "the acceptance writer's planning form on another branch than `plan-<slug>` (no CLI path reaches it). The
  composed `accept-plan` off the retained base checkout, with the exact command in `[FIX]`".
- §4.5 (lines 155-157): drop the parenthetical "(the basic `devkit spec proposal accept` records acceptance on the
  `cloud-pr` route)".

### `CAP-DLV-proposal-handoff` (non-rule)

- Error table `SPEC_PROPOSAL_NOT_APPROVED` (line 380): "`[FIX]` records it with `devkit spec proposal accept-plan`
  after Planning, or `accept --direct` for an eligible draft, after the user's acceptance".

### `UC-plan-and-hand-off-a-proposal`

- Scope (line 41): the command list keeps `accept` with "(`--direct` only)".
- Extension 5b (lines 105-107) and Scenario 10 (lines 243-249): when the workflow does not open `plan-accept` (a
  missing feedback sweep, an envelope hold), `devkit spec proposal accept-plan <slug> --by user --mode accept_only`
  exits `2` with `SPEC_PROPOSAL_APPROVAL_NOT_READY`, `[DETAIL]` listing the unmet checks and holds, nothing written;
  the scenario title becomes "An unopened acceptance gate refuses the acceptance".
- Scenario 11 (lines 250-256): the When step runs `devkit spec proposal accept-plan <slug> --by policy --mode
  accept_only`; the outcome (policy not auto) stays.
- Scenario 13 (lines 268-271): the `[FIX]` names `accept-plan` after Planning or `accept --direct`.
- Extension 7c (lines 136-138, the repair branch) stays.

### Decisions

- `ADR-retire-host-less-topology` supersedes in part `ADR-proposal-acceptance`'s plain-route clauses (Accept command:
  "Without `--direct` it accepts a proposal in review ... the Planning acceptance in one step"; Repair: "the plain form
  keeps its precondition"; Follow-ups: "(the Host locally, autohub)"; Confirmation: `SPEC_PROPOSAL_ACCEPTANCE_UNRECORDED`
  is raised by handoff, to which `accept-plan` is added). The one-writer decision, `--direct`, `--check`, the repair
  and the handoff guard stay.

### Outside `docs/` (named for Development)

- Code: `packages/devkit-spec/src/devkit_spec/features/delivery/cli/proposals.py` (the `accept` command refuses a call
  without `--direct`; docstrings 18-19 and 347-352), `features/proposals/usecases/accept.py` (refusal and fix texts at
  117-120, 136-137 and 288, module and `execute` docstrings), `base/errors.py` (`ProposalNotApprovedError` fix at
  156-167 names `accept-plan`; docstrings 183-196; the dead class-level fix at 250-257 goes),
  `features/proposals/usecases/scaffold.py:364-366`.
- Guidance and package text: `bundle/workflows/sdd-proposal.md:111` reads "The gate passes with `devkit spec
  proposal accept-plan <slug> --by user|policy --mode accept_only|accept_and_handoff`, run from the base checkout
  (no `--note`) after explicit acceptance or owning `plan-accept=auto` delegation" and drops "in the Planning's own
  checkout" from the gate's location; `bundle/workflows/sdd-proposal.md:100`, `bundle/skills/spec/references/proposals-catalog.md:10`,
  `bundle/skills/spec/references/worker-records.md:17`, `bundle/templates/proposal.md:46`,
  `packages/devkit-spec/README.md:69-71` (`spec-review-proposal/SKILL.md.jinja:17` goes with Phase 1b).
- Tests: `tests/integration/features/proposals/test_proposal_accept.py::test_the_planning_form_on_its_branch` becomes a
  use-case-level test (`AcceptProposalUseCase().execute(..., direct=False)`) of the planning form and its
  `SPEC_PROPOSAL_WRONG_WORKTREE`, and a new CLI test refuses `accept` without `--direct` with a `[FIX]` naming
  `accept-plan`; the `draft` case of `test_forms_the_command_does_not_accept` stays a refusal and a
  `reviewing` case without `--direct` is added; `tests/e2e/features/delivery/test_plan_accept_cli.py` (2 cases) keeps
  `accept` rejecting `--mode` and `--effort`; text assertions in `test_proposal_handoff.py::test_only_an_accepted_proposal_is_handed_off`,
  `test_direct_acceptance_guidance.py`, `test_proposal_review_report_guidance.py` and `test_help_and_notices.py` follow
  the new wording.

## 6. Mode rename `local-orchestrated` to `orchestrated` (answer q2 b)

Every occurrence of `local-orchestrated` (any case) and of the prose "local orchestration" for the mode becomes
`orchestrated` / "orchestrated mode" in the files below; historical `specs/`, `docs/_archive/`, `docs/materials/` and
generated managed or projected copies are not edited (sync regenerates the copies). `accept-plan --mode` values and the
`planning`/`direct`/`repair` acceptance forms are unrelated. "Host-orchestrated adaptive runs"
(`ADR-reject-adaptive-lifecycle-hooks`) and the verb in `spec-delegate/references/worker.md:53` are a different meaning
and stay. Inventory at HEAD `6419f1dea` (historical Git `f5b7f8a2d297fc2aff72636da96b9c8823d544b8:docs/proposals/PROP-host-only-delivery-model/envelopes/scout-08.yaml`): 34 files with the literal plus 2 with the prose
only. Rule drafts for `CAP-HARN-agent-guidance` **Classification** and `CAP-DLV-project-policy` **Git policy levels**
are in section 1.

### `CAP-DLV-delivery-roles`

3. **One activity orchestrator**: Replaces **One orchestrator per activity**. WHILE a spec activity runs, the activity worker in `orchestrated` mode or
   the Host in `direct` mode MUST own its assignments and the combined result (`ADR-spec-worktree-orchestrator`).

On landing the rule keeps the name **One orchestrator per activity**. Non-rule: line 207 (§4.1.2 intro) renames the mode.

### `CAP-DLV-delivery-workflows`

5. **Batched final checks**: Replaces **Batching.** The Host MUST save the target SHA before the first merge and use it for final affected-test selection,
   preserving full fallback and required frontend checks. An orchestrated batch MAY run final checks once after
   all selected merges and in-scope repairs. Every landed unit remains pending until the combined HEAD passes.

This is §4.8 item 5; on landing it keeps the name **Batching.** Non-rule: lines 558 and 569 rename the mode.

### `CAP-DLV-project-policy`

10. **Autonomy between decision boundaries**: Replaces **Autonomy between boundaries**. Within agreed intent
    and existing authority, agents SHOULD choose implementation details, run commands, inspect failures, correct
    defects, revalidate and retry without asking the user; a routine negative result alone needs no user input. Helper
    commands and validation procedures MUST NOT add a human approval or acknowledgment solely to process routine
    findings; they SHOULD report completed work, failures or unknown outcomes with stable codes and deterministic next
    actions. A required check MAY still block an invalid transition; the agent resolves its cause within scope. Agents
    MUST escalate when a defined human decision is due, the agreed goal, scope or contract must change, necessary
    authority is missing, an explicit stop rule applies, or the problem cannot be resolved within the agreement; they
    MUST preserve and report actual partial state. In orchestrated mode a worker escalates to the Host, which brings
    only necessary decisions to the user.

On landing the rule keeps the name **Autonomy between boundaries** and its rule-ID pointer
(`CAP-DLV-project-policy#decision-boundaries-and-task-intent`); only "In local orchestration" changes.

### Non-rule and document edits (name only)

- Capabilities: `CAP-HARN-agent-guidance` lines 228 (skills table) and 265; `CAP-INT-mcp-services` lines 112 and 163;
  `CAP-WT-task-worktrees` line 57 ("The local orchestration Host" becomes "The orchestrated-mode Host").
- Architecture: `ARCH-04-delivery-strategy` lines 54-55 and 75; `ARCH-04-1-ecosystem-boundaries` lines 90 (glossary-like
  Host row, "inline Planning" unchanged), 99 and 116; `ARCH-04-2-delivery-policy` lines 22 and 59.
- Use cases: `UC-plan-and-hand-off-a-proposal` lines 13, 14, 115 and Scenario 19 title (line 308);
  `UC-drive-development-to-integration` lines 11, 12, 90, 163, 220, 351, 408, 410, 449 and Scenario 22 title (line 349).
- Steering and development: `docs/steering/glossary.md` line 84; `docs/development/ci-cd.md` lines 71 and 75.
- Decisions (name repair, no decision change): `ADR-local-and-pull-request-integration` lines 149 and 306;
  `ADR-mcp-runtime-and-shared-artifacts` lines 147 and 215; `ADR-test-selection-and-ci` lines 4, 27, 87 and 126;
  `ADR-verification-execution-ownership` lines 14, 27 and 40; `ADR-spec-worktree-orchestrator` line 30;
  `ADR-delivery-approval-and-lifecycle-authority` line 243.
- Outside `docs/` (named for Development): `guides/install/verification-ownership.md` lines 10, 21 and 46; spec bundle
  under `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/`: `skills/spec-delegate/SKILL.md`,
  `skills/spec-delegate/references/payload.md`, `skills/spec-integrate/SKILL.md.jinja`,
  `skills/spec-orchestrate/SKILL.md.jinja` (title and description "Local-orchestrated mode" included),
  `skills/spec-orchestrate/references/isolated-execution.md`, `skills/spec-orchestrate/references/waves.md`,
  `skills/spec/references/completion.md.jinja`, `skills/spec/references/worker-records.md`,
  `skills/spec/references/worktree.md.jinja`, `workflows/sdd-proposal.md`, `workflows/sdd-session-feature.md`; the
  policy template help text `packages/devkit-spec/src/devkit_spec/features/policy/services/config.py:89`; tests
  asserting the literal: `tests/integration/bundles/spec/test_role_contracts.py:491-492`,
  `test_wave_dispatch_guidance.py:24`, `test_isolated_execution_guidance.py:95,99`, and the docstring of
  `test_moved_target_guidance.py:1`.
- Verification: `git grep -n -i 'local-orchestrated' -- . ':!specs' ':!docs/proposals' ':!docs/_archive'
  ':!docs/materials' ':!.devkit/managed'` returns nothing outside release-only content after Development's sync.
