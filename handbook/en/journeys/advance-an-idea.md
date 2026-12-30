---
sources:
  CAP-DIST-sync-and-transactions: e195a9f7167374fd324338950aa90af2dbe2df41
  CAP-DLV-adaptive-development: 85fd8614744e2c3d762d8f3ec65aa41e113f0016
  CAP-DLV-adaptive-kernel: 4f932d53e520fe8fe34cad21510a214f0e7fb7ae
  CAP-HARN-agent-guidance: 0a59d0863f541e23c71a093754abfad8e925f715
  UC-advance-an-idea: 2e17fbcac8bbe3e867799eb5b2b837a3506bd247
title: Advance an idea
---

# Advance an idea

<!-- handbook:provenance -->
> Snapshot of devkit `v0.4.0` at source commit `dcbf48eec3e8`, generated 2026-12-30. The Living Spec under `docs/` prevails on any conflict; this page is not updated between refreshes.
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
easier to find, the Host reads the project’s active Steering before defining success or choosing an experiment.
Agree on the success criteria, permitted changes and effort limit. If observation leaves
a choice open, the Host preserves the verified version and tries the least costly test that could settle it.

Compare alternatives on the same inputs, environment and checks. For a close or consequential result,
ask someone other than the author to reproduce it. Keep the strongest verified version. On a tie or
an inconclusive comparison, keep the existing version if it still qualifies.
The Host checks the retained version through representative use and reports any gaps.

If evidence challenges an assumption, or you ask what depends on it, the Host reports the current choices explicitly
linked to that assumption. It names the sources it checked and any unresolved references, and lists possible matches
separately. The review itself changes no decision, record or work status.

## Check the work

The Host can work alone or delegate. Ask for `with lead` to give each independent task a lead.
Writers sharing a worktree edit separate files. Once they finish, one person or agent commits the combined work.
The Host checks actual changes against the assignment and can use a boundary snapshot for comparison.

Before landing, run the checks the project and its extensions require, including applicable task and batch checks.
The Host chooses additional probes and reviews based on risk.
`uv run devkit adaptive plan --tier batch --base <commit>` lists the checks, document targets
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

- [UC-advance-an-idea](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/usecases/delivery/UC-advance-an-idea.md)
- [CAP-DLV-adaptive-development](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/capabilities/delivery/CAP-DLV-adaptive-development.md)
- [CAP-DLV-adaptive-kernel](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/capabilities/delivery/CAP-DLV-adaptive-kernel.md)
- [CAP-HARN-agent-guidance](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/capabilities/harness/CAP-HARN-agent-guidance.md)
- [CAP-DIST-sync-and-transactions](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/capabilities/distribution/CAP-DIST-sync-and-transactions.md)
