---
sources:
  CAP-DLV-delivery-workflows: 24df8421f884de1af1a703ff3cefd0bb1228eff1
  CAP-DLV-project-policy: 9c1376afd7ba1e0e48731c1b3dc36ab5699bc3e9
  CAP-INT-mcp-services: 44f0843cee5cf6b14f2af083b7f233643e230310
  CAP-WT-task-worktrees: 2246e03c5b6c0130bc0eb6323a2233b88adae35e
title: Integration
---

# Integration

<!-- handbook:provenance -->
> Snapshot of devkit `v0.4.0` at source commit `dcbf48eec3e8`, generated 2026-12-30. The Living Spec under `docs/` prevails on any conflict; this page is not updated between refreshes.
<!-- /handbook:provenance -->

[Handbook](../README.md)

Scoped CLI integration lands a specific branch and cleans up its associated Git resources. The Host checks
the source using its own runtime, including any workflow holds, before seeking approval.
Keep the base checkout and its runtime outside the worktree that will be removed.

## Prepare the exact effects

From the base checkout, run `uv run devkit integration prepare dev-login --route local`.
Read the source and target SHAs, route, policy, merge strategy, worktree and branch cleanup in the result.
Preparation leaves the target and worktree in place.

With `dev-integration=ask`, the Host presents those effects and the verified report for your decision.
After approval, use the digest from that preparation.

```sh
uv run devkit integration integrate dev-login --route local --expected-digest <digest>
```

The digest detects a change in scope. Approval comes from the conversation or, for local integration,
the shared base's `dev-integration=auto` policy. A policy edit in the source alone cannot approve its own merge.

## Choose the route

| Route | Requirements and effects |
| --- | --- |
| `local` | Builds the result outside the base checkout and fast-forwards the base to it. The default `no-ff` strategy can merge a moved base if the changes combine cleanly. `ff-only` requires the source to contain the target. No fetch, push or remote deletion occurs. |
| `pull-request` | Requires explicit approval, authenticated `gh` and a source containing the target. Publishes the branch and opens or reuses the PR. Pins the approved source SHA for the merge and verifies landing before deleting the remote branch under a lease and cleaning up locally. |

When `[worktree] pull_request = "required"`, use `--route pull-request` for both commands.
`INTEGRATION_CHECKS_PENDING` leaves the PR open. After required checks and reviews pass, inspect the PR,
prepare again and obtain a fresh decision. Merge queues and protection bypasses are unsupported.

## Interpret the result

`landed_sha` identifies the confirmed landing. Before confirmation, `verification=not_started`.
After confirmation, even `status=completed` leaves `verification=pending` until the Host
[checks the landed project](../journeys/drive-development-to-integration.md).
Read the cleanup notices even on exit zero.

| Result | Next action |
| --- | --- |
| `INTEGRATION_AUTHORITY_REQUIRED`, `INTEGRATION_REQUEST_STALE`, `INTEGRATION_TARGET_MOVED` | Prepare the current scope again and renew authority for it. |
| `INTEGRATION_GENERATED_SEEDED` | After synchronizing dependencies and assets, regenerate the listed files with `uv run devkit generated regen <ids>` and commit them before final checks. |
| `INTEGRATION_CLEANUP_INCOMPLETE` | Inspect `uv run devkit worktree status` and the target. For an already merged, marked worktree, run `uv run devkit worktree finish dev-login`. If only an extension failed, run its specific recovery command. |

If a remote result is uncertain, inspect the PR and remote ref before another write. Keep local recovery
information until remote cleanup is confirmed. Prepare only the remaining work to avoid a second merge.

## Sources

- [CAP-INT-mcp-services](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/capabilities/integration/CAP-INT-mcp-services.md)
- [CAP-DLV-project-policy](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/capabilities/delivery/CAP-DLV-project-policy.md)
- [CAP-DLV-delivery-workflows](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/capabilities/delivery/CAP-DLV-delivery-workflows.md)
- [CAP-WT-task-worktrees](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/capabilities/worktree/CAP-WT-task-worktrees.md)
