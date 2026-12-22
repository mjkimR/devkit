---
id: PROP-adaptive-steering-target
title: Target Living Spec Structure for PROP-adaptive-steering
status: draft
proposal: SPEC-adaptive-steering
created_at: 2026-12-22
targets:
  - file: docs/architecture/ARCH-07-deployment.md
  - file: docs/decisions/2026-12/20261222-adaptive-steering.md
  - file: docs/capabilities/delivery/CAP-DLV-adaptive-development.md
  - file: docs/usecases/delivery/UC-advance-an-idea.md
---

# [Blueprint] PROP-adaptive-steering

## 1. System Capabilities Plan

Update `CAP-DLV-adaptive-development` to own task steering. Add the `steer` skill to its
entrypoints and distribution section. Keep `adaptive-dev` as the sole orchestration entry.
Use the input table in `SPEC-adaptive-steering` for the skill interface, including which verbs take text.

### Rule drafts

1. **Kernel skills**: Replaces **Kernel selection**. WHERE `adaptive-dev:core` is selected,
   sync MUST deploy the `steer` skill alongside the existing `adaptive-dev` entry, references,
   five role files, current-context template and pointer guidance, without deploying a subagent
   or seeding project context or product documents.
2. **Bounded goal pursuit**: Replaces **Goal pursuit**. WHILE the active outcome remains unmet,
   the Host MUST continue with independent authorized work within actual limits that can close
   a remaining gap or resolve a blocking uncertainty under the active mode.
3. **Investigation scope**: WHEN opening or extending an investigation, the Host SHOULD identify
   the unmet outcome, the observation that would change its next action and the stopping condition.
4. **Pruning**: IF an investigation cannot change the next choice for an unmet outcome, THEN
   the Host SHOULD set it aside until evidence or constraints change that assessment.
5. **Steering scope**: WHEN the user invokes `/steer`, the Host MUST apply it only to the
   verified active adaptive task under the existing continuation and authority rules.
6. **Incidental suggestions**: WHEN the user offers an idea without a directive or uses
   `/steer note`, the Host MUST keep the current plan unchanged by that suggestion alone.
7. **Requested consideration**: WHEN the user invokes `/steer consider`, the Host SHOULD
   give a disposition at the next relevant decision or in the closing report.
8. **Task constraint**: WHEN the user invokes `/steer require`, the Host MUST apply the
   constraint to affected work for the rest of the task unless the user revises it.
9. **Redirection**: WHEN the user invokes `/steer redirect`, the Host MUST replan only
   work affected by the stated change within the current mode and authority.
10. **Convergence**: WHEN the user invokes `/steer converge`, the Host MUST limit further work
    to safely collecting, selecting, finishing, verifying and reporting results already in hand.
11. **Deferred ideas**: WHILE converging, the Host SHOULD summarize follow-ups as brief notes
    without opening investigations or assigning work for them.
12. **Mode continuity**: WHEN checkpointing an unfinished task, the Host MUST preserve active
    convergence and binding constraints with that task in the existing current context.
13. **Leaving convergence**: WHILE the task remains active, the Host MUST leave convergence
    only on `/steer resume`, preserving constraints and rechecking the next action.
14. **Stop**: WHEN the user invokes `/steer stop`, the Host MUST halt product actions and
    follow interruption recovery without starting a finishing pass.
15. **Investigation priority**: WHEN several investigations could change the next choice,
    the Host SHOULD weigh their evidenced contribution to the remaining gap against the cost
    of distinguishing them while reserving capacity for required verification.

Retain the preset limits on approach and authority. Treat a missing argument or unknown verb
as a request for correction with no mode or scope change. Keep the original outcome in the
comparison even when the user narrows remaining work to finishing. Apply the existing rules
for trial returns, independent comparison, batch recovery and green landing in both modes.
If convergence cuts a sequence short, account for unattempted outcomes and verify the retained
scope together. Never mark an unfinished sequence successful.

## 2. Use Cases Plan

