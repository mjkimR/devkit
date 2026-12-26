---
id: ADR-blueprint-held-direction
title: Proposal direction stays in the blueprint until Development
summary: For accepted proposal direction, we keep Planning's rule drafts in target-docs.md and leave capability files to Development and session-depth Doc-first authoring, to restore parallel Planning on shared capabilities, accepting that open proposals show only through the overlay.
proposal: SPEC-decouple-planned-rule-markers
supersedes: [ADR-planned-direction-placement, ADR-discard-rejected-planning]
status: accepted
created_at: 2026-12-07
---

# [ADR-blueprint-held-direction] Proposal direction stays in the blueprint until Development

Superseded in part by `ADR-decision-context`: clause 3, so far as it raises a session that only records a lasting answer.

## 1. Context & Problem Statement

`ADR-planned-direction-placement` makes Planning write a proposal's new and replacing rules as planned rules in the
owner capability documents on `plan-<slug>`. That is why a `planning-worker` derives the `planned-rules` write scope
(`CAP-DLV-delivery-roles` section 4.2), why Planning runs that touch one capability serialize (their committed paths
are `current` scope evidence) and why a rejected Planning branch must never be merged. Its consequences list the
cost: parallel Planning runs on one capability conflict, and the base carries a rule beside its planned replacement
until Development.

