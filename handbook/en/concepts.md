---
sources:
  ARCH-08-1-agent-output: 35a38a8e1b109cc0767ef01b1f5c0f1af72f7af3
  CAP-COLL-work-scope-registry: 770a9a34e1df5991c3a8440ae65617044dfa52a3
  CAP-DIST-agent-projections: de19c7b0c787e1883ee9a6243e53412ae411206e
  CAP-DIST-context-and-playbooks: 263d2d7fa7518a713932edc64539fbdc843fd5d0
  CAP-DIST-essential-bundle: 66a7fcf77bd2d95f8e02a190aa0a66766f5023a2
  CAP-DIST-global-scope: 538ed69980c9c19c55ffabf9ff7709d346e2da19
  CAP-DIST-manifest-spec: 873a9b9942daa15e7bcc2fdfe146a7b54badc33b
  CAP-DIST-sync-and-transactions: e195a9f7167374fd324338950aa90af2dbe2df41
  CAP-DIST-workspace-ownership: 0c6798099c9efc13c7177ad8e68175abec151dec
  CAP-DLV-adaptive-development: 85fd8614744e2c3d762d8f3ec65aa41e113f0016
  CAP-DLV-adaptive-kernel: 4f932d53e520fe8fe34cad21510a214f0e7fb7ae
  CAP-DLV-backlog-and-milestones: eb8ecaf3e72a33fe57b73f7c3a60e2e1828547a2
  CAP-DLV-delivery-workflows: 24df8421f884de1af1a703ff3cefd0bb1228eff1
  CAP-DLV-project-policy: 9c1376afd7ba1e0e48731c1b3dc36ab5699bc3e9
  CAP-DLV-proposal-planning: 2c9919f9ab7f1c266fd3b16b3cd2671be0104585
  CAP-DLV-spec-bundles: 9de831ec11ad09c78f3423c05b8ae315f23b4860
  CAP-DLV-workflow-envelopes: 4845dc511b192cae5386746433a5e724475f8075
  CAP-DLV-workflow-orchestration: 9d43a87bf751384ae9685ad25c3e82cacaded331
  CAP-DOCS-contract-evidence: b6d362775c5c2d5bd60c230da2c104c266edd839
  CAP-DOCS-document-model: 2256821eb03e9c7fe2173f56835a5c35cd0468ef
  CAP-GATE-commit-gates: ea12b181971a89f6970341371b0af1df2a470f1c
  CAP-GOV-rules-engine: 917e8eb540946fb708f73e9f4b518811683504c6
  CAP-HARN-agent-guidance: 0a59d0863f541e23c71a093754abfad8e925f715
  CAP-INT-mcp-services: 44f0843cee5cf6b14f2af083b7f233643e230310
  CAP-WT-task-worktrees: 2246e03c5b6c0130bc0eb6323a2233b88adae35e
title: Concepts
---

# Concepts

<!-- handbook:provenance -->
> Snapshot of devkit `v0.4.0` at source commit `dcbf48eec3e8`, generated 2026-12-30. The Living Spec under `docs/` prevails on any conflict; this page is not updated between refreshes.
<!-- /handbook:provenance -->

