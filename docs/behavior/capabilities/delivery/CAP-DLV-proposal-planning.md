---
id: CAP-DLV-proposal-planning
aliases:
  - CAP-DLV-proposal-incubation
title: Proposal Planning and Handoff
summary: "Proposal Planning defines bundle layout, eligibility, approval, retirement and handoff policy. Detailed lifecycle execution and command interfaces belong to CAP-DLV-proposal-authoring, CAP-DLV-proposal-acceptance and CAP-DLV-proposal-handoff."
area: delivery
status: active
created_at: 2026-10-13
usecases:
  - UC-plan-and-hand-off-a-proposal
invariants: [INV-request-ownership]
entrypoints:
  - packages/devkit-development/src/devkit_spec/bundles/development/bundle/skills/spec/references/proposal-rejection.md
  - packages/devkit-development/src/devkit_spec/features/delivery/cli/proposals.py
  - packages/devkit-development/src/devkit_spec/features/delivery/usecases/native_plan_accept.py
  - packages/devkit-development/src/devkit_spec/features/delivery/usecases/native_handoff.py
  - packages/devkit-development/src/devkit_spec/bundles/development/bundle/skills/spec-review-proposal/SKILL.md
  - packages/devkit-development/src/devkit_spec/features/policy/cli/commands.py
  - packages/devkit-development/src/devkit_spec/features/proposals/usecases/scaffold.py
  - packages/devkit-development/src/devkit_spec/features/proposals/usecases/handoff.py
  - packages/devkit-development/src/devkit_spec/features/proposals/usecases/roadmap.py
  - packages/devkit-development/src/devkit_spec/features/scope/services/active_work.py
  - packages/devkit-development/src/devkit_spec/features/scope/services/blockers.py
  - packages/devkit-development/src/devkit_spec/features/delivery/usecases/attach.py
---

# [CAP-DLV-proposal-planning] Proposal Planning and Handoff

## 1. Summary

Proposal Planning settles an idea (a feature, a technical spike, an architectural change) before it becomes a feature
spec: `proposal`-depth work, whose direction must be decided first, shapes it in a proposal bundle bound to workflow
`sdd-proposal`. `devkit_spec.features.proposals`
implements the lifecycle and `devkit spec proposal new|padr|accept|accept-plan|handoff|prune|check` exposes it. One
acceptance writer records every acceptance: `accept-plan` reaches it after Planning, and `accept --direct` for an
eligible draft in Backlog (`ADR-proposal-acceptance`). The handoff is a cross-layout
move devkit's own `devkit workflow handoff` cannot make: it creates the spec bundle (`CAP-DLV-spec-bundles`), carries
the proposal body, promotes preliminary decisions, moves materials, rewrites what pointed into the proposal and
removes it.

Scope: sdd
Applies: global/intent/planned-direction

Scope: sdd
Applies: global/intent/change-value

Scope: sdd
Applies: global/intent/human-interaction

Scope: sdd
Applies: global/intent/local-concurrency

Scope: sdd
Applies: global/intent/recurring-decisions

## 2. Scope & Boundary

- **In-Scope**: proposal bundle layout and frontmatter, slug rules, Planning eligibility, acceptance authority,
  handoff preservation policy and retirement/feedback policy, and devkit-development's active-work provider, which reports the
  proposals and specs under way to `devkit docs show` and `devkit docs list --active-work`
  (`CAP-DLV-proposal-planning#active-work-sources`, `CAP-DLV-proposal-planning#active-proposals`,
  `CAP-DLV-proposal-planning#one-item-per-work` and `CAP-DLV-proposal-planning#bounded-discovery`), and its blockers
  provider, which reports what holds those units up to the `blockers` option of devkit-docs' area rollup use case
  (`CAP-DLV-proposal-planning#blocker-sources` to `CAP-DLV-proposal-planning#blocking-feedback`).
- **Out-of-Scope**:
  - Detailed lifecycle command, write, output, library and recovery interfaces: `CAP-DLV-proposal-authoring`
    (`new`, `padr`, `check`), `CAP-DLV-proposal-acceptance` (`accept`, `accept-plan`, `report`) and
    `CAP-DLV-proposal-handoff` (`handoff`, `prune`).
  - The stages and gates of `sdd-proposal` and of the workflow the spec follows: `CAP-DLV-delivery-workflows`.
  - Planning's question rounds, acceptance and rejection procedure and the Backlog decomposition: the `spec` skills
    (`CAP-HARN-agent-guidance`; Backlog: `CAP-DLV-backlog-and-milestones`).
  - The spec bundle skeleton and binding rules shared with `devkit spec new`: `CAP-DLV-spec-bundles`.
  - Registering the new bundle's work scope: `CAP-COLL-work-scope-registry`.
  - Format and reference rules over proposal files: `CAP-GOV-spec-rules`.
- **Non-Goals**:
  - **Scope Excluded**: inferring approval. Neither `accept` nor handoff derives the user's choice from context;
    `accept` requires explicit user acceptance or owning `plan-accept=auto` policy and creates no task-intent approval record.
  - **Scope Excluded**: moving into a worktree. Handoff runs in the workspace it is given; task worktrees are
    devkit's `devkit worktree`.
  - **Scope Excluded**: archives. Rejected and handed-off proposals are deleted; Git history keeps them.

## 3. Business Rules & Policies

1. **A proposal and a spec never share a slug**: a handed-off `PROP-<slug>` maps to exactly one `SPEC-<slug>`.
   `new` and `handoff` MUST refuse a slug whose `SPEC-<slug>` exists, declared or as an alias
   (`SPEC_PROPOSAL_SLUG_CONFLICT`); a document that cannot be indexed never blocks them.
2. **Approval is explicit and recorded**: Handoff MUST require `status: accepted`, which `accept-plan` (after
   Planning) or `accept --direct` (an eligible draft) writes once the user gave `plan-accept` or owning policy
   delegated it. Anything else is `SPEC_PROPOSAL_NOT_APPROVED` (`INTERACTION`: stop and ask the user; its `[FIX]` names
   `devkit spec proposal accept-plan` after Planning and `accept --direct` for an eligible draft). A bundle bound to `sdd-proposal` MUST also have its effective accepted
   `gate:plan-accept` record (the rule of
   `CAP-DLV-proposal-planning#workflow-records-stay-behind-acceptance-carries-by-name` that carries it); without it the
   handoff refuses before writing (`SPEC_PROPOSAL_ACCEPTANCE_UNRECORDED`, `INTERACTION`: never record an acceptance
   unasked; without a `worker` envelope the user's acceptance is repaired with `accept --direct` on the base, with one
   the user decides on
   reverting the Planning merge). A single-file or unbound proposal, which carries no gate record, and one bound to
   another workflow keep the status-only rule. A proposal marked `needs_decompose: true` is split in Backlog, never
   handed off (`SPEC_PROPOSAL_NEEDS_DECOMPOSE`), and one proposal hands off to exactly one spec.
