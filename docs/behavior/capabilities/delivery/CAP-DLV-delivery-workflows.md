---
id: CAP-DLV-delivery-workflows
title: Delivery Workflows
summary: "SDD stages govern delivery, retention of human answers, approval and final verification. An activity orchestrator admits disjoint assignments in one spec checkout, verifies combined changes and releases dependents from committed wave handoffs."
area: delivery
status: active
created_at: 2026-10-13
usecases:
  - UC-route-development-intent
  - UC-plan-and-hand-off-a-proposal
  - UC-drive-development-to-integration
  - UC-handle-delivery-problems-and-exceptions
invariants: [INV-request-ownership]
entrypoints:
  - packages/devkit-development/src/devkit_spec/bundles/development/bundle/workflows/
  - packages/devkit-development/src/devkit_spec/features/delivery/cli/proposals.py
  - packages/devkit-agt/src/devkit_agt/features/integration/cli.py
  - packages/devkit-development/src/devkit_spec/features/worker/cli/commands.py
  - packages/devkit-development/src/devkit_spec/bundles/development/bundle/subagents/git-operator.md
  - packages/devkit-development/src/devkit_spec/bundles/development/bundle/skills/spec-orchestrate/references/isolated-execution.md
  - packages/devkit-development/src/devkit_spec/bundles/development/bundle/skills/spec-orchestrate/SKILL.md
  - packages/devkit-development/src/devkit_spec/bundles/development/bundle/skills/spec-review/SKILL.md
---

# [CAP-DLV-delivery-workflows] Delivery Workflows

## 1. Summary

The `development` bundle ships one devkit workflow definition per combination of `planning-depth` and `task-kind`
(`kind = "workflow"` assets in `packages/devkit-development/src/devkit_spec/bundles/development/bundle/workflows/`), five host-neutral subagent contracts
(`kind = "subagent"` assets in `packages/devkit-development/src/devkit_spec/bundles/development/bundle/subagents/`) and the `roles` document asset (role files in `packages/devkit-development/src/devkit_spec/bundles/development/bundle/roles/`), all in the `core` preset. devkit's workflow engine
evaluates the definitions (`CAP-DLV-workflow-orchestration`);
`devkit sync` projects the subagent contracts into each agent host's subagent directory
(`CAP-DIST-agent-projections`). The
definitions are the only source of stage order, checks, gates and returns: an executor reads them, never an ad-hoc
sequence.

Scope: sdd
Applies: global/intent/documentation-drift

Scope: sdd
Applies: global/intent/root-cause

Scope: sdd
Applies: global/intent/change-value

Scope: sdd
Applies: global/intent/agent-autonomy

Scope: sdd
Applies: global/intent/recurring-decisions

Scope: sdd
Applies: global/intent/spec-history

## 2. Scope & Boundary

- **In-Scope**: the five definitions (layout, anchor, stages, gates, entry and exit checks, returns, declared checks),
  the approval semantics of `plan-accept`, `proposal-handoff`, `dev-integration` and the `exception` stage, the envelope kinds
  the stages require, the `activity-effort` rules of review and reconcile, wave dispatch, handoffs and recovery, the optional UX review, and Host-led branch and final verification.
- **Out-of-Scope**:
  - Role contracts, delegated work boundaries and worker inspection: `CAP-DLV-delivery-roles`.
  - Evaluating a definition, recording answers and envelopes, binding units: devkit's `devkit workflow` commands.
  - Creating and binding a spec bundle: `CAP-DLV-spec-bundles`.
  - Creating a proposal and the cross-layout handoff: `CAP-DLV-proposal-planning`.
  - The effective approval, stage, Git and routing policy: `CAP-DLV-project-policy`.
  - The procedures a stage names (the `spec*` skills), classification, depth changes and closes:
    `CAP-HARN-agent-guidance`; Backlog: `CAP-DLV-backlog-and-milestones`.
- **Non-Goals**:
  - **Scope Excluded**: conditional stages. Each classification is one workflow; a change of depth adds a Unit,
    closes the work or, for a queued draft the user reclassifies as `session` at pickup, deletes the draft in Backlog
    (`ADR-delivery-classification`), never a stage switched on by content.
  - **Scope Excluded**: a Development direction gate. Choices inside the agreed intent are the executor's; a problem
    that breaks the agreement stops the work as a problem.
  - **Scope Excluded**: runner evaluation. The executor declares `lint-ci-clean` and `merged` with `--given` and
    integrates each unit through the integration procedure; `class: runner` checks are declared, never evaluated.
  - **Scope Excluded**: runtime model routing. Distribution owns opt-in subagent model levels and shared project
    overrides (`CAP-DIST-agent-projections`); `activity-effort` determines review and verification thoroughness.


## 3. Business Rules & Policies

1. **One definition per classification**: the workflow id is `sdd-<planning-depth>[-<task-kind>]`. `session` uses
   `sdd-session-feature` or `sdd-session-bugfix`, `spec` uses `sdd-spec-feature` or `sdd-spec-bugfix`, `proposal` uses
   `sdd-proposal` until handoff and then `sdd-spec-<task_kind>`. A team review is `proposal` depth plus PR policy, not
   a workflow. A behavior-preserving change across several areas, including a finding agreed in the `code-sweep`
   skill's decision round (`CAP-DLV-maintenance-sweep`), takes the ordinary task kind and depth criteria and is
   normally `spec` depth with waves (`ADR-remove-overall-refactor`). The axes are not stored as fields: the Unit's
   kind and the bound workflow show them.
2. **Definitions are authoritative**: an executor MUST take stage order, checks, gates and returns from
   `devkit workflow show <id>` / `devkit workflow show --unit <dir>` and `devkit workflow next --unit <dir>`. The
   Markdown body of a definition keeps only rules the schema cannot express.
3. **Shared stages are identical**: a stage id used by several definitions MUST have the same exit checks, gate,
   role, isolation, skills and artifacts in each; `devkit workflow validate` with no arguments reports a difference
   as `SHARED_STAGE_MISMATCH`. Returns are each workflow's own.
4. **Gates are named `<activity>-<decision>`**: `plan-accept`, `proposal-handoff` and `dev-integration`; the `exception`
   stage belongs to no activity. Numbered gate names are not used.
5. **Decision boundaries and authority**: `plan-accept`, `proposal-handoff`, and `dev-integration` independently permit
   `ask` or `auto`, default `ask`. User decisions are explicit; policy delegation is reported as policy, never fabricated
   user consent. `accept-plan --by user|policy` and `accept --direct --by user|policy` record acceptance and status
   together; `policy` requires the retained base's `plan-accept=auto` policy. Planning merge is an acceptance effect, not Development result acceptance. Under
   `ask`, the Host may combine acceptance and handoff in one conversation, then invokes the CLI. Verified local effects still obey readiness, exact report,
   SHA, worktree and cleanup guards; publication and host permissions remain separate.
   `workflow return` voids the stage and later decision records and envelopes. Policy delegation never disables checks.
6. **Explicit task authorization**: an explicit instruction MUST authorize the task's goal, scope, verification,
   `task-kind` and `planning-depth` before work starts. SDD workflows MUST NOT declare an intent approval gate or
   create intent approval records. Intent stage IDs, non-gate checks and return targets remain stable. Existing
   valid intent decisions remain inert history without migration. A handed-off spec retains only plan-accept as
   an acceptance audit record (`ADR-remove-plan-intent-gate`,
   `CAP-DLV-proposal-planning#workflow-records-stay-behind-acceptance-carries-by-name`).
7. **No Development direction gate**: Development starts from the agreed intent. Implementation choices inside it
   are made with the recommended option and recorded; a non-blocking improvement is reported as feedback (a
   follow-up draft proposal is also allowed); only a problem that cannot be solved without changing the agreed goal,
   scope or contract stops the work. At `high` the review loop also stops it
   (`CAP-DLV-delivery-workflows#activity-effort-sets-the-review-never-the-floor`, `ADR-review-loop`): a batch that is
   not minor at the cap round, a recurring P1, and a P1 the implementer holds invalid that the reviewer asserts again
   after one more round given the counter-evidence are each
   a `problem` in the run's `worker` envelope (the contested one with the disagreement and the evidence). The Host
   owns the recovery within the authorized goal, scope and constraints, and recovery adds no user approval gate; it
   closes a contested P1 only with evidence that its failure condition does not apply under the agreed contract, and
   changing an acceptance criterion or waiving an agreed constraint needs the user's decision. A Host-directed
   recovery gets one further fresh round outside the cap, named by its `resolution` envelope. A session reports a cap
   or recurrence hand-over in the conversation and does not integrate, and the Host resolves a contested P1 against
   the agreed contract; none of this is the `exception` stage. A worker records it and ends; the Host decides
   recovery or a close. There is no return from Development to Planning.
8. **`dev-integration` is per integration unit** (one pull request): it has no exit checks of its own and is asked as
   soon as `integration-approval` is current, that is once the final change report holds. Under `auto` it passes only
   after the path's required review, reconciliation and checks pass, at every `activity-effort`, `low` included.
   Docs reflection and conflict resolution within the approved intent need no re-approval.
