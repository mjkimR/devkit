---
sources:
  CAP-DLV-uiux-improvement: cfddd228a90279ea9489af7d30799fd3dda3fa1f
  UC-improve-an-interface-and-user-flow: da715f31ce5c1d09dd1aeeaa57ebfb01575406f0
title: Improve an interface and user flow
---

# Improve an interface and user flow

<!-- handbook:provenance -->
> Snapshot of devkit `v0.4.0` at source commit `dcbf48eec3e8`, generated 2026-12-30. The Living Spec under `docs/` prevails on any conflict; this page is not updated between refreshes.
<!-- /handbook:provenance -->

[Handbook](../README.md)

Explicitly invoke `/app-uiux-improve <goal>` with the interface, representative task and constraints. A design-only request ends when you receive the design.

For review alone, a selected Impeccable audit runs only if both the host and the command prevent all writes, including saving the audit. Otherwise the coordinator reviews the interface directly and tells you which checks it could not perform.

Before implementation, choose the announced outside-workflow procedure or the consumer workflow; the latter keeps its required steps and reviews. Product constraints, host permissions and applicable checks remain effective on either route. Route choice supplies no separate Git authority.

1. Inspect the actual target and executable local branch before edits. For structure or flow changes, identify the objects, relationships and actions using the project’s glossary, object register and UX documents if available. Otherwise, describe them in conversation. A negative visual detector result does not prove the interface is absent.
2. Choose useful design perspectives and synthesize a direction. A focus orders work; only explicit constraints or deferrals become non-goals.
3. Apply the approved goal and verify the branch with the same representative task/data and a repeatable capture method. Label mock coverage and missing live coverage. Color changes include computed effective-color contrast ratios for key pairs and states.
4. Report accepted changes, checks, limits, stale document statements and their separate follow-up, plus any remaining Git effects needing authority.

## Optional Impeccable session

If you have not already chosen whether to use Impeccable, the agent reports whether it appears installed and asks in the first round of questions. An unanswered question leaves it unselected.

When you select an Impeccable session, it receives a bounded brief while the coordinator pauses product edits. Refinement that needs no Q&A can run in a fresh child agent that loads the skill natively. Interactive relay requires observed native skill loading and continuation in the same child agent; `shape` and `critique` also require their nested roles. The first phase reads the target and prepares the full question packet without editing files. All answers—including suggestions backed by repository sources—wait for your confirmation before that same child agent makes edits. If required capabilities are missing, continuation in the same child is lost, or a required autonomy probe is unavailable, stop dependent work and switch to a user-operated session or an authorized inline route without claiming the probe ran.

Accept only listed edits that stay within the approved goal, and report any other changes instead of reverting or deleting them unasked. Read local-only context by absolute path without assuming permission to copy, commit or remove it. Editing `PRODUCT.md` or `DESIGN.md` requires explicit permission for the file and action. If the supported upstream Impeccable capability provides no audit persistence operation, return the findings in the report and disclose that persistence is unavailable.

## Context links

If setup reports `LINK_SOURCE_INVALID` for files at the previous path, move those files into `docs/reference/materials/impeccable` without overwriting existing work.

On requested setup, `sh <installed-skill>/scripts/link-impeccable-context.sh` links root context to `docs/reference/materials/impeccable` in the current worktree. Show `/PRODUCT.md`, `/DESIGN.md` and `/.impeccable` before adding these local Git excludes. `--check` inspects drift without writes. Preserve tracked roots and occupied or replaced entries; merge differing content only on your direction.

## Sources

- [UC-improve-an-interface-and-user-flow](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/usecases/delivery/UC-improve-an-interface-and-user-flow.md)
- [CAP-DLV-uiux-improvement](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/capabilities/delivery/CAP-DLV-uiux-improvement.md)