3. **The follow-up workflow comes from `task_kind`; effort hints stay on the proposal**: `workflow` in `proposal.md` is devkit's
   binding of the proposal unit itself; `task_kind` (`feature` or `bugfix`, confirmed at `plan-accept`) selects the follow-up workflow `sdd-spec-<task_kind>` (any other value is `SPEC_PROPOSAL_INVALID`), while `planning_effort` and `dev_effort` (`low` | `medium` | `high`, scaffolded default `medium`) are non-authoritative activity-effort hints on `proposal.md`. `planning_effort` guides Planning and `dev_effort` is refined before `plan-accept` to guide Development (`[HANDOFF]` and `HandoffResult.dev_effort` expose it). After handoff the bound workflow carries the
   `task-kind` and `spec.md` has neither a `kind` field (`ADR-delivery-classification`) nor `planning_effort`/`dev_effort` fields (confirmed run effort is recorded on `worker-NN.yaml` envelopes).
4. **Validate everything before writing**: handoff checks the slug, the proposal file and its frontmatter, the
   approval, `namespace` (`global` or registered, else `SPEC_PROPOSAL_INVALID`), `summary` (a string, else
   `SPEC_PROPOSAL_INVALID`), `planning_effort` and `dev_effort` (`low` | `medium` | `high` when present, else `SPEC_PROPOSAL_INVALID`), the slug conflict, the workflow binding and every path it would create before its first
   write. A path that already exists (except the dated materials directory, which is merged into: `CAP-DLV-proposal-handoff#feedback-and-materials`), a
   merge conflict with that directory, two PADRs that would become the same ADR, a graduating `ADR-<slug>` or
   `SPEC-<slug>` or a translated alias (`CAP-DLV-proposal-handoff#spec-bundle` and `CAP-DLV-proposal-handoff#padr-promotion`) that equals an existing document ID or alias or another
   ID or translated alias graduating in the same handoff, a carried bundle file whose path under the materials directory a file or symbolic link of `materials/`
   takes too (or lies below; a `materials/` that is itself a symbolic link takes every such path), or a path it would
   create (the spec bundle, an ADR, the materials directory, a carried file) whose directory resolves outside the
   workspace is `SPEC_PROPOSAL_TARGET_EXISTS`; a proposal alias whose `SPEC-` translation has a date-based form
   (`PROP-<YYYYMMDD>-<x>`) is `SPEC_PROPOSAL_INVALID`; a legacy proposal or PADR slug whose first segment has no letter is
   `SPEC_PROPOSAL_SLUG_INVALID`.
5. **Roll back a failed write**: any failure or interrupt while writing the spec bundle, the blueprint, the ADRs or
   moving the materials and carried files removes what was written, restores the text of every ADR it gave a pointer
   (`CAP-DLV-proposal-handoff#padr-promotion`), moves them back and keeps the proposal, so the handoff can be rerun. The roll-back MUST NOT remove a directory that still holds something it could not move back, and MUST
   NOT move, remove or record a path that existed before the handoff: no pre-existing file or directory of a merged
   materials directory is recorded as written or moved, on one file system or across file systems. An advisory
   error (such as `FRONTMATTER_INVALID` binding `spec.md`) is reported with its own code after a complete roll-back,
   any other failure, and any incomplete roll-back, as `SPEC_PROPOSAL_HANDOFF_FAILED`. An interrupt propagates unchanged after
   the roll-back, with a warning for each path that is left. The roll-back covers these writes only. After a later interrupt,
   discard the changes the handoff made, which are all uncommitted changes in a worktree the command created, keep any other work and rerun. Across file systems the materials and carried files are copied
   and their sources removed only after every write succeeded, so a partial copy is removed like any other written
   file.
6. **Promoted decisions are accepted**: a PADR promoted to an ADR is accepted by definition.
7. **Rewriting never fails a handoff**: what cannot be mapped stays as it was and is reported
   (`SPEC_PROPOSAL_LINK_UNRESOLVED`); rewritten ID references are reported for rereading
   (`SPEC_PROPOSAL_REFS_REWRITTEN`), because whether a sentence named the proposal as its origin or as the work to do
   cannot be decided mechanically.
8. **Removal last**: the proposal is removed after every write and rewrite; if it cannot be removed the handoff still
   succeeded and `SPEC_PROPOSAL_CLEANUP_FAILED` names what to delete. Nothing else in the bundle is lost with it:
   files outside `proposal.md`, `target-docs.md`, the promoted `PADR-*.md` and `materials/` are carried to the
   materials directory first (`CAP-DLV-proposal-handoff#feedback-and-materials`), except open feedback, which enters the spec's feedback directory.
   Operating-system junk and the unit's workflow records
   (`CAP-DLV-proposal-planning#workflow-records-stay-behind-acceptance-carries-by-name`) are excluded.
