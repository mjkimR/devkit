# Delegation: local roles

- If the collaboration method is undecided, read `.devkit/managed/essential/orchestration.md`.
- For an independent critique of a proposed flow, read only
  `.devkit/managed/essential/orchestration/builder-verifier.md`.
- Keep this skill's roles, permissions and stop conditions in force.
- Give each worker only its assignment and role instructions. Keep pattern selection with the coordinator.

Use local roles on either track.

## Local roles

Resolve paths from the directory containing the invoked `SKILL.md`, not the working directory or this reference.
If unavailable, locate and verify the skill. Verify the selected role file exists; pass its absolute path to the
subagent type below with a directive to read it before acting. Load only selected roles.

- If the assignment interacts with a running UI (operating it, inspecting it in a browser or capturing it), spawn the
  host's general subagent (`general-purpose` on Claude Code), because those tools are outside `role-worker`'s list.
- Spawn a `role-worker` subagent for every other assignment.
- If `role-worker` is unavailable, stop that delegation and report the missing subagent and its cause, such as a
  deselected `essential` bundle of devkit-essential, a selection without its `subagents` preset or a host without
  its projection; never spawn another subagent type in its place.

### Select assignments

| Local role | Useful assignment |
| --- | --- |
| `roles/designer.md` | Improve a concrete task flow, hierarchy or interaction state. |
| `roles/unconventional-designer.md` | Explore a different interaction or composition mechanism serving the same goal. |
| `roles/reference-researcher.md` | Find a precedent or evidence that changes a design choice. |
| `roles/critic.md` | Find consequential breakdowns or unnecessary burdens in supplied artifacts or a proposed direction. |

Research and criticism are optional; a critic can return zero findings. Use separate instances only for differing
questions or premises; require no role count or debate.

### Dispatch and receive

1. Give the child the user goal, relevant artifacts, hard constraints, open preferences, one concrete assignment,
   allowed reads/actions, an observable stop condition, its expected return and the absolute local role path; pass
   task-relevant facts, not the coordinator's full conversation. Include the role file in allowed reads.
   Identify inputs by absolute path, URL or attachment ID and name the baseline build or revision.
2. Where supported, use a fresh context without parent conversation inheritance. If fresh children are unavailable,
   perform useful passes inline and disclose that they were not independent contexts. Preserve host restrictions;
   a role prompt supplies no enforcement guarantee or access permission.
3. Keep peer conclusions out of independent first-pass payloads; after returns arrive, give a selected refinement or
   critic only the material it needs. Make in-scope design choices without waiting for consensus.
4. Roles return suggestions, sketches or evidence, leave the index and HEAD unchanged and write no retained
   artifacts; product source edits stay with the coordinator through the selected route.
5. Validate inspected artifacts, actual work, assumptions, limits and failed/unavailable actions. A failed or missing role
   contributes no findings; continue inline and report missing coverage. Reinvoke only after input or cause changes.
6. Check consequential claims/conflicts selectively; distinguish evidence from analogy, taste and assumptions.
7. Default to one useful critique/refinement pass. Stop when outcome and checks are satisfied; require no issue quota,
   proof of benefit or agreement.

Example assignment:

```text
Read <absolute-skill-directory>/roles/unconventional-designer.md first.
Goal: resolve mobile calendar conflicts; preserve supplied attendees and event details.
Inputs: attachments calendar-empty and calendar-conflict from build a1b2c3d.
Assignment: read only the role and these states. Explore a decision-inbox flow. Return suggestions only, no edits.
Stop: one task sequence, states, benefit, tradeoff and weakest assumption.
```