With bare markers (`ADR-bare-planned-markers`) a planned rule no longer names its work, so a proposal's planned
rules on the base could no longer be found, re-pointed or deleted when the proposal is closed. The active-work
overlay of `SPEC-active-work-cli-overlay` (a `depends_on` prerequisite still in Planning; assumed to show reviewing
and accepted proposals and open specs on each Living Spec document their `target-docs.md` `targets` name, across
the base and local `plan-*`/`dev-*` branches) supplies the visibility the in-body placement gave. The milestone
also asks for Doc-first authoring of `status: planned` documents and `[planned]` rules at `sdd-session` depth, which
`CAP-DLV-delivery-workflows#a-session-has-no-unit-and-no-artifacts` forbids today ("a Living Spec change raises the
depth to `spec`").

## 2. Decision Drivers

- Parallel Planning on shared capability documents, with no merge conflicts between Planning branches.
- A closed, superseded or rejected proposal leaves nothing in capability files.
- Accepted direction stays visible on the base without editing shared files.
- Doc-first design can be written without a Unit when it changes no code and no current contract.
- No new gate or blocking check.

## 3. Considered Options

- **A. Planning keeps writing planned rules, now bare, in capability files**: direction in the contract it changes;
  keeps the `planned-rules` scope, serialized Planning and unmerged-rejection dependency, and bare markers of a
  dropped proposal can no longer be traced to it.
- **B. Planning drafts rule changes in `target-docs.md`; capability files change in Development or by Doc-first
  authoring (selected)**: Planning branches touch only the proposal directory; visibility comes from the overlay.
- **C. Planning drafts in `target-docs.md` and handoff writes them as bare `[planned]` rules**: Planning is parallel,
  but Development branches conflict on capability files and a close must find untraceable bare markers.

Comparison: `docs/materials/2026-12/20261207-decouple-planned-rule-markers/options.md` O1.

## 4. Decision Outcome

Chosen: B.

1. **Planning drafts**: Planning writes each capability rule the proposal adds or changes as a rule draft in
   `target-docs.md` (a replacement as a draft under a new name whose first sentence is `Replaces **<current
   name>**.`), lists every Living Spec file it changes in `targets` and changes no file outside its proposal
   directory except a new follow-up draft proposal. → `CAP-DLV-proposal-planning` section 3, rule
   **Planning drafts rule changes in the blueprint** (MUST).
2. **Worker scope**: a `planning-worker` writes its proposal directory only; `devkit spec worker inspect` derives no
   `planned-rules` scope. → `CAP-DLV-delivery-roles` section 4.2 and the role table.
3. **Session-depth Doc-first authoring**: a session may add or edit `[planned]` rules (with `Replaces` replacements)
   and create or edit `status: planned` documents when it changes no production code and, in a document of another
   status, nothing but `[planned]` rules; removing a marker and any other Living Spec change still raise the depth
   to `spec`. `status: planned` documents rely on `SPEC-living-spec-status-unification` (a `depends_on`
   prerequisite added in this Planning), which validates that status and exempts such documents from the
   entrypoint and format checks that refuse them today. →
   `CAP-DLV-delivery-workflows` section 3, rule **A session has no unit and no artifacts** (MUST).
4. **Never implemented unasked**: a `[planned]` rule or `status: planned` document is direction to stay compatible
   with, implemented only when the current task's scope or acceptance criteria name it. →
   `CAP-DLV-delivery-workflows` section 3, rule **Planned direction is implemented only when scoped** (MUST).
5. **Development settles planned direction**: `spec-sync` inspects every `[planned]` rule and `status: planned`
   frontmatter in the documents its `reconcile.md` targets, and records each as delivered, kept with a reason or
   removed; `devkit docs refs <SPEC ID> --direction in` is no longer the way to find them, and an undelivered
   planned rule stays as it is instead of being removed or re-pointed. The `spec-sync` evidence check of
   `CAP-DLV-delivery-workflows#activity-effort-sets-the-review-never-the-floor` selects each rule the change adds or
   replaces from its blueprint drafts as well as each rule whose `[planned]` marker it removes. →
   `CAP-DLV-delivery-workflows` section 3, rule **Spec-sync settles planned direction in its targets** (MUST); the
   evidence-check sentence has no carrier, because `SPEC-opt-in-contract-evidence` retired that check from
   `CAP-DLV-delivery-workflows#activity-effort-sets-the-review-never-the-floor`.
6. **Nothing to restore or delete**: a Planning return for decomposition restores no capability file, and a
   supersede or abandon close of an accepted proposal deletes no planned rule, because none was written; a
   rejected Planning branch holds nothing outside the proposal directory. Work started before this decision is the
   exception: a Planning branch still open moves each of its planned rules into a `target-docs.md` draft and
   restores those capability files to the merge base on its first turn after a refresh brings this change, and a
   supersede or abandon close deletes the legacy rules whose marker still names the closed proposal. The unmerged
   rejection procedure of
   `ADR-discard-rejected-planning` and `devkit spec proposal settle-conflicts` are not changed by this decision
   (their causes, branch-only records and sibling handoff rewrites, remain).
7. **Adaptive development**: unchanged by this decision; `ADR-planned-direction-placement` clause 9 is left to
   `SPEC-living-spec-guidance-cleanup`.

Supersedes in part `ADR-planned-direction-placement`: clause 1, Planning writes planned rules in capability bodies; clause 2, what target-docs keeps; clause 3, the Planning write scope; clause 4, the restore and close deletions of planned rules; clause 5, spec-sync finding planned rules by the spec ID and removing or re-pointing an undelivered one; and clause 6, implementing a planned rule when its marker names the task.

Supersedes in part `ADR-discard-rejected-planning`: clause 6, the planned rules of a rejected proposal.

## 5. Consequences

- Good: Planning runs on the same capability run in parallel; their branches never conflict in capability files.
- Good: closing or rejecting a proposal never touches capability files.
- Good: Doc-first direction needs no Unit when it changes nothing current.
- Bad: a reviewing or accepted proposal's rule direction is read in its `target-docs.md`, found through the
  overlay, not in the capability body.
- Bad: if `SPEC-active-work-cli-overlay` lands without the document-level overlay, accepted direction is visible only
  by listing proposals; this proposal depends on it for that reason.
- Neutral: Planning branches started before this lands move their planned rules into their blueprint on their next
  turn; accepted work keeps its legacy markers until its own `spec-sync` or close (`ADR-bare-planned-markers`
  clause 8).

## 6. Confirmation

`devkit spec worker inspect` tests showing a Planning unit's scope without a `planned-rules` source; review of the
changed `planning`, `planning-worker`, `spec-sync`, `reconcile-reviewer`, session workflow and constitution text
against clauses 1-6; `git diff --name-only $(git merge-base <base> HEAD)..HEAD` on the next Planning branch listing
only its proposal directory.