Follow a change from the first instruction an agent reads to the last check after integration.
For a specific task, use the [journey index](README.md#journeys). For short definitions, see the [glossary](glossary.md).

## What a project shares

A **bundle** groups assets such as instructions, skills and rules in a `bundle.toml` manifest. A **preset** selects
a subset. A wheel can supply bundles to many projects, and a repository can also define its own bundles.
Run `uv run devkit status --bundles` to see what is available and which presets the project selects.
For example, the default `essential:subagents` provides five generic roles and guidance on choosing a collaboration pattern. The optional `essential:skills`
provides user-invoked skills such as `kit-code-sweep`. To select both, use `essential:all`.

`uv run devkit sync` deploys the selection. When you review the resulting files, look at who owns each one.

| Location | What to do |
| --- | --- |
| `.devkit/config.toml` | Agree on shared settings here. Keep supported checkout preferences in `.devkit/config.local.toml`. |
| `.devkit/managed/` and host projections such as `.agents/skills/` | Let sync maintain these copies. Customize an upstream asset with `uv run devkit override create <bundle>:<asset>`. |
| `.devkit/installation.json` | Commit this receipt. Run `uv run devkit sync --check` to check for drift. |

For eligible personal assets, the **user-global scope** is separate. Run `devkit status --global` with the global
tool to inspect what is installed under your home directory. See [Distribution](areas/distribution.md).

## How an agent gets instructions

The root `AGENTS.md` points to the guidance the project uses. Where a bundle requires context,
`uv run devkit get-context <bundle>` gives the agent its starting instructions and tells it what to read for the
task. For example, `uv run devkit get-context development` explains how to settle a task’s approach and names the
guidance to read for it.

A **skill** gives the agent an entry point. A **playbook** describes a procedure you can invoke or confirm.
A **subagent** takes a bounded assignment from the main agent, the **Host**, which accepts or rejects the result.

In ordinary text output, look for facts on stdout and advisories on stderr. With `--format json`, the command
includes both in one object. Use the stable code to recognize an issue and the action it gives to decide what to do.
See [CLI output](areas/cli.md) and [Advisories](areas/advisory.md).

## How to read the Living Spec

A use case describes a goal. A capability describes the behavior that supports it. Follow the document ID to
the source with `uv run devkit docs resolve <ID>`. When deciding what you can rely on, check the status.

- A document marked `status: planned` or a **planned rule** marked `[planned]` describes intended behavior.
- A rule marked `[partial]` applies within its stated limit.
- A **contract marker** lets a test name the rule it checks. The **rule status** `linked` tells you a counted test
  names the rule. Check the test result separately before relying on a pass.

See [Documents](areas/documents.md) for lookup, evidence and archived documents.

## Which development approach applies

The `development` bundle supplies both approaches, and the choice belongs to each task. Check
`uv run devkit config show` for the project default, `development.approach`. A new request inherits that default
unless you start it with `/spec` for SDD or `/adaptive-dev` for adaptive development.
For example, in an adaptive project, `/spec add CSV export` selects SDD for the export task alone.
The agent settles the approach once, when the task starts. Follow-ups, retries and delegated work keep it until the
request is complete, even if the project default changes. Both approaches run project and document checks.

### Adaptive development

With `adaptive-dev`, the Host coordinates the work through `/adaptive-dev`. Look in `.devkit/adaptive-dev.md`
for the **adaptive-dev current context**, including the goal, observations and next action. Lasting decisions and
behavior belong in project documents. An [adaptive extension](journeys/extend-adaptive-development.md)
can add domain roles and checks.

The **task tier** checks each returned writing task against its boundaries and applicable checks. At the
**batch tier**, the Host verifies and reviews the combined result before it lands. `uv run devkit adaptive plan --tier batch --paths src/app.py`
lists the applicable batch checks for a change to `src/app.py`. The Host still needs to run them.

When one goal needs several batches, the Host can arrange them in a **batch sequence**. Each batch passes
its checks and lands before the next begins. The final review covers the whole sequence.

### Spec-driven development

With `sdd`, the agent reads `uv run devkit spec policy` and classifies the request.
The task kind identifies a feature or a bugfix. The activity effort sets how thoroughly the agent reviews and
verifies the work. Planning depth determines what you need to settle first.

| Depth | When it fits | Where to look |
| --- | --- | --- |
| `session` | The change fits the existing contract and can be checked in the session. | The conversation and commits. |
| `spec` | The direction is clear and the change needs an explicit plan. | `specs/<YYYY-MM>/<YYYYMMDD>-<slug>/`, where requirements, plan and tasks guide implementation. |
| `proposal` | The direction still needs a decision. | `docs/work/proposals/PROP-<slug>/`, where Planning records the options and the chosen direction. |

A **Unit** is the proposal or spec directory a workflow
operates on. A session has no Unit. For a Unit, `uv run devkit workflow next --unit <dir>` names the current
**stage** and what remains. An **envelope** records evidence such as a review or a worker’s questions. A later
answer has its own record so you can follow the decision.

### Work that waits

Both approaches share one backlog in the repository. When you defer a request, the agent saves it with its rationale
as a **neutral request**, a queued proposal with no approach chosen yet. The backlog also holds SDD draft proposals.
Ask the agent what to work on next, and it considers both along with active or paused adaptive work.
To look yourself, run `uv run devkit docs list proposal spec`.

The approach is settled when someone picks the request up. SDD turns it into a formal draft proposal. Adaptive development
moves it into an **Adaptive workspace**, a `spec.md` under `specs/<YYYY-MM>/<YYYYMMDD>-<slug>/` with a short header and
free-form notes. **Pickup evidence** in `pickup.yaml` connects the work to its original request. Adaptive work that
starts immediately can skip both the queue and the workspace.

## Who decides when work can move forward

In SDD, `plan-accept` settles the proposal’s direction, `proposal-handoff` allows Development to begin and
`dev-integration` governs landing the result. Check the policy at each boundary. With `ask`, the agent waits for
your decision. With `auto`, shared policy authorizes the specified action within its limits.

A **commit gate** checks Git operations independently. For example, the installed `rules-check` gate can block a
commit if the staged snapshot violates a repository rule. Reproduce the check with `uv run devkit rules check --staged`.

## How parallel work reaches the base branch

A **task worktree** isolates an activity branch in a separate checkout. For parallel SDD activities,
`uv run devkit spec scope collect` reports observed overlap. Missing evidence can leave the picture incomplete.
The Host uses the report to schedule work. Inside one spec, a **task wave** groups tasks for joint verification in
the same checkout.

The Host checks the branch before [integration](areas/integration.md). The integration command binds the Git
effects and reports `verification=pending` after a confirmed landing. The Host then synchronizes the landed
runtime and checks the final result. A successful merge alone leaves those checks outstanding.

## Sources

- [ARCH-08-1-agent-output](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/system/architecture/ARCH-08-1-agent-output.md)
- [CAP-COLL-work-scope-registry](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/capabilities/collaboration/CAP-COLL-work-scope-registry.md)
- [CAP-DIST-agent-projections](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/capabilities/distribution/CAP-DIST-agent-projections.md)
- [CAP-DIST-context-and-playbooks](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/capabilities/distribution/CAP-DIST-context-and-playbooks.md)
- [CAP-DIST-essential-bundle](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/capabilities/distribution/CAP-DIST-essential-bundle.md)
- [CAP-DIST-global-scope](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/capabilities/distribution/CAP-DIST-global-scope.md)
- [CAP-DIST-manifest-spec](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/capabilities/distribution/CAP-DIST-manifest-spec.md)
- [CAP-DIST-sync-and-transactions](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/capabilities/distribution/CAP-DIST-sync-and-transactions.md)
- [CAP-DIST-workspace-ownership](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/capabilities/distribution/CAP-DIST-workspace-ownership.md)
- [CAP-DLV-adaptive-development](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/capabilities/delivery/CAP-DLV-adaptive-development.md)
- [CAP-DLV-adaptive-kernel](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/capabilities/delivery/CAP-DLV-adaptive-kernel.md)
- [CAP-DLV-backlog-and-milestones](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/capabilities/delivery/CAP-DLV-backlog-and-milestones.md)
- [CAP-DLV-delivery-workflows](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/capabilities/delivery/CAP-DLV-delivery-workflows.md)
- [CAP-DLV-project-policy](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/capabilities/delivery/CAP-DLV-project-policy.md)
- [CAP-DLV-proposal-planning](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/capabilities/delivery/CAP-DLV-proposal-planning.md)
- [CAP-DLV-spec-bundles](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/capabilities/delivery/CAP-DLV-spec-bundles.md)
- [CAP-DLV-workflow-envelopes](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/capabilities/delivery/CAP-DLV-workflow-envelopes.md)
- [CAP-DLV-workflow-orchestration](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/capabilities/delivery/CAP-DLV-workflow-orchestration.md)
- [CAP-DOCS-contract-evidence](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/capabilities/documents/CAP-DOCS-contract-evidence.md)
- [CAP-DOCS-document-model](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/capabilities/documents/CAP-DOCS-document-model.md)
- [CAP-GATE-commit-gates](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/capabilities/gate/CAP-GATE-commit-gates.md)
- [CAP-GOV-rules-engine](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/capabilities/governance/CAP-GOV-rules-engine.md)
- [CAP-HARN-agent-guidance](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/capabilities/harness/CAP-HARN-agent-guidance.md)
- [CAP-INT-mcp-services](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/capabilities/integration/CAP-INT-mcp-services.md)
- [CAP-WT-task-worktrees](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/capabilities/worktree/CAP-WT-task-worktrees.md)
