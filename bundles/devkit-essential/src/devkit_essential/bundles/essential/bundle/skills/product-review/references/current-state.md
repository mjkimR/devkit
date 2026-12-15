# 2. Discovery

Start with the decision, constraints, normal case and consequential exception.

1. Follow the trigger through proof of completion, including off-product work such as checking a message,
   asking a colleague or verifying a downstream job.
2. At each handoff, record the actor, object, visible facts, source of truth, possible changes and where work resumes.
   For a service, trace the caller, operation, state and observable result.
3. Trace the effect of changing one condition, such as a restricted role, missing input, reversed relationship,
   shared dependency or unknown result.
4. Flag repeated work, unsupported decisions, lost intent at handoffs and tasks blocked even on the normal path.
5. Separate stated intentions, documented behavior, implementation evidence and directly observed outcomes.
   Record conflicts between sources.
   When logs show a transition, avoid inferring how users felt.
6. For a broad scan, sample by frequency, consequence and difficulty of recovery.
   Name the areas, roles and variants inspected and skipped.
7. Rank structural opportunities separately from local defects.
   For each gap, name the task a change would improve and the boundary the current distinction may protect.

Return the current task or workaround, ranked opportunities and counterexamples.
For each evidence gap, state the test that would resolve it and the decision it would inform.
In discover mode, stop here.