9. **Rejection discards the Planning branch**: a rejected proposal's `plan-<slug>` branch MUST never be merged into
   the base, and the procedure never writes `status: rejected` on the base (`ADR-discard-rejected-planning`). The party that
   received the user's rejection ends Planning without a worker. From the base checkout, while `plan-<slug>` still
   exists, it writes one Backlog commit on the base that:
   - writes a rejection ADR when the rejection is a lasting decision likely to come up again (a direction
     deliberately not taken); the Host judges and names its judgment in the rejection report, and the user may ask
     for or against an ADR. The ADR restates the user's decision and reason and references the proposal as a deleted
     document (`~~PROP-<slug>~~`), never a branch commit;
   - keeps the Intent for each answer given for later cases, including drafts without a PADR, and preserves
     each supporting PADR as an ADR
     (`CAP-DLV-delivery-workflows#one-recorder-for-a-lasting-answer`);
   - copies research still useful into the rejection ADR's evidence or a `docs/decisions/materials/` document, reading it from the
     branch (`git show <ref>:<path>`, `<ref>` being `plan-<slug>`, or `origin/plan-<slug>` when only the fetched
     remote branch exists);
   - moves the open proposal feedback by the retirement procedure below, reading branch files the same way; where a
     feedback file exists on both, the branch copy is authoritative;
   - applies the prerequisite disposition to every incoming `depends_on` edge and turns historical mentions into
     struck-through references; a mention of a branch-only document cites the rejection commit, never a branch
     revision;
   - deletes the base's draft of the proposal directory; no `archive/` directory is kept;
   - carries the user's decision and its reason in its message (kept through a squash), rewritten as one English
     decision sentence naming `user` and never as a conversation quote (the records rule in
     `.devkit/managed/development/context/sdd.md`, selected through the common development constitution).

   It then closes a Planning pull request, deletes a pushed remote branch within existing network authorization (or
   reports it left), and runs `devkit worktree finish plan-<slug> --discard` from the base checkout when a local
   branch or worktree exists; a dirty Planning worktree is refused, never forced. The rejection report names the
   commit, the ADR or why none was written, the preservation paths and the discarded branch tip as a recovery point
   until Git collects it. Open questions of the last Planning run are not answered; their records go with the
   branch, and no new rejection sweep runs. A draft rejected before any Planning branch exists takes the same base
   commit without the branch steps. When a step cannot complete (a feedback collision, an unresolved live dependency,
   an edge the user has not disposed of), the base commit is not written: the executor commits `status: rejected`
   with the decision sentence on the unmerged `plan-<slug>` only, reports the blocker and finishes the procedure once
   it is cleared; that branch is still never merged.
   A `rejected` proposal on the base is legacy, merged before this procedure or by mistake. It is never resumed,
   accepted or handed off, and the tools hold to it: its `plan-accept` is never answered, the attach check refuses
   it on `plan-` and `dev-` branches, and a whole-workspace `devkit rules check -p hygiene` warns about each one
   (`SPEC_PROPOSAL_REJECTED_PENDING`, the `devkit.hygiene` extension) until the same procedure removes it, its
   commit also reverting what the merged Planning branch changed outside the proposal directory, planned rules
   included.
10. **Discovery is dynamic**: active proposals are listed with `devkit docs list proposal`, never through catalog
    tables maintained in README files. A `draft` whose `plan-<slug>` exists, locally or fetched from a remote, is
    listed as `reviewing` with its `planning_branch` through devkit-development's status overlay
    (`CAP-DOCS-document-lookup` section 3.6): Planning is running there. Only the display changes;
    the base's `status` is never written for it, and a branch made elsewhere shows once it is fetched.
11. **Hand off on the slug's Development branch**: at either `[tool.spec] worktree` level, a handoff in a checkout,
    linked or base, whose branch is not `dev-<slug>` (a detached HEAD included) MUST be refused before anything is
    read or written (`SPEC_PROPOSAL_WRONG_WORKTREE`), so the spec bundle never lands on another task's branch and the
    accepted proposal is never deleted from the base itself. A workspace outside Git is not checked.
12. **Workflow records stay behind; acceptance carries by name**: proposal workflow decisions and envelopes,
    including historical intent decisions, MUST be dropped with the retired proposal and listed; Git history keeps
    them. The effective accepted `gate:plan-accept` record MUST be carried to the bound spec with its original `by`
    and `PROP-<slug>: <note>` provenance (`PROP-<slug>` when no note exists). It retains the proposal stage, satisfies no spec stage and serves only
    the acceptance audit trail. An unbound spec
    records nothing. A recording failure returns `SPEC_PROPOSAL_GATE_NOT_CARRIED` without undoing the handoff;
    restore the acceptance audit record from history after resolving the cause. No intent decision is carried.
13. **Backlog changes only a draft not in Planning**: A neutral request follows `INV-request-ownership#unclaimed-before-change`. Backlog edits, splits and deletes formal proposals by hand, so before
    each such change the agent MUST run `devkit spec proposal check <slug>`, which refuses
    (`SPEC_PROPOSAL_IN_PLANNING`) while `plan-<slug>` exists locally or as a fetched remote branch (Planning changes the
    proposal on that branch only), and for a proposal that is no longer `draft`. Fetch first to see a
    branch made elsewhere. The list display of `CAP-DLV-proposal-planning#discovery-is-dynamic` is not the check:
    Planning may start right after a listing.
    `padr` and `new --with-target-docs` on an existing bundle apply the branch half of the guard themselves: while
    `plan-<slug>` exists they write a PADR or `target-docs.md` only from the checkout of that branch
    (`SPEC_PROPOSAL_IN_PLANNING` elsewhere). Beside its edits Backlog may accept an eligible
    draft directly (`CAP-DLV-proposal-planning#one-writer-of-an-acceptance`), the one status change it makes, and, on
    the user's decision, reclassify it as a `session` task (`INV-request-ownership#session-reclassification`,
    `ADR-delivery-classification`); both commit only on the base checkout. The
    `size` of a draft never prevents either.
    When a draft shows mixed task kinds or goals that can be verified, shipped and rolled back separately, the Host
    SHOULD propose a split to the user before Planning, a direct acceptance or a session reclassification. `size`
    decides no split and no eligibility (`CAP-DLV-proposal-planning#advisory-execution-estimate`). The exits, applied on the user's decision:
    split (`new --decomposed-from`, keeping the parent's `milestone`) or promote (a new milestone holding the children,
    for three or more children or a long-running theme). Backlog MAY delegate a decomposition to the read-only
    `decomposer` role
    (`CAP-DLV-delivery-roles` §4.1), only for a merged `needs_decompose` return, the user's request or a screen that
    found separate goals; the Host verifies its return and applies the split with these commands, and the parent's
    open feedback still takes the retirement move (3.1), never a child.
    A Backlog draft, milestone exit item or decomposer child that states a count or a claim about existing code or
    guidance cites its source (`path:line` or the count method) or marks it unverified; a decomposition carries the
    parent's evidence pointer to each child. Planning's first-turn recheck remains the verification.
    For decomposition discovered in Planning, its executor commits `draft` plus `needs_decompose: true`, retained
    materials and answers closing pending questions; before that commit it restores each capability or invariant
    document its `target-docs.md` `targets` list to its content at the branch's merge base, so the return lands no
    planned rule (`CAP-DLV-proposal-planning#planning-drafts-rule-changes-in-the-blueprint`). The Host integrates that
    return and removes local and fetched Planning branch blockers under existing merge, cleanup and network authority,
    then reruns the Backlog check on
    the base before creating children. Changing status alone is insufficient. The decomposition refusal retains
    `SPEC_PROPOSAL_IN_PLANNING` and directs the caller to this Host-managed return, never to retry on the plan branch.
    Two changes delete the draft on the base while `plan-<slug>` exists, because they discard that branch: a rejection
    (`CAP-DLV-proposal-planning#rejection-discards-the-planning-branch`) and a session reclassification that the user
    confirmed for a claimed draft (`INV-request-ownership#session-reclassification`).