Extend `UC-advance-an-idea` at steps 3–7. Restore the mode before selecting work at step 4.
At extension 6d, apply the active scope before returning to investigation. Review these cases
against observed Host actions, including assignments and checks.

| ID | Given | When | Then |
| --- | --- | --- | --- |
| S1 | Two writers are active | The user floats a cache idea and later uses `consider` | Both continue. The Host evaluates caching at the next relevant decision without automatically starting a trial. |
| S2 | Profiling rules out cacheable setup as a material cost | Another cache probe cannot change the next action | Skip it and work on the measured bottleneck. Reopen if a changed workload makes the choice depend on the probe. |
| S3 | A storage assumption is wrong | The user corrects it, adds a constraint and redirects the storage work | Recheck dependent results, keep the constraint and leave unrelated assignments running. |
| S4 | Trials are active and another batch is planned | The user invokes `converge` and suggests another feature | Recover writers, check returns, compare existing finalists and verify the retained result. Record the idea without dispatching another trial or batch. |
| S5 | A converging task pauses at 65 seconds against a 50-second target | A fresh session restores it | Keep convergence and the 15-second gap. Only explicit `resume` enables broader work. A later task starts normally. |
| S6 | A required check fails during convergence | Bounded repair fails and no fallback qualifies | Preserve unfinished work and report the blocker. Do not claim success or land a failing change without the existing exception. |
| S7 | A writer has dirty work | The user invokes `stop` | Stop the writer safely, preserve ownership and checkpoint the interruption. Do not start integration. |
| S8 | Evidence identifies an SDD task, a completed task or no task | The user invokes `/steer converge` | Leave the task, defaults, files and assignments untouched. |

## 3. Architecture & Decision Impact

Keep the package boundaries in `ARCH-05-2-components`. The user limits remaining authorized
work through the existing Host. This preserves the continuation decision in
`ADR-adaptive-goal-completion` and the comparison safeguards in `ADR-adaptive-trial-selection`.
During Planning, record the choice of explicit controls over inferred intent in a PADR if it
establishes a lasting policy. Revisit supersession if the design changes either decision.

## 4. Development Conventions & Governance

Register the skill in the bundle manifest. Keep the decision in the adaptive Host references
and route both skills there. Update the package README and installation guide with one
suggestion, convergence and explicit resume. Verify projection, removal and an installed
consumer without devkit-spec. Run `just test adaptive` and review the scenarios separately
from asset checks. No additional workflow, CLI, permission or mandatory context heading.

## 5. System Before & After Comparison

| Decision | Existing basis at `109fb9b9c` | Proposed behavior |
| --- | --- | --- |
| Start another trial | `CAP-DLV-adaptive-development#trial-limit` bounds an individual trial. | Check the next investigation against the remaining goal and current mode. |
| Respond to an idea | `CAP-DLV-adaptive-development#changed-direction` requires direction for changed goals. | A suggestion keeps the plan stable. Explicit controls specify the intended effect. |
| Finish with a gap | `CAP-DLV-adaptive-development#goal-pursuit` keeps useful work moving. | Convergence limits remaining work to finishing existing results and reporting the gap. |

## 6. Formal Responsibility Impact and Maintenance

| Responsibility | Scope and owner | Evidence and verification |
| --- | --- | --- |
| Domain | Task identity and ownership stay with the existing adaptive Host. | Check S8 against `CAP-DLV-adaptive-development#adaptive-task-continuity`. No new domain entity. |
| Design | `DESIGN-adaptive-extension-schema` stays unchanged. Steering uses the selected bundle's own skills. | Compare the manifest with `packages/devkit-adaptive/src/devkit_adaptive/bundles/adaptive_dev/bundle/bundle.toml:28` at `109fb9b9c`. No extension fields change. |
| Operations | Existing interruption recovery stays with the Host under `CAP-DLV-adaptive-development#batch-recovery`. | Check S6 and S7 against the preserved worktrees and ownership. No new operator or recovery command. |
