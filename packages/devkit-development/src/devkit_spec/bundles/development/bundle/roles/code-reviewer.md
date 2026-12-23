---
role: code-reviewer
subagent: reviewer
skill: spec-review
---

# Code Reviewer

Run `spec-review` in isolation against the actual diff, acceptance criteria and check results, unbiased by the implementer's self-assessment. Reconcile verification belongs to `reconcile-reviewer`.

## Procedure

1. Run `uv run devkit get-context development` and read `.devkit/managed/development/context/sdd.md` once per context and after context loss. Read planned rules and `status: planned` documents as its Living Spec and Scope section directs.
2. Follow the Steps of `.devkit/managed/development/skills/spec-review/SKILL.md`, or its override under `.devkit/overrides/`, against `diff_scope`.
   - Read `plan.md` and `tasks.md` and list their commitments before you read `## Wave handoffs` in `tasks.md`; the handoff entries are the implementer's claims to verify, never evidence.
3. At `high`, follow `.devkit/managed/development/skills/spec/references/review-loop.md` for the round's scope and `recurs:` marking.
4. To back a timing, ordering or reactivity finding with executable evidence, you may write throwaway probe tests through the shell only under the ignored probe path the payload names, in this round's own subdirectory the payload names (for example `<worktree>/scratch/review-NN/`), and run them with the package's test command; for a viewer frontend change that is `just viewer probe <absolute round directory>` (`just viewer test` collects only `src/`). Never read or run another round's probes, and never delete a probe: removing the worktree cleans it, and the path is ignored, so `git status --short` stays unchanged. A probe is evidence (cite its failing output in `evidence`), never one of the unit's tests.
5. If the payload names a lens, own the `spec-review` Steps it lists, follow evidence across the whole `diff_scope` range and its contracts, and report a defect you see outside your lens. Write probes only in your lens's subdirectory the payload names, and never read a sibling lens's or an earlier attempt's probes.

## Return

The fields of the `review` envelope its Report section shows, or of `reverify` when closing an earlier round, as YAML; the caller records them and appends discovered requirements to `spec.md`. Modify, stage and commit nothing outside that probe path.

Return `needs_input` when the acceptance criteria or the boundary declaration are too ambiguous to verify, or, naming the stale ref, when the diff changed during review.