14. **One writer of an acceptance**: One acceptance writer records the user's acceptance in one step, after the
    user's explicit acceptance (`--by user`) or validated owning policy delegation (`--by policy`). Its form follows
    from the route and the status: `planning` for a proposal in review on its `plan-<slug>`, on the CLI reached only
    through `devkit spec proposal accept-plan` (the writer itself refuses another branch with
    `SPEC_PROPOSAL_WRONG_WORKTREE`); `direct` with `accept --direct` for an eligible draft; `repair` with
    `accept --direct` for an `accepted` proposal without an effective `gate:plan-accept`. `accept` without `--direct`,
    and every other combination, a `rejected`, single-file or unbound proposal included, is
    `SPEC_PROPOSAL_ACCEPT_REFUSED`; for a proposal in review its `[FIX]` names `accept-plan`. A direct acceptance and a repair MUST hold every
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

15. **Planning review before acceptance**: when a bound proposal in Planning reaches `plan-accept`, the agent reviews
    the proposal, PADRs and envelopes of the final committed `plan-<slug>` source directly before presenting
    acceptance. Acceptance operates on that committed proposal and requires no separate report;
    `devkit spec proposal report <slug> [--source-sha <sha>]` shows an optional summary briefing.

16. **Formal responsibility impact**: WHEN Planning assesses a change, the agent MUST record design, domain and
    operations impact in the existing blueprint/plan: affected IDs or prospective destinations, statements,
    source identity, sole owner, maintenance action and verification, or a bounded source-based unaffected reason.
    The generated blueprint supplies these prompts alongside existing sections. No unaffected document, fixed
    reading order or whole-layer update is required. Identity and authoring policy are consumed from the docs core
    (`CAP-DOCS-document-model`, `CAP-DOCS-documentation-ownership`). Test: `packages/devkit-development/tests/integration/features/proposals/test_proposal_scaffold.py`.

17. **Planning drafts rule changes in the blueprint**: For each rule of a capability or invariant document the proposal
    adds or changes, Planning MUST write a rule draft in its `target-docs.md` (a change as a draft under a different
    bold name whose first sentence is `Replaces **<current name>**.`), list every Living Spec file the proposal changes
    in `targets`, and change no file outside its proposal directory except a new follow-up draft proposal; restoring a
    capability or invariant document to its content at the branch's merge base (the return restore of
    `CAP-DLV-proposal-planning#backlog-changes-only-a-draft-not-in-planning` or the move of legacy planned rules into
    the blueprint) is no such change. A draft cites only IDs that exist on the Planning branch and may cite an
    existing `[planned]` rule by its rule ID. The planning worker's write scope is the proposal directory
    (`CAP-DLV-delivery-roles`). Development writes each draft it delivers into the owner document as a current rule,
    or as a `[planned]` rule for a part the spec defers, so a Planning return for decomposition, a rejection and a
    supersede or abandon close of an accepted proposal change no capability or invariant document, except that the close
    deletes each legacy rule whose malformed marker `[planned: PROP-<slug>]` names the closed proposal
    (`ADR-blueprint-held-direction`).
18. **Active-work sources**: devkit-development's `devkit.docs.active_work` provider (`CAP-DOCS-document-lookup` section 3.7)
    MUST read every unit of the current checkout's working tree and the tip commit of every local `plan-*` and `dev-*`
    branch, and MUST NOT fetch, read a remote-tracking ref, check out or read another worktree's uncommitted files.
