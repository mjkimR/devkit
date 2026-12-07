---
id: PROP-execution-size-xl-screening-target
title: Living Spec targets for execution-size estimation and cohesive XL screening
proposal: PROP-execution-size-xl-screening
status: draft
created_at: 2026-12-07
targets:
  - file: docs/capabilities/delivery/CAP-DLV-proposal-planning.md
  - file: docs/capabilities/delivery/CAP-DLV-proposal-acceptance.md
  - file: docs/capabilities/delivery/CAP-DLV-proposal-handoff.md
  - file: docs/capabilities/delivery/CAP-DLV-delivery-workflows.md
  - file: docs/capabilities/delivery/CAP-DLV-workflow-definitions.md
  - file: docs/capabilities/harness/CAP-HARN-agent-guidance.md
  - file: docs/usecases/delivery/UC-plan-and-hand-off-a-proposal.md
  - file: docs/usecases/delivery/UC-route-development-intent.md
  - file: docs/designs/delivery/DESIGN-proposal-handoff/design.md
  - file: docs/decisions/2026-10/20261022-proposal-acceptance.md
  - file: docs/architecture/ARCH-04-1-ecosystem-boundaries.md
---

# Living Spec targets for `PROP-execution-size-xl-screening`

These rule drafts define the proposed eligibility and carry contracts. Planning will verify the concrete wire format and reason codes against both acceptance and handoff services before approval.

## CAP-DLV-proposal-planning

1. **Screen an editable Backlog draft**: Replaces **Backlog changes only a draft not in Planning**. WHEN Backlog edits, splits or deletes a proposal, the Host MUST run `devkit spec proposal check <slug>` immediately before the change. Require draft status and no local or fetched Planning branch. Fetch first to observe branches created elsewhere under existing network authority. A listing cannot authorize the edit. While that branch exists, `padr` writes only from its checkout. Preserve `SPEC_PROPOSAL_IN_PLANNING` and the direction to complete the Host-managed return. Rejection alone may delete the base draft while discarding its Planning branch.
   - Backlog's only status change is direct acceptance of an eligible draft on the base checkout. At pickup the user may explicitly reclassify a draft without PADRs as a session, on the base, preserving its open feedback.
   - Screen newly estimated work for mixed task kinds and for independently verifiable, shippable and reversible goals. Record the optional scalar `decomposition_screen` as exactly `split` or `cohesive`. Never seed a positive screen. A split or boolean `needs_decompose: true` takes precedence over cohesive at any size. For an unscreened XL keep Planning entry unmet until the Host screens it. For a cohesive XL admit ordinary Planning. Preserve absent/empty size and exact S/M/L on old drafts without a screen. Reject malformed size or screen and name its allowed values. A held entry produces no approval request. Never edit a size to clear a hold.
   - On the user's decision, split with `new --decomposed-from` and retain the parent milestone, or promote three or more children or a long-running theme into a new milestone. The Host may consult the read-only decomposer for a returned split, user request, XL screening or obvious mixed outcomes. Verify its result and apply the user's decision. Move open parent feedback through retirement, outside the children.
   - On discovering separate outcomes during Planning, the executor completes the applicable feedback sweep and answers outstanding questions, retains materials, restores each target capability to the branch merge base and commits the draft return with `needs_decompose: true`. The Host integrates the return, removes local/fetched branch blockers under existing authority and reruns the Backlog check on base. A status edit alone cannot authorize creating children.