9. **Living Spec before `dev-integration`**: the Living Spec reflection, a resolved `reconcile.md` and
   `status: completed` of the anchor MUST be complete before the gate; an optional review feedback breakpoint between
   `review-refine` and `living-spec-draft` adds no stage, check or approval file. The reflection includes the owning root or namespace `reference/background/glossary.md`,
   where it exists, when the change introduces or renames a domain term (`spec-sync`, first step), and, when `spec.md`
   has a Screens section, each drafted screen written to `docs/behavior/ux/`, its step citations in the use cases and its
   register rows in the owning root or namespace `reference/background/ux-objects.md`, each a `reconcile.md` target (`ADR-ux-screens`).
   Reflection MUST include affected formal DOMAIN, DESIGN and OPS statements and source/detail/artifact maintenance
   in existing plan/reconcile bodies, with changed/deleted canonical and support paths as targets. Each responsibility
   has affected IDs, source identity, sole statement owner, action and evidence, or a bounded unaffected reason.
   The `reconcile.md` frontmatter indexes that body assessment: affected IDs per role in `related_designs`,
   `related_domains` or `related_operations`, or `formal_docs.<role>: "none: <reason>"`, which
   `RULE-reconcile-contract` requires when a commit newly resolves the record (`ADR-formal-document-review`).
   Core identity and role policy remain with `CAP-DOCS-document-model` and `CAP-DOCS-documentation-ownership`.
   Per-feature `spec-sync` reflects the core contract delta. The docs drift area of the separately invoked
   `code-sweep` skill (`CAP-DLV-maintenance-sweep`) reviews accumulated drift; it adds no delivery stage
   or scheduler. Each mismatch needs the user's explicit disposition before corrections enter this workflow.
10. **Integration is a stage, not a persona**: its code authority is limited to conflict resolution and the
    verification that needs; its docs authority is the reflection the approved change requires. It re-verifies only
    what conflict resolution and docs reflection changed and does not restart code review.
11. **Exception stage**: every workflow has the out-of-band `exception` stage, entered on `exception-raised` and left
    on `exception-handled`, both `human` checks, without a gate. It distinguishes three failure kinds: retry cap
    exceeded, execution or tool failure, unresolved semantic conflict. A problem the Host handles itself never goes
    through it.
12. **Bugfix evidence order**: a reproduction precedes the fix. In `sdd-spec-bugfix` a `red` envelope
    (`checks.reproduced`) precedes a `green` envelope (`checks.resolved`, `checks.preserved`); in `sdd-session-bugfix`
    a failing reproduction test (`reproduce-session`) precedes the fix and the Red then Green evidence is in the
    session report. A compile, environment or test-setup failure unrelated to the defect is not reproduction evidence.
13. **A session has no unit and no artifacts**: `sdd-session-*` declare no layout and no stage or exit check that
    requires a Unit, envelope, spec, reconcile document or gate record file, at every `activity-effort`. They are not evaluated by `devkit workflow next`; the
    executor follows their stages from `devkit workflow show <id>` and reports the change, effort, review result,
    verification and remaining constraints in the final response or PR body. A session MAY author planned direction:
    add, edit or delete `[planned]` rules of capability and invariant documents, a `Replaces **<current name>**.`
    replacement included, and create or edit documents with frontmatter `status: planned`, when it changes no
    production code and, in a document of another status, nothing but `[planned]` rules. A planned rule in the `model` list of a model's manifest is excluded. WHEN the user gives an answer for later cases during a
    session, the session MAY add or widen an Intent record in a commit of its own, with an ADR only when
    independently required, whether or not production code changes. Removing a `[planned]` marker, an answer that supersedes an ADR or
    changes a current rule, any other lasting design record, a contract change and any other Living Spec change raise
    the depth to `spec` (`ADR-blueprint-held-direction`, `ADR-decision-context`).
14. **Proposal Planning ends at handoff** (`CAP-DLV-proposal-planning`): `sdd-proposal` declares no `next`
    candidates, because devkit's `devkit workflow handoff` rebinds a unit in place and refuses a candidate with
    another anchor (`HANDOFF_LAYOUT_MISMATCH`). Once `plan-accept` holds, `next` reports the unit complete
    (`[STAGE: - complete=yes]`, no `[HANDOFF]` line) and Development starts with `devkit spec proposal handoff <slug>`.
    An eligible draft may skip Planning by a **direct acceptance** (`ADR-proposal-acceptance`):
    Backlog work on the base checkout, under every pull-request policy, where the Host sweeps its own acceptance
    session at `collect-feedback` and records `plan-accept` with `devkit spec proposal accept <slug> --by user
    --direct --note "<reason>"`, without `reviewing`. It has no Planning branch, run, `activity-effort` or `worker` envelope; the
    stage schema is unchanged, and the request shows "Planning: skipped (direct acceptance)" where a Planning
    acceptance shows its effort record.
