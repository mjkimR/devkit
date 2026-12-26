---
id: CAP-DLV-backlog-and-milestones
title: Repository Backlog and Milestones
summary: "The Host keeps neutral requests and formal drafts in a repository Backlog, groups them into milestone themes, recommends next work by direct unit prerequisites, milestone, priority and size, and changes milestone status only on the user's decision."
area: delivery
status: active
created_at: 2026-12-09
usecases:
  - UC-advance-an-idea
  - UC-route-development-intent
entrypoints:
  - packages/devkit-development/src/devkit_spec/bundles/development/bundle/skills/spec/references/backlog.md.jinja
  - packages/devkit-development/src/devkit_spec/bundles/development/bundle/skills/spec/references/milestone-completion.md
  - packages/devkit-development/src/devkit_spec/bundles/development/bundle/skills/spec/references/roadmap-catalog.md
  - packages/devkit-development/src/devkit_spec/bundles/development/bundle/skills/spec-next/SKILL.md
  - packages/devkit-development/src/devkit_spec/bundles/development/bundle/subagents/decomposer.md
---

# [CAP-DLV-backlog-and-milestones] Repository Backlog and Milestones

## 1. Summary

Deferred requests wait in a shared repository backlog. The Host can place neutral requests and formal drafts
in milestone themes and recommend eligible work before selecting a delivery task. Milestones frame themes and bind no design choice. No issue
tracker is involved (`ADR-roadmap-and-milestones-ledger`).

## 2. Scope & Boundary

- **In-Scope**: Backlog routing and its draft, split and reclassification decisions; ordering claims between drafts;
  `spec-next` ranking; milestone themes, close, drop, reopen, merge and storage; direct unit prerequisites and the
  lifecycle decisions that touch them.
- **Out-of-Scope**:
  - Classification, depth changes and closes of running work: `CAP-HARN-agent-guidance`; the milestone code-sweep
    offer: `CAP-HARN-agent-guidance#milestone-code-sweep-offer`.
  - Proposal creation, Planning and handoff: `CAP-DLV-proposal-planning`; acceptance: `CAP-DLV-proposal-acceptance`.
  - Milestone identity, placement and completion assertions as document data: `CAP-DOCS-document-model`; their
    placement checks: `CAP-GOV-spec-rules`.

## 3. Business Rules & Policies

### 3.1 Repository Backlog and next work

The spec classification reference routes Backlog to its repository-only procedure (`ADR-roadmap-and-milestones-ledger`). Immediate session/spec requests use inline Planning; a deferred request can remain neutral until pickup. Formal SDD intake and decomposition produce drafts. Decomposed_from and supersedes preserve request origin through handoff. Backlog reviews feedback, places drafts in milestones and prepares explicit user decisions for milestone activation, closing and dropping. On the user's explicit `plan-accept`, Backlog may accept an eligible draft directly on the base checkout, after `devkit spec proposal accept --direct --check`, the Host's judgment that the direction leaves nothing to compare and its sweep of the acceptance session, with no Planning branch, run, effort or worker envelope (`ADR-proposal-acceptance`). On the user's explicit decision at pickup, a queued draft without PADRs whose work is `session` depth may be deleted in one base commit that preserves its open feedback and done as a session under a new slug (`ADR-delivery-classification`). Backlog may delegate a split to the read-only `decomposer` role, only for a merged `needs_decompose` return, the user's request or a screen that found separate goals. `size` is an optional advisory wave estimate that gates nothing, decides no split and no eligibility, and that the Host or a planning worker may revise (`CAP-DLV-proposal-planning`); intake asks for no estimate. Before Planning, a direct acceptance or a session reclassification, the Host proposes a split to the user when a draft shows mixed task kinds or goals that can be verified, shipped and rolled back separately (`CAP-DLV-proposal-planning#backlog-changes-only-a-draft-not-in-planning`). Backlog drafts, milestone exit items and decomposer children cite the source of a count or claim about existing code or guidance, or mark it unverified. Before and after a Backlog role run the checkout is clean; the Host resolves every cited ID, requires proposed slugs to be unused, applies only what the user decides and names the role in the Backlog commit body, with no envelope. No issue field or tracker intake/closing applies.

A draft that claims its handoff precedes another proposal's, or whose cost depends on another proposal's or spec's state, is checked when the claim is written, before the draft is committed, and again on the draft's first Planning turn as part of the head-pinned recheck, which Planning runs on its first turn and after each Host refresh of the branch, before the first Planning decision or folding answers: each named unit's base `status` and any local or already fetched `dev-<slug>` branch, fetching only within existing network authorization. The branch check is required because a handed-off proposal stays `accepted` on the base and at HEAD until its Development integrates. A `dev-<slug>` branch or a `SPEC-<slug>` means the named proposal was handed off and the premise is rewritten before the draft is committed or the first Planning decision is made; an ordering against a still-accepted proposal with no `dev-<slug>` branch is the user's sequencing decision, stated in the draft's body, and a first Planning turn that finds none asks it in its question round. The successor-declared `depends_on` stays the only ordering edge: no ordering field, no edge written onto an accepted proposal and no handoff, accept or `devkit spec proposal check` notice is added (`ADR-roadmap-and-milestones-ledger`, `ADR-proposal-acceptance`). Check: rendered backlog and planning guidance and `test_ordering_claim_guidance.py`.

