---
sources:
  ARCH-08-1-agent-output: 2b2baaab9067f27b211e688778862e6e8e6dd458
  CAP-COLL-work-scope-registry: 0c8ad9d651d84e1c14b5e890f5427f9450d5402c
  CAP-DIST-agent-projections: 591fd14e568db7d3fb5e7ec4dea53fa07d52f25d
  CAP-DIST-context-and-playbooks: f520c7d7b2aca8a87deddddac3076cbb4ac8e217
  CAP-DIST-essential-bundle: fa322ab17b927532e67165f6cbdedd4ee0038b6f
  CAP-DIST-global-scope: 99148b80a4359540e2717da49699bd373152493c
  CAP-DIST-manifest-spec: e1b9b3ec6902befe65f9768fa5cf7b0618deec67
  CAP-DIST-sync-and-transactions: 8d3dcc27372c84a5957c48e4449a7bc1e0e15931
  CAP-DIST-workspace-ownership: 0c6798099c9efc13c7177ad8e68175abec151dec
  CAP-DLV-adaptive-development: 6ea997298493339e10854c4083cc7bac51830c2f
  CAP-DLV-adaptive-kernel: a167fa7113dfb365b26f6693cbe6d773279a2871
  CAP-DLV-backlog-and-milestones: 825857a178f18687f9de0b75a098a7611e42f7a8
  CAP-DLV-delivery-workflows: 49e557377a0aff8ba29a9c83a2534cbc0c1dc67d
  CAP-DLV-project-policy: e5492926f23dd543a038e9c30bccae3d6e666a9c
  CAP-DLV-proposal-planning: d9918d4f58363bf459667fe594de1669cf01139d
  CAP-DLV-spec-bundles: bd5de3d10c15cf096451e338712ab62ebfe49d5f
  CAP-DLV-workflow-envelopes: ed392f96b1a03c4d80bf4892a2f4c8a8e024759b
  CAP-DLV-workflow-orchestration: 0d17deb3f82453a4032f7ce02d1bdac6e68048f9
  CAP-DOCS-contract-evidence: 5a954f19cead709e569a7a2ff65ecdfa63152529
  CAP-DOCS-document-model: 8f3d59e91f4078c12a29059da83f0398d16ddf41
  CAP-GATE-commit-gates: 6dcf25e2cbd00c5f24cee377edf6fc5f627b70bf
  CAP-GOV-rules-engine: 2857691e86c95133c42787f13a37e97c7b139c60
  CAP-HARN-agent-guidance: 3452c085bf2520803ece39b59d882837513ff294
  CAP-INT-mcp-services: 44f0843cee5cf6b14f2af083b7f233643e230310
  CAP-WT-task-worktrees: 81b3708b63b131ece97b7a43189300a8d709ea34
title: Concepts
---

# Concepts

<!-- handbook:provenance -->
> Snapshot of devkit `v0.3.0` at source commit `16248adfb316`, generated 2026-12-24. The Living Spec under `docs/` prevails on any conflict; this page is not updated between refreshes.
<!-- /handbook:provenance -->

