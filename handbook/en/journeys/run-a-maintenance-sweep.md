---
sources:
  CAP-DIST-essential-bundle: 7785558350dfb03727d2c084c7115ef5155afebc
  CAP-DLV-maintenance-sweep: 173b84b70c9b9e5eba2dcd53a5745da91d977355
  UC-run-a-maintenance-sweep: 20790c67c516266cdd03f16828da574c5d03228f
title: Run a maintenance sweep
---

# Run a maintenance sweep

<!-- handbook:provenance -->
> Snapshot of devkit `v0.2.0` at source commit `a1fea1ae8816`, generated 2026-12-12. The Living Spec under `docs/` prevails on any conflict; this page is not updated between refreshes.
<!-- /handbook:provenance -->

[Handbook](../README.md)

Before a release, you might want to know which CLI options still have callers or why tests take longer.
Invoke `/code-sweep` and name the areas and paths to examine. The optional `essential:skills` preset supplies
this skill. If a user-global copy has the same name, check which one your agent loads.

## Set the scope

Choose any combination of MCP tools, CLI commands, code cleanup, performance, tests, documentation drift,
compression and splitting. For a test review, include any limits on resources or acceptable delays in detecting
failures. The agent records the starting revision, local changes and baseline results. It checks each candidate
at the cited location and drops claims without evidence or a concrete cost.

## Decide in one round

Review `P1` findings first, then `P2`. For each item, choose a change that preserves behavior, a behavior change
or fix, a contract change, deferral or keeping the current behavior. For example, removing a command changes its
contract. If there is no usage data, removal needs separate confirmation.

The only file the sweep writes is a local Markdown report. Look in the project's materials directory or the path
you supplied. Its outcome is `decided`, `partially decided` or `stopped at decision round`. Unanswered items stay
pending. Recheck any finding whose cited path changed during the sweep. You decide separately how to carry out
the agreed changes.

## Sources

- [UC-run-a-maintenance-sweep](https://github.com/mjkimR/devkit/blob/v0.2.0/docs/usecases/governance/UC-run-a-maintenance-sweep.md)
- [CAP-DLV-maintenance-sweep](https://github.com/mjkimR/devkit/blob/v0.2.0/docs/capabilities/delivery/CAP-DLV-maintenance-sweep.md)
- [CAP-DIST-essential-bundle](https://github.com/mjkimR/devkit/blob/v0.2.0/docs/capabilities/distribution/CAP-DIST-essential-bundle.md)
