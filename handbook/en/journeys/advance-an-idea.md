---
sources:
  CAP-DIST-sync-and-transactions: 8d3dcc27372c84a5957c48e4449a7bc1e0e15931
  CAP-DLV-adaptive-development: 6ea997298493339e10854c4083cc7bac51830c2f
  CAP-DLV-adaptive-kernel: a167fa7113dfb365b26f6693cbe6d773279a2871
  CAP-HARN-agent-guidance: 3452c085bf2520803ece39b59d882837513ff294
  UC-advance-an-idea: 3efad27f6ec65b17626fd5511077ece95aa33b89
title: Advance an idea
---

# Advance an idea

<!-- handbook:provenance -->
> Snapshot of devkit `v0.3.0` at source commit `16248adfb316`, generated 2026-12-24. The Living Spec under `docs/` prevails on any conflict; this page is not updated between refreshes.
<!-- /handbook:provenance -->

[Handbook](../README.md)

Use `/adaptive-dev` to answer a product question, try a bounded change or verify a representative task.
For example, ask the agent to check whether a first-time visitor can save a draft and find it after reopening the app.
Adaptive development can remain the project's development approach for the life of the product.

## Before you start

Install `devkit-development` and select its bundle with `uv run devkit add development`.
If the project already has `devkit-spec` or `devkit-adaptive`, first follow the [upgrade steps](../areas/distribution.md#select-project-bundles).
The bundle supplies both the `/adaptive-dev` and `/spec` entries.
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

If evidence challenges an assumption, or you ask what depends on it, the Host reports the current choices explicitly
linked to that assumption. It names the sources it checked and any unresolved references, and lists possible matches
separately. The review itself changes no decision, record or work status.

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

## Pick up or return queued work

An immediate experiment needs neither a queued request nor a workspace. When you pick up a
[queued request](route-development-intent.md#queue-work-for-later) as adaptive work, the Host publishes an Adaptive
workspace at `specs/<YYYY-MM>/<YYYYMMDD>-<slug>/spec.md` and retires the proposal in the same change.
The `pickup.yaml` file beside it holds the pickup evidence, including the original request, source revision and task.
Use the workspace for notes and choices, or leave its body empty.

You can pause the work and resume the same task later. If you return it to the queue, the Host keeps the attempt as
history and creates one new request for the remaining scope. Picking up that request starts a new task.
Before marking picked-up work complete, the Host records the outcome and its verification in the workspace,
so they remain when the current context is replaced. Inconclusive evidence leaves the work unfinished.

## Resume later

Only the Host updates the adaptive-dev current context in `.devkit/adaptive-dev.md`.
The `Source:` line identifies the last work commit it describes. Use `Documents` to find the relevant records
or see which items remain `undocumented`. After an interruption, start with `In flight` for the failed checks,
active assignments and recovery action. The file also records the goal, decisions, verification and next useful action.

[Adopting SDD](adopt-sdd-from-adaptive-development.md) requires your explicit choice.

## Sources

- [UC-advance-an-idea](https://github.com/mjkimR/devkit/blob/v0.3.0/docs/usecases/delivery/UC-advance-an-idea.md)
- [CAP-DLV-adaptive-development](https://github.com/mjkimR/devkit/blob/v0.3.0/docs/capabilities/delivery/CAP-DLV-adaptive-development.md)
- [CAP-DLV-adaptive-kernel](https://github.com/mjkimR/devkit/blob/v0.3.0/docs/capabilities/delivery/CAP-DLV-adaptive-kernel.md)
- [CAP-HARN-agent-guidance](https://github.com/mjkimR/devkit/blob/v0.3.0/docs/capabilities/harness/CAP-HARN-agent-guidance.md)
- [CAP-DIST-sync-and-transactions](https://github.com/mjkimR/devkit/blob/v0.3.0/docs/capabilities/distribution/CAP-DIST-sync-and-transactions.md)
