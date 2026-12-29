# Verification for `SPEC-development-context-routing`

## Measured result

The complete run of `uv run devkit docs model check INV-development-context-verification --workers 3`
matched 81 of 81 outcomes in 32.8 seconds. The digest is
`1375ce663f355f2e02ca6bf8a9198b0d077162cf6f2ef14cac58565650d39a1e`. The table below uses a separate replay for counts.
It is independent of the smaller Planning trial. TLC 2.19 from the project pin 1.7.4 ran on
OpenJDK 24.0.1, one worker per configuration and up to three JVMs at once, including startup.
Failures stop on the first counterexample. Their counts can vary with enumeration order.

The source and installed checks cover 157 reviewed spans. On the same tree, changing
“before defining success” to “after defining success” in the Adaptive context left both
approach references and the Steering target intact. Checking just those references
detected zero faults in one example. With span checks enabled the same example reported
one change and named Outcome, Choice and First. Re-encoding the delivery of Steering
after the success decision in Trigger.cfg violates Fresh. No runtime gate changed.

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
cues in `context_sources.py`, update the applicable side of the model and its examples, and only
then update the reviewed lines. Cite a superseding clause or equivalent case before retiring one.
Run both context integration modules and `test_installed_consumer.py`, the complete model command
and document rules on the combined tree. Supply the existing workspace wheels and project checker.
The source inventory is outside the model digest.

## Replay counts

