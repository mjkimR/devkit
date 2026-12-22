# Optional local assignments

- If the collaboration method is undecided, read `.devkit/managed/essential/orchestration.md`.
- To compare independent solution proposals, read only
  `.devkit/managed/essential/orchestration/council.md`.
- Keep this skill's roles, permissions and stop conditions in force.
- Give each worker only its assignment and role instructions. Keep pattern selection with the coordinator.

1. Select only assignments that can change the useful directions:
   - `roles/solution-explorer.md`: reuse with distinct premises about ownership, timing, simplification or mechanisms.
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
   condition and expected return. Put no product or retained-file writes in a role's write boundary.
4. Where supported, spawn a fresh context without parent conversation inheritance. Keep peer conclusions out of
   first-pass payloads and pass relevant facts, not the coordinator's complete narrative. Fresh contexts do not
   isolate files, credentials or ambient project guidance.
5. If fresh children are unavailable, perform selected passes inline and disclose that they were not independent
   contexts; invent no independent roles or returns. A failed or missing role is missing coverage, not agreement.
6. Wait for actual returns and check assigned scope, hard constraints, evidence and unknowns before synthesis.
   Resolve disagreements by their consequences for this problem.
7. If a supported objection can change the choice, use the optional response exchange below. Stop when useful
   directions and material uncertainty are clear.

Example assignment: read the absolute installed solution-explorer role first; explore cross-process status sharing
with the premise that an existing store owns status, keeping the supplied latency and access constraints. Read only
the supplied schema and consumer code. Return ownership, stale/failure behavior, benefit, adoption cost and the
assumption that could reverse the recommendation; stop once the mechanism is concrete and unknowns are named.

## Optional critique response

1. Select only supported objections that can change feasibility, a consequential tradeoff or the recommendation
   against the goal or hard constraints. Mere preference and zero supported findings need no author response.
2. After independent first passes, give the original explorer the actual candidate, selected objections, evidence,
   failure conditions, affected choice and preserved constraints, as a response assignment of
   `roles/solution-explorer.md`. Normally allow one critic pass and at most one author response per affected candidate.
3. If the original explorer cannot return, disclose missing author coverage and label any inline analysis as the
   coordinator's own. Invent no author reply, agreement or independent finding.
4. Validate each actual response: accept and revise, rebut with inspected evidence or explicitly labeled inference,
   or identify a bounded unknown. Keep inaccessible support and uninspected claims visible; a role assertion alone
   does not prove an objection refuted.
5. For each selected objection, report the actual response or revision and the coordinator's reasoned disposition
   against the preserved constraints. Keep surviving alternatives, useful benefits and decision-changing unknowns;
   require no serialized schema or retained document.
6. Synthesize after the exchange; the critic gets no automatic further reply. Before another pass, name a concrete
   unresolved question that can change the recommendation and a finite pass/time bound. If none exists or the bound
   is reached, return the unresolved assumption and stop without starting implementation.

Example: a critic shows that a cached status owner can return stale data after a worker crash. The explorer accepts
and revises the mechanism with lease expiry, or rebuts with inspected evidence that the existing store already
expires ownership. The coordinator checks that response against the latency constraint. If expiry behavior is
uninspected, keep that unknown instead of claiming the objection refuted. A missing explorer return stays missing
coverage, even if the coordinator sketches lease expiry inline.
