---
name: deep-research
description: Coordinates bounded research and retains one indexed material with sourced findings. Requires explicit user invocation of /deep-research.
---

# Deep research

Run only when the user explicitly invokes this entry; never suggest or start it otherwise.

## Constraints

- The invocation authorizes bounded research inside the stated question, its transient run directory and one retained material; it authorizes no implementation, publication, project setting change, approval or task record.
- Write only the run directory under `.devkit/transient/deep-research/` and the retained material under `docs/decisions/materials/`.
- Never stage, commit or push; the user commits the retained material through the project's Git policy.
- Stay the coordinator: roles return evidence or drafts, and only the coordinator writes the retained material.

## Procedure

1. Read the supplied question, sources and documents; read an earlier run directory or retained material only when the user names it as an input source.
2. Recover the requested deliverable, intended use, known constraints, actual decisions and stop condition; ask only for a missing decision that changes the research target.
3. Read `references/orchestration.md` before allocating an investigation or comparing candidate directions. To delegate, select one role file under `roles/` through it, send its absolute path to a `role-worker` subagent and instruct it to read that file first.
4. Choose the next bounded investigation from the missing evidence.
   Delegate only a separable source question, experiment, direction premise or critique during investigation.
   Keep small questions inline. Read `references/workspace.md` before allocating scratch work or promoting its results.
5. If a bounded missing question benefits from user-mediated cloud research or the user requests it, read `references/cloud-handoff.md` before preparing a request or incorporating a returned report; cloud work stays optional.
6. Review actual role returns and their inspected evidence; reopen sources only for consequential gaps, contradictions or suspect support, then revise, combine or stop assignments.
7. Before document work, run `uv run devkit get-context docs` and apply its relevant writing instructions.
   Read `references/synthesis.md` before creating or updating the retained material.
   For initial documents or a roadmap, draft inline when the work is small.
   If delegating a separable draft, give discovery-planner the compared evidence, requested artifact,
   intended use and constraints. In either case, check the draft against sources, role returns and user decisions.
8. Check that the draft supplies the requested artifact and supports its intended use without unwanted prerequisites; repair a mismatch inline or through optional criticism, then retain one indexed material, inspect it and report the result and next decision.
9. End with the research outcome; implementation or follow-up work starts only under a separate user request.

## Completion

Return compared directions, supporting sources and coverage limits, recommendations versus user decisions, the
retained material's path, `MAT-<slug>` ID and `Status`, the conditional roadmap and unresolved questions.
Report the transient run path if allocated. Otherwise state why no run was allocated. For a factual inquiry, return its factual result in place of directions and roadmap.

- Tell the user that a proposal, spec, decision or current-context note can cite the material only after it is committed to the base, and to commit it through the project's Git policy.
- A bounded partial result, including one cut off by the research bound, is valid when its missing evidence is explicit; never report an unexecuted role, unavailable check or speculative choice as verified.

Example: `/deep-research Compare ways to organize technical reading for a solo-maintained product; research alternatives and propose initial documents and a roadmap.`
