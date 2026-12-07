---
id: MAT-xl-screening-spike
created_at: 2026-12-07
---

# [MAT-xl-screening-spike] Proposal eligibility and the fourth dependent wave

The Planning probe inspected commit `df6ff64fc6050edff7971bcdeec78f40d5a341bc`. The return and Round 1 findings are retained at `2c406ca639899f045c6610b6c37cd7c4bbe75456`. The matrix and checkpoint below are design cases. Planning turn 2 withdrew the screened-XL matrix (Q4) and the fourth-wave checkpoint (Q5) on the user's direction; this material is retained as evidence for the source anchors and pilot facts, and `MAT-size-restriction-inventory` holds the current design basis. The first Planning turn rechecked every anchor at `b9fe78ac3` (main `3c28196ba`, which integrates the completed `SPEC-spec-wave-execution`); see [Head recheck](#head-recheck-at-b9fe78ac3). Line references below are current at that head.

## Q4. Screen the same source at each lifecycle boundary

The probe found that absent size passed, uppercase XL was blocked with or without explicit false `needs_decompose`, and lowercase xl was blocked. Both `packages/devkit-spec/src/devkit_spec/base/axes.py:29` and the spec bundle's `workflows/sdd-proposal.md:23` encode absent/S/M/L. Attach inspects the requested tip and distinguishes accepted Planning and Development branches (`features/delivery/usecases/attach.py:106` in devkit-spec). Direct acceptance and repair call size checks that ordinary Planning acceptance skips (`features/proposals/usecases/accept.py:152,159-160`, called at `:302`). Composed acceptance checks only `needs_decompose` on its source (`features/delivery/usecases/native_plan_accept.py:148-149`). Plain and composed handoff check status and `needs_decompose`, not size, at `features/proposals/usecases/handoff.py:377,382-386` and `features/delivery/usecases/native_handoff.py:157,165-168`. Attach refuses `needs_decompose` and a nonaccepted size blocker at `features/delivery/usecases/attach.py:111-116`.

| Input | New Planning / nonaccepted attach | Direct / repair | Planning acceptance | Plain / composed handoff |
| --- | --- | --- | --- | --- |
| Legacy absent/empty size or S/M/L, no screen or split marker | Existing eligibility | Existing guards | Existing review | Existing accepted-source guards |
| XL without an explicit screen | Hold for Backlog screening | Refuse XL | Hold | No newly accepted direction to carry |
| Explicit split or boolean true at any size, including a contradictory cohesive screen | Route to decomposition | Refuse | Return evidence to Backlog | Refuse before effects |
| XL explicitly screened cohesive | Admit | Refuse every XL | Inspect the complete packet on the reviewed commit at ordinary plan-accept | Require bound Planning acceptance and the same packet, then preserve it under its own spec heading |
| Malformed size or screen | Identify invalid field/value | Report blocker | Refuse | Refuse new invalid input |
| XL first established by the Development task graph | Already handed off | Inapplicable | Completed decision remains closed | Hold before production edits and route the actual graph through the worker-problem procedure |

An accepted legacy source with an effective decision retains its historical eligibility. Preserve historical unbound/single-file status-only handoff and accepted-plan attachment; preserve all Development attachment identity checks. A newly screened XL requires bound acceptance. A missing historical gate cannot be manufactured by repairing an XL. A timestamp, default value or branch name cannot prove that a person screened an old draft.

The current workflow accepts declarative disk checks and declared runner/human checks (`packages/devkit/src/devkit_agt/features/workflow/models/checks.py:29,98-129` and `services/evaluation/primitives.py:55,128-143` under that feature). A generic five-argument conditional can compare fields, but replicates the eligibility matrix across the definition and devkit-spec. Spike a read-only delegation from workflow evaluation to one devkit-spec screening function without importing spec policy into devkit-agt. Replay `tests/integration/features/proposals/test_size_gate.py` cases through workflow next, source-tip attach, both acceptance services and both handoffs. In the Planning-return fixture, reach collect-feedback with `needs_decompose: true` and sweep it before retirement. A running Planning return must not be sent back to intent by the fresh-entry checks.

The current handoff body renderer demotes ordinary proposal design subsections into Carried Proposal Notes. Exercise its preserved-section path with a valid packet, then missing keys, duplicate keys, empty values and an altered source. Assert refusal before mutation and verify extraction only from the dedicated section of the generated spec.

## Q5. Decide whether to release a fourth dependent wave