Follow a change from the first instruction an agent reads to the last check after integration.
For a specific task, use the [journey index](README.md#journeys). For short definitions, see the [glossary](glossary.md).

## What a project shares

A **bundle** groups assets such as instructions, skills and rules in a `bundle.toml` manifest. A **preset** selects
a subset. A wheel can supply bundles to many projects, and a repository can also define its own bundles.
Run `uv run devkit status --bundles` to see what is available and which presets the project selects.
For example, the default `essential:subagents` provides five generic roles and guidance on choosing a collaboration pattern. The optional `essential:skills`
provides user-invoked skills such as `code-sweep`. To select both, use `essential:all`.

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
| `proposal` | The direction still needs a decision. | `docs/proposals/PROP-<slug>/`, where Planning records the options and the chosen direction. |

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

- [ARCH-08-1-agent-output](https://github.com/mjkimR/devkit/blob/v0.3.0/docs/architecture/ARCH-08-1-agent-output.md)
- [CAP-COLL-work-scope-registry](https://github.com/mjkimR/devkit/blob/v0.3.0/docs/capabilities/collaboration/CAP-COLL-work-scope-registry.md)
- [CAP-DIST-agent-projections](https://github.com/mjkimR/devkit/blob/v0.3.0/docs/capabilities/distribution/CAP-DIST-agent-projections.md)
- [CAP-DIST-context-and-playbooks](https://github.com/mjkimR/devkit/blob/v0.3.0/docs/capabilities/distribution/CAP-DIST-context-and-playbooks.md)
- [CAP-DIST-essential-bundle](https://github.com/mjkimR/devkit/blob/v0.3.0/docs/capabilities/distribution/CAP-DIST-essential-bundle.md)
- [CAP-DIST-global-scope](https://github.com/mjkimR/devkit/blob/v0.3.0/docs/capabilities/distribution/CAP-DIST-global-scope.md)
- [CAP-DIST-manifest-spec](https://github.com/mjkimR/devkit/blob/v0.3.0/docs/capabilities/distribution/CAP-DIST-manifest-spec.md)
- [CAP-DIST-sync-and-transactions](https://github.com/mjkimR/devkit/blob/v0.3.0/docs/capabilities/distribution/CAP-DIST-sync-and-transactions.md)
- [CAP-DIST-workspace-ownership](https://github.com/mjkimR/devkit/blob/v0.3.0/docs/capabilities/distribution/CAP-DIST-workspace-ownership.md)
- [CAP-DLV-adaptive-development](https://github.com/mjkimR/devkit/blob/v0.3.0/docs/capabilities/delivery/CAP-DLV-adaptive-development.md)
- [CAP-DLV-adaptive-kernel](https://github.com/mjkimR/devkit/blob/v0.3.0/docs/capabilities/delivery/CAP-DLV-adaptive-kernel.md)
- [CAP-DLV-backlog-and-milestones](https://github.com/mjkimR/devkit/blob/v0.3.0/docs/capabilities/delivery/CAP-DLV-backlog-and-milestones.md)
- [CAP-DLV-delivery-workflows](https://github.com/mjkimR/devkit/blob/v0.3.0/docs/capabilities/delivery/CAP-DLV-delivery-workflows.md)
- [CAP-DLV-project-policy](https://github.com/mjkimR/devkit/blob/v0.3.0/docs/capabilities/delivery/CAP-DLV-project-policy.md)
- [CAP-DLV-proposal-planning](https://github.com/mjkimR/devkit/blob/v0.3.0/docs/capabilities/delivery/CAP-DLV-proposal-planning.md)
- [CAP-DLV-spec-bundles](https://github.com/mjkimR/devkit/blob/v0.3.0/docs/capabilities/delivery/CAP-DLV-spec-bundles.md)
- [CAP-DLV-workflow-envelopes](https://github.com/mjkimR/devkit/blob/v0.3.0/docs/capabilities/delivery/CAP-DLV-workflow-envelopes.md)
- [CAP-DLV-workflow-orchestration](https://github.com/mjkimR/devkit/blob/v0.3.0/docs/capabilities/delivery/CAP-DLV-workflow-orchestration.md)
- [CAP-DOCS-contract-evidence](https://github.com/mjkimR/devkit/blob/v0.3.0/docs/capabilities/documents/CAP-DOCS-contract-evidence.md)
- [CAP-DOCS-document-model](https://github.com/mjkimR/devkit/blob/v0.3.0/docs/capabilities/documents/CAP-DOCS-document-model.md)
- [CAP-GATE-commit-gates](https://github.com/mjkimR/devkit/blob/v0.3.0/docs/capabilities/gate/CAP-GATE-commit-gates.md)
- [CAP-GOV-rules-engine](https://github.com/mjkimR/devkit/blob/v0.3.0/docs/capabilities/governance/CAP-GOV-rules-engine.md)
- [CAP-HARN-agent-guidance](https://github.com/mjkimR/devkit/blob/v0.3.0/docs/capabilities/harness/CAP-HARN-agent-guidance.md)
- [CAP-INT-mcp-services](https://github.com/mjkimR/devkit/blob/v0.3.0/docs/capabilities/integration/CAP-INT-mcp-services.md)
- [CAP-WT-task-worktrees](https://github.com/mjkimR/devkit/blob/v0.3.0/docs/capabilities/worktree/CAP-WT-task-worktrees.md)
