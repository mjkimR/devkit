---
id: PROP-execution-size-xl-screening
title: Execution-size estimation and cohesive XL screening
summary: "Estimate execution size from independent implementation bundles and verified dependency stages. Screen proposals for separable outcomes and confirm cohesive XL work at plan-accept."
status: reviewing
created_at: 2026-12-07
target_area: capabilities/delivery/
priority: high
size: L
planning_effort: medium
dev_effort: medium
task_kind: feature
decomposed_from: PROP-intra-spec-wave-orchestration
depends_on: [SPEC-spec-wave-execution]
workflow: sdd-proposal
boundaries:
  owns:
    - docs/capabilities/delivery/CAP-DLV-proposal-planning.md
    - docs/capabilities/delivery/CAP-DLV-proposal-acceptance.md
    - docs/capabilities/delivery/CAP-DLV-proposal-handoff.md
    - docs/capabilities/delivery/CAP-DLV-delivery-workflows.md
    - docs/capabilities/delivery/CAP-DLV-workflow-definitions.md
    - docs/capabilities/harness/CAP-HARN-agent-guidance.md
    - docs/usecases/delivery/UC-plan-and-hand-off-a-proposal.md
    - docs/usecases/delivery/UC-route-development-intent.md
    - docs/designs/delivery/DESIGN-proposal-handoff/
    - docs/decisions/2026-10/20261022-proposal-acceptance.md
    - docs/architecture/ARCH-04-1-ecosystem-boundaries.md
    - packages/devkit-spec/pyproject.toml
    - packages/devkit-spec/src/devkit_spec/base/axes.py
    - packages/devkit-spec/src/devkit_spec/base/errors.py
    - packages/devkit-spec/src/devkit_spec/features/proposals/
    - packages/devkit-spec/src/devkit_spec/features/delivery/
    - packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/workflows/sdd-proposal.md
    - packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec/references/backlog.md.jinja
    - packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec/references/planning.md
    - packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec/references/proposals-catalog.md
    - packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec/references/worker-records.md
    - packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec/SKILL.md.jinja
    - packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec-next/references/next-work.md
    - packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec-delegate/references/payload.md
    - packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/templates/proposal.md
    - packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/subagents/decomposer.md
    - packages/devkit-spec/tests/integration/features/proposals/
    - packages/devkit-spec/tests/integration/features/delivery/
    - packages/devkit/src/devkit_agt/features/workflow/
    - packages/devkit/tests/integration/features/workflow/
  excludes:
    - packages/devkit-spec/src/devkit_spec/features/worker/
    - packages/devkit-dist/src/devkit_dist/features/distribution/services/bundles/subagents.py
---

# [PROP-execution-size-xl-screening] Execution-size estimation and cohesive XL screening

## 1. Background & Hypothesis

A four-stage migration can have one useful end state and one rollback boundary. Today's XL label blocks that migration from Planning even if dividing it would duplicate a contract or expose an unsafe intermediate state. Removing the gate alone would silently clear the original split signal on existing drafts. Separating execution estimates from delivery boundaries should allow cohesive work through while keeping independent goals, historical decisions and accountable acceptance visible.

## 2. Technical Spike Questions

1. How can workflow evaluation and the spec lifecycle call one screening predicate on the same source? Compare a narrow read-only evaluation hook with a generic conditional frontmatter primitive. Prove that an active Planning return marked `needs_decompose: true` still reaches `collect-feedback`.
2. Can ordinary and composed acceptance and handoff reject the same invalid Unified XL packet before their first mutation? Exercise the heading, keys, reason codes and dedicated spec section in the blueprint, including a malformed packet and a legacy accepted source.
3. Which evidence from the completed `SPEC-spec-wave-execution` pilot establishes that the wave-three decision survives restart? Replay changed-base and missing-evidence cases. `MAT-xl-screening-spike` distinguishes measured source behavior from these proposed checks. Planning found that the pilot records Starting HEAD and Observed base per attempt but ran three waves on one unchanged base without a held wave or live restart, and its recovery procedure never reobserves the base; the checkpoint's base comparison and restart reassessment are therefore new procedure verified by the Q5 walkthrough fixtures.

## 3. Proposed Design & Impact

At Backlog, estimate independent implementation bundles delegable at baseline concurrency and dependency stages whose predecessors require verification. Finalize the estimate from the verified task graph before production edits. Ignore physical worker count, retries, waiting for review and capacity-driven serialization. Keep the classification, planning depth and activity effort independent.

| Size | Execution shape |
| --- | --- |
| S | One bundle in one wave. The lightweight direct path remains available. |
| M | Two or three independent bundles in one wave. This is the typical proposal default. |
| L | Four or more independent bundles in one wave, or two to three dependent waves. |
| XL | Four or more dependent waves, including a single serial migration. |