The worker record already carries a blocking problem and its matching resolution. The procedure lives in the spec bundle's `skills/spec/references/worker-records.md:5`. The completed pilot shows the orchestrator can recover each attempt's Starting HEAD, Observed base and five items from the committed handoff, but its run never moved the base, held a wave or restarted live (see [Head recheck](#head-recheck-at-b9fe78ac3)). The walkthrough below therefore stays the verification basis for the checkpoint.

| Observation | Expected disposition before wave four |
| --- | --- |
| Wave one observed base A. Wave three observes B. | Inspect A..B against verified interfaces, rollback scope and remaining whole-spec review/reconcile targets. Record both SHAs, relevant paths, remaining checks and disposition in the third handoff's next-inputs item. Evidence of unaffected drift permits continue. |
| Drift changed a prerequisite or evidence is unavailable. | Repair and revalidate against B within existing authority, otherwise hold and route the blocker to the Host. A checkpoint grants no permission to fetch, merge or switch bases. |
| Context resets just before the fourth wave. | Read the last committed disposition and compare the observed base with its recorded B. Reassess changed or missing evidence before dispatch. |

These are restart and moving-base walkthroughs. No four-wave runtime measurement or checkpoint implementation is claimed here.

## Head recheck at b9fe78ac3

Recorded in historical Git `08651da91f692ebac55de76a6bdd7a6b5ed2c2ff:docs/proposals/PROP-execution-size-xl-screening/envelopes/scout-01.yaml` (source anchors) and historical Git `08651da91f692ebac55de76a6bdd7a6b5ed2c2ff:docs/proposals/PROP-execution-size-xl-screening/envelopes/scout-02.yaml` (pilot evidence).

**Source anchors.** All Q4 anchors still resolve; the corrections are folded above. Additional facts:

- No workflow-evaluation provider exists. Checks are a fixed primitive set plus declared runner/human checks that are never evaluated (`packages/devkit/src/devkit_agt/features/workflow/models/checks.py:98-129,203-229`, `services/evaluation/primitives.py:128-143`). `.devkit/architecture.toml:68,78` gives devkit-agt no edge to devkit-spec. The only precedent for devkit-agt calling a devkit-spec predicate is the `devkit.attach_check` entry-point group (`packages/devkit-spec/pyproject.toml:31-32`, `packages/devkit/src/devkit_agt/features/worktree/services/extensions.py:40,85-90`, generic loader `packages/devkit-core/src/devkit_core/core/extensions.py:66-100`).
- The handoff body renderer has no preserved-section path: every unlisted H2 becomes a Carried Proposal Note (`packages/devkit-spec/src/devkit_spec/features/proposals/services/body.py:86-100,125-154`, `usecases/specs.py:131-141`).
- `ADR-proposal-acceptance` says no size limit applies to direct acceptance (`docs/decisions/2026-10/20261022-proposal-acceptance.md:226`), while `accept.py:159-160` already refuses XL on the direct path. The partial supersession reconciles that existing mismatch.
- `test_size_gate.py` covers the predicate, `workflow next`, plan-intent and direct `--check` only (`packages/devkit-spec/tests/integration/features/proposals/test_size_gate.py:55-131`).
- No Backlog draft in this repository carries `size: XL` at this head; the legacy hold protects consumer projects and future drafts.

**Pilot evidence (`SPEC-spec-wave-execution`).**

| Question | Delivered fact | Consequence for this proposal |
| --- | --- | --- |
| Graph depth | `devkit spec wave check` prints only `valid` or `sequential`; the wave count stays internal (`packages/devkit-spec/src/devkit_spec/features/worker/usecases/check_wave.py:13-32`, `services/wave_graph.py:66-121`). | The finalized estimate counts declared `## Wave N` sections in a valid graph; `features/worker/` stays excluded. |
| Handoff record | Each attempt records Starting HEAD, Observed base, task IDs and five items; item 5 is next-wave inputs, disposition and any user question. Only headings and attempt order are validated (`skills/spec/references/worker-records.md:31-43`, `docs/capabilities/delivery/CAP-DLV-spec-bundles.md:238-249`, `features/entrypoints/repositories/bundle.py:115-146`). | Anchor the checkpoint to item 5 of the latest green Wave 3 attempt; its disposition is procedure text, not a validated token. |
| Recovery | Restart replays green/held/stale waves from `HEAD:tasks.md`; it never reobserves the base. Stale means a repaired lower wave (`skills/spec-orchestrate/references/recovery.md:12-89`, `docs/operations/OPS-spec-wave-recovery.md:13-26`). | The checkpoint's base comparison and restart reassessment are new procedure owned here, consuming the recorded Observed base. |
| Pilot run | 3 declared waves, 14 green attempts, no held attempt, one base `200f4c6` throughout; review-found failures repaired as new attempts; timing per single wave; restart only in fixtures (`specs/2026-12/20261207-spec-wave-execution/tasks.md:108-274`, `packages/devkit-spec/tests/integration/features/worker/test_wave_recovery.py:74-88`). | No measured fourth-wave, changed-base or live restart evidence exists. The Q5 walkthrough remains the verification basis. |
| Capability text | `CAP-DLV-delivery-workflows` rules 1-24 have no rule IDs; §4.7 Executor Commands holds the plan attach row (`docs/capabilities/delivery/CAP-DLV-delivery-workflows.md:62-284,462,477`). | The two drafts become new rules after 24 and cite rules 11 (exception stage) and 24 (resume at a verified commit). |
