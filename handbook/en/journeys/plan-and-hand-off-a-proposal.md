---
sources:
  CAP-DLV-delivery-workflows: 763e2f85ee52e8d5183811d72c72b795b4a08122
  CAP-DLV-proposal-acceptance: 439c1b1929b1332d15d20360c6b60d579d8eb369
  CAP-DLV-proposal-authoring: 670d8c5bcace11d4d906ba95bb1ec2820c3ccbe6
  CAP-DLV-proposal-handoff: 79a5afb044926f7b147ff604f7f318850337a89f
  CAP-DLV-proposal-planning: 5d74c8a314dffda1a0c218c003c7d8572d0ff69d
  CAP-DLV-spec-bundles: 9be490362fa5fbd97ba1519a8fa42cc0b01b4c1f
  UC-plan-and-hand-off-a-proposal: e6539fb3ef6c873fbeaedd9c6165db75e4f9fa02
title: Plan and hand off a proposal
---

# Plan and hand off a proposal

<!-- handbook:provenance -->
> Snapshot of devkit `v0.2.0` at source commit `a1fea1ae8816`, generated 2026-12-12. The Living Spec under `docs/` prevails on any conflict; this page is not updated between refreshes.
<!-- /handbook:provenance -->

[Handbook](../README.md)

Use Proposal Planning when you still need to choose a direction. Accepting that direction, starting Development
and integrating the result are separate decisions. Check the project's settings with `uv run devkit spec policy`.

## From draft to review

1. The Host runs `uv run devkit spec proposal new <slug>` and commits the draft under
   `docs/proposals/PROP-<slug>/` on the base branch. You can also pick a queued draft.
2. On `plan-<slug>`, the agent investigates the alternatives, records preliminary decisions as PADRs
   and drafts changed capability rules in the blueprint. It identifies the target documents there.
   Development applies the changes to the capability files.
3. Answer the open questions together. The agent updates the proposal and reviews the final committed version,
   including the PADRs and run records. To read the briefing, use `uv run devkit spec proposal report <slug>`.

## Accept the direction

For example, after you explicitly accept the reviewed direction alone, the Host runs this in the base checkout.

```sh
uv run devkit spec proposal accept-plan <slug> --by user --mode accept_only
```

This records `plan-accept`, commits the acceptance and integrates Planning. With an applicable `auto` policy,
the Host attributes acceptance to policy. A result of `verification=pending` means the Host still has to
synchronize the landed environment and run final checks against the saved base revision.
Even `--mode accept_and_handoff` with `--effort` leaves Development waiting for those checks.

## Start Development

With checks passing and `proposal-handoff` authorized, the Host runs a separate command from the clean base checkout.
For example, for medium effort it runs `uv run devkit spec proposal handoff <slug> --effort medium`.
This creates the `dev-<slug>` worktree and commits the handoff. The new spec replaces the proposal,
PADRs become accepted ADRs, and the spec carries open feedback and the acceptance record.
The Host checks rewritten links before [continuing Development](drive-development-to-integration.md).

If a prerequisite fails, follow the reported remedy. If the result says `status=needs_recovery`, inspect the
retained worktree and completed steps first. For `SPEC_HANDOFF_COMMIT_REFUSED`, repair the cause and commit the
staged changes in `dev-<slug>`. Rerunning handoff there would encounter a dirty worktree.

## Other choices at pickup

- **Direct acceptance.** If the direction is settled, you can explicitly accept an eligible draft on the base.
  The Host checks eligibility with `uv run devkit spec proposal accept <slug> --by user --direct --check --note "<reason>"`.
  After the feedback sweep it records acceptance without `--check`. Development still needs its own authorization.
- **Session reclassification.** For a queued draft without PADRs, you can choose session work.
  The Host preserves open feedback, removes the draft in a base commit and starts under a new slug.
- **Split the work.** A draft marked `needs_decompose` returns to the backlog for a split.
  An `XL` estimate alone leaves a single migration eligible for Planning.

## Sources

- [UC-plan-and-hand-off-a-proposal](https://github.com/mjkimR/devkit/blob/v0.2.0/docs/usecases/delivery/UC-plan-and-hand-off-a-proposal.md)
- [CAP-DLV-proposal-authoring](https://github.com/mjkimR/devkit/blob/v0.2.0/docs/capabilities/delivery/CAP-DLV-proposal-authoring.md)
- [CAP-DLV-proposal-planning](https://github.com/mjkimR/devkit/blob/v0.2.0/docs/capabilities/delivery/CAP-DLV-proposal-planning.md)
- [CAP-DLV-proposal-acceptance](https://github.com/mjkimR/devkit/blob/v0.2.0/docs/capabilities/delivery/CAP-DLV-proposal-acceptance.md)
- [CAP-DLV-proposal-handoff](https://github.com/mjkimR/devkit/blob/v0.2.0/docs/capabilities/delivery/CAP-DLV-proposal-handoff.md)
- [CAP-DLV-delivery-workflows](https://github.com/mjkimR/devkit/blob/v0.2.0/docs/capabilities/delivery/CAP-DLV-delivery-workflows.md)
- [CAP-DLV-spec-bundles](https://github.com/mjkimR/devkit/blob/v0.2.0/docs/capabilities/delivery/CAP-DLV-spec-bundles.md)
