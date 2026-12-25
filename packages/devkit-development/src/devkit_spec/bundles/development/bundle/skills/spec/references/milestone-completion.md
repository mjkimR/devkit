# Milestone completion review

Read for a requested Backlog close review, or to propose one after the milestone's known work finishes. File placement follows [Backlog](backlog.md) Milestones.

## Prepare one candidate

1. Read the goal, exit condition and non-goals; judge whether the intended scope is fully decomposed into proposals. Empty membership proves nothing.
2. List the direct members: `devkit docs refs MS-<slug> --direction in -n 0` (frontmatter membership, not prose references), with `devkit docs list proposal --history --all-namespaces -n 0` (rejected members included).
   Count only direct proposals, including neutral requests. Treat historical placement as evidence and count no workspace as a member.
3. Inspect the local base and known `plan-`/`dev-` activity without switching another task's checkout, and report the base commit used. Use focused Git inspection for a proposal that left through handoff; persist no descendant graph.
   Follow former IDs and return links with `shared-backlog` from `devkit get-context docs`.
   For transferred Adaptive work, verify the completed outcome and reachable verification file against the agreed scope.
4. Prepare one candidate: each member delivered, explicitly excluded or moved, and the exit condition met for the agreed scope. Update the goal or exit condition when the scope shrank.
   - An unresolved in-scope proposal (queued, draft, reviewing or accepted) or unfinished handed-off work blocks the close.
   - Check remaining scope on a returned attempt's successor. Keep deferred requests until authorized disposition, regardless of age or milestone closure.
   - A retained rejected member needs an explicit scope disposition.
   - Handoff, deletion, rejection or reassignment alone proves no delivery.
5. Review planned direction for rot: run `devkit rules check -p hygiene` and read its `SPEC_PLANNED_INVENTORY` notice for planned rules and `status: planned` documents that delivered or dropped work left behind. If the `code-sweep` skill is projected, offer the user to invoke it for its docs drift area with the candidate.
   - Report each stale planned item or drift as feedback or follow-up work. Such a finding alone keeps no milestone open and adds no gate.
6. If work is outstanding, the exit condition is unmet or required evidence is missing or inconclusive, keep the milestone open and name the remaining check. Report missing user confirmation separately from evidence gaps.

## Confirm and write

Two assertions under the body's `Completion review`:

```text
Decomposition: pending
Direct proposal work: pending
```

1. Present both assertions with the candidate. Missing or previously confirmed assertions authorize nothing.
2. Immediately before writing, re-read scope and membership and recheck the evidence. If either changed, or the approved candidate cannot be re-established after a pause, present the candidate again; an interruption alone does not invalidate the user's confirmation.
3. On the user's confirmation of both, write `Decomposition: confirmed`, `Direct proposal work: confirmed` and `status: done` in one Backlog commit, from `planned` or `active`, and move the file with `git mv` into the archive of the milestone's docs root (`docs/work/roadmap/` to `docs/_archive/work/roadmap/`, or `docs/packages/<name>/work/roadmap/` to `docs/packages/<name>/_archive/work/roadmap/`) in that same commit.

## Later changes

- Semantic scope changes reset both completion assertions to pending; normal handoff does not, nor does a wording or format correction that keeps the meaning.
- To extend a `done` milestone, on the user's decision reopen it to `active` (Backlog Milestones, Reopen) or put the new scope in another milestone. Merging into a broader theme milestone is not such an extension: the theme's own assertions decide its close.
- Closing an unchanged `done` milestone writes nothing. A `dropped` milestone is no close candidate. Existing `done` records stay as they are unless merged or an exact content-preserving relocation batch is approved.

## Placement, drop and retained history

- Drop: present unsettled members and dependent milestones with the concrete reassignment, clearing or rejection. On the user's decision, record that disposition, set dropped and move into `<docs-root>/_archive/work/roadmap/` in one Backlog commit. Drop does not create or confirm either completion assertion. An unchanged archived drop writes nothing.
- The close/drop/reopen candidate includes its file movement; reuse approval for those exact effects, with no extra archive-only gate. Recheck source and destination immediately before applying; a destination collision stops the operation without overwriting. Otherwise create the destination's parent directory, run `git mv` and repair the relative links of current files that cross the moved boundary, all in the same commit. A changed candidate needs a fresh decision.
- For an existing-history relocation batch (done or dropped milestones still at the legacy `<docs-root>/roadmap/_archive/`), present the exact source/destination files under `<docs-root>/_archive/work/roadmap/` and their current contents. Reuse the user's authority for that exact unchanged batch and move only those milestone files by the same move steps (destination check, parent directory, `git mv`, same-commit link repair of current files), comparing the moved files' bytes before/after. Keep absent historical assertions absent; invent no status or evidence.
- A merge (Backlog Milestones) works from either supported location; merged IDs stay as theme aliases.
