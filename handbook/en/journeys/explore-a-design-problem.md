---
sources:
  CAP-DLV-design-exploration: 1fc1acf3a11236a76debe35b627609b8473abd9e
  UC-explore-a-design-problem: e22052dc5f3e0e951bc990a4579999ff30d2f157
title: Explore a design problem
---

# Explore a design problem

<!-- handbook:provenance -->
> Snapshot of devkit `v0.4.0` at source commit `dcbf48eec3e8`, generated 2026-12-30. The Living Spec under `docs/` prevails on any conflict; this page is not updated between refreshes.
<!-- /handbook:provenance -->

[Handbook](../README.md)

Select the opt-in `design-explore` bundle, then explicitly invoke `/design-explore <problem>` for architecture,
data models, module boundaries or a processing/development workflow.
For example, ask whether to separate file parsing from validation. Compare how each design handles malformed data and how easily a caller can recover.

1. Give the goal, existing design, hard constraints and open preferences.
2. The coordinator chooses distinct premises and evidence questions. A small problem stays inline.
   Delegated exploration, research or critique uses the `essential` bundle’s `role-worker` subagent.
3. Independent first passes withhold peer conclusions where fresh children are supported.
   Without that support, the result discloses shared context and missing coverage.
4. The synthesis preserves useful differences and unconventional mechanisms rather than averaging them away.
   Criticism has evidence and failure conditions; zero findings is valid and one useful refinement is normally enough.
5. You receive directions and a justified recommendation in conversation. Only an explicitly requested destination
   authorizes the coordinator to retain the result in that destination's existing format.

There is no required cast, candidate count, score, prototype or proof-of-benefit experiment.
Roles leave product source, retained files, settings, index and HEAD unchanged.
Invocation authorizes no implementation, settings change, commit, approval or publication.
A refused destination stays blocked while the useful conversation result remains available.

## Test a consequential objection

A critic sees the proposal under a neutral label. For one response to an objection, the coordinator can return to the original explorer only if the proposal, sources and constraints still match. Once the objection is resolved, the coordinator delivers the requested output. It judges support per objection and retains disagreement or uncertainty; agreement and role labels prove nothing. A missing author response is disclosed. Another pass needs a concrete decision-changing question and finite bound, with no automatic critic reply or implementation.

## Sources

- [UC-explore-a-design-problem](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/usecases/delivery/UC-explore-a-design-problem.md)
- [CAP-DLV-design-exploration](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/capabilities/delivery/CAP-DLV-design-exploration.md)
