---
id: MAT-xl-screening-spike
created_at: 2026-12-07
---

# [MAT-xl-screening-spike] Proposal eligibility and the fourth dependent wave

The Planning probe inspected commit `df6ff64fc6050edff7971bcdeec78f40d5a341bc`. The return and Round 1 findings are retained at `2c406ca639899f045c6610b6c37cd7c4bbe75456`. The matrix and checkpoint below are design cases. The S/M/L pilot in `PROP-spec-wave-execution` will supply measured evidence.

## Q4. Screen the same source at each lifecycle boundary

The probe found that absent size passed, uppercase XL was blocked with or without explicit false `needs_decompose`, and lowercase xl was blocked. Both `packages/devkit-spec/src/devkit_spec/base/axes.py:29` and the spec bundle's `workflows/sdd-proposal.md:23` encode absent/S/M/L. Attach inspects the requested tip and distinguishes accepted Planning and Development branches (`features/delivery/usecases/attach.py:106` in devkit-spec). Direct acceptance and repair call size checks that ordinary Planning acceptance skips (`features/proposals/usecases/accept.py:152,287`). Composed acceptance checks its source separately (`features/delivery/usecases/native_plan_accept.py:148`). Plain and composed handoff check acceptance and decomposition at `features/proposals/usecases/handoff.py:377` and `features/delivery/usecases/native_handoff.py:157`.

| Input | New Planning / nonaccepted attach | Direct / repair | Planning acceptance | Plain / composed handoff |
| --- | --- | --- | --- | --- |
| Legacy absent/empty size or S/M/L, no screen or split marker | Existing eligibility | Existing guards | Existing review | Existing accepted-source guards |
| XL without an explicit screen | Hold for Backlog screening | Refuse XL | Hold | No newly accepted direction to carry |
| Explicit split or boolean true at any size, including a contradictory cohesive screen | Route to decomposition | Refuse | Return evidence to Backlog | Refuse before effects |
| XL explicitly screened cohesive | Admit | Refuse every XL | Inspect the complete packet on the reviewed commit at ordinary plan-accept | Require bound Planning acceptance and the same packet, then preserve it under its own spec heading |
| Malformed size or screen | Identify invalid field/value | Report blocker | Refuse | Refuse new invalid input |
| XL first established by the Development task graph | Already handed off | Inapplicable | Completed decision remains closed | Hold before production edits and route the actual graph through the worker-problem procedure |

An accepted legacy source with an effective decision retains its historical eligibility. Preserve historical unbound/single-file status-only handoff and accepted-plan attachment; preserve all Development attachment identity checks. A newly screened XL requires bound acceptance. A missing historical gate cannot be manufactured by repairing an XL. A timestamp, default value or branch name cannot prove that a person screened an old draft.

The current workflow accepts declarative disk checks and declared runner/human checks (`packages/devkit/src/devkit_agt/features/workflow/models/checks.py:29` and `services/evaluation/primitives.py:55` under that feature). A generic five-argument conditional can compare fields, but replicates the eligibility matrix across the definition and devkit-spec. Spike a read-only delegation from workflow evaluation to one devkit-spec screening function without importing spec policy into devkit-agt. Replay `tests/integration/features/proposals/test_size_gate.py` cases through workflow next, source-tip attach, both acceptance services and both handoffs. In the Planning-return fixture, reach collect-feedback with `needs_decompose: true` and sweep it before retirement. A running Planning return must not be sent back to intent by the fresh-entry checks.

The current handoff body renderer demotes ordinary proposal design subsections into Carried Proposal Notes. Exercise its preserved-section path with a valid packet, then missing keys, duplicate keys, empty values and an altered source. Assert refusal before mutation and verify extraction only from the dedicated section of the generated spec.

## Q5. Decide whether to release a fourth dependent wave

The worker record already carries a blocking problem and its matching resolution. The procedure lives in the spec bundle's `skills/spec/references/worker-records.md:5`. Use the pilot's committed handoff evidence to decide exactly what the orchestrator can recover at the third green wave. Use its timing, failed-check and restart results to tune the checkpoint walkthrough.

| Observation | Expected disposition before wave four |
| --- | --- |
| Wave one observed base A. Wave three observes B. | Inspect A..B against verified interfaces, rollback scope and remaining whole-spec review/reconcile targets. Record both SHAs, relevant paths, remaining checks and disposition in the third handoff's next-inputs item. Evidence of unaffected drift permits continue. |
| Drift changed a prerequisite or evidence is unavailable. | Repair and revalidate against B within existing authority, otherwise hold and route the blocker to the Host. A checkpoint grants no permission to fetch, merge or switch bases. |
| Context resets just before the fourth wave. | Read the last committed disposition and compare the observed base with its recorded B. Reassess changed or missing evidence before dispatch. |

These are restart and moving-base walkthroughs. No four-wave runtime measurement or checkpoint implementation is claimed here.
