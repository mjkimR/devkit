# Verification for `SPEC-development-context-routing`

## Measured result

The complete run of `uv run devkit docs model check INV-development-context-verification --workers 3`
matched 85 of 85 outcomes in 24.7 seconds. The digest is
`69feef8eca0d6869c8e6a768bad755193328c5c541a95fc983ecbdafb9cffd27`. The table below uses a separate replay for counts.
It is independent of the smaller Planning trial. TLC 2.19 from the project pin 1.7.4 ran on
OpenJDK 24.0.1, one worker per configuration and up to three JVMs at once, including startup.
Failures stop on the first counterexample. Their counts can vary with enumeration order.

The traces at `80e7fa011` failed Stale and Erase on the initial Design.
The corrected traces fail at action two. Edited retains prose revision 1 instead of 2.
Retired sets protection false after dropping prose.
The study fault retains the matching document and skips only the fresh route decision.
As a negative control, removing routes from Transient in an isolated replay of Route.cfg
let the old observation satisfy that check. TLC then exhausted 66 distinct states without
a violation, which would fail the manifest expectation.
The planner witness has common and Adaptive context, role, overlay and shared-code evidence.
The baseline witness has only its playbook and both contexts. Neither has coordinator entry reads.
The source and installed checks cover 157 reviewed spans. On the same tree, changing
“before defining success” to “after defining success” in the Adaptive context left both
approach references and the Steering target intact. Checking just those references
detected zero faults in one example. With span checks enabled the same example reported
one change and named Outcome, Choice and First. Re-encoding the delivery of Steering
after the success decision in Trigger.cfg violates Fresh. No runtime gate changed.

### Recovery evidence

On the original handoff, adding the independent role ordering check made
`Direct.cfg` fail `Safe`. The corrected route reads the named contract first.
For a selected Adaptive role, the assigned overlay follows the role.
The generic brief and the brief-only designer have no named role requirement.
All three order faults preserve the full set of required inputs.
`RoleLate` fails on the planner's common read. `NestedLate` fails on the
reviewer's common read at epoch 2 after one completed action.
`OverlayEarly` fails at the implementer's overlay read while the role remains queued.

The original inventory failed 17 probes covering association removal and
passage changes. The repaired inventory independently checks all 50 nonstatic
entries. A changed cue names the affected subset separately from the full file.
An overlay edit names Planner and Implementer. A route recheck edit names Study
and StudySkill. The other 107 files receive static checks.

### Held routes

The first `HeldForced.cfg` replay returned `holds` with the completion-only
check. The corrected `Minimal` fails when `Start` queues shared-code for
`Unsafe`. The queue still contains both Steering and inventory.
The normal `WitnessUnsafe` reaches the hold after independent work.
`WitnessRead` and `WitnessSkip` still reach completion. The table keeps the
role-order replay for unchanged traces and updates the two Minimal faults
and these three witnesses from a separate replay.

## How to follow a trace

Read the input key in `Cases.tla`, the obligation in `Expected.tla` and the ordered route in
`Delivery.tla`. In `Routing.tla`, inspect the actor, epoch, local evidence and saved
pre-action set. To see the raw trace, run the pinned jar in a scratch copy of the model files.
For example, with a fresh working directory containing the model files, run
`java -XX:+UseParallelGC -Xmx512m -cp "$HOME/.cache/devkit/tla2tools-1.7.4.jar" tlc2.TLC -workers 1 -metadir states -config Borrowed.cfg Routing.tla`.
For the named result alone use `uv run devkit docs model check INV-development-context-verification --only Borrowed.cfg`.

| Configuration | Observation and source to review |
| --- | --- |
| Missing, Late, Selected | The actor lacks common or selected context at action time. See `CAP-HARN-agent-guidance#context-first` and the development constitution. |
| Borrowed, Lost | The successor skips a read or a nested reviewer retains it across loss. Check the constitution and `CAP-HARN-agent-guidance#fresh-reading`. |
| Default, Wrong | The resumed task uses a flipped default or mismatched evidence. See `CAP-HARN-agent-guidance#sdd-continuation` and the Adaptive skill's continuation procedure. |
| Route, Order | The study skips reevaluation or reverses entry reads. Check the Adaptive extension reference steps 1–3. |
| Original, Background | Reused discovery omits the governing clause or writing omits relevant background. Check `CAP-HARN-agent-guidance#original-before-edit` and `CAP-HARN-agent-guidance#context-first`. |
| Trigger, Stale, Uncertain, Incomplete, Erase | Compare the success decision, topic revision, freshness reset, hold and preserved decision with `ADR-project-steering-reading` §4 and project Steering instructions. |
| RoleLate, NestedLate | Compare RoleFirst with procedure step 1 of the Essential role worker and reviewer. |
| OverlayEarly | Compare OverlayAfterRole with `CAP-DLV-adaptive-development#kernel-roles` and the selected role boundaries. |
| HeldForced | Compare the mandatory queue with `Unsafe` in `Expected.tla` before the unsafe link holds the choice. |
| Forced, Role | The Host volunteers a read but the route requires it, or a selected implementer omits it. Compare `CAP-DLV-adaptive-development#reuse-decisions` with the Adaptive role files. |
| Forbidden | A brief-only designer reads repository input. Check the essential moonshot designer's Input section. |
| Reference | Delegating a trial omits the method guidance. See `CAP-HARN-agent-guidance#reference-first`. |
| Stall | The action remains disabled after all reads. Only Progress is checked. |
| Witness configurations | Each checks Safe and negates its own target. A violation of NoWitness demonstrates that case alone. |