Spec-next treats a slug with a plan-/dev- branch, a reviewing/accepted proposal or an incomplete formal spec, and an active or paused Adaptive workspace, as in progress; queued drafts do not suppress idle recommendations. After the unit prerequisite filter below, eligible neutral request and draft order is critical first, milestone rank (active, ready planned, no milestone, then for critical work unready planned, done and dropped), milestone created_at/ID, priority, size, draft created_at/ID. Noncritical unready/finished milestone drafts and all needs_decompose drafts are Backlog actions (needs_decompose names the decomposer), and a draft showing mixed task kinds or goals that can be verified, shipped and rolled back separately gets the split screen before Planning; size decides no split and never decides eligibility; unit-ready critical drafts still rank first; milestone exceptions never bypass unit prerequisites. For lookup prefer the active checkout on its activity branch, otherwise local dev, local plan, then checkout. Include branch-only work, prefer specs for a shared slug and show drafts with a known Planning branch as reviewing. Filter the joined rows by state and milestone after resolving historical placement. The skill supplies deterministic ties/defaults; the CLI adds no sorting. It recommends intent confirmation when absent, offers Planning, a direct acceptance or a session reclassification for the draft, and mentions open feedback hygiene.

Proposal acceptance and handoff run through Host-authorized CLI operations (`ADR-delivery-approval-and-lifecycle-authority`).
The Host reviews the proposal, every PADR and the envelopes at the final committed `plan-<slug>` source, presents
the findings and effects, and invokes `devkit spec proposal accept-plan` only after the user's decision under `ask`.
`devkit spec proposal report` renders an optional briefing; acceptance requires no published report
(`CAP-DLV-proposal-planning`). A report never carries approval or permissions. Refinement requires exclusive
Planning ownership, committed changes and a fresh review of the committed source; accepted plans use follow-up
workflows.

1. **Deferred request**: WHEN the user defers work under either approach, the Host MUST save the request and rationale in a neutral proposal without selecting a delivery task.
2. **Common lookup**: WHEN listing work, the Host MUST join proposal and spec anchors across namespaces with known workflow and branch information, including unassigned requests and active or paused work without targets. Report ID, title, status, priority, placement, approach, namespace, source path and revision. Show conflicts and unavailable sources. Listing conveys no ownership.
3. **Single pickup**: WHEN transferring a request, the Host MUST publish one validated change conditional on the observed integration tip or through equivalent serialized checks. Until publication the candidate remains provisional.
4. **Mixed next work**: WHEN recommending work, the Host MUST offer active or paused Adaptive tasks through their original evidence, exclude returned attempts and rank eligible neutral requests with drafts. Default priority to high and size to M. Place missing creation dates last. Hold a request until its reconsideration condition holds.
5. **Stale requests**: WHEN a request ages or its milestone closes, the Host MUST retain it until authorized transfer or disposition.
6. **Retirement safety**: IF a decision, reference, open follow-up or recovery fact lacks a verified durable destination, THEN the Host MUST retain the last valid owner.

### 3.2 Milestones

Milestones are MS documents at the global or a registered namespace's roadmap root (`ADR-namespace-milestone-roots`) with goal, exit condition and non-goals, never copied work lists. User and agent jointly review the theme and decompose it into direct PROP members. Only proposal anchors declare membership; handoff omits milestone metadata and historical SPEC metadata is ignored. Milestones are loosely managed themes that bind nothing: proposal Planning concretizes and settles scope and requirements, and guidance never uses a milestone's goal, exit condition or non-goals as constraints on design options. Prefer a multi-unit phase, release or architectural theme advancing `ARCH-01-introduction-and-goals`, with observable phase-level outcomes and capability boundaries, over a milestone that only sequences one proposal; a theme may begin with one proposal while broader intended scope is not authored. CLI flags, branch names, file layouts and scenario tests belong in proposals/specs. Activation shows unmet dependencies but permits an explicit out-of-order decision. Close planned/active milestones through one current Backlog candidate: sufficient decomposition, direct proposal work delivered or explicitly excluded/moved, and the exit condition met for the resulting agreed scope. The `spec` skill's `references/milestone-completion.md` holds the review, confirmation and drop steps; the review reports its local base commit without claiming remote freshness and reconstructs no delivery lineage. Handoff, deletion, rejection, reassignment and empty membership alone never prove delivery. Outstanding in-scope work, an unmet exit condition or inconclusive required evidence keeps the milestone open with the remaining check named; missing confirmation is a separate gap. The user confirms both plain body assertions and status done together in one Backlog commit, without a third approval. Unchanged authorization survives interruption or context compaction, while material changes or an unestablishable approved candidate/evidence require reconfirmation. Actual semantic scope changes (new required work, exclusion or moving scope elsewhere) reset both assertions to pending in the authorized scope edit. Normal handoff/mechanical identity relocation does not change scope/decomposition and requires no milestone review, reset or reconfirmation. Relevant completion evidence is checked at close, with no pre-handoff or integration hook. Pure wording/format corrections preserving meaning do not invalidate. Extending done scope requires user-owned reopen to active with pending assertions or another milestone. Unchanged done writes nothing, dropped is not a close candidate, and existing done assertions remain unchanged during approved content-preserving relocation. Done/dropped records remain hidden history unless merged: on the user's Backlog decision, small milestones of any status MAY merge into a broader theme milestone that lists their IDs in `aliases` with both assertions pending, in one commit that deletes the merged files, runs `devkit rules fix` and removes `depends_on` edges between them; remaining scope moves to draft proposals in the theme, which stays planned or active while scope remains and closes only through both confirmations. A merge is not an in-place extension (`ADR-roadmap-and-milestones-ledger`).