2. **Record an acceptance with screened eligibility**: Replaces **One writer of an acceptance**. WHEN recording acceptance, `accept` MUST require explicit user acceptance or validated owning policy delegation and select exactly one form. Use Planning for a reviewing proposal on its own Planning branch (`SPEC_PROPOSAL_WRONG_WORKTREE` otherwise), direct for an eligible draft with `--direct`, and repair for an accepted proposal with `--direct` and no effective plan-accept. Reject other combinations, including rejected, single-file or unbound inputs, with `SPEC_PROPOSAL_ACCEPT_REFUSED`.
   - For direct and repair, collect every blocker in one `SPEC_PROPOSAL_NOT_ELIGIBLE` result with one `blocking:` detail each. Refuse every XL, split or true decomposition marker and malformed size/screen. Retain absence of supersession, local/fetched Planning branch and envelope holds, and the feature/bugfix check (absent defaults to feature). Require the main worktree on a non-activity branch, at the target of origin/HEAD when resolvable. Outside Git omit this checkout test. Repair additionally refuses a worker envelope. Preserve the Host's semantic direct-eligibility review.
   - Direct and repair require a reason in `--note` and retain the recorded direct form, skipped-Planning reason and confirmed task kind. On eligible acceptance change only the status value to accepted. Repair leaves status intact. Record plan-accept through `record_answer`; preserve feedback sweep, disabled and policy-skip evaluation. If the gate stays closed, restore the original proposal bytes and return `SPEC_PROPOSAL_GATE_NOT_OPEN` with checks and holds. `--check` evaluates eligibility without mutation. No intent decision is required.
   - Plain acceptance performs no commit, merge or handoff. Backlog commits a direct acceptance on base. Authorized `accept-plan` composes the existing Planning commit, integration and optional handoff, checking the reviewed packet before effects.
3. **Estimate verified execution**: WHEN authoring an estimate, the Host MUST use the four bundle/dependency bands in the proposal and finalize it against the actual task graph before production edits. Count the declared `## Wave N` sections of a graph that `devkit spec wave check` reports valid as dependency stages; a sequential `tasks.md` counts as one stage. Document the bands and optional screen in §4.3, replacing the current XL definition of two or more specs, and state that a legacy S/M/L label stays as written until Planning re-estimates it against the bands.

Rule 13 removes automatic decomposition based solely on XL, the fixed S/M/L intent expression and its unconditional nonaccepted Planning attach refusal. Rule 14 replaces the old size-only blocker with screened eligibility and an explicit bar on all XL direct/repair forms. The replacement drafts above retain the unrelated branch, retirement, form, authority, feedback, failure and rollback clauses.

## CAP-DLV-proposal-acceptance

1. **Confirm the reviewed XL packet**: WHEN a cohesive XL is presented for ordinary plan-accept, plain and composed acceptance MUST read one complete Unified XL packet from the reviewed source before any decision, status or integration effect. The Host reviews its substance with the proposal, PADRs and envelopes at the ordinary gate.

Proposed grammar: a single column-zero `## Unified XL` heading containing exactly one fenced YAML mapping. Ignore headings in code, comments and frontmatter. Require exactly these six case-sensitive keys, each once with a nonblank string value. Reject duplicate headings, duplicate/unknown keys, nested values and empty values. A valid fixture follows.

```yaml
invariant: "Both readers must accept records written during the migration."
split_cost: "Shipping the writer first would strand records on the original reader."
integration_owner: "The storage maintainer owns the combined change."
verification: "Run compatibility tests with both readers against old and new records."
rollback: "Revert the writer and both reader adapters together."
third_wave_checkpoint: "Compare the observed base and reader fixtures before wave four."
```

In §§4.1 and 4.6 specify proposed refusal reasons `SPEC_PROPOSAL_XL_SCREEN_REQUIRED` (obtain the Backlog screen), `SPEC_PROPOSAL_SCREEN_INVALID` (correct the reported field/value), `SPEC_PROPOSAL_UNIFIED_XL_REQUIRED` (supply the missing section) and `SPEC_PROPOSAL_UNIFIED_XL_INVALID` (repair the reported heading/key). A complete packet yields ordinary eligibility subject to every existing gate. Direct/repair retain the aggregate outer refusal and identify XL even if the packet is complete. Existing adapter exit and eligibility contracts remain in effect.

## CAP-DLV-proposal-handoff

1. **Carry the accepted XL section**: WHEN handing off a newly screened XL, plain and composed handoff MUST validate the same committed packet and effective bound Planning decision before any write, and copy the reviewed section once under the dedicated top-level `## Unified XL` heading in `spec.md`. Exclude that section from `## 5. Carried Proposal Notes` and its renumbered variant. Preserve key names and reviewed values without synthesizing missing fields.
2. **Preserve historical handoff eligibility**: WHEN handling a legacy acceptance valid on its original source, handoff MUST retain its existing effective-gate requirements for bound proposals and status-only eligibility for historical unbound inputs. A newly screened case follows the new contract. Acceptance status or a timestamp alone cannot manufacture a screen or a recorded decision.