## Maintaining the interpretation

In `packages/devkit-development/tests/support/spec_support/context_spans.tsv` the columns are
source, modeled cases or static classification, and SHA-256 of rendered text with whitespace
collapsed. Static entries have identity, link and projection checks only. Their operation is outside
the actions in `Cases.tla`. Context-sensitive relevance, the decision to reopen a design and the
quality of evidence stay with reviewers. A digest difference establishes stale review evidence only.

For a new Knowledge instruction or a changed handoff, compare the affected file with the reviewed
revision. Check governing clauses and role exceptions separately. Re-evaluate the case keys and
cues in `context_sources.py` and independent sets in `test_context_sources.py`, update the applicable side of the model and its examples, and only
then update the reviewed lines. Cite a superseding clause or equivalent case before retiring one.
Run both context integration modules and `test_installed_consumer.py`, the complete model command
and document rules on the combined tree. Supply the existing workspace wheels and project checker.
The source inventory is outside the model digest.

## Replay counts

| Configuration | Generated | Distinct | Seconds | Expected result |
| --- | ---: | ---: | ---: | --- |
| Decisions.cfg | 18 | 18 | 1.64 | holds |
| Direct.cfg | 2619 | 2592 | 3.70 | holds |
| Transfer.cfg | 114 | 111 | 1.89 | holds |
| Progress.cfg | 2619 | 2592 | 2.80 | holds |
| Stall.cfg | 12 | 12 | 1.78 | temporal |
| Missing.cfg | 13 | 13 | 2.14 | invariant:Timely |
| Late.cfg | 13 | 13 | 1.77 | invariant:Timely |
| Borrowed.cfg | 37 | 37 | 1.74 | invariant:Timely |
| Stale.cfg | 85 | 82 | 1.82 | invariant:Fresh |
| Default.cfg | 103 | 100 | 2.88 | invariant:Continuity |
| Forced.cfg | 4 | 4 | 0.80 | invariant:Minimal |
| Forbidden.cfg | 7 | 7 | 2.47 | invariant:Allowed |
| Wrong.cfg | 25 | 25 | 1.26 | invariant:Continuity |
| Route.cfg | 64 | 64 | 1.65 | invariant:Timely |
| Original.cfg | 34 | 34 | 1.42 | invariant:Timely |
| Trigger.cfg | 28 | 28 | 2.46 | invariant:Fresh |
| Reference.cfg | 31 | 31 | 1.41 | invariant:Timely |
| Role.cfg | 22 | 22 | 1.60 | invariant:Timely |
| Erase.cfg | 85 | 82 | 2.62 | invariant:Fresh |
| Selected.cfg | 16 | 16 | 1.56 | invariant:Timely |
| Background.cfg | 25 | 25 | 1.70 | invariant:Timely |
| Order.cfg | 19 | 19 | 1.68 | invariant:Ordered |
| Lost.cfg | 22 | 22 | 2.22 | invariant:FreshStart |
| Uncertain.cfg | 67 | 67 | 2.53 | invariant:FreshStart |
| Incomplete.cfg | 55 | 55 | 2.01 | invariant:Fresh |
| WitnessDirect.cfg | 16 | 16 | 1.44 | invariant:NoWitness |
| WitnessSkill.cfg | 28 | 28 | 1.58 | invariant:NoWitness |
| WitnessPlain.cfg | 25 | 25 | 1.24 | invariant:NoWitness |
| WitnessPlaybook.cfg | 19 | 19 | 1.08 | invariant:NoWitness |
| WitnessDelegate.cfg | 37 | 37 | 1.91 | invariant:NoWitness |
| WitnessNested.cfg | 19 | 19 | 1.23 | invariant:NoWitness |
| WitnessResume.cfg | 37 | 37 | 1.48 | invariant:NoWitness |
| WitnessTypo.cfg | 34 | 34 | 1.24 | invariant:NoWitness |
| WitnessPlanning.cfg | 49 | 49 | 1.39 | invariant:NoWitness |
| WitnessAgain.cfg | 94 | 91 | 2.43 | invariant:NoWitness |
| WitnessDesign.cfg | 46 | 46 | 1.46 | invariant:NoWitness |
| WitnessScout.cfg | 19 | 19 | 1.43 | invariant:NoWitness |
| WitnessBrief.cfg | 10 | 10 | 2.30 | invariant:NoWitness |
| WitnessFunction.cfg | 22 | 22 | 1.26 | invariant:NoWitness |
| WitnessWrite.cfg | 19 | 19 | 1.24 | invariant:NoWitness |
| WitnessExperiment.cfg | 22 | 22 | 1.32 | invariant:NoWitness |
| WitnessClear.cfg | 16 | 16 | 1.86 | invariant:NoWitness |
| WitnessKnown.cfg | 16 | 16 | 1.66 | invariant:NoWitness |
| WitnessAdaptive.cfg | 31 | 31 | 2.24 | invariant:NoWitness |
| WitnessStudy.cfg | 67 | 67 | 1.37 | invariant:NoWitness |
| WitnessStudySkill.cfg | 67 | 67 | 1.48 | invariant:NoWitness |
| WitnessOutcome.cfg | 61 | 61 | 1.41 | invariant:NoWitness |
| WitnessChoice.cfg | 61 | 61 | 1.94 | invariant:NoWitness |
| WitnessFirst.cfg | 61 | 61 | 1.31 | invariant:NoWitness |
| WitnessReopen.cfg | 94 | 94 | 1.24 | invariant:NoWitness |
| WitnessSettled.cfg | 31 | 31 | 1.56 | invariant:NoWitness |
| WitnessRead.cfg | 34 | 34 | 0.77 | invariant:NoWitness |
| WitnessSkip.cfg | 31 | 31 | 0.89 | invariant:NoWitness |
| WitnessPlanner.cfg | 25 | 25 | 1.31 | invariant:NoWitness |
| WitnessImplementer.cfg | 25 | 25 | 1.67 | invariant:NoWitness |
| WitnessBound.cfg | 22 | 22 | 2.46 | invariant:NoWitness |
| WitnessUnbound.cfg | 19 | 19 | 1.66 | invariant:NoWitness |
| WitnessLocal.cfg | 22 | 22 | 1.79 | invariant:NoWitness |
| WitnessResearch.cfg | 34 | 34 | 1.49 | invariant:NoWitness |
| WitnessEvidence.cfg | 31 | 31 | 1.39 | invariant:NoWitness |
| WitnessRepair.cfg | 109 | 106 | 1.32 | invariant:NoWitness |
| WitnessHandoff.cfg | 126 | 123 | 1.54 | invariant:NoWitness |
| WitnessLoss.cfg | 91 | 91 | 1.83 | invariant:NoWitness |
| WitnessMissingTask.cfg | 4 | 4 | 1.76 | invariant:NoWitness |
| WitnessMismatch.cfg | 4 | 4 | 2.04 | invariant:NoWitness |
| WitnessAmbiguous.cfg | 4 | 4 | 2.09 | invariant:NoWitness |
| WitnessReuse.cfg | 88 | 85 | 1.50 | invariant:NoWitness |
| WitnessAdded.cfg | 121 | 118 | 1.63 | invariant:NoWitness |
| WitnessEdited.cfg | 91 | 88 | 1.29 | invariant:NoWitness |
| WitnessRemoved.cfg | 118 | 115 | 1.43 | invariant:NoWitness |
| WitnessRetired.cfg | 88 | 85 | 1.35 | invariant:NoWitness |
| WitnessUncertain.cfg | 136 | 133 | 1.65 | invariant:NoWitness |
| WitnessAbsent.cfg | 28 | 28 | 2.24 | invariant:NoWitness |
| WitnessEmpty.cfg | 43 | 43 | 1.46 | invariant:NoWitness |
| WitnessUnsafe.cfg | 19 | 19 | 0.70 | invariant:NoWitness |
| WitnessBlocked.cfg | 34 | 34 | 2.47 | invariant:NoWitness |
| WitnessUnavailable.cfg | 19 | 19 | 1.34 | invariant:NoWitness |
| WitnessBaseline.cfg | 19 | 19 | 2.05 | invariant:NoWitness |
| WitnessNestedLoss.cfg | 40 | 40 | 1.38 | invariant:NoWitness |
| WitnessAdaptiveStart.cfg | 34 | 34 | 1.57 | invariant:NoWitness |
| WitnessSddDelegation.cfg | 19 | 19 | 1.25 | invariant:NoWitness |
| RoleLate.cfg | 7 | 7 | 1.53 | invariant:RoleFirst |
| NestedLate.cfg | 28 | 28 | 1.86 | invariant:RoleFirst |
| OverlayEarly.cfg | 7 | 7 | 1.60 | invariant:OverlayAfterRole |
| HeldForced.cfg | 4 | 4 | 0.71 | invariant:Minimal |
