# Development context routing trial

Source snapshot `4dc735adaaf7c0436283fdd7c08b64ad7d2a87df`. The first Planning commit changed only the proposal status.
The source and installed copies of `sdd.md`, `adaptive-dev.md` and `project-steering.md` matched.
No active spec or incoming proposal link imposed an ordering constraint.
The proposal for `SPEC-knowledge-curation` was still a draft with no matching Development branch at lookup.

## Options compared by the planner

| Option | Observable benefit | Cost and failure mode |
| --- | --- | --- |
| Keep the existing checks | No new fixtures. The integration test `spec/test_steering_guidance.py` checks both SDD references for each role. | A role may contain both strings after the governed action. No evidence of ordering across contexts. |
| Minimal change, add independent example tests and a small isolated model | Easy to run and remove. A trace can expose stale reads. | Separate example lists in the tests and model can omit the same new entry. A model alone cannot detect a changed shipped trigger. |
| Target structure, use one verification invariant plus source and installed checks | Existing manifest and record cover model edits. An inventory joins independently authored obligations and delivery by case ID and catches unmatched entries. | Reviewers maintain the two interpretations and source mapping. Removal is local to tests and one invariant bundle. |

Choose the target structure. Detecting changed instructions with expectations held fixed and checking
progress across interruption are explicit outcomes. A self-derived expectation cannot expose the same
fault in its own input. `ADR-invariant-models` §4 already supplies a runner, expected failures and a
freshness check. Its digest does not include arbitrary shipped prose. Keep that comparison in tests.

## Evidence and exceptions

Under `packages/devkit-development/src/devkit_spec/bundles/development/bundle/` compare
`context/sdd.md:21-28,66-67` and `context/adaptive-dev.md:6-17` with `context/project-steering.md:3-20`.
Both Scouts found fresh design reads. The Adaptive skill Procedure adds extension discovery at entry.
`adaptive/roles/implementer.md:28` and `adaptive/roles/planner.md:29` direct the selected role
to read for helper work. Preserve these local instructions separately from the Host recommendation
in `CAP-DLV-adaptive-development#reuse-decisions`. An early Scout and a brief-only alternative
designer are distinct from the agent framing the decision. See the two Scout records for inbound references.

Reuse `tests/support/spec_support/bundle_text.py#text` for normalized wording and
`tests/support/spec_support/bundle_text.py#raw` for structural assertions within the same package.
Extend the real consumer in `tests/e2e/bundles/adaptive_dev/test_installed_consumer.py`.
Keep explicit source classifications separate from rendered text because installation may omit a file.
A reviewed passage fingerprint without its semantic comparison establishes only identity.

## Bounded measurement

Ran the project pin 1.7.4 (TLC 2.19) on OpenJDK 24.0.1, macOS arm64, one worker.
The table reports the second complete invocation of each case using wall time including JVM startup.
The first run produced identical counts. Timings are observations on this machine.

| Actors | Revisions | Losses | Actions | Borrow | Generated | Distinct | Seconds | Result |
| ---: | ---: | ---: | ---: | --- | ---: | ---: | ---: | --- |
| 1 | 2 | 1 | 2 | FALSE | 348 | 136 | 0.81 | Holds |
| 2 | 2 | 1 | 2 | FALSE | 1,276 | 464 | 0.73 | Holds |
| 2 | 3 | 2 | 3 | FALSE | 5,252 | 1,752 | 0.75 | Holds |
| 2 | 2 | 1 | 2 | TRUE | 219 | 120 | 0.70 | Safe violated, exit 12 |

The last case starts with a design, neither actor having read. Actor 1 reads revision 1, transfers,
and actor 2 acts with evidence still zero. TLC stops early with 75 states queued.
This violates `CAP-HARN-agent-guidance#fresh-reading`. Keep at least one combined run with two
actors, a revision change, a loss, a default flip and two actions, the second a repair. Include a
witness with those events together. The larger case tests growth. Neither proves a bound on final runtime.

The trial abstracts one always available collection into a revision number. It permits one transfer,
one default flip and bounded loss and editing. It uses weak fairness of Read and Act. Approach and flip
are inert labels here. Production verification still needs the full decision table, independent transitions,
task continuity, topic inventories, blocked input and coverage for both approaches.

To reproduce, save the module as `RoutingProbe.tla` in an authorized scratch directory. Set
`Actors`, `MaxRev`, `Losses`, `Steps` and `Bad` in `Probe.cfg` from the first five columns.

```text
CONSTANTS Actors = 2 MaxRev = 2 Losses = 1 Steps = 2 Bad = FALSE
SPECIFICATION Spec
INVARIANT Safe
PROPERTY Done
```

Use the verified project jar and a separate state directory per run.

```sh
/usr/bin/time -p java -XX:+UseParallelGC -Xmx512m -Djava.io.tmpdir="$scratch" -cp "$jar" tlc2.TLC -workers 1 -metadir "$scratch/meta" -config "$scratch/Probe.cfg" "$scratch/RoutingProbe.tla"
```

```tla
---- MODULE RoutingProbe ----
EXTENDS Naturals
CONSTANTS Actors, MaxRev, Losses, Steps, Bad
VARIABLES actor, rev, seen, loss, left, moved, flip, approach, design, violation
v == <<actor,rev,seen,loss,left,moved,flip,approach,design,violation>>
Init ==
  /\ actor = 1 /\ rev = 1 /\ seen = [i \in 1..Actors |-> 0]
  /\ left = Steps /\ loss = Losses /\ moved = FALSE /\ flip = FALSE
  /\ approach \in {"SDD","Adaptive"} /\ design \in BOOLEAN /\ violation = FALSE
Read ==
  /\ seen[actor] # rev
  /\ seen' = [seen EXCEPT ![actor] = rev]
  /\ UNCHANGED <<actor,rev,loss,left,moved,flip,approach,design,violation>>
Transfer ==
  /\ ~moved /\ Actors > 1 /\ actor' = 2 /\ moved' = TRUE
  /\ UNCHANGED <<rev,seen,loss,left,flip,approach,design,violation>>
Lose ==
  /\ loss > 0 /\ loss' = loss - 1 /\ seen' = [seen EXCEPT ![actor] = 0]
  /\ UNCHANGED <<actor,rev,left,moved,flip,approach,design,violation>>
Edit ==
  /\ rev < MaxRev /\ rev' = rev + 1
  /\ UNCHANGED <<actor,seen,loss,left,moved,flip,approach,design,violation>>
Switch ==
  /\ ~flip /\ flip' = TRUE
  /\ UNCHANGED <<actor,rev,seen,loss,left,moved,approach,design,violation>>
Act ==
  /\ (~design \/ seen[actor] = rev \/ (Bad /\ seen[1] = rev))
  /\ left' = left - 1 /\ design' = TRUE
  /\ violation' = (violation \/ (design /\ seen[actor] # rev))
  /\ UNCHANGED <<actor,rev,seen,loss,moved,flip,approach>>
Next == IF left > 0 THEN Read \/ Transfer \/ Lose \/ Edit \/ Switch \/ Act
        ELSE UNCHANGED v
Spec == Init /\ [][Next]_v /\ WF_v(Read) /\ WF_v(Act)
Safe == ~violation
Done == <>(left = 0)
====
```
