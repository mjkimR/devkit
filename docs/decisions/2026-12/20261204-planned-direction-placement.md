---
id: ADR-planned-direction-placement
title: Accepted direction lives in capability bodies, not target-docs
summary: 'Planning writes the proposal''s new and replacing capability rules as planned rules in the owner documents on its plan branch, Development removes the markers it delivers, and target-docs.md keeps only what rules cannot carry; living-spec guidance and the spec constitution admit marked rules.'
proposal: SPEC-planned-rule-markers
status: accepted
created_at: 2026-12-03
---

# [ADR-planned-direction-placement] Accepted direction lives in capability bodies, not target-docs

Superseded in part by `ADR-adaptive-doc-first-direction`: clause 9, adaptive development without planned markers.

Superseded in part by `ADR-blueprint-held-direction`: clause 1, Planning writes planned rules in capability bodies; clause 2, what target-docs keeps; clause 3, the Planning write scope; clause 4, the restore and close deletions of planned rules; clause 5, spec-sync finding planned rules by the spec ID and removing or re-pointing an undelivered one; and clause 6, implementing a planned rule when its marker names the task.

Superseded in part by `ADR-living-spec-lifecycle-status`: clause 7, which admits marked rules as the only place unbuilt behavior is written in `docs/`; a `status: planned` Living Spec document is the other place.

## 1. Context & Problem Statement