15. **`activity-effort` sets the review, never the floor**: WHEN concurrent emulated-host leaf writes contribute to a
    spec, the orchestrator MUST commission independent whole-spec `code-reviewer` review of the actual range,
    including at `low` effort. Otherwise the author performs low-effort code review and records it as self-review.
    Reconciliation follows its own effort policy, including self-verification at `low`. Development reviews at `medium` with one mandatory initial `code-reviewer` pass regardless
    of size and a separate `reconcile-reviewer` check, at `high` with both reviewers in the bounded review loop below.
    Review MUST compare the formal responsibility assessment with the actual implementation diff and retained
    source identity, including composed artifact moves/transfers, ordinary links and obsolete source anchors.
    Source changes invalidate affected comparison evidence; required mismatches cannot be documented away.
    For what `diff_scope` adds or changes, never for older gaps, `reconcile-reviewer` reports recorded role coverage
    the diff contradicts (P1), a new persisted format, identity derivation or ordering without a statement in its
    owner (P2), a new code without a documented trigger condition (P2) and new capability text that restates
    mechanism (P3) (`ADR-formal-document-review`).
    Only medium permits omitting the initial reconcile reviewer when all affected contracts and documents are
    identified, agreement with the actual diff is directly demonstrated, and no unresolved contract interpretation or
    cross-component impact remains (behavior or agent-facing text changed in more than one package, in more than one
    capability area, or in a package and the repository tooling; the change's own Living Spec reflection and
    references updated elsewhere do not count). The implementer then records a self-check, omission reason and
    verification evidence in `reconcile-check`; small size alone is insufficient. At medium the implementer verifies
    fixes and subsequent changes and decides repeat calls, considering expanded scope, uncertain correctness and
    contract interpretation. A failed or stale initial call is not required-review evidence. These choices do not
    change the effort, stages or required policies (`ADR-review-loop`).
    The implementer always writes, fixes and resolves the Living Spec reflection and `reconcile.md`; the
    verification at every effort is a `reconcile-check` envelope the `living-spec-draft` exit reads, so its findings
    are fixed in the reconcile and never reopen `review-refine`. A closing check re-verifies the whole reflection,
    names the earlier reconcile-check in its summary and repeats each earlier finding still open or waived, the
    waived ones with a waiver reason; a finding it resolved is cited by the earlier record. Newly discovered findings remain open; a required contract mismatch
    cannot be waived. The existing generic finding fields suffice; `reverify --from` does not accept reconcile-check.
    At `high`, code review, reconcile verification and Planning criticism run in rounds. Each round is a fresh
    reviewer given the earlier rounds' findings, the round's diff scope and the effort: round 1 covers the whole
    change, each later round every fix since the previous round, never a subset. The implementer fixes every finding
    of a round together (a `P2` or `P3` may be waived with a reason; a `P2` omission whose purpose is unmet,
    or a `P2` result that misses its purpose, only by a record `CAP-DLV-delivery-workflows#owed-deliverables-carry-forward` names) and closes the round with `reverify` (for
    Planning, a reverify of the `challenger-NN` round, written after each fold at `medium` too) or a new
    `reconcile-check`; a P1 the implementer holds invalid stays open
    there with its counter-evidence and sends the batch to the next round. The loop ends when a round finds nothing, or
    when every fix of the batch is minor (confined to the named location, a text-only or prescribed edit, no contract
    change, shown by a test or by the diff) and is self-verified with its reason and evidence; the initial reviewer
    calls, the first reconcile verification included, are never replaced by a self-check, and a recurring finding is
    never self-verified. Each round's summary starts with `round <N>;`; the cap is 3 rounds after the initial one and
    is not reset by `devkit workflow return` within a segment. Each loop counts its own kind; a round without the
    marker counts, in sequence order, only before the loop's first marked round and only when a `worker` envelope of
    the segment written before that marker records `activity_effort: high`; the higher number holds when a marker
    disagrees with that count, a `reverify` is never a round, a fold of the user's answers is a new batch of the same loop that gets at most one
    fresh round outside the cap, and a re-plan the Host orders after the review criteria changed starts a fresh loop
    at round 1 under the same recovery and fold rules (`ADR-review-loop`). A batch not minor at the cap round and a recurring P1
    (`recurs:` at the start of the reviewer's `issue`) stop the work
    (`CAP-DLV-delivery-workflows#no-development-direction-gate`). Recurrence means the same failure condition remains
    after an attempted fix, including an incomplete fix, or returns; the reviewer names the earlier
    finding and explains the shared failure condition. A distinct defect introduced by a fix is a new finding:
    sharing a file, topic or cause alone is insufficient, and a different remedy does not reclassify an unresolved
    earlier failure. Existing severity, minor-fix and round-cap conditions apply to both. A finding whose `evidence` path is not
    in the round's diff file list is out of scope: it is fixed with the batch and never counts as a recurrence; a
    `challenger` finding whose `suggested_action` starts with `Decision needed:` stays out of the loop and goes to
    `plan-accept`. The procedure ships in the `spec`
    skill's `references/review-loop.md`.
    Every finding of a `review`, `reconcile-check` or `challenger` envelope carries `severity` `P1`, `P2` or `P3` at
    every effort, with one `P1` definition per review kind (a contract or acceptance-criterion violation, a missing or
    contradicting reflection, a failing or conflicting design); the reviewer sets it, the implementer records it
    unchanged, and it affects no check (`CAP-DLV-workflow-envelopes`).
    A session reviews at the same levels but its reviewer returns a message and nothing is written; when `high` is
    proposed for a session, the proposal advises `spec` depth for work that creates or changes a contract or a
    document kind and `proposal` depth for work that reverses an accepted decision. Proposal Planning runs
    questions only at `low`, one `challenger` pass at `medium` (a `scout` when the direction needs evidence) and, at
    `high`, two or more options compared, a `scout` starting from `devkit docs refs <ID> --direction in` for each
    capability, invariant document and ADR the proposal touches, then `challenger` rounds of the same loop. A proposal
    scaffolds non-authoritative `planning_effort` and `dev_effort` hints (`low` | `medium` | `high`, default `medium`)
    in `proposal.md`: `planning_effort` is stated at intake and pre-fills Planning start, `dev_effort` is
    refined during Planning before `plan-accept` and returned by `handoff` to pre-fill Development start, while the
    confirmed `activity-effort` of each run is recorded only on its `worker-NN.yaml` envelope (with any override reason
    in `summary`). The effort is always proposed with a reason when the activity starts, and the `plan-accept`
    request shows each Planning run's effort, the refined `dev_effort` hint and the support-role envelopes present,
    naming a `challenger`, or a `scout` at `high`, that the effort required and no envelope shows, and each
    `challenger` round with the `reverify` that closes it, and each `ux-review` round with its open findings, which
    the user decides there. Gates, exit checks and `required` policies hold at every effort.
    The UX review (`ADR-ux-screens`) is an optional delegation before code, never a stage or a gate: the
    isolated, read-only `ux-reviewer` runs `spec-ux-review` on drafted screens (`ADR-ux-screens`) in
    Planning (recorded at `spike`) or, at spec depth, after the Screens section of `spec.md` is written and before the
    plan (inside `specify` before `spec-plan`, or `characterize` before `plan-tasks` for a bugfix, recorded at that
    stage). It walks each linked use case's main scenario and extensions through the screens and scores each screen
    0, 1 or 2 on six rubric items with evidence for every score below 2; it checks the link-rule items on the drafts
    by hand as its own judgment, outside the rubric. Its findings carry no severity and stay out of the review loop;
    a unit has at most two independent reviewer rounds. At `build-verify` the Development implementer closes the last
    round with a further `ux-review` envelope marking each finding `resolved` or `waived` with a reason, including
    findings already folded into the drafts at `specify` or `characterize` and their implementation verification.
    This closing record is not another independent reviewer round. UX drafts cite an existing project-owned style
    or token source; when none exists and the change decides style, the author drafts a shared project-owned source
    within the agreed write scope. No fixed filename or seeded style file is required. The effort table recommends one round at
    `medium` and `high` when screens change; a `session` task applies the `ux-writing` instruction and runs none.
16. **Declared supersession severity**: WHEN a `challenger` finds that a Planning design conflicts with an accepted ADR
    or a rule of a capability or invariant document, it MUST grade the finding `P1` unless the proposal declares the
    change by a PADR with `supersedes` naming that ADR or a `Replaces` rule draft in `target-docs.md` naming that rule;
    for a declared supersession it MUST judge the planned transition (the proposal's edit set, rule drafts and PADRs),
    never the files Development has yet to write, grading `P1` where a changed clause, citation or consumer is left
    contradicting or undeclared, `P2` where the superseded decision's recorded drivers are left unanswered, and `P3`
    with a `suggested_action` starting `Decision needed:` where only the user's tradeoff choice remains.
    `packages/devkit-development/tests/integration/bundles/spec/test_effort_procedure.py`
    Entrypoints: `packages/devkit-development/src/devkit_spec/bundles/development/bundle/skills/spec/references/review-loop.md`, `packages/devkit-development/src/devkit_spec/bundles/development/bundle/roles/challenger.md`
17. **Only the workers write to Git**: Within a delegated activity, read-only roles and the editing `implementer`
    MUST retain `x-git-actions: [read]` and MUST NOT stage or commit. The two activity workers retain
    `x-git-actions: [read, commit]`, write their own records and commit only on their activity branch. They MUST NOT
    push, merge, rebase, reset or amend. Only the activity orchestrator writes shared Unit records, updates
    checkboxes and commits waves. In direct mode the Host acts under its existing authority
    (`ADR-orchestration-workers`, `ADR-spec-worktree-orchestrator`).

18. **Record commits per actor turn**: WHEN another actor will read an executor's records (a worker return, a gate
    request, a review dispatch, integration preparation), the executor MUST have committed them with ordinary Git
    hooks; consecutive stage records of one actor turn MAY share one commit. The executor MUST commit code before a
    review reads it, a reproduction test before its fix, an `answer` record before its fold, a `resolution` with its
    fix, a wave handoff with its source, and its records after each independent `code-reviewer` or
    `reconcile-reviewer` return. Accompanying source and document changes, Planning returns, acceptance and decision
    transactions, the Living Spec reflection with its reconcile resolution and problem or emergency work keep their
    combined manual commits. For one fully authored envelope as the sole pending file, the executor MAY use
    `devkit workflow envelope commit --unit DIR --file envelopes/NAME.yaml` (`CAP-DLV-workflow-envelopes`); review,
    reverify, final-report and no-findings feedback envelopes are eligible after their associated work is committed.
    Evidence SHAs remain unchanged. Integration preparation follows record commit; a changed HEAD invalidates older
    preparation. A known Git, hook or signing failure uses same-file retry after fixing the cause, while uncertain
    effects require inspection. This adds no approval, push or merge authority. At feature `specify`, uncommitted
    Screens are reviewed against the last committed HEAD with an uncommitted-draft assumption. Findings are folded
    before `spec-plan` and `spec-tasks`; after `RULE-task-coverage` passes, spec, plan, tasks and associated UX review
    records share one ordinary manual commit. A review record is not detached while its reviewed spec remains
    uncommitted. Source guidance checks: `packages/devkit-development/tests/integration/bundles/spec/test_envelope_commit_guidance.py`
    and `packages/devkit-development/tests/integration/bundles/spec/test_feedback_guidance.py`.
19. **Planned direction is implemented only when scoped**: an executor MUST treat a `[planned]` rule or a document with
    `status: planned` as direction that new work stays compatible with, never as current behavior, and MUST implement it
    only when the current task's scope or acceptance criteria name that rule or document
    (`ADR-blueprint-held-direction`).
20. **Spec-sync settles planned direction in its targets**: WHEN `spec-sync` runs, the implementer MUST inspect every
    `[planned]` rule, `Replaces` replacements included, and every `status: planned` frontmatter in the documents its
    `reconcile.md` targets list, and for each one the change delivers remove the marker (deleting the replaced rule and
    renaming the replacement per `capability-writing`; a replacement that a model represents keeps its own name, and
    the citations of the old rule move to it) or set the status to `active`, recording the outcome in the
    `reconcile.md` body; one the change does not deliver stays as it is. For what `diff_scope` adds or changes,
    `reconcile-reviewer` MUST report as P2 a target's planned rule or document that the diff delivers but leaves marked
    (`ADR-blueprint-held-direction`).
21. **Pre-dispatch disjointness**: BEFORE dispatching a validated wave, the orchestrator MUST record the clean
    starting HEAD, index and literal assignments, and compare canonical scopes and known tool outputs across leaves
    and against reservations (`CAP-DLV-spec-bundles`). An escaping, intersecting or unbounded output holds
    dispatch. Narrow or serialize collisions and retain shared generation with the orchestrator.
22. **Inspect aggregate changes**: WHEN all writers stop, the orchestrator MUST account for each leaf return and
    compare HEAD, index, tracked changes, deletions, both rename endpoints and untracked paths against the starting
    state and the admitted union before running shared tools (`CAP-DLV-delivery-roles`).
23. **Tiered wave release**: BEFORE releasing dependents, the orchestrator MUST inspect shared-tool outputs, run the
    wave's check tier on the final combined tree and commit the handoff with its verified source. For a non-final
    wave the tier is the wave's declared exits, every test on the carried expected-failure list, and the project's
    fast checks: lint, type checks, the unit and integration tests that the changes since the wave's starting HEAD
    affect (all of them where the project has no affected-test selection), and the e2e tests whose files the wave
    added, changed or renamed, tracked or untracked. For the final declared wave, which a one-wave graph also is, the
    tier is every declared exit of every wave, and the final-wave tasks' exits MUST together include the project's
    complete verification. Every final-tier check MUST pass. Identical commands run once in task order. A missing
    return, a skipped exit or a failing check that `CAP-DLV-delivery-workflows#declared-red-handoff` does not admit
    holds the wave until repair and verification. BEFORE the final change report the orchestrator MUST confirm that
    the final wave's latest journal entry is a current `green` entry. The orchestrator MAY run check leaves
    concurrently after every writer stops; each runs only frozen or locked commands with its own output and cache
    paths, the orchestrator inspects the tree again after they return and before the handoff commit, records their
    results and decides the release. The worker writes one envelope for the entire turn.
24. **Declared red handoff**: WHEN a non-final wave's tier fails only on tests, the orchestrator MAY release
    dependents with a `red` handoff when each failing test is either (a) declared, in `tasks.md` at the wave's
    recorded starting HEAD, in the `_Expected-Red:` field of the task that breaks it, naming a task of a later wave
    that clears it, or (b) recorded: outside every later wave, neither the test file nor the source it exercises
    lying in a later task's `_Boundary:`. When (b) is uncertain the test does not qualify; a wave appended later re-evaluates
    every case (b) admission against its boundaries. Each handoff MUST carry forward every admitted failure not yet
    cleared, by test ID with its case and clearing task, and the orchestrator MUST pass that list to the next wave's
    leaves, which MUST NOT fix a listed test unless their task clears it. A listed test that still fails at its
    clearing task's wave holds that wave. For each case (b) failure the orchestrator appends a repair task to the
    final wave whose boundary is the affected paths of the causing task and whose exit runs that test. A listed test
    that passes early leaves the list without a hold. Lint, type, rule, sync and generated-output failures always
    hold. A `red` entry requires the wave to add at least one admitted failing test; a wave whose only failures are
    carried tests records `green` with the list. A `red` entry is never recorded for the final declared wave.
25. **Block unsafe turns**: IF an unexplained outside-scope change survives quiescence, THEN the orchestrator MUST
    preserve it, invalidate the wave checks and hold dependents. A blocked return reports the last committed HEAD,
    dirty paths and status of the sole problem envelope. Any emergency commit is limited to admitted paths and that
    envelope. The Host retains the worktree on `SPEC_WORKER_WORKTREE_DIRTY` and rejects committed outside paths on
    `SPEC_WORKER_SCOPE_OUTSIDE`. See `OPS-spec-wave-recovery`.
26. **Resume at a verified commit**: WHEN resuming from committed handoffs, the orchestrator MUST replay attempts
    in append order per wave. Only a later `green` or `red` entry for the same wave clears its hold, and a `red`
    entry releases with its listed expected failures. A repair entry invalidates earlier `green` and `red` entries of
    higher-numbered waves. Each stale prerequisite requires fresh checks and a committed `green` or `red` entry in
    order. For every active `green` or `red` entry at HEAD, the shared Markdown scanner must establish a unique
    first-parent commit introducing the intact entry. Missing, ambiguous or rewritten evidence holds dispatch.
    Inspect each subsequent commit and the net range, then index, worktree and untracked paths, and recheck changed
    prerequisites before release. `DESIGN-spec-wave-execution` owns the journal identity and recovery mechanism.
    Evidence: `packages/devkit-development/tests/integration/features/worker/test_wave_recovery.py`.
27. **Lens fan-out within one review pass**: WHEN an orchestrator commissions a `code-reviewer` pass at
    `review-refine`, a `reconcile-reviewer` check at `living-spec-draft` or a `challenger` pass at Planning `spike`,
    it MAY run that pass as concurrent read-only leaves of the same role, each assigned one named lens, choosing the
    split and its parallelism on its own judgment. Each lens MUST name the items of the role's procedure it owns,
    and the lenses together MUST own every item. Every leaf MUST receive the same stage, `activity-effort`,
    `diff_scope` base and head, shared contracts, earlier-round evidence and check results, with its lens; the
    orchestrator reruns missing or stale checks before dispatch and leaves read them. The orchestrator MUST merge the
    returns into the single `review`, `reconcile-check` or `challenger` envelope of that pass and record in its
    `assumptions` every lens, a lens without findings included, with the items it owned.
    - For a split, the coordinator reads `.devkit/managed/essential/orchestration/review-lenses.md` directly
      and gives each leaf only its assigned brief. The rules of this pass take precedence.
    - The split is one pass and one round: it never advances the `round <N>;` marker, a cap, recurrence or recovery,
      and `CAP-DLV-delivery-workflows#activity-effort-sets-the-review-never-the-floor`'s fresh-reviewer, whole-change
      and whole-batch conditions apply to the leaves together. No size or scope threshold requires or forbids a split;
      one whole-scope reviewer remains a valid pass at every effort.
    - Findings from several lenses are combined only when they describe the same violated contract, trigger and
      failure condition; the combined finding keeps the highest severity a leaf assigned and every leaf's evidence,
      each tagged with its lens. Distinct failure conditions stay separate findings, also at one location. A lens
      reporting nothing cancels no finding. Conflicting evidence stays on the finding for the existing contested-P1
      handling; `recurs:` stays at the start of `issue` and `Decision needed:` at the start of `suggested_action`. A
      combined finding is in the round's scope when any of its evidence paths is in the round's diff.
    - Only completed returns for every lens on the same range form a pass. Report missing input on
      `needs_input` and hold the pass. Zero findings count only with completed coverage.
    - A changed range, unconfirmed termination or invalid snapshot comparison invalidates the whole batch.
      Confirm termination before restarting on a newly pinned range with all lenses or one whole-scope reviewer.
      Only a failed, missing or timed-out leaf in a valid batch can be retried alone after addressing its cause.
      Verify identical inputs and compare a fresh pair with the original starting snapshot
      (`CAP-DLV-delivery-roles`). Discard the batch if either comparison fails. Run sequentially if necessary
      and hold if required independent review is unavailable.
    Evidence: `packages/devkit-development/tests/integration/bundles/spec/test_review_fanout_guidance.py`.
28. **An estimate never gates Development**: WHEN a spec's verified task graph differs from the proposal's `size`
    estimate, including growth to four or more dependent waves, the orchestrator MUST continue without a hold
    (`CAP-DLV-proposal-planning#advisory-execution-estimate`) and MAY note the grown estimate in the plan-deviations
    item of the wave handoff. A changed goal or scope or a newly required direction still stops the work as a problem
    (`CAP-DLV-delivery-workflows#no-development-direction-gate`).
29. **Plan commitments verified at final review**: WHEN a `spec-review` at `review-refine` reviews a Unit that has
    `plan.md` and `tasks.md`, the reviewer MUST verify that every `plan.md` commitment and every checked task, as
    written before implementation started, is delivered in the diff or covered by a reason recorded in `plan.md`, a
    wave handoff's item 2 or an envelope's assumptions. The rule applies to every such review, the `low`-effort
    self-review included.
    Evidence: `packages/devkit-development/tests/integration/bundles/spec/test_review_plan_completeness_guidance.py`.
30. **Handoff entries are claims**: WHEN a `spec-review` at `review-refine` reads `## Wave handoffs`, the reviewer
    MUST verify each recorded plan deviation, deferral and remaining issue against the final state instead of
    accepting the entry as evidence.
    Evidence: `packages/devkit-development/tests/integration/bundles/spec/test_review_plan_completeness_guidance.py`.
31. **An omission quotes its purpose**: IF a `spec-review` finding reports a `plan.md` commitment or task as omitted
    without quoting the acceptance criterion, Living Spec contract, ADR or written `plan.md`, `tasks.md` or proposal
    rationale it leaves unmet, THEN the reviewer MUST grade it no higher than `P3`. A deferral still carried at
    final review without a disposing record (`CAP-DLV-delivery-workflows#owed-deliverables-carry-forward`) is not
    graded by this rule.
    Evidence: `packages/devkit-development/tests/integration/bundles/spec/test_review_plan_completeness_guidance.py`.
32. **Disclosure never lowers a defect**: WHEN a `spec-review` finding reports a defect that a wave handoff,
    `plan.md` or an envelope records, the reviewer MUST grade it at the level it would carry unrecorded.
    Evidence: `packages/devkit-development/tests/integration/bundles/spec/test_effort_procedure.py`.
33. **Wave deviations recorded**: WHEN a wave omits, defers or substitutes a `plan.md` commitment or a task
    deliverable, the orchestrator MUST record it in that handoff's item 2.
    Evidence: `packages/devkit-development/tests/integration/bundles/spec/test_role_contracts.py`.
34. **Owed deliverables carry forward**: WHILE a deferred deliverable, or an omission whose quoted purpose is unmet,
    is neither cleared by a task nor disposed of by an `answer` entry, a `resolution` or a recorded follow-up
    feedback or draft proposal, the orchestrator MUST carry it in item 4 of every later handoff.
    Evidence: `packages/devkit-development/tests/integration/bundles/spec/test_role_contracts.py`.
35. **SDD task lifecycle**: WHILE the resolved task is SDD, the Host MUST apply its classified workflow through
    completion with every applicable check and approval under `CAP-DLV-delivery-workflows#one-definition-per-classification`.
36. **Adaptive task isolation**: WHILE the resolved task is Adaptive, the Host MUST keep it free of implicit
    SDD classification, Units, stages, approvals and envelopes.
37. **Context validation**: WHEN a guarded operation receives task context, it MUST validate the continuation
    through the shared resolver before mutation, including nested operations.
38. **Invalid context refusal**: IF resolution fails, THEN guarded operations MUST refuse before mutation with
    the same advisory as policy inspection.
39. **Inactive mutation**: IF the task resolves to Adaptive or context is absent under an Adaptive default,
    THEN guarded operations MUST refuse before mutation with `SPEC_LIFECYCLE_INACTIVE` (exit 2).
40. **Legacy SDD callers**: WHEN context is absent under an SDD default, guarded operations MUST retain their
    existing SDD checks and behavior.

41. **Cause before fix**: WHEN a bugfix has its reproduction, the implementer MUST confirm the cause with runtime
    evidence before writing the fix, or state in the `green` envelope or the session report what remains uncertain.
    Evidence: `packages/devkit-development/tests/integration/bundles/spec/test_bugfix_cause_guidance.py`.
42. **Fault repaired at its origin**: IF the state behind a defect should never exist, THEN the implementer MUST fix
    what produces it instead of guarding against it. Under `sdd-spec-bugfix`, such an origin outside the task's
    `_Boundary:` is repaired through a recorded scope extension when an adjacent, not denied file is enough and the
    characterized scope and contract stay unchanged, through a return to `characterize` when that scope changes, and
    otherwise becomes a problem for the Host.
    Evidence: `packages/devkit-development/tests/integration/bundles/spec/test_bugfix_cause_guidance.py`.
43. **Loosened checks verified**: WHEN a diff under `spec-review` loosens a check (a raised limit, a new exclusion, a
    disabled or downgraded rule, a suppression, a removed, skipped or weakened test), the reviewer MUST verify its
    reason and name the change in the envelope summary or session report, and report a loosening whose reason it cannot
    verify as a finding. The rule applies at every effort, and a split pass carries each named change into its merged
    summary.
    Evidence: `packages/devkit-development/tests/integration/bundles/spec/test_loosened_check_guidance.py`.
44. **Refuted changes reverted**: IF runtime evidence refutes a bugfix hypothesis, THEN the implementer MUST revert every
    change it motivated.
    Evidence: `packages/devkit-development/tests/integration/bundles/spec/test_bugfix_cause_guidance.py`.
45. **Matching faults follow scope**: WHEN a bugfix's cause is known, the implementer MUST search for the same fault
    elsewhere, fix matches inside the task's scope and report the others.
    Evidence: `packages/devkit-development/tests/integration/bundles/spec/test_bugfix_cause_guidance.py`.
46. **Purpose kept in the spec**: WHEN `spec-specify` rewrites a spec whose problem statement carries a purpose paragraph,
    the author MUST keep the paragraph's meaning at the start of the problem statement, with every `Assumed:` mark the
    user has not confirmed.
    Evidence: `packages/devkit-development/tests/integration/bundles/spec/test_proposal_purpose_guidance.py`.
47. **Result compared with the purpose**: WHEN a `spec-review` at `review-refine` reviews a Unit whose spec carries a
    purpose, the reviewer MUST compare the delivered result as a whole with it. A result that meets every criterion and
    misses the purpose is a finding at `P2`, disposed of only by a record that
    `CAP-DLV-delivery-workflows#owed-deliverables-carry-forward` names.
    Evidence: `packages/devkit-development/tests/integration/bundles/spec/test_review_plan_completeness_guidance.py`.
48. **One recorder for a lasting answer**: WHEN the user settles a choice for later cases, the run that folds it
    MUST record the answer once in Intent. For a recorded question the `answer` envelope names the Intent key
    and any required decision ID. Planning puts the complete draft and destination in `target-docs.md`.
    Development applies the carried draft even without a PADR. IF work is rejected, abandoned or otherwise
    dropped, THEN the same base commit MUST preserve each answer in Intent and any supporting ADR.
    The independent decision procedures still apply (`ADR-intent-sources`).
    Entrypoints: `packages/devkit-development/src/devkit_spec/bundles/development/bundle/context/settled-decisions.md`, `packages/devkit-development/src/devkit_spec/bundles/development/bundle/skills/spec/references/worker-records.md`, `packages/devkit-development/src/devkit_spec/bundles/development/bundle/skills/spec-sync/SKILL.md`
    Evidence: `packages/devkit-development/tests/integration/bundles/test_settled_decisions_guidance.py`.
49. **Change compared with the human decision**: WHEN a `challenger` reviews a design or a `spec-review` reviews a result,
    at every effort and depth, and the change newly requires, forbids, allows or stops delivering something, the reviewer
    MUST compare the state after the whole change with the last human decision in force behind that effect
    (`CAP-DOCS-documentation-ownership#protected-changes`). The previous version, a rule text that agents adapted and a
    choice that only a gate policy accepted do not count as that decision. An effect without such a decision is an ordinary
    choice (`CAP-DOCS-documentation-ownership#ordinary-choices`) and no finding.
    Evidence: `packages/devkit-development/tests/integration/bundles/test_change_against_decision_guidance.py`.
    Entrypoints: `packages/devkit-development/src/devkit_spec/bundles/development/bundle/roles/challenger.md`, `packages/devkit-development/src/devkit_spec/bundles/development/bundle/skills/spec-review/SKILL.md`, `packages/devkit-development/src/devkit_spec/bundles/development/bundle/context/settled-decisions.md`
50. **Review fixes compared too**: WHEN a Planning turn ends or a fix closes a `spec-review` finding, the author MUST make the
    same comparison for the finished proposal or for the fix.
    Evidence: `packages/devkit-development/tests/integration/bundles/test_change_against_decision_guidance.py`.
    Entrypoints: `packages/devkit-development/src/devkit_spec/bundles/development/bundle/skills/spec/references/planning.md`, `packages/devkit-development/src/devkit_spec/bundles/development/bundle/skills/spec-review/SKILL.md`
51. **Drift repaired without a question**: IF the comparison finds that the change would lose a decided outcome or freedom,
    THEN the author MUST restore it inside the agreed scope without asking the user. The user is asked only if the decision
    cannot be kept, should itself change, or the evidence leaves open which decision holds
    (`CAP-DOCS-documentation-ownership#unresolved-authority`). Drift that landed earlier outside the scope is recorded as a
    follow-up and prompts no question.
    Evidence: `packages/devkit-development/tests/integration/bundles/test_change_against_decision_guidance.py`.
    Entrypoints: `packages/devkit-development/src/devkit_spec/bundles/development/bundle/context/settled-decisions.md`
52. **Decision readings in the spec**: WHEN rewriting an SDD spec, the author MUST verify before and after the rewrite
    that §4 preserves each applicable scenario ID and the contents of
    `CAP-DLV-proposal-planning#decision-readings-in-criteria` against the original in force.
    Test: `packages/devkit-development/tests/integration/bundles/test_settled_decisions_guidance.py`.
    Entrypoints: `packages/devkit-development/src/devkit_spec/bundles/development/bundle/skills/spec-specify/SKILL.md`, `packages/devkit-development/src/devkit_spec/bundles/development/bundle/context/settled-decisions.md`
53. **Missing inputs**: IF a direct spec or incomplete transfer leaves a choice uncovered, THEN the spec author MUST
    discover its governing decisions and supply the same scenarios in §4 at `specify` or `characterize`.
    Test: `packages/devkit-development/tests/integration/bundles/test_settled_decisions_guidance.py`.
    Entrypoints: `packages/devkit-development/src/devkit_spec/bundles/development/bundle/skills/spec-specify/SKILL.md`
54. **Reading and check by task**: WHEN planning an SDD Unit edit, the author MUST link each affected task,
    including a reproduction test, through its `_Requirements:` IDs to the original readings in `plan.md` §1
    and checks in §6.
    Test: `packages/devkit-development/tests/integration/bundles/test_settled_decisions_guidance.py`.
    Entrypoints: `packages/devkit-development/src/devkit_spec/bundles/development/bundle/skills/spec-plan/SKILL.md`, `packages/devkit-development/src/devkit_spec/bundles/development/bundle/skills/spec-tasks/SKILL.md`

## 4. Interfaces & Data Contracts

### 4.1 Workflow Catalog

| Workflow | Classification | Layout (`work_dir` / `unit_path`) | Anchor | Gates |
| --- | --- | --- | --- | --- |
| `sdd-session-feature` | `session` × `feature` | none | none | `dev-integration` |
| `sdd-session-bugfix` | `session` × `bugfix` | none | none | `dev-integration` |
| `sdd-spec-feature` | `spec` × `feature` | `specs` / `{date:%Y-%m}/{date:%Y%m%d}-{slug}` | `spec.md` | `dev-integration` |
| `sdd-spec-bugfix` | `spec` × `bugfix` | `specs` / `{date:%Y-%m}/{date:%Y%m%d}-{slug}` | `spec.md` | `dev-integration` |
| `sdd-proposal` | `proposal` (either kind) | `docs/work/proposals` / `PROP-{slug}` | `proposal.md` | `plan-accept` |

Each definition with a unit sets its own `layout`, so spec bundles and proposal bundles live where the document model
expects them and `devkit workflow list` finds both. `schema_version` is `1` in every definition.

### 4.2 Stages

`devkit workflow show <id>` is the authoritative list; in order (gate in parentheses):

- **`sdd-session-feature`**: `intent-session`, `execute-verify`, `report-session`, `commit-session` (exit
  `lint-ci-clean`), `approval-session` (`dev-integration`), `merge` (exit `merged`).
- **`sdd-session-bugfix`**: `intent-session`, `reproduce-session`, then the stages of `sdd-session-feature` from
  `execute-verify` on.
- **`sdd-spec-feature`**: `intent`, `specify`, `build-verify`, `review-refine`, `living-spec-draft`,
  `collect-feedback`, `final-change-report`, `integration-approval` (`dev-integration`), `integrate`, `merge`.
- **`sdd-spec-bugfix`**: `intent`, `characterize`, `plan-tasks`, `reproduce`, `fix-verify`, then the
  stages of `sdd-spec-feature` from `review-refine` on.
- **`sdd-proposal`**: `intent-proposal` (its exit is `anchor-exists` only), `spike` (optional in the schema and never
  current on its own, but run whenever the Planning effort requires a `challenger`,
  `CAP-DLV-delivery-workflows#activity-effort-sets-the-review-never-the-floor`, or the direction needs evidence; having
  no exit check, it may show under `[DONE]` before any review ran, which is not Planning evidence: the support-role
  envelopes recorded at `spike` are),
  `collect-feedback`, `direction-handoff` (`plan-accept`), `handoff` (no exit check, no return:
  Development never returns to Planning).

Every workflow also has `exception`. Stage details of the spec-bundle workflows:

| Stage | Entry | Exit | Role / isolation | Skills |
| --- | --- | --- | --- | --- |
| `intent` | | `anchor-exists` | developer / none | `spec` |
| `specify` | `anchor-exists` | `file-exists(plan.md)`, `tasks-exists`, `not-skeleton(spec.md)`, `not-skeleton(plan.md)`, `not-skeleton(tasks.md)`, `lint-clean` | developer / none | `spec-specify`, `spec-plan`, `spec-tasks` |
| `characterize` (bugfix) | `anchor-exists` | `not-skeleton(spec.md)`, `lint-clean` | developer / none | `spec-specify` |
| `plan-tasks` (bugfix) | `not-skeleton(spec.md)` | `file-exists(plan.md)`, `tasks-exists`, `not-skeleton(plan.md)`, `not-skeleton(tasks.md)`, `lint-clean` | developer / none | `spec-plan`, `spec-tasks` |
| `reproduce` (bugfix) | `tasks-exists` | `envelope-check-pass(red reproduced)` | developer / none | `spec-specify` |
| `fix-verify` (bugfix) | `envelope-check-pass(red reproduced)` | `tasks-all-checked`, `envelope-check-pass(green resolved)`, `envelope-check-pass(green preserved)`, `lint-clean` | developer / none | `spec-specify` |
| `build-verify` | `tasks-exists` | `tasks-all-checked`, `lint-clean` | developer / none | |
| `review-refine` | `tasks-all-checked` | `envelope-review-passed` | code-reviewer / preferred | `spec-review`, `spec-delegate` |
| `living-spec-draft` | `envelope-review-passed` | `frontmatter(reconcile.md status resolved)`, `envelope-completed(reconcile-check)`, `anchor-status-completed` | reconcile-reviewer / preferred (verification only; implementer writes) | `spec-sync`, `spec-delegate` |
| `collect-feedback` | `frontmatter(reconcile.md status resolved)` | `envelope-check-pass(feedback swept)` | developer / none | `spec-feedback` |
| `final-change-report` | `envelope-check-pass(feedback swept)` | `envelope-check-pass(final-report tests)`, `envelope-check-pass(final-report build)`, `envelope-check-pass(final-report lint)` | developer / none | `spec` |
| `integration-approval` | the three final-report checks | none | developer / none | `spec` |
| `integrate` | the three final-report checks | `frontmatter(reconcile.md status resolved)`, `anchor-status-completed`, `lint-ci-clean` | developer / none | `spec-integrate` |
| `merge` | `lint-ci-clean` | `merged` | `-` / none | |
| `exception` | `exception-raised` | `exception-handled` | developer / none | `spec` |

For a proposal, `collect-feedback` has entry `anchor-exists` and the same exit, gate, role, isolation,
skills and artifacts as the Development stage. Feedback files and sweep envelopes live in the proposal, without
requiring a spec or reconcile record. Before every Planning return (including questions), the executor sweeps the run;
it writes a `feedback` envelope on the first return, whenever the sweep records an observation or incomplete
coverage and when the latest `feedback` envelope is not PASS, and when a later enabled sweep completes with no observation records `swept=PASS recorded=0` as a check of
its single `worker` record. Latest-envelope checks do not enforce run freshness mechanically;
the executor validates coverage. Stage-off writes no envelope, requested-only writes policy-skip PASS, zero
observations passes, and incomplete coverage records FAIL with its gap. Rejection starts no new agent, uses the last
recorded coverage/skip/gap and moves the open feedback in its own base commit
(`CAP-DLV-proposal-planning#rejection-discards-the-planning-branch`). A direct acceptance has no Planning run: the
Host's sweep covers the acceptance session, under the same policy, before `devkit spec proposal accept --direct`; a
draft deleted for a session
reclassification preserves its open feedback in its deletion commit. Handoff drops Planning envelopes; Development
runs its own sweep.

The `spike` stage of `sdd-proposal` delegates to the `scout` role (isolation `preferred`, skill `spec-delegate`) and
writes into the proposal's `materials/`; `scout` and `challenger` returns are recorded as envelopes at
`spike`. The `report-session` stage of a session runs `spec-review` and, unless
`collect-feedback` is switched off, `spec-feedback`; it runs no `spec-sync`, because a session has no reconcile record.

### 4.3 Gates

| Gate | Stage(s) | Approval key (`[workflow.approvals]`) |
| --- | --- | --- |
| `plan-accept` | `direction-handoff` | `ask` or `auto` |
| `proposal-handoff` | none: `devkit spec proposal accept-plan --mode accept_and_handoff` and `devkit spec proposal handoff --effort` read it | `ask` or `auto` |
| `dev-integration` | `integration-approval`, `approval-session` | `dev-integration` (`ask` or `auto`) |

- A gate waiting for the user: `devkit workflow next` prints `[WAITING: human gate:<gate>]` with a
  `[REQUEST: id=gate:<gate> ...]`. A `plan-accept` acceptance is `devkit spec proposal accept-plan <slug> --by user
  --mode accept_only|accept_and_handoff` after Planning, or `accept <slug> --by user --direct --note <reason>` for a
  direct acceptance, and a decline of plan-accept `--action decline --by user --note "<reason>"`. A
  `dev-integration` OK is `--given dev-integration` on every later `next`, and an objection about the change takes the
  stage's return path. Every
  definition with that gate declares `gates: {dev-integration: {answer: given}}`, so `next` ends its `[REQUEST]` with
  `answer=given`.
- `dev-integration = "auto"`: the gate passes by policy; its stage never stays current, so `next` lists it as
  `[GATE_PASSED: dev-integration stage=integration-approval policy=auto source=policy]` (JSON `passed_gates`), the basis
  every report cites.
- `--given <gate>` asserts a gate for one run.
- The workflow definitions fix the policies each stage gate accepts (`gates.<gate>.policies`):
  `plan-accept` and `dev-integration` take `ask` or `auto`. A configured policy outside them stops every devkit workflow
  command that evaluates the unit with `WORKFLOW_GATE_POLICY`. `proposal-handoff` is declared by no stage, so workflow
  commands never check it. `devkit spec policy` and the spec commands that read an approval policy refuse any of the
  three boundaries outside `ask` or `auto` with `SPEC_CONFIG_INVALID` (`CAP-DLV-project-policy`).
- `plan-accept` is asked only for a proposal in review, or for a draft once a direct acceptance wrote
  `status: accepted`: the `direction-handoff` exit is `frontmatter(proposal.md status reviewing|accepted)`, so a draft
  otherwise, or a rejected (legacy) proposal, gets no request. Under `plan-accept = "auto"` the gate passes by policy
  and `handoff` has no exit, so once feedback is swept `next` prints `[STAGE: - complete=yes]` for a `reviewing`
  proposal before any acceptance ran. A Planning run in that state records its `worker` envelope at `direction-handoff`, never
  `handoff` or `-` (the `spec` skill's `worker-records.md`): open questions recorded there hold `plan-accept`, so
  the composed acceptance refuses with `SPEC_PROPOSAL_APPROVAL_NOT_READY`, and the run records no acceptance or
  handoff effect.

### 4.4 Checks

| Check | Class | Meaning |
| --- | --- | --- |
| `anchor-exists` | devkit | `file-exists(spec.md)` under the spec layout, `file-exists(proposal.md)` under the proposal layout. |
| `file-exists(plan.md)` | devkit | The bundle has `plan.md`. |
| `tasks-exists`, `tasks-all-checked` | devkit | `tasks.md` exists / every task is checked. |
| `not-skeleton(<file>)` | devkit | The file no longer carries `<!-- devkit:skeleton -->` (`CAP-DLV-spec-bundles`). |
| `lint-clean` | devkit | `devkit rules` (linter phase) passes on the unit's files. |
| `frontmatter(<file> <key> <value>)` | devkit | A frontmatter value, e.g. `frontmatter(reconcile.md status resolved)`. |
| `anchor-status-completed` | devkit | The anchor has `status: completed`. |
| `envelope-review-passed` | devkit | The latest review round passed (review, then reverify). |
| `envelope-check-pass(<kind> <key>)` | devkit | The latest envelope of the kind has `checks.<key>` starting with `PASS`. |
| `lint-ci-clean` | declared `runner` | `devkit rules check --ci --base <ref>` passes on the committed head; the Developer runs it after the commit and CI re-runs it. |
| `merged` | declared `runner` | The integration unit is merged into the base branch. |
| `exception-raised`, `exception-handled` | declared `human` | A retry cap, tool failure or unresolved semantic conflict was raised / its cause was handled by the user. |

Runner checks are never evaluated by `next`; they are declared with `--given lint-ci-clean` / `--given merged` once
CI and the merge (or the local cumulative check) report. `revision-ancestor(red green)` is
available to a project that wants stricter bugfix ordering.

### 4.5 Envelopes

Envelopes are devkit envelope files under a unit's `envelopes/`, written and validated with the `devkit workflow
envelope` commands (`CAP-DLV-workflow-envelopes`); a malformed envelope never satisfies a check. A session writes none.

| Kind | File | Written by |
| --- | --- | --- |
| `review`, `reverify` | `envelopes/review-NN.yaml`, `envelopes/reverify-NN.yaml` | the reviewing executor; reverify closes the review round, and in Planning the executor's reverify (`--from envelopes/challenger-NN.yaml`, `review: challenger-NN.yaml`) closes a `challenger` round |
| `red` | `envelopes/red-NN.yaml` (`checks.reproduced`) | the implementer |
| `green` | `envelopes/green-NN.yaml` (`checks.resolved`, `checks.preserved`) | the implementer |
| `feedback` | `envelopes/feedback-NN.yaml` (`checks.swept`), in the proposal or spec Unit | the executor; a Planning run's first return, every run with observations or incomplete coverage and a run after a non-PASS `feedback` envelope write one; a later run whose enabled sweep completes with none records `swept=PASS recorded=0` on its `worker` envelope |
| `final-report` | `envelopes/final-report-NN.yaml` (`checks.tests`, `build`, `lint`) | the implementer |
| `challenger`, `scout` | role returns | the caller, from the role's fields; a `challenger` round is closed by a `reverify` |
| `ux-review` | `envelopes/ux-review-NN.yaml`, the `ux-reviewer`'s round outside the review loop (no severity, at most two rounds), recorded at `spike`, `specify` or `characterize`; read by no check | the caller, from the role's fields; at `build-verify` the implementer closes the last round with a further `ux-review` marking each finding `resolved` or `waived`, including draft-fixed findings; closure is not an independent reviewer round |
| `reconcile-check` | the reconcile verification at `living-spec-draft`, read by its exit (`envelope-completed(reconcile-check)`) | the implementer: self-check at `low`, reconcile-reviewer's returned fields at `medium`/`high`, medium self-verification of the initial check or `high` self-verification of a minor-fix batch under `CAP-DLV-delivery-workflows#activity-effort-sets-the-review-never-the-floor`; identify verifier, evidence, any initial omission reason and, at `high`, the `round <N>;` marker |
| `worker` | one run's result, exactly one per run: the applied `activity-effort`, the run's `questions` (status `needs_input`) and its `problem` (`cause`, `attempts`, `recovery`; `failed` requires it) | the run itself: a worker, the Host in `direct`, or the Host for a range it blocks |
| `answer` | the rewritten answers to a run's questions (`answers_to: worker-NN.yaml`), one decision per question, and the run's `assumptions` the user settled (`settles`, by 1-based position; an answer may hold settles alone) | the run that processes them, first, in a commit of its own |
| `resolution` | the fix of a run's problem (`resolves: worker-NN.yaml`, `summary`) | whoever actually fixed it, with the fix |

A unit is held while a `worker` envelope's problem has no `resolution` naming it (blocked) or a question has no
`answer` (waiting): devkit passes no gate, by any source; the Host approves a local integration and a pull request merges only while `devkit workflow envelope check --format json` reports
`"blocked": false` and no `pending_questions`. Unanswered questions are `choose` requests
(`question:worker-NN.<id>`, `answer=envelope`) that `devkit workflow answer` refuses. Formats and roles:
`ADR-orchestration-workers`.

A role returns `status` (`completed`, `needs_input`, `failed`), `summary`, `findings` (`issue`, `evidence`,
`failure_condition`, `suggested_action`, and `severity` `P1`, `P2` or `P3` on every `review`, `reconcile-check` and
`challenger` finding, `CAP-DLV-delivery-workflows#activity-effort-sets-the-review-never-the-floor`), `assumptions`,
`unverified_areas`, `checks` and `diff_scope`. Docs impact has no envelope key: it lives in `reconcile.md`.

### 4.6 Role Contracts

`CAP-DLV-delivery-roles` owns the five subagent contracts and the `roles` role files (§4.1), reusable lifecycle executor (§4.1.1), one-shot activity
workers (§4.1.2) and worker-result inspection (§4.2). Stage assignments and review effort remain defined here.

### 4.7 Executor Commands (devkit)

| Command | Use |
| --- | --- |
| `devkit workflow next --unit <dir> [--given <check>]...` | Current stage, unmet checks, `[NEXT_SKILL]`, `[WAITING]`, `[DELEGATE]`, `[SKIPPED]`. |
| `devkit workflow show <id>` / `--unit <dir>` | Render a definition. |
| `devkit workflow answer --unit <dir> --request gate:<gate> --action accept\|decline --by user` | Record a custom gate decision, or decline `plan-accept`. |
| `devkit spec proposal accept <slug> --by user\|policy --direct --note <reason> [--check]` | Record a direct acceptance of an eligible draft, or repair an accepted proposal without its record, on the base (`CAP-DLV-proposal-planning`). |
| `devkit spec proposal accept-plan <slug> --by user\|policy --mode accept_only\|accept_and_handoff [--effort <effort>]` | The Host accepts a reviewed Planning branch and integrates and cleans up `plan-<slug>`, with `accept_and_handoff` also preparing the handoff, left not started (`CAP-DLV-proposal-acceptance`). |
| `devkit workflow return --unit <dir> --to <stage>` | Go back within the activity; voids later approvals and earlier envelopes of those stages. |
| `devkit workflow bind --unit <dir> --workflow <id>` | Bind an unbound unit, or change its workflow. |
| `devkit workflow validate` | Validate definitions; `SHARED_STAGE_MISMATCH` across definitions. |
| `devkit workflow list` | List units of every layout. |
| `devkit workflow envelope worker\|answer\|resolution --unit <dir> ...` | A run's record (`--stage` and `--effort` always; `--scope-extensions-file`, `--questions-file`, `--problem`, `--tried`, `--recovery`), its answers (`--answers-to`, `--answers-file`, `--settle`) or a fix (`--resolves`). |
| `devkit workflow envelope check --unit <dir> [--format json]` | Malformed envelopes and the hold: `[BLOCKED]`, `[PENDING_QUESTION]`; `blocked`, `problems`, `pending_questions` in JSON. |
| `devkit worktree start <branch> [--no-worktree \| --existing-branch <branch> --unit <dir>]` | Start `plan-<slug>` or `dev-<slug>` in a worktree or the current checkout, or continue an existing branch after devkit-development's attach check (a `plan-` attach refuses a rejected or `needs_decompose` proposal). |
| `devkit worktree finish <branch>` | Clean up a branch the base already contains: remove the worktree, delete the branch when `delete_branch=yes`, and run the post-finish extension; no fetch or push. `devkit integration integrate <branch> --route local` lands a branch; `--merge` refuses with `WORKTREE_MERGE_RETIRED`. |
| `devkit worktree status --stale` | Activity branches idle beyond `[worktree] stale_after`; also warned by `devkit rules check -p hygiene`. |

### 4.8 Branch verification and final landed verification

1. **Branch checks.** Before approval, the Host MUST run the source runtime's required tests, lint/types, rules and
   workflow/envelope checks. Unresolved problems, pending questions and incomplete stage evidence hold integration
   at this Host boundary. Generic integration parses none of those source records.
2. **Final verification.** After confirmed Git landing and its scoped cleanup, the Host MUST synchronize the target
   environment from landed dependency declarations and invoke fresh processes. It synchronizes bundles, regenerates
   stale tracked artifacts and commits regeneration before running required final checks against the resulting HEAD.
3. **Completion evidence.** The Host MUST report checked HEAD, commands and outcomes before reporting delivery
   complete. The merge CLI's `verification=pending` and successful exit are not proof of external checks. A moved
   HEAD requires inspecting the added changes and refreshing affected checks.
4. **Recovery.** IF setup, imports or final checks fail, THEN delivery MUST remain unfinished. The Host repairs the
   target within agreed scope and rechecks without merge replay or automatic rollback. Direct project test commands
   may diagnose a broken wrapper; required rule/workflow checks still require repairing the tool.
5. **Batching.** The Host MUST save the target SHA before the first merge and use it for final affected-test selection,
   preserving full fallback and required frontend checks. An orchestrated batch MAY run final checks once after
   all selected merges and in-scope repairs. Every landed unit remains pending until the combined HEAD passes.
6. **Acceptance.** Proposal acceptance retains direction eligibility and explicit authority, but composed acceptance
   yields before handoff. The Host verifies the accepted landing and invokes handoff in a fresh process with the
   unchanged authorized scope, mode and effort (`CAP-DLV-proposal-planning`).

`spec-plan`, `spec-review` and `spec-integrate` follow the consumer repository's required checks; reviewers reuse
valid results and run missing or stale checks. After synchronization, `devkit generated check` and required
regeneration and commits precede final tests, lint/types and governance checks. Affected selection never compares
main to itself. A failed check requires in-scope target repair and recheck; feedback alone does not complete the
work. Nightly and release CI remain a backstop.

The orchestrated-mode Host MUST own post-integration asynchronous launch, collection, cleanup and final
integrated coverage. Development workers MUST run required native checks synchronously in their assigned
worktree, including necessary selective E2E, and return source-specific evidence. Worker payloads MUST NOT
inherit the Host exec lifecycle; common completion guidance routes to it only for the Host after landing.
Direct/session work retains native verification. Actor and task select responsibility, not directory location;
the executor CLI has no role or cwd restriction. Rendered guidance and worker-projection regression tests in
`packages/devkit-development/tests/integration/bundles/spec/test_isolated_execution_guidance.py` check instruction routing;
actual agent compliance is Review only. `ADR-verification-execution-ownership` records this boundary.

Before choosing asynchronous verification, the Host inspects repository documentation, scripts, runner configuration and CI for actual required commands and coverage. It establishes independently runnable groups and verifies what the retained synchronous command excludes and what the asynchronous command covers, preserving all existing required coverage. Directory names and test labels establish neither E2E existence, cost nor independent runnability. If verification is unseparated, unclear or has no independently runnable subset, the Host keeps the existing required commands synchronously. Consumers need no E2E tier; guidance neither manufactures empty coverage nor automatically restructures verification. Overlapping broad commands do not establish reduced blocking by adding a duplicate E2E run. Devkit's selector commands are its own adoption example.

Where independent required groups are established, orchestrated-mode use keeps the project's known synchronous group synchronous and selected required E2E MAY run through `CAP-HARN-isolated-execution` while independent work continues. The Host records baseline B, tested SHA A and outstanding coverage; an ancestor pass never attests a later HEAD. Required final E2E passes at current landed HEAD or an explicit empty selection covers its complete uncovered interval, including generated repairs. At the next failed/unknown result check, hold further merges and prioritize repair. Background `wait --clean` composes observation and eligible cleanup, while execution tools own notification delivery and the Host owns acceptance. One outstanding run is the starting recommendation, not an executor policy.

The source `spec-orchestrate` skill SHOULD start with one outstanding isolated E2E run after the project's established
synchronous verification group and preserve its existing full fallback. It launches native argv at fixed A,
backgrounds one `exec wait --clean` through the tool, continues independent work and collects its result. Tool
notification limits, default retention and separate execution/cleanup outcomes remain explicit. WHILE main
advances, the Host MUST retain the earliest uncovered interval, including generated repairs, and MUST NOT label A's
result as testing descendant C. Before completion, current landed HEAD needs required synchronous results and passing
required E2E there or an explicit empty E2E selection across the complete uncovered interval. Repair after a
failed/unknown result uses no merge replay or automatic rollback. Git-operator remains a Git executor. Source
guidance tests cover launch/work/collection ordering; actual Host compliance is Review only (`ADR-isolated-test-runs`).

`ADR-post-merge-verification` records this boundary. Guidance regressions in
`packages/devkit-development/tests/integration/bundles/spec/test_moved_target_guidance.py` check the sequence; the Host's
execution of external project checks is review-only, not enforced by the merge CLI.

## Source feedback at completion

`ADR-feedback-lifecycle-ledger` defines promoted and resolved as terminal routes: promotion transfers tracking to
identified follow-up work; resolution closes a direct verified fix without promotion. Only open feedback needs action.
Task entry preserves source FB IDs and scope through handoff and drafting. Terminal references require no completion
disposition or re-verification and do not implicitly authorize source writes. Completion of follow-up work never
converts promoted sources to resolved.

`CAP-DLV-project-policy` (Feedback capture policy) owns the lookup before a recording. The user-invoked
`feedback-consolidation` playbook deletes or consolidates terminal feedback as `CAP-HARN-agent-guidance` lists; a
recurrence after deletion is recorded as a fresh observation, and Git history retains the originals
(`ADR-feedback-lifecycle-ledger`).

At `living-spec-draft`, review only explicit open direct-fix sources against implementation and verification and
record outcomes in `reconcile.md`. At `report-session`, do the same before committing and report outcomes without
a new artifact. Record outcome and evidence for resolutions; incomplete or unverified direct fixes stay open.
Include source files needing updates in task/delegation boundaries; otherwise the Host applies their dispositions.
Recheck only resolutions newly made by this task if later changes invalidate evidence. This obligation is independent
of capture settings and collect-feedback policy and grants no integration authority or additional workflow gate.

Development starts use `devkit spec proposal handoff` after the Host presents the accepted proposal, current
report and worktree/setup effects and receives conversational approval under `ask`. The command returns the selected
effort as the run input; the worker envelope records that effort. Under `auto`, the command reads the policy from the
retained base and uses the proposal's declared `dev_effort`. Final integration retains its separate gate.

## Shared document context

SDD guidance MUST load `devkit get-context docs` before using document contracts. The docs bundle owns shared
authoring instructions and templates; spec retains lifecycle gates, immutable decision supersession and completed
spec preservation. Installing devkit-development auto-selects docs. Select the paired assets explicitly with `devkit add development`. Explicitly removing docs requires
`devkit add docs` to restore the supported SDD selection (`ADR-document-system`).


## Adaptive development applicability

Spec creation, proposal creation or extension, PADR creation, direct acceptance (including eligibility),
Planning acceptance and handoff accept a single optional `--task-context JSON` or public keyword
`task_context: str | None = None`. This is a `mode=continue` request to
`CAP-DIST-sync-and-transactions#task-continuity`. Check configuration before resolving a continuation. Preserve raw input through
duplicate-key validation. Malformed input or `mode=new` yields `ARGUMENT_INVALID`. An unresolved
continuation yields `TASK_APPROACH_UNRESOLVED`. Public operations raise the advisory. CLI refusals exit 2.

For identified work always supply the continuation, even under SDD. Check each participating checkout
before its first effect. Preserve files, index, refs, worktrees, scope records and approval history on
preflight refusal. A continuation grants no authority. Recover the original evidence before retrying live work.
Only a separate new request may select SDD afresh. Generic workflows, read-only inspection, document lookup
and independent checks remain available.

The installed attachment extension leaves generic non-SDD Units to generic validation in adaptive development and preserves
its SDD checks for explicitly SDD-bound Units. Scoped cleanup retains its no-bundle default; adaptive development may retain
cleanup for concretely recorded SDD ownership. Mode changes grant no broader cleanup authority.
