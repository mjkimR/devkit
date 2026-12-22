# Optional local assignments

- If the collaboration method is undecided, read `.devkit/managed/essential/orchestration.md`.
- To compare independent solution proposals, read only
  `.devkit/managed/essential/orchestration/council.md`.
- Keep this skill's roles, permissions and stop conditions in force.
- Give each worker only its assignment and role instructions. Keep pattern selection with the coordinator.

1. Select only assignments that can change the useful directions:
   - `roles/solution-explorer.md`: assign separate explorers with distinct premises about ownership, timing, simplification or mechanisms.
   - `roles/reference-researcher.md`: resolve a bounded precedent or evidence question.
   - `roles/design-critic.md`: test a consequential assumption in an actual candidate after exploration.
2. Resolve each selected role from the directory containing the invoked `SKILL.md`, not the working directory or
   this reference's directory; if the skill location is missing, locate and verify it first. Verify the role exists
   and pass its absolute installed path to a `role-worker` subagent; load only that role. If the assignment
   interacts with a running UI, spawn the host's general subagent (`general-purpose` on Claude Code) instead,
   because those tools are outside `role-worker`'s list.
   If `role-worker` is unavailable, stop that delegation and report the missing subagent and its cause, such as a
   deselected `essential` bundle of devkit-essential, a selection without its `subagents` preset or a host without
   its projection; never spawn another subagent type in its place.
3. Supply a self-contained assignment: role path to read first, problem and goal, premise, hard constraints versus
   preferences, relevant facts and source paths, permitted tools/actions, absolute read/write boundaries, stop
   condition and expected return.
   Include the role file and assigned sources in the read boundary. Allow no product or retained-file writes.
4. For each initial assignment and each critique, use a fresh context without parent conversation inheritance
   where supported. Fresh contexts do not isolate files, credentials or ambient project guidance.
   Keep peer conclusions out of independent exploration and research briefs.
   Give the critic the actual candidate under a neutral label, inline or at a readable absolute path.
   Withhold peer assessments and the coordinator's preferred verdict.
5. If fresh children are unavailable, perform selected passes inline and disclose that they were not independent
   contexts; invent no independent roles or returns. A failed or missing role is missing coverage, not agreement.
6. Wait for actual returns and check assigned scope, hard constraints, evidence and unknowns before synthesis.
   Resolve disagreements by their consequences for this problem.
7. If a supported objection can change the choice, use the optional response exchange below. Stop when useful
   directions and material uncertainty are clear.

Example assignment for a skill installed under `/project/.agents/skills/design-explore/`:

> Read `/project/.agents/skills/design-explore/roles/solution-explorer.md` first.
> Read only that role file, `/project/schema.sql` and `/project/consumer.py`. Write nothing.
> Explore sharing status across processes through the existing store within the supplied latency and access limits.
> Return ownership, stale/failure behavior, benefit, adoption cost and the assumption that could reverse the choice.
> Stop once the mechanism is concrete and unknowns are named.

## Optional critique response

1. Select only supported objections that can change feasibility, a consequential tradeoff or the recommendation
   against the goal or hard constraints. Mere preference and zero supported findings need no author response.
2. Resume only the original explorer and only if the candidate, relevant sources
   and constraints still match its first pass. If inputs changed, recheck affected evidence before synthesis.
   If the original explorer cannot return or its context is stale, disclose missing author coverage and label any
   inline analysis as the coordinator's own. Invent no author reply, agreement or independent finding.
3. After independent first passes, give the returning explorer the actual candidate, selected objections, evidence,
   failure conditions, affected choice and preserved constraints as a response assignment of `roles/solution-explorer.md`.
   Normally allow one critic pass and at most one author response per affected candidate.
4. Validate each actual response: accept and revise, rebut with inspected evidence or explicitly labeled inference,
   or identify a bounded unknown. Keep inaccessible support and uninspected claims visible; a role assertion alone
   does not prove an objection refuted.
5. For each selected objection, report the actual response or revision and the coordinator's reasoned disposition
   against the preserved constraints. Keep surviving alternatives, useful benefits and decision-changing unknowns;
   require no serialized schema or retained document.
6. Synthesize after the exchange. The critic gets no automatic further reply.
   If the choice is resolved, end the exchange and return the recommendation through steps 6 and 7 of `SKILL.md`.
   Before another pass, name a concrete unresolved question that can change the recommendation and a finite pass/time
   bound. If no such pass is available or the bound is reached, end the exchange and report the remaining uncertainty
   through those same steps. In both cases, handle any requested destination and stop without starting implementation.

Example: a critic shows that a cached status owner can return stale data after a worker crash. The explorer accepts
and revises the mechanism with lease expiry, or rebuts with inspected evidence that the existing store already
expires ownership. The coordinator checks that response against the latency constraint. If expiry behavior is
uninspected, keep that unknown instead of claiming the objection refuted. A missing explorer return stays missing
coverage, even if the coordinator sketches lease expiry inline.