Three texts say the Living Spec holds current behavior only: the docs bundle constitution ("`docs/` describes
current behavior, structure and choices"), the spec constitution §2 ("`docs/` is the Living Spec: the current
capabilities, …") and `living-spec-writing` ("Current State and History"). Accepted direction therefore lives in a
proposal's `target-docs.md`, which the owner documents ignore until Development, and in ad-hoc sentences such as "a
future direction" or "Not implemented" that carry no work reference. The user decided that planned direction is
written directly in capability bodies with a visible marker (`ADR-rule-markers`), that the base carries only
direction from an accepted proposal or an open spec while a proposal under review writes it in its own worktree, that
a planned rule is a constraint to design toward and is implemented only by the task it names, and that the
current-state wording and `target-docs.md` shrink accordingly (`SPEC-planned-rule-markers` directions 5, 6 and 9).

Today a `planning-worker` may write only its proposal directory, which `devkit spec worker inspect` also derives as a
proposal unit's whole scope (`CAP-DLV-delivery-roles` §4.2), and a rejected proposal's Planning branch is merged with
only its status changed (the former rejection rule of `CAP-DLV-proposal-planning`). Both meet this decision: the first
blocks writing planned rules, the second would land a rejected proposal's planned rules on the base. The user decided
that a rejected proposal's Planning branch is never merged (Planning answer q1). This decision fixes which changes
become planned rules, who writes and removes them, what `target-docs.md` keeps and which guidance changes.

## 2. Decision Drivers

- One contract read: an agent reading a capability sees current rules and accepted rules side by side.
- No rule on the base claims behavior that does not exist without a marker that says so.
- Light checks: no gate or blocking check is added; the hygiene notices of `ADR-rule-markers` surface leftovers.
- A marker is per rule; non-rule content (scope, interface tables, code tables) has no marker.

## 3. Considered Options

Which changes become planned rules:

| Option | Covers | Ambiguity |
| --- | --- | --- |
| A. New rules and replacing rules (a new name, stating the rule it replaces); everything else in `target-docs.md` | Additions and behavior changes of rules | Two rules side by side until Development; the marker tells them apart |
| B. New rules only | Additions | Behavior changes, the main case of a changed contract, stay outside the body |
| C. Every Living Spec change, edited in place | Everything | Interface tables, scope and removals have no marker; current behavior is overwritten before it changes |

Who writes them: Planning on `plan-<slug>` (direction 5, fixed) or Development after handoff (rejected: the base
would carry accepted direction only after handoff, contrary to direction 5).

## 4. Decision Outcome

Chosen: A, written by Planning.

1. **Planned rules in the body**: for each rule the proposal adds, Planning writes the rule in its owner capability
   document with `[planned: PROP-<slug>]`, at the place the rule will live. For each current rule whose behavior the
   proposal changes, Planning writes a planned replacement under a different bold name whose first sentence is
   `Replaces **<current name>**.`; the current rule stays unchanged until Development delivers the replacement. A
   planned rule cites only IDs that exist on the Planning branch (current documents, its proposal and its PADRs);
   a citation of a document still to be created stays in `target-docs.md` until Development writes it, so no planned
   rule fails `RULE-document-reference` on the Planning branch.
2. **`target-docs.md` keeps the rest**: removal of a current rule; new, renamed, moved or retired documents;
   non-rule sections (scope, interfaces, code and output tables); use cases and their Screens drafts; architecture,
   decisions, conventions and governance; and the before/after comparison. `targets` keeps listing every Living Spec
   file the proposal changes, including those that already hold its planned rules, so a proposal that writes planned
   rules has a `target-docs.md`.
3. **Planning write scope**: a `planning-worker` writes the proposal directory and the capability documents listed
   in its `target-docs.md` `targets`, and there only planned rules of its own proposal. The role's write row and the
   Planning payload say so, and `devkit spec worker inspect` derives a proposal unit's scope as the unit directory
   plus each `targets` file whose `unnamespaced(path)` (`devkit_docs.base.layout`, already imported there) starts
   with `docs/capabilities/`, with source `planned-rules`. The contract's statement that the next worker reads only
   the proposal bundle also names those capability files.
4. **Rejection**: a rejected proposal's Planning branch is never merged into the base, so its planned rules never
   reach it; the rejection is recorded as an ADR when it is lasting, and the branch is deleted. That procedure
   changes every rejection, with or without planned rules, and is delivered by `SPEC-unmerged-proposal-rejection`;
   this decision requires only that it is in force before Planning writes planned rules, so
   `SPEC-planned-rule-markers` depends on it and integrates after it. Every other path that ends a proposal without delivery while keeping its Planning content on the base
   removes the proposal's planned rules in the commit that ends it: a Planning return for decomposition restores each
   capability file in `targets` to its content at the branch's merge base before the return is committed, and a
   supersede or abandon close of an accepted proposal deletes its planned rules in the close commit.
5. **Development**: `spec-sync` finds the spec's planned rules with `devkit docs refs SPEC-<slug> --direction in`
   (handoff has rewritten the proposal ID), removes the marker from each rule the spec delivers, deletes each current
   rule a delivered replacement names, drops the `Replaces` sentence and renames the replacement to the replaced
   rule's bold name unless the change intends a new name, so the rule ID and its citations survive the change. A planned rule the spec does not deliver
   keeps a marker only when it is re-pointed to another open proposal or spec; otherwise it is removed and handed off
   as deferred work. A delivered rule that holds only in part as a lasting state gets `[partial]`.
6. **Agent guidance**: a planned rule is a constraint to design toward and stay compatible with; implement it only
   when the current task is the proposal or spec its marker names. A `partial` rule is current behavior within its
   stated limit. This goes into the spec constitution §2.
7. **Wording relaxations**: the docs constitution, `living-spec-writing` and `capability-writing` admit marked rules
   as the only place unbuilt behavior is written in `docs/`; the spec constitution §2 states the base convention and
   rule 6. Exact text: the proposal's `target-docs.md` §5.
8. **Ad-hoc wording**: sentences that describe future or unaccepted direction without a marker (`target-docs.md`
   §1 inventory) become current-state limits or are removed; none becomes a marker, because none sits on a rule or
   names an accepted proposal or open spec.
9. **Adaptive development**: unchanged. Its documenter writes current state, and a marker needs a proposal or spec;
   `CAP-DLV-adaptive-development` keeps its rule that a document describing unimplemented behavior is a defect
   unless it is an agreed shared interface.

## 5. Consequences

- Good: Development and parallel Planning runs read accepted direction in the contract they change; `target-docs.md`
  shrinks to structural and non-rule changes.
- Good: `devkit docs refs <work ID> --direction in` replaces reading a blueprint to find planned rules.
- Bad: a Planning branch now changes capability documents. Its committed paths are `current` scope evidence
  (`CAP-COLL-work-scope-registry` horizon rule), so Planning runs that plan rules in the same capability document
  serialize instead of running in parallel, and merging two accepted Planning branches can conflict in that file.
- Bad: until Development delivers a replacement, the document holds the current rule and its planned replacement.
- Bad: the placement cannot land before `SPEC-unmerged-proposal-rejection` stops merging rejected Planning branches.
- Neutral: a direct acceptance of a draft without Planning writes no planned rules; its Development writes current
  state as today.

## 6. Confirmation

Review of the changed guidance against this decision; the hygiene notices of `ADR-rule-markers` on a fixture
workspace where a completed spec still names a planned rule; and a check at `SPEC-planned-rule-markers`
integration that `SPEC-unmerged-proposal-rejection` has landed, so the base's rejection procedure no longer merges a
rejected Planning branch.