Extend the §4.1 mapping and readiness code table. Test absent, malformed and duplicate packets through preview and execution, with byte-preservation of inputs on refusal. For a valid source compare the accepted mapping and the dedicated output heading in both handoff paths.

## CAP-DLV-delivery-workflows

1. **Hold an unreviewed late XL**: IF the finalized task graph first establishes XL after handoff, THEN the worker MUST hold before production edits and raise the existing worker problem with the observed graph, split cost and missing authority. The Host resolves it through existing scope and exception authority. A newly required direction or changed goal goes to the user. Completed Planning history remains closed. The problem follows rule 11's exception route.
2. **Reassess the fourth wave**: WHEN wave three is green and a fourth dependent wave remains, the orchestrator MUST record, in item 5 of the latest green Wave 3 attempt under `## Wave handoffs`, the Observed base of the first Wave 1 attempt and the currently observed base, affected interfaces, remaining whole-spec code review and reconciliation, rollback feasibility and a disposition of continue, repair or hold. Revalidate changed prerequisites before continuing. Hold when evidence or authority is missing. After a restart under rule 24, reobserve the base and reassess before dispatching wave four when the disposition is missing or the base differs from the recorded one.

In §4.7 keep existing-branch attachment guards. Refuse a rejected or decomposition-marked Planning source. For a nonaccepted Planning source, hold an unscreened XL, an explicit split or malformed fields, while admitting an explicitly cohesive XL. Retain `WORKTREE_ATTACH_REFUSED`, tip-based evaluation, the accepted-source size exception and existing Development attach identity checks. The prerequisite child owns general wave dispatch and recovery. Use its pilot evidence to verify this XL-specific policy.

## Workflow evaluation, guidance and use cases

`CAP-DLV-workflow-definitions` owns the workflow evaluation interface. Add one read-only check class resolved through a new entry-point group, following the `devkit.attach_check` precedent, called with the committed or working source; the `sdd-proposal` intent exit names it in place of the size-only `frontmatter` condition. Keep one typed screening function in devkit-spec for fresh entry, attach, ordinary/direct/repair/composed acceptance and both handoffs. The generic evaluator must not import SDD policy. Planning rejected a conditional frontmatter primitive: it incurs a second truth table and an expanded disk-check language. Preserve normal unmet feedback from `workflow next`. The intent-exit check reads only `size` and `decomposition_screen`, never `needs_decompose`, so an in-progress Planning return marked `needs_decompose: true` reaches `collect-feedback`; a Planning return never edits the screen. Test a return with the boolean marker on a cohesive XL and on an M draft. Remove the stale `plugin` check-class mention (§2) and name the new check's fail-closed load-failure code. `ARCH-04-1-ecosystem-boundaries` lists the new entry-point group beside the existing extension hooks. If the user selects spec-side enforcement instead (proposal question q1), the exit only widens to accept `XL` and none of this engine text changes.

In `CAP-HARN-agent-guidance` update only Backlog decomposition and classification guidance. Align the spec bundle text that still treats every XL as decompose-first: the Planning step that returns a size other than S/M/L (`skills/spec/references/planning.md`), `spec-next` eligibility and Backlog actions (`skills/spec-next/references/next-work.md`), the spec skill table, proposals catalog and delegate payload, and the late-XL problem in `skills/spec/references/worker-records.md`. In `UC-route-development-intent` compare a parser bug plus an independent feature with a four-stage migration. In `UC-plan-and-hand-off-a-proposal` show the historical hold, mixed split, reviewed cohesive packet, missing-field refusal and successful dedicated carry.

## Decision, design and maintenance

Promote `PADR-execution-size-screening` at authorized handoff. Add the reciprocal partial-supersession pointer at the affected clause in `ADR-proposal-acceptance` and retain its accepted status. `DESIGN-proposal-handoff` owns the section extraction, mapping and pre-effect checks in both paths. Update its walkthrough against the body renderer and accepted-source fixtures. The existing proposal and Unit relationships keep their identity, and no domain relationship changes. For operations the existing worker-problem owner handles a late estimate or unsupported checkpoint disposition. Verify that route with the restart cases in `MAT-xl-screening-spike`. The pilot's graph parser, general recovery procedure and leaf contracts remain owned by `SPEC-spec-wave-execution`.
