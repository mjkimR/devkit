---
sources:
  CAP-DIST-sync-and-transactions: 35839dbb52be9ee0c4bf288b46c7669f2cfbd5cd
  CAP-DLV-adaptive-development: 679286604a1da860ca389dfc544d262609c0e042
  CAP-DLV-adaptive-kernel: 0628f0493714132bebb3a1721d72546c41275a33
  CAP-HARN-agent-guidance: 8d921bfabf5bbce0c87e5cc36ea1204d47b43c3b
  UC-advance-an-idea: de8f18715540914daca309420156c3761f7eabce
title: Advance an idea
---

# Advance an idea

<!-- handbook:provenance -->
> Snapshot of devkit `v0.2.2` at source commit `51ea5f162788`, generated 2026-12-22. The Living Spec under `docs/` prevails on any conflict; this page is not updated between refreshes.
<!-- /handbook:provenance -->

[Handbook](../README.md)

Use `/adaptive-dev` to answer a product question, try a bounded change or verify a representative task.
For example, ask the agent to check whether a first-time visitor can save a draft and find it after reopening the app.
Adaptive development can remain the project's development approach for the life of the product.

## Before you start

Install `devkit-adaptive` and select the bundle with `uv run devkit add adaptive-dev`.
Use `/adaptive-dev` for one new request even if the project defaults to `sdd`.
To make adaptive development the default for ordinary requests, set this in `.devkit/config.toml`.

```toml
[development]
approach = "adaptive-dev"
```

Check `configuration.development.approach` in `uv run devkit config show`. Selecting the bundle alone leaves
the default unchanged. If the setting is invalid, the Host stops before product work.
An existing [SDD task](route-development-intent.md) continues under SDD.

## Set the goal and limits

1. Tell the Host what you want to learn or resume. It checks the implementation, run instructions and
   `.devkit/adaptive-dev.md`. It resolves project extensions with `uv run devkit adaptive extensions show`,
   reads the required documents and follows the routes that apply.
2. If the context looks stale, the Host runs `uv run devkit adaptive context check` and
   `uv run devkit adaptive boundary list`. An outstanding boundary signals interrupted work.
   The Host checks current files before relying on a recorded result.
3. The Host asks for a product decision only when it changes the next action. It then runs the agreed experiment,
   implements the change or checks the representative flow. Missing evidence stays unverified.

## Compare trials

For a specific action, the Host performs it and runs the usual checks. For an outcome such as making drafts
easier to find, agree on the success criteria, permitted changes and effort limit. If observation leaves
a choice open, the Host preserves the verified version and tries the least costly test that could settle it.

For one trial, the Host compares the result directly with the baseline under the same conditions.
For competing trials, an independent reviewer reproduces the baseline and each finalist on the same inputs,
even when the trials ran in sequence. A tie or inconclusive evidence favors the eligible existing version.
The Host checks the retained version through representative use and reports any gaps.

## Check the work

The Host can use a planner, clarifier, implementer, reviewer or documenter. Each role reports to the Host.
Concurrent writers work in separate worktrees. The Host records each delegation with a boundary snapshot,
then checks the returned changes and runs the task tier for each writing task. An out-of-scope change
requires investigation before the Host can accept the result.

Before landing, the Host runs the batch tier on the combined result, including full verification, review and
document checks. `uv run devkit adaptive plan --tier batch --base <commit>` lists the checks, document targets
and uncovered paths. The Host runs the checks separately. See [Extend adaptive development](extend-adaptive-development.md)
for project-specific checks and roles.

For a goal too large to review in one batch, the Host uses a batch sequence. Each batch passes its checks
and lands before the Host plans the next one. The final review checks the combined result against the
original goal. On resume, the Host compares the sequence pointer in `In flight` with Git to see what landed.

## Resume later

Only the Host updates the adaptive-dev current context in `.devkit/adaptive-dev.md`.
The `Source:` line identifies the last work commit it describes. Use `Documents` to find the relevant records
or see which items remain `undocumented`. After an interruption, start with `In flight` for the failed checks,
active assignments and recovery action. The file also records the goal, decisions, verification and next useful action.

[Adopting SDD](adopt-sdd-from-adaptive-development.md) requires your explicit choice.

## Sources

- [UC-advance-an-idea](https://github.com/mjkimR/devkit/blob/v0.2.2/docs/usecases/delivery/UC-advance-an-idea.md)
- [CAP-DLV-adaptive-development](https://github.com/mjkimR/devkit/blob/v0.2.2/docs/capabilities/delivery/CAP-DLV-adaptive-development.md)
- [CAP-DLV-adaptive-kernel](https://github.com/mjkimR/devkit/blob/v0.2.2/docs/capabilities/delivery/CAP-DLV-adaptive-kernel.md)
- [CAP-HARN-agent-guidance](https://github.com/mjkimR/devkit/blob/v0.2.2/docs/capabilities/harness/CAP-HARN-agent-guidance.md)
- [CAP-DIST-sync-and-transactions](https://github.com/mjkimR/devkit/blob/v0.2.2/docs/capabilities/distribution/CAP-DIST-sync-and-transactions.md)
