---
sources:
  CAP-DIST-essential-bundle: ff550d8e6e51e5669dfb64f347f1254a2933faff
  CAP-DLV-maintenance-sweep: 5579dc488954595babc46c4fc3a920407af1fe38
  UC-run-a-maintenance-sweep: 15b6545973d7b36b511fa1d35046349a3a34a90b
title: Run a maintenance sweep
---

# Run a maintenance sweep

<!-- handbook:provenance -->
> Snapshot of devkit `v0.2.2` at source commit `6e07a1b3a50a`, generated 2026-12-22. The Living Spec under `docs/` prevails on any conflict; this page is not updated between refreshes.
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

Before asking for decisions, the agent compares the work done with each selected checklist.
If you leave a test command unanswered, the report marks it `not_run` and records a coverage gap.
Even a `decided` report can have gaps.

## Decide in one round

Review `P1` findings first, then `P2`. For each item, choose a change that preserves behavior, a behavior change
or fix, a contract change, deferral or keeping the current behavior. For example, removing a command changes its
contract. If there is no usage data, removal needs separate confirmation.

The decision round gives only the count of minor findings (`P3`). The report lists each one with its area,
location, observation and smallest fix. These items need no decision and do not count as pending.

The only file the sweep writes in the repository is a local Markdown report. Look in the project's materials directory or the path
you supplied. Its outcome is `decided`, `partially decided` or `stopped at decision round`. Unanswered items stay
pending. Recheck any finding whose cited path changed during the sweep. You decide separately how to carry out
the agreed changes.

## Sources

- [UC-run-a-maintenance-sweep](https://github.com/mjkimR/devkit/blob/v0.2.2/docs/usecases/governance/UC-run-a-maintenance-sweep.md)
- [CAP-DLV-maintenance-sweep](https://github.com/mjkimR/devkit/blob/v0.2.2/docs/capabilities/delivery/CAP-DLV-maintenance-sweep.md)
- [CAP-DIST-essential-bundle](https://github.com/mjkimR/devkit/blob/v0.2.2/docs/capabilities/distribution/CAP-DIST-essential-bundle.md)
