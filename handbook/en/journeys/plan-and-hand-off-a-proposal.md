---
sources:
  CAP-DLV-delivery-workflows: 24df8421f884de1af1a703ff3cefd0bb1228eff1
  CAP-DLV-proposal-acceptance: 1983ef06561ffadf038ab30ae7be3b7e78efbfcc
  CAP-DLV-proposal-authoring: ef0c1488c532d3e179412550ad92c89fab5573b0
  CAP-DLV-proposal-handoff: e0e1d1878ef6bba2b7dfed4b6d449684204828a8
  CAP-DLV-proposal-planning: 2c9919f9ab7f1c266fd3b16b3cd2671be0104585
  CAP-DLV-spec-bundles: 9de831ec11ad09c78f3423c05b8ae315f23b4860
  UC-plan-and-hand-off-a-proposal: 79acb7eaa7456c693900629040935155261b448c
title: Plan and hand off a proposal
---

# Plan and hand off a proposal

<!-- handbook:provenance -->
> Snapshot of devkit `v0.4.0` at source commit `dcbf48eec3e8`, generated 2026-12-30. The Living Spec under `docs/` prevails on any conflict; this page is not updated between refreshes.
<!-- /handbook:provenance -->

[Handbook](../README.md)

Use Proposal Planning when you still need to choose a direction. Accepting that direction, starting Development
and integrating the result are separate decisions. For an identified SDD task, put the verified continuation JSON in `context`.
Check `uv run devkit spec policy --task-context "$context"` and keep the same task ID through handoff.
The examples below assume that context.

## From draft to review

1. The Host runs `uv run devkit spec proposal new <slug> --task-context "$context"` and commits the draft under
   `docs/work/proposals/PROP-<slug>/` on the base branch. You can also pick a queued draft.
   To adopt a [neutral request](route-development-intent.md#queue-work-for-later), the Host names the task kind, for example
   `uv run devkit spec proposal new <slug> --from-queue --task-kind feature --task-context "$context"`.
   This turns the committed request into a formal draft in place and keeps its text and supporting files.
   The Host publishes the draft before Planning starts.
2. Before framing options, the agent reads the project’s active Steering. On `plan-<slug>`, it investigates
   alternatives and records preliminary decisions as PADRs. The blueprint identifies the target documents
   and drafts the capability and invariant rules to apply during Development.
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

- [UC-plan-and-hand-off-a-proposal](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/usecases/delivery/UC-plan-and-hand-off-a-proposal.md)
- [CAP-DLV-proposal-authoring](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/capabilities/delivery/CAP-DLV-proposal-authoring.md)
- [CAP-DLV-proposal-planning](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/capabilities/delivery/CAP-DLV-proposal-planning.md)
- [CAP-DLV-proposal-acceptance](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/capabilities/delivery/CAP-DLV-proposal-acceptance.md)
- [CAP-DLV-proposal-handoff](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/capabilities/delivery/CAP-DLV-proposal-handoff.md)
- [CAP-DLV-delivery-workflows](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/capabilities/delivery/CAP-DLV-delivery-workflows.md)
- [CAP-DLV-spec-bundles](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/capabilities/delivery/CAP-DLV-spec-bundles.md)