19. **Active proposals**: WHEN a proposal's status read at a source is `reviewing` or `accepted`, the provider MUST
    report it with each file of its `target-docs.md` `targets` (a `waived` target excluded) as `via=targets` and each
    `boundaries.owns` entry that resolves to a file under `docs/` as `via=owns`, a file under both as `via=targets`.
    An entry MUST resolve in the order `RULE-proposal-boundaries` uses (the repository root, the proposal's namespace
    docs root, `docs/`, then a capability area under the namespace's and the global `behavior/capabilities/`) to its first
    existing path in the source's tree, and an entry resolving to a directory or to a path outside `docs/` MUST
    contribute no path.
20. **One item per work**: the provider MUST report each work ID once, read from the current checkout when it is on that
    slug's `dev-<slug>` or `plan-<slug>` branch, else from the local `dev-<slug>` branch, else from the local
    `plan-<slug>` branch, else from the current checkout, and MUST NOT report `PROP-<slug>` WHILE any source holds
    `SPEC-<slug>`, whatever its status.
21. **Bounded discovery**: the provider MUST stop reading branches after 5 seconds and report as skipped, with its
    reason, every branch it did not read, could not read or whose slug names more than one unit, while still reporting
    the work of every other source; a branch whose slug names no proposal or spec carries no work and MUST NOT be
    reported as skipped, and outside Git the provider MUST report the current checkout's work alone, without a skipped
    source. In the current checkout, a slug with several units of one kind gives its one active unit, and several
    active units of one kind are reported as a skipped source (`checkout`) instead of an item.
22. **Blocker sources**: devkit-development's `devkit.docs.blockers` provider (`CAP-DOCS-document-lookup` section 3.9) MUST
    read the units and sources `CAP-DLV-proposal-planning#active-work-sources` names, select each work's source as
    `CAP-DLV-proposal-planning#one-item-per-work` does, stop and report skipped sources as
    `CAP-DLV-proposal-planning#bounded-discovery` does, and attach each blocker of a unit to the paths that work's
    active-work item carries (`CAP-DLV-proposal-planning#active-proposals`, `CAP-DLV-spec-bundles#active-spec-units`).
23. **Pending questions as blockers**: WHEN an active unit's envelopes at its selected source hold a pending question
    by `CAP-DLV-workflow-envelopes` section 4, the provider MUST report one `question` item per such question.
24. **Held units as blockers**: WHEN an active unit's envelopes at its selected source hold an unresolved problem or a
    malformed `worker` envelope by `CAP-DLV-workflow-envelopes` section 4, the provider MUST report one `problem` item
    per such envelope; IF the unit's envelopes cannot be read at that source, THEN the provider MUST report the unit as
    a skipped source.
25. **Unfinished dependencies**: WHEN an active unit's `depends_on` lacks a unique valid completed spec in the current checkout under `CAP-DLV-backlog-and-milestones#scheduling-proof`, the provider MUST report one `dependency` item per unsatisfied ID. The SDD provider infers no pending records or target paths for Adaptive work.
26. **Blocking feedback**: the provider MUST report one `feedback` item per open feedback document of the current
    checkout's document index whose `severity` is `critical` or `blocked` and whose `target` equals an indexed
    document's ID (a `#` fragment dropped) or workspace-relative path, on that document's path, and MUST NOT read
    feedback from a branch.
27. **Advisory execution estimate**: WHEN authoring or revising `size`, the author SHOULD use the four wave bands
    of §4.3. The estimate MUST NOT gate any lifecycle step: Planning entry, attach, every acceptance form,
    handoff, Development, review and integration behave the same at every size, and a legacy label stays as written
    until someone revises it. The Host or a planning worker MAY revise it on its own judgment; after handoff no size
    is recorded, and Development follows `CAP-DLV-delivery-workflows#an-estimate-never-gates-development` for a grown
    task graph (`ADR-execution-size-screening`).
28. **Moonshot by judgment**: WHEN a Planning turn at `medium` or `high` effort finds the proposal's direction open,
    the Planning runner (the Host in `direct` mode or the `planning-worker`) MAY spawn `moonshot`
    (`CAP-DIST-agent-projections#moonshot-subagent`) on its own judgment, and MUST spawn it when the user asks; a
    missing or `unsupported` moonshot is named in that turn's `worker` summary, never an alternative the runner writes
    itself. A `low` turn runs questions only
    (`CAP-DLV-delivery-workflows#activity-effort-sets-the-review-never-the-floor`). Review only.
    Entrypoints: `packages/devkit-development/src/devkit_spec/bundles/development/bundle/skills/spec/references/planning.md`, `packages/devkit-development/src/devkit_spec/bundles/development/bundle/subagents/planning-worker.md`, `packages/devkit-development/src/devkit_spec/bundles/development/bundle/skills/spec-delegate/SKILL.md`
29. **Moonshot on request**: WHILE work runs at `spec` or `session` depth, the Host MUST NOT spawn `moonshot` unless the
    user requests it. Review only.
    Entrypoints: `packages/devkit-development/src/devkit_spec/bundles/development/bundle/skills/spec-delegate/SKILL.md`
30. **Moonshot brief**: The Planning runner MUST give `moonshot` only the proposal's goal and success outcomes in its
    own words, the hard invariants (secrets, destructive operations and published compatibility contracts) and the
    user's settled decisions and sizing as constraints without their rationale, withholding steering, decisions,
    capabilities, invariant documents, architecture, conventions and source code. Review only.
    Entrypoints: `packages/devkit-development/src/devkit_spec/bundles/development/bundle/skills/spec/references/planning.md`
31. **Divergence routing**: WHEN `moonshot` returns, the Planning runner MUST route each divergence of each returned
    design and each returned idea from the Planning design by its class: a rule-forced one, or a better one a rule
    blocks, to the user question round with the choices keep the rule, a one-off exception or an ADR revision
    candidate; a better one no rule blocks to a Planning decision in `proposal.md`, except one
    `CAP-DLV-proposal-planning#direction-tradeoff-question` sends to the user; a lacked-context or no-better one to the
    moonshot material only. A divergence is better when, with evidence, it meets the goal, a success outcome or a settled decision
    better or wins on a direction axis, and fails no agreed acceptance criterion. A lacked-context divergence resting on
    a fact the Living Spec does not hold SHOULD also become feedback in the run's feedback sweep.
    `packages/devkit-development/tests/integration/bundles/spec/test_planning_citation_guidance.py`
    Entrypoints: `packages/devkit-development/src/devkit_spec/bundles/development/bundle/skills/spec/references/planning.md`, `packages/devkit-development/src/devkit_spec/bundles/development/bundle/skills/spec/references/direction-axes.md`
32. **Direction tradeoff question**: WHEN two viable options of a Planning turn, neither of which a rule forces or
    blocks and a `moonshot` divergence included, diverge so that the option cheaper now is worse on a direction axis
    with evidence observable now, and the proposal's stated drivers and the user's settled decisions do not rank them,
    the Planning runner MUST put the choice to the user in the question round as a question titled
    `Direction tradeoff: <subject>`, stating each option's immediate cost, later cost, reversibility and affected rules
    with one recommended option. Only the user answers it: its `answer` record MUST carry `by: user`, except the
    `choice: null` closure that ends Planning on a return to Backlog for decomposition, and while it is open it holds
    `plan-accept`, also under `plan-accept = "auto"`. IF a settled decision that the runner missed ranks the options,
    THEN the Host MUST close the question with `choice: null` and `by: host`, naming that decision, and the runner
    records the choice under `CAP-DLV-proposal-planning#ranked-tradeoff-decision`.
    `packages/devkit-development/tests/integration/bundles/test_settled_decisions_guidance.py`
    `packages/devkit-development/tests/integration/bundles/spec/test_planning_citation_guidance.py`
    Entrypoints: `packages/devkit-development/src/devkit_spec/bundles/development/bundle/skills/spec/references/planning.md`, `packages/devkit-development/src/devkit_spec/bundles/development/bundle/skills/spec/references/direction-axes.md`, `packages/devkit-development/src/devkit_spec/bundles/development/bundle/skills/spec/references/worker-records.md`
33. **Ranked tradeoff decision**: WHEN two viable options of a Planning turn, neither of which a rule forces or
    blocks, diverge so that the option cheaper now is worse on a direction axis with evidence observable now, and the
    proposal's stated drivers or the user's settled decisions rank them, the Planning runner MUST record the choice as a
    Planning decision in `proposal.md` naming the deciding driver or decision.
    `packages/devkit-development/tests/integration/bundles/spec/test_planning_citation_guidance.py`
    Entrypoints: `packages/devkit-development/src/devkit_spec/bundles/development/bundle/skills/spec/references/planning.md`, `packages/devkit-development/src/devkit_spec/bundles/development/bundle/skills/spec/references/direction-axes.md`
34. **Minimal and target options**: WHEN a Planning turn compares options at `high` effort, or runs at `medium` or
    `high` effort without `moonshot`, and a direction axis is at stake with evidence observable now, the Planning runner MUST
    include the minimal change and the target-structure option among its own compared options in `proposal.md`,
    labelled as its own and never as `moonshot` designs. `packages/devkit-development/tests/integration/bundles/spec/test_planning_citation_guidance.py`
    Entrypoints: `packages/devkit-development/src/devkit_spec/bundles/development/bundle/skills/spec/references/planning.md`
35. **Moonshot material**: WHEN a Planning turn runs `moonshot`, the Planning runner MUST save its return and the
    classification of its divergences as one material in the proposal's `materials/`, noting `isolation: brief only`
    when the host status is not `native`. Review only.
    Entrypoints: `packages/devkit-development/src/devkit_spec/bundles/development/bundle/skills/spec/references/planning.md`
36. **Purpose first**: WHEN writing a proposal, the author MUST open it with a purpose paragraph that says who should be
    better off, what improves for them and what result would miss the point.
    Evidence: `packages/devkit-development/tests/integration/bundles/spec/test_proposal_purpose_guidance.py`.
37. **Assumed purpose**: IF the requester did not state or confirm a part of the purpose, THEN the author MUST mark that
    part `Assumed:`.
    Evidence: `packages/devkit-development/tests/integration/bundles/spec/test_proposal_purpose_guidance.py`.
38. **Purpose shown at acceptance**: WHEN presenting a proposal for acceptance, after Planning or directly, the Host MUST
    show the purpose with its `Assumed:` marks. Acceptance by the user confirms the marks shown. Acceptance by policy
    confirms none.
    Evidence: `packages/devkit-development/tests/integration/bundles/spec/test_proposal_purpose_guidance.py`.
39. **Purpose shown at creation**: WHEN reporting a new draft to the user, the agent MUST show its purpose, without asking
    for confirmation or waiting for a reply.
    Evidence: `packages/devkit-development/tests/integration/bundles/spec/test_proposal_purpose_guidance.py`.
40. **Missing purpose**: IF a proposal has no purpose paragraph at its first Planning turn or before a direct acceptance,
    THEN the Planning runner or the Host MUST write one from the proposal and the task request.
    Evidence: `packages/devkit-development/tests/integration/bundles/spec/test_proposal_purpose_guidance.py`.
41. **Purpose change**: IF evidence calls for a different purpose, THEN the Planning runner MUST keep the current one and
    put the old purpose, the new one and the reason to the user in the turn's question round. A rewording that keeps the
    meaning is no change.
    Evidence: `packages/devkit-development/tests/integration/bundles/spec/test_proposal_purpose_guidance.py`.
42. **Purpose compared before the turn ends**: WHEN a Planning turn ends at any effort, the Planning runner MUST have
    compared the finished proposal with its purpose.
    Evidence: `packages/devkit-development/tests/integration/bundles/spec/test_proposal_purpose_guidance.py`.
43. **Decision readings in criteria**: WHEN a settled decision governs a proposed change, the Planning runner MUST
    record its trigger, protected outcome, exceptions, accepted cost, open choices, original clause to read before
    editing and observable check in an Acceptance Criteria scenario.
    Test: `packages/devkit-development/tests/integration/bundles/test_settled_decisions_guidance.py`.
    Entrypoints: `packages/devkit-development/src/devkit_spec/bundles/development/bundle/templates/proposal.md`, `packages/devkit-development/src/devkit_spec/bundles/development/bundle/skills/spec/references/planning.md`, `packages/devkit-development/src/devkit_spec/bundles/development/bundle/context/settled-decisions.md`

### 3.1 Planning feedback retirement

Planning writes direct `feedback/<name>.md` files with `FB-<name>` and existing feedback metadata.
Handoff preflight requires readable frontmatter, a path-derived ID, nonblank title, a known status and an undated
kebab-case name. Missing/unknown status, unreadable/malformed files, nested directories and symbolic-link feedback
sources are refused with `SPEC_PROPOSAL_INVALID` before writes. Non-Markdown sidecars and README keep generic
preservation. Unsafe/conflicting destinations use `SPEC_PROPOSAL_TARGET_EXISTS`.

Only `open` feedback enters the new spec's `feedback/`; `promoted`, `resolved`, `dismissed` and
`forwarded` files follow the materials path. IDs, statuses and observation dates stay unchanged. Feedback uses
the existing preflight, move, cross-filesystem rollback and exact/source relocation maps, never generic carry a second
time. Link/ID rewrites retain the best-effort notice contract of
`CAP-DLV-proposal-planning#rewriting-never-fails-a-handoff`.

A proposal receiving feedback records full source FB IDs and its received scope in a `Source feedback` body
section. Handoff carries those references into the spec (feature and bugfix); drafting retains them. Promotion routes
work and closes the feedback without claiming implementation success. Promoted and other terminal sources require
no completion edits or re-verification; their references remain traceability. Handoff never resolves open feedback.
Only direct fixes of explicit open sources are checked at completion under `ADR-feedback-lifecycle-ledger`.

Without handoff, a decomposition return keeps feedback in place until authorized Host deletion; a rejection
(`CAP-DLV-proposal-planning#rejection-discards-the-planning-branch`) moves open feedback in its own base commit, and a
draft deleted for a session reclassification (`CAP-DLV-proposal-planning#backlog-changes-only-a-draft-not-in-planning`)
preserves its open feedback the same way, in its deletion commit.
Before any such deletion, the Host moves open files once to `specs/<current-month>/feedback/<today>-<name>.md` in
the same commit, preserving observation dates; settled records remain in Git. Inspect all source/destination paths
and IDs.
Keep the source on invalid input, collision, failed move or unresolved live dependency. Update relative links;
historical references to retired proposal/PADR/settled-feedback IDs use existing strikethrough syntax plus retrievable
Git revision/path context. Current document-reference/link validation must pass before committing deletion.
Do not copy observations into every decomposed child or automatically settle them. The `spec` skill's
`references/feedback-retirement.md` defines the Host procedure; no cleanup command is added.

## 4. Interfaces & Data Contracts

### 4.1 Bundle Layout

The formal layout applies after creation or adoption. A queued request follows `CAP-DOCS-document-model#workspace-discrimination` until pickup.

```text
docs/work/proposals/PROP-<slug>/
├── proposal.md       # required: purpose, background, hypothesis, spike questions, design; the workflow anchor
├── target-docs.md    # optional (new --with-target-docs, also later): rule drafts and other Living Spec changes
├── decisions/        # preliminary decision records, PADR-<slug>.md; devkit's gate records <NN>-<request>.yaml
├── envelopes/        # devkit envelopes of the proposal unit (a delegated spike), when any
├── feedback/         # direct feedback files; open files follow the spec at handoff
└── materials/        # research, benchmarks, surveys
```

`new` writes only the files (`proposal.md`, and `target-docs.md` with `--with-target-docs`): Git tracks no empty
directory, so a `plan-<slug>` worktree would not hold one. To an existing bundle without `target-docs.md`,
`new <slug> --with-target-docs` adds only that file, titled from `proposal.md`, and leaves every other file unchanged
(`CAP-DLV-proposal-authoring` §4.4 lists its refusals). Each directory is created by the command that first writes
into it: `decisions/` by `padr` or devkit's first gate record, `envelopes/` by the first envelope, `feedback/` by the
first feedback file and `materials/` by its first file (`SPEC-proposal-scaffold-and-handoff-pointers`).

A single-file proposal `docs/work/proposals/PROP-<slug>.md` can be handed off too; it has no PADRs, materials or
blueprint, and its body is not carried (the spec gets the plain skeleton). `target-docs.md` is recommended for
`size: M` or `L` or when Living Spec structural changes are expected, and required when the proposal adds or changes a
rule of a capability or invariant document (`CAP-DLV-proposal-planning#planning-drafts-rule-changes-in-the-blueprint`):
`proposal.md` says why, `target-docs.md` what changes, its rule drafts included.

Markdown under `materials/` follows the material convention (file `<YYYYMMDD>-<slug>.md`, `id: MAT-<slug>`,
`created_at`, H1 `# [MAT-<slug>] <title>`); `RULE-spec-format` skips `materials/` directories, so the frontmatter is
recommended, not checked. Non-Markdown files need no metadata. After handoff the files live under `docs/decisions/materials/`.

### 4.2 Slugs

A slug is normalized: a leading `PROP-` and a trailing `.md` are dropped, every run of characters other than letters,
digits, `_` and `-` becomes `-`, outer dashes are trimmed, and the result is lower-cased (`"PROP-Fast Engine"` is
`fast-engine`). A slug, or a PADR title, with no letter or digit left is `SPEC_PROPOSAL_SLUG_INVALID`. The slug of a
new proposal or PADR also needs a letter in its first `-` segment (`2024-budget` reads as the retired number-based ID
`2024`; `RULE-id-convention`): `new` and `padr` refuse one with `SPEC_PROPOSAL_SLUG_INVALID`, and `handoff` refuses a
legacy proposal or PADR whose slug starts that way, before writing anything, with a `[FIX]` to rename it.

### 4.3 `proposal.md` Frontmatter

This table describes formal proposals. Adoption takes the request metadata from the committed queue source and replaces the unassigned marker with the SDD binding.

| Key | Meaning |
| --- | --- |
| `id` | `PROP-<slug>`. |
| `title` | `--title` (default: the slug). |
| `summary` | One or two English sentences (`--summary`); carried to `spec.md`. Without the option, `new` writes the commented placeholder `# summary: <one or two English sentences: what this proposal changes and why>`, which the agent replaces with the field before committing. |
| `status` | `draft` (scaffolded), `reviewing`, `accepted`; `rejected` is a legacy terminal value that the rejection procedure (`CAP-DLV-proposal-planning#rejection-discards-the-planning-branch`) never writes. |
| `created_at` | Scaffold date. |
| `target_area` | `--target-area` (default `behavior/capabilities/<area>/`, a trailing `/` added): the capability area on graduation. It and every `boundaries.owns` entry name an existing repository path, docs-root path or capability area, a path the Development will create by its nearest existing parent directory (never the repository root: a new top-level directory gets no entry, only the proposal text and Development's `_Boundary:` entries, a move-only one being covered by the owned directory its content moves from), and a path a `depends_on` prerequisite will create or move by its current path until that prerequisite lands, the expected path then going into Development's `_Boundary:` entries; `RULE-proposal-boundaries` warns on the rest and on the placeholder, and the Planning executor clears its reports before the `plan-accept` request (`ADR-proposal-acceptance`). |
| `namespace` | Optional (`--namespace`): `global` or a registered namespace (`CAP-DOCS-namespaces`); carried to `spec.md`. Every file of the bundle belongs to it. |
| `priority` | `critical`, `high` (scaffolded), `medium`, `low`. |
| `size` | An advisory execution estimate (`CAP-DLV-proposal-planning#advisory-execution-estimate`) counted in dependent waves (waves whose predecessors need verification), ignoring worker count, retries, review waits and capacity-driven serialization and, beyond `S`, leaf count: `S` one wave with one leaf; `M` (scaffolded) one wave; `L` two or three dependent waves; `XL` four or more dependent waves, including a single serial migration. The orchestrator chooses the leaf count. No command reads it; spec-next orders by it. |
| `milestone` | Optional (`--milestone`): one existing MS ID at the global roadmap root or a registered namespace's roadmap root (`CAP-GOV-spec-rules` Milestone validation contract) for planned/active or in that docs root's `_archive/work/roadmap/` for done/dropped, or one of its aliases (the canonical ID is written); canonical filename/identity and status/location are validated before writing and never carried to `spec.md`. A done or dropped milestone returns `SPEC_PROPOSAL_MILESTONE_INACTIVE` without blocking creation or changing the milestone. |
| `boundaries` | `owns` (scaffolded: the target area) and `excludes` (scaffolded: `docs/decisions/records/`); carried to `plan.md` and `tasks.md`. |
| `task_kind` | `feature` (scaffolded default) or `bugfix` (`--task-kind`): the provisional `task-kind`, confirmed at `plan-accept`; the spec follows `sdd-spec-<task_kind>`. |
| `planning_effort` | `low`, `medium` (scaffolded default) or `high` (`--planning-effort`): non-authoritative Planning `activity-effort` hint, stated at intake; not carried to `spec.md`. |
| `dev_effort` | `low`, `medium` (scaffolded default) or `high` (`--dev-effort`): non-authoritative Development `activity-effort` hint, provisional in Backlog and refined during Planning before `plan-accept`; returned by `handoff` (`dev_effort`) and not carried to `spec.md`. |
| `supersedes` | Optional (`--supersedes PROP-<old>`): the accepted proposal a close by supersede replaces; it must exist (`SPEC_PROPOSAL_NOT_FOUND`) and be `accepted` (`SPEC_PROPOSAL_NOT_APPROVED`). |
| `decomposed_from` | Optional (`--decomposed-from PROP-<source>`): an editable draft source; another slug, existing, draft, and without a Planning branch. Carried as provenance even after source deletion. |
| `needs_decompose` | Optional (`--needs-decompose`): `true` marks a draft Backlog splits before Planning starts. |
| `workflow` | devkit's binding of the proposal unit (`sdd-proposal`). |

The scaffolded body opens with the `**Purpose.**` paragraph, followed by the sections `1. Background & Hypothesis`, `2. Technical Spike Questions`,
`3. Proposed Design & Impact` and `4. Lifecycle & Retirement Criteria`.

### 4.4 PADRs and the Blueprint

- `padr <slug> <title> [--summary TEXT] [--slug SLUG]` writes `decisions/PADR-<padr slug>.md`, where the PADR slug is
  `--slug` (a leading `PADR-` dropped, normalized as in 4.2) or else the title's slug; the title stays free text, so
  `padr plans "2024 roadmap" --slug roadmap-2024` works where the title alone is refused. The file has `id`, `title`, `summary` (or
  the commented placeholder `# summary: <English Y-statement: For <context>, we <decision>, to <quality>, accepting <downside>.>`), `proposal:
  PROP-<slug>`, the commented line `# supersedes: [ADR-<slug>]` (uncommented, it names the ADRs the decision replaces; the comment names the `Supersedes in part` sentence for Decision Outcome,
  wholly or in part, and Decision Outcome names the replaced clauses; `CAP-DOCS-document-model`), `status: draft`,
  `created_at`, and a body shaped like the decision template: the H1, then Context & Problem Statement, Decision
  Drivers, Considered Options, Decision Outcome, Consequences, Confirmation. The frontmatter alone carries status and
  date: the PADR body MUST carry no Status, Date, Deciders or Involved Components line. PADR IDs are unique across the repository, aliases included (`SPEC_PROPOSAL_EXISTS`).
- A PADR has no withdrawn status: one withdrawn before `plan-accept` is deleted from `decisions/` in the Planning fold
  commit, and the proposal's Planning decisions name its ID and the reason. Handoff promotes every PADR left there.
- `target-docs.md` declares `id: PROP-<slug>-target`, `proposal: PROP-<slug>`, `status: draft`, `created_at` and
  `targets: []` (one `- file: <workspace-relative path>` per Living Spec file the proposal changes, the capability
  and invariant documents its rule drafts change included; read by
  `devkit spec scope collect` as `future` evidence once the proposal has a `plan-*` source, while a queued draft is
  not observed). Its body covers the rule drafts and the other changes of capability and invariant documents (removed
  rules; new, renamed or retired documents; scope, interface and code tables), use cases, architecture and decisions,
  conventions and governance, and a before/after comparison. Under use cases, a `Screens (docs/behavior/ux/)` subsection
  holds the drafted screens when the proposal changes what a person sees: one draft per screen, modal or panel in the
  `ux` template's shape, with the use case step citations and root `docs/reference/background/ux-objects.md` or
  namespace `docs/packages/<name>/reference/background/ux-objects.md` rows they need and new IDs in plain text;
  namespace UX reads both registers when they exist; `spec-specify` carries them into `spec.md` at handoff
  (`ADR-ux-screens`).

### Milestone closure boundary

Normal PROP-to-SPEC handoff or mechanical identity relocation does not change milestone scope/decomposition
and requires no milestone review, reset or reconfirmation. Handoff removes direct membership without proving
implementation; unfinished work still in the agreed scope blocks closure. At close, inspect code/Git as needed
rather than retaining delivery lineage. Actual new work, exclusion or moving scope elsewhere changes semantic
scope; explicit exclusion/movement is a scope disposition, never delivery. `CAP-DLV-backlog-and-milestones` defines the
current two-confirmation Backlog review. No lifecycle hook or runtime milestone mutation is introduced.

### 4.5 Lifecycle interfaces

The stage capabilities hold the detailed interface contracts:

- Handoff steps (preflight, writes and recovery), carrying the proposal body, rewriting links and references, and
  prune: `CAP-DLV-proposal-handoff` §4.1 to §4.4.
- Commands and options, output, library and codes: `CAP-DLV-proposal-authoring` §4.1 to §4.4,
  `CAP-DLV-proposal-acceptance` §4.1 to §4.4 and `CAP-DLV-proposal-handoff` §4.5 to §4.8.
- Host-authorized proposal lifecycle CLI: `CAP-DLV-proposal-acceptance` §4.5; the composed handoff:
  `CAP-DLV-proposal-handoff` §4.9.
- Proposal review briefings and combined acceptance, and policy-aware decision boundaries:
  `CAP-DLV-proposal-acceptance` §4.6 and §4.7.
- Approach precondition: `CAP-DLV-delivery-workflows` Adaptive development applicability.

The active-work provider is registered in the entry-point group `devkit.docs.active_work` as
`spec = devkit_spec.features.scope.services.active_work:active_work`; it returns
`{"items": [{"id", "kind", "status", "ref", "paths": [{"path", "via"}]}], "skipped": [{"source", "reason"}]}`
(`CAP-DOCS-document-lookup` section 3.7).

The blockers provider is registered in the entry-point group `devkit.docs.blockers` as
`spec = devkit_spec.features.scope.services.blockers:blockers`; it returns
`{"items": [{"id", "kind", "summary", "source", "paths"}], "skipped": [{"source", "reason"}]}`, items ordered by ID
(`CAP-DOCS-document-lookup` section 3.9). Item IDs are `<unit ID>:<envelope file name>#<question id>` (question),
`<unit ID>:<envelope file name>` (problem), `<unit ID>:depends_on:<target ID>` (dependency) and the feedback ID
(feedback). `source` is `<ref>:<path>` for a branch read and the workspace-relative path for the checkout: the
envelope file for a question or problem, the unit's anchor for a dependency, the feedback document for feedback.
`summary` is the question's title, the problem's cause, `malformed worker envelope: <reason>` for a malformed `worker`
envelope, `depends on <ID> (<status>)` for a dependency (`not indexed` for an ID the checkout does not index) and the
feedback's title, and the item ID when that text is blank. A unit whose envelopes cannot be read is skipped as
`<ref>:<unit directory>` for a branch and as the unit directory for the checkout, with an `unreadable: <reason>` reason,
or the discovery-budget reason when the bound runs out.
