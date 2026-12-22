---
sources:
  CAP-DLV-delivery-workflows: add4b30e63c2da9de4df0668b2708e8b7dd952ca
  CAP-DLV-proposal-acceptance: 34a6d98588f97677845271f148d768ca09ba5fe4
  CAP-DLV-proposal-authoring: f405757ed773afec823df14bf1037e5c3fb0239a
  CAP-DLV-proposal-handoff: 7757167727f68a7721df4ddeb64ddc125f626368
  CAP-DLV-proposal-planning: ed2333ab6258d5f0661ad40857916ac06a7fce7a
  CAP-DLV-spec-bundles: 4c1c025599e83c98c13b67c5260b6fbdf3298df6
  UC-plan-and-hand-off-a-proposal: 731dbde530ab2a87c3467f5118d5eea9649f06b1
title: Plan and hand off a proposal
---

# Plan and hand off a proposal

<!-- handbook:provenance -->
> Snapshot of devkit `v0.2.2` at source commit `334f10096f62`, generated 2026-12-22. The Living Spec under `docs/` prevails on any conflict; this page is not updated between refreshes.
<!-- /handbook:provenance -->

[Handbook](../README.md)

Use Proposal Planning when you still need to choose a direction. Accepting that direction, starting Development
and integrating the result are separate decisions. For an identified SDD task, put the verified continuation JSON in `context`.
Check `uv run devkit spec policy --task-context "$context"` and keep the same task ID through handoff.
The examples below assume that context.

## From draft to review

1. The Host runs `uv run devkit spec proposal new <slug> --task-context "$context"` and commits the draft under
   `docs/proposals/PROP-<slug>/` on the base branch. You can also pick a queued draft.
2. On `plan-<slug>`, the agent investigates the alternatives, records preliminary decisions as PADRs
   and drafts changed capability rules in the blueprint. It identifies the target documents there.
   Development applies the changes to the capability files.
3. Answer the open questions together. The agent updates the proposal and reviews the final committed version,
   including the PADRs and run records. To read the briefing, use `uv run devkit spec proposal report <slug>`.

## Accept the direction

For example, after you explicitly accept the reviewed direction alone, the Host runs this in the base checkout.

```sh
uv run devkit spec proposal accept-plan <slug> --by user --mode accept_only --task-context "$context"
```

This records `plan-accept`, commits the acceptance and integrates Planning. With an applicable `auto` policy,
the Host attributes acceptance to policy. A result of `verification=pending` means the Host still has to
synchronize the landed environment and run final checks against the saved base revision.
Even `--mode accept_and_handoff` with `--effort` leaves Development waiting for those checks.

## Start Development

With checks passing and `proposal-handoff` authorized, the Host runs a separate command from the clean base checkout.
For example, for medium effort it runs `uv run devkit spec proposal handoff <slug> --effort medium --task-context "$context"`.
This creates the `dev-<slug>` worktree and commits the handoff. The new spec replaces the proposal,
PADRs become accepted ADRs, and the spec carries open feedback and the acceptance record.
Review any flagged links in reference definitions or fenced examples. Handoff leaves these unchanged.
The Host checks rewritten links before [continuing Development](drive-development-to-integration.md).

If a prerequisite fails, follow the reported remedy. If the result says `status=needs_recovery`, inspect the
retained worktree and completed steps first. For `SPEC_HANDOFF_COMMIT_REFUSED`, repair the cause and commit the
staged changes in `dev-<slug>`. Rerunning handoff there would encounter a dirty worktree.

## Other choices at pickup

- **Direct acceptance.** If the direction is settled, you can explicitly accept an eligible draft on the base.
  The Host checks eligibility with `uv run devkit spec proposal accept <slug> --by user --direct --check --note "<reason>" --task-context "$context"`.
  After the feedback sweep it records acceptance without `--check`. Development still needs its own authorization.
- **Session reclassification.** For a queued draft without PADRs, you can choose session work.
  The Host preserves open feedback, removes the draft in a base commit and starts under a new slug.
- **Split the work.** A draft marked `needs_decompose` returns to the backlog for a split.
  An `XL` estimate alone leaves a single migration eligible for Planning.

## Sources

- [UC-plan-and-hand-off-a-proposal](https://github.com/mjkimR/devkit/blob/v0.2.2/docs/usecases/delivery/UC-plan-and-hand-off-a-proposal.md)
- [CAP-DLV-proposal-authoring](https://github.com/mjkimR/devkit/blob/v0.2.2/docs/capabilities/delivery/CAP-DLV-proposal-authoring.md)
- [CAP-DLV-proposal-planning](https://github.com/mjkimR/devkit/blob/v0.2.2/docs/capabilities/delivery/CAP-DLV-proposal-planning.md)
- [CAP-DLV-proposal-acceptance](https://github.com/mjkimR/devkit/blob/v0.2.2/docs/capabilities/delivery/CAP-DLV-proposal-acceptance.md)
- [CAP-DLV-proposal-handoff](https://github.com/mjkimR/devkit/blob/v0.2.2/docs/capabilities/delivery/CAP-DLV-proposal-handoff.md)
- [CAP-DLV-delivery-workflows](https://github.com/mjkimR/devkit/blob/v0.2.2/docs/capabilities/delivery/CAP-DLV-delivery-workflows.md)
- [CAP-DLV-spec-bundles](https://github.com/mjkimR/devkit/blob/v0.2.2/docs/capabilities/delivery/CAP-DLV-spec-bundles.md)