Milestone storage follows `ADR-docs-root-archive-placement` and `ADR-namespace-milestone-roots`: planned/active at
`<docs-root>/work/roadmap/` of the milestone's docs root (global or a registered namespace's), done/dropped at that
root's `<docs-root>/_archive/work/roadmap/`. Close, drop and reopen each keep one commit; each moves the file with
`git mv` after confirming the destination does not exist and creating its parent directory, and repairs the
relative links of current files that cross the moved boundary in the same commit. Close commits done, both confirmed assertions and movement together.
Drop commits the agreed member/dependency disposition, dropped and movement together without creating completion
assertions. Reopen commits active, both assertions pending and movement to the root together. These effects belong
to the concrete user decision; no extra archive-only gate applies. Repeating unchanged archived close/drop
writes nothing. Destination collisions stop without overwriting. Merges work from
either location and retain aliases; the theme status selects its location. Check: rendered milestone guidance and
`test_milestone_archive_guidance.py` with labelled simulated decisions and actual Git states.

1. **Milestone evidence**: WHEN reviewing a milestone, the Host MUST count only direct proposal members and check verified outcomes separately for former members. Historical placement, empty membership, removal and transfer cannot establish delivery. Keep both user confirmations for the same close candidate. Reset both on scope change and recheck changed evidence even after a mechanical move.
2. **Milestone goal as a cross-check**: WHERE a proposal belongs to a milestone, its author and its `challenger` MUST
   read the milestone's goal only to notice a purpose that points another way. The author corrects the proposal when the
   request settles the conflict and asks the user otherwise.
   Evidence: `packages/devkit-development/tests/integration/bundles/spec/test_proposal_purpose_guidance.py`.

### 3.3 Direct unit prerequisites and lifecycle decisions

Backlog/spec-next and explicit proposal pickup or direct-spec intake inspect optional depends_on without a new
CLI or gate. Resolve the local base once before listing candidates and report both ref and commit.
Read namespace registrations, candidates, direct target anchors, milestone membership, prerequisites and all
ordering fields from that commit across namespaces, including archived milestones. Live checkout diagnostics
determine whether to offer idle work and supply no ranking inputs. Never substitute active branch completion,
fetch implicitly or claim remote freshness. Only one uniquely resolved SPEC anchor with status completed satisfies
an edge for scheduling; do not recursively reopen that SPEC's prerequisites. For a transferred Adaptive spec also require verified pickup evidence under `CAP-DLV-proposal-handoff`. Formal completion is a status signal, not task,
reconcile, approval or coverage certification. No dependencies means unit-ready. Report each blocked draft's exact
ID and reason: unfinished proposal, rejected proposal, unfinished spec, or invalid/unknown target. Missing,
malformed, ambiguous or unreadable base evidence requires Backlog repair. Filter ordinary and critical candidates
before existing milestone/priority ordering. Explicit user pickup may override order, recording unsatisfied IDs
and reasons in proposal Planning decisions, `spec.md` or `ordering_exception` in pickup evidence for an empty body; it cannot waive malformed references or cycle diagnostics.

Before decompose, supersede, reject, delete or session reclassification, inspect incoming depends_on references
across all namespaces, retaining only live direct unit edges. Review each edge with the user and replace it with
the required child/successor set, or remove it only for an explicit prerequisite waiver. Apply the disposition in
the same authorized change. Stop the lifecycle mutation when dependent edits exceed the allowed scope and ask the
Host to coordinate; never edit another worker's checkout. Retained rejected PROP anchors resolve but remain
blocked. Missing targets never mean ready. Do not rewrite completed history, infer successors through provenance
or store a lineage graph. On-demand code/Git inspection can answer downstream milestone outcome questions;
proposal disappearance is not completion evidence.

1. **Scheduling proof**: WHEN checking a direct prerequisite at the selected local base, the Host MUST require a unique valid completed spec. For transferred Adaptive work verify the retained source, pickup, outcome and verification destination. A returned attempt remains unsatisfied. Provenance confers no readiness. See `ADR-shared-request-ownership`.