| Configuration | Generated | Distinct | Seconds | Expected result |
| --- | ---: | ---: | ---: | --- |
| Decisions.cfg | 18 | 18 | 1.64 | holds |
| Direct.cfg | 2703 | 2676 | 1.74 | holds |
| Transfer.cfg | 114 | 111 | 1.61 | holds |
| Progress.cfg | 2,703 | 2,676 | 3.60 | holds |
| Stall.cfg | 12 | 12 | 1.69 | temporal |
| Missing.cfg | 13 | 13 | 1.55 | invariant:Timely |
| Late.cfg | 13 | 13 | 1.95 | invariant:Timely |
| Borrowed.cfg | 37 | 37 | 1.95 | invariant:Timely |
| Stale.cfg | 25 | 25 | 1.68 | invariant:Fresh |
| Default.cfg | 103 | 100 | 1.69 | invariant:Continuity |
| Forced.cfg | 34 | 34 | 1.77 | invariant:Minimal |
| Forbidden.cfg | 7 | 7 | 1.90 | invariant:Allowed |
| Wrong.cfg | 25 | 25 | 1.84 | invariant:Continuity |
| Route.cfg | 61 | 61 | 1.90 | invariant:Timely |
| Original.cfg | 34 | 34 | 1.65 | invariant:Timely |
| Trigger.cfg | 28 | 28 | 1.71 | invariant:Fresh |
| Reference.cfg | 31 | 31 | 1.61 | invariant:Timely |
| Role.cfg | 34 | 34 | 1.55 | invariant:Timely |
| Erase.cfg | 40 | 40 | 1.64 | invariant:Fresh |
| Selected.cfg | 16 | 16 | 1.58 | invariant:Timely |
| Background.cfg | 25 | 25 | 1.63 | invariant:Timely |
| Order.cfg | 19 | 19 | 1.66 | invariant:Ordered |
| Lost.cfg | 22 | 22 | 1.60 | invariant:FreshStart |
| Uncertain.cfg | 67 | 67 | 1.76 | invariant:FreshStart |
| Incomplete.cfg | 55 | 55 | 1.92 | invariant:Fresh |
| WitnessDirect.cfg | 16 | 16 | 1.82 | invariant:NoWitness |
| WitnessSkill.cfg | 28 | 28 | 1.87 | invariant:NoWitness |
| WitnessPlain.cfg | 25 | 25 | 1.63 | invariant:NoWitness |
| WitnessPlaybook.cfg | 19 | 19 | 1.65 | invariant:NoWitness |
| WitnessDelegate.cfg | 37 | 37 | 1.80 | invariant:NoWitness |
| WitnessNested.cfg | 19 | 19 | 1.69 | invariant:NoWitness |
| WitnessResume.cfg | 37 | 37 | 1.77 | invariant:NoWitness |
| WitnessTypo.cfg | 34 | 34 | 1.65 | invariant:NoWitness |
| WitnessPlanning.cfg | 49 | 49 | 1.59 | invariant:NoWitness |
| WitnessAgain.cfg | 94 | 91 | 1.53 | invariant:NoWitness |
| WitnessDesign.cfg | 46 | 46 | 1.89 | invariant:NoWitness |
| WitnessScout.cfg | 19 | 19 | 1.73 | invariant:NoWitness |
| WitnessBrief.cfg | 10 | 10 | 2.43 | invariant:NoWitness |
| WitnessFunction.cfg | 22 | 22 | 2.57 | invariant:NoWitness |
| WitnessWrite.cfg | 19 | 19 | 2.46 | invariant:NoWitness |
| WitnessExperiment.cfg | 22 | 22 | 2.42 | invariant:NoWitness |
| WitnessClear.cfg | 16 | 16 | 3.41 | invariant:NoWitness |
| WitnessKnown.cfg | 16 | 16 | 2.98 | invariant:NoWitness |
| WitnessAdaptive.cfg | 31 | 31 | 3.33 | invariant:NoWitness |
| WitnessStudy.cfg | 67 | 67 | 2.81 | invariant:NoWitness |
| WitnessStudySkill.cfg | 67 | 67 | 2.78 | invariant:NoWitness |
| WitnessOutcome.cfg | 61 | 61 | 2.59 | invariant:NoWitness |
| WitnessChoice.cfg | 61 | 61 | 2.01 | invariant:NoWitness |
| WitnessFirst.cfg | 61 | 61 | 1.89 | invariant:NoWitness |
| WitnessReopen.cfg | 94 | 94 | 1.96 | invariant:NoWitness |
| WitnessSettled.cfg | 31 | 31 | 2.00 | invariant:NoWitness |
| WitnessRead.cfg | 34 | 34 | 1.94 | invariant:NoWitness |
| WitnessSkip.cfg | 31 | 31 | 1.80 | invariant:NoWitness |
| WitnessPlanner.cfg | 37 | 37 | 1.66 | invariant:NoWitness |
| WitnessImplementer.cfg | 37 | 37 | 1.84 | invariant:NoWitness |
| WitnessBound.cfg | 34 | 34 | 1.83 | invariant:NoWitness |
| WitnessUnbound.cfg | 31 | 31 | 1.53 | invariant:NoWitness |
| WitnessLocal.cfg | 34 | 34 | 1.60 | invariant:NoWitness |
| WitnessResearch.cfg | 34 | 34 | 1.67 | invariant:NoWitness |
| WitnessEvidence.cfg | 31 | 31 | 1.63 | invariant:NoWitness |
| WitnessRepair.cfg | 109 | 106 | 1.74 | invariant:NoWitness |
| WitnessHandoff.cfg | 138 | 135 | 1.49 | invariant:NoWitness |
| WitnessLoss.cfg | 91 | 91 | 1.53 | invariant:NoWitness |
| WitnessMissingTask.cfg | 4 | 4 | 1.72 | invariant:NoWitness |
| WitnessMismatch.cfg | 4 | 4 | 1.51 | invariant:NoWitness |
| WitnessAmbiguous.cfg | 4 | 4 | 2.14 | invariant:NoWitness |
| WitnessReuse.cfg | 88 | 85 | 2.56 | invariant:NoWitness |
| WitnessAdded.cfg | 121 | 118 | 2.20 | invariant:NoWitness |
| WitnessEdited.cfg | 91 | 88 | 2.15 | invariant:NoWitness |
| WitnessRemoved.cfg | 118 | 115 | 2.13 | invariant:NoWitness |
| WitnessRetired.cfg | 88 | 85 | 2.10 | invariant:NoWitness |
| WitnessUncertain.cfg | 136 | 133 | 1.93 | invariant:NoWitness |
| WitnessAbsent.cfg | 28 | 28 | 1.91 | invariant:NoWitness |
| WitnessEmpty.cfg | 43 | 43 | 1.71 | invariant:NoWitness |
| WitnessUnsafe.cfg | 19 | 19 | 1.19 | invariant:NoWitness |
| WitnessBlocked.cfg | 34 | 34 | 1.76 | invariant:NoWitness |
| WitnessUnavailable.cfg | 19 | 19 | 1.79 | invariant:NoWitness |
| WitnessBaseline.cfg | 31 | 31 | 1.67 | invariant:NoWitness |
| WitnessNestedLoss.cfg | 40 | 40 | 1.58 | invariant:NoWitness |
| WitnessAdaptiveStart.cfg | 34 | 34 | 1.55 | invariant:NoWitness |
| WitnessSddDelegation.cfg | 19 | 19 | 1.52 | invariant:NoWitness |