Screen new estimates for mixed task kinds or independent goals that can be verified, shipped and rolled back separately. Record `decomposition_screen: cohesive|split` only after screening. Explicit split or `needs_decompose: true` routes any size to decomposition. Preserve the hold on unscreened legacy XL. Allow explicitly cohesive XL into Planning. Refuse all XL direct admissions and repairs. At the ordinary `plan-accept` decision the Host assesses the packet on the committed source. Its exact section, six fields and failure cases are defined in the blueprint. Plain and composed handoff validate and preserve that packet for Development. A new estimate reaching XL for the first time after handoff holds production edits through the existing worker problem/resolution procedure. The Host assesses the actual graph, split cost and authority. A changed goal or newly required direction returns to the user through existing scope/exception routes. Completed Planning history stays closed.

After the third green wave and before the fourth, the orchestrator compares the initial base with the current base and assesses affected prerequisites, remaining whole-spec review and reconcile targets, and rollback feasibility. Record continue, repair or hold with evidence in item 5 of the latest green Wave 3 attempt in `## Wave handoffs`, comparing its recorded Observed base with the wave-one attempt's. On restart reobserve the base and repeat the assessment if the disposition is missing or the base differs from the recorded one. A checkpoint grants no new Git or approval authority. The pilot supplied the record format but no fourth-wave or moving-base run, so the walkthrough in `MAT-xl-screening-spike` settles the operating detail.

**Planning decisions.**

- Screening hook (open: user question q1). The `sdd-proposal` intent exit must pass `size` absent/S/M/L or `XL` with `decomposition_screen: cohesive`, which one `frontmatter` check cannot express. Recommended: one read-only, package-registered check resolved through a new entry-point group like `devkit.attach_check`, failing closed with its own load-failure code, so devkit-agt calls the single devkit-spec screening function without importing it. This reopens part of the workflow plugin checks removed in `cb2e33eb1`, so the user decides. The alternative keeps the engine closed: widen the exit to accept `XL` and enforce the screen only in devkit-spec (`proposal check`, attach, acceptance), at the cost that `workflow next` lists a plan-intent request for an unscreened XL. A generic conditional frontmatter primitive is rejected: it duplicates the screening truth table in the definition (`envelopes/scout-01.yaml`, `envelopes/challenger-01.yaml`).
- Intent-exit predicate: it reads only `size` and `decomposition_screen`, never `needs_decompose`, and needs no evaluation phase. A Planning return sets `needs_decompose: true` and leaves the screen unchanged, so `workflow next` still reaches `collect-feedback`; Backlog, `proposal check`, attach and acceptance enforce the decomposition markers.
- Finalized estimate: the dependency-stage count is the number of declared `## Wave N` sections in a graph `devkit spec wave check` reports valid; a sequential `tasks.md` counts as one stage and never establishes a late XL. A serial migration is estimated XL at Backlog from its stages. `devkit spec wave check` output and `features/worker/` stay unchanged (`envelopes/scout-02.yaml`).
- Unified XL packet: kept as six required nonblank keys in one fenced mapping. The four call sites share one parser, and key presence is the only mechanical evidence that the reviewed packet survived to handoff; its substance stays the Host's plan-accept review.
- Size: re-estimated from M to L under the proposal's own bands: one predicate stage, then four or more independent consumer bundles (workflow check, acceptance, handoff carry, attach, guidance).
- Checkpoint record: the disposition goes into item 5 of the latest green Wave 3 attempt, because attempts repeat per wave and only that entry reflects the tree wave four would build on.

**Ownership and Non-Goals.** This child owns size interpretation, Backlog and Planning eligibility, the accepted XL packet, its handoff, the late-XL hold and the fourth-wave admission condition. `SPEC-spec-wave-execution` owns task graph syntax, validation, host projections, leaf write scope, wave records and generic recovery, combined verification and the S/M/L pilot. Consume those outputs without changing their contracts. In the shared delivery-workflows document, this child owns XL-specific checkpoint/hold and §4.7 attachment eligibility.

## 4. Lifecycle & Retirement Criteria

The prerequisite `SPEC-spec-wave-execution` completed and integrated, so Planning started at size M. Planning resolves the spike questions against the fixtures, records the implementation boundary and reviews `PADR-execution-size-screening` at ordinary plan-accept. On authorized handoff carry the blueprint and material and promote the decision through the existing lifecycle. Development verifies the screening matrix across all lifecycle entrypoints, the preserved spec packet, a Planning decomposition return, a late XL and a restarted checkpoint. If rejected, preserve reusable evidence and apply the existing proposal retirement procedure.
