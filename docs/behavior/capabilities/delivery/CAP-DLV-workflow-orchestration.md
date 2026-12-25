---
id: CAP-DLV-workflow-orchestration
title: "Delivery Workflow Orchestration"
summary: "Multi-stage delivery procedures declared as data, unit bindings, and activity tracking."
area: delivery
status: active
created_at: 2026-10-17
---

# [CAP-DLV-workflow-orchestration] Agent Workflow Engine: Architecture Overview

**Package**: `devkit_agt.features.workflow` (`devkit workflow` CLI). Commands, exit codes, error codes and output: `CAP-DLV-cli-and-output`.
**Related**: `CAP-DLV-workflow-definitions`, `CAP-GOV-rules-engine`, `CAP-DIST-context-and-playbooks`.

## 1. Delivery Model

A multi-stage delivery procedure (for example `sdd-spec-feature`: `intent`, `specify`, `build-verify`, `review-refine`, `living-spec-draft`, `collect-feedback`, `final-change-report`, `integration-approval`, `integrate`, `merge`) must be followed the same way by every coding agent a repository uses. `devkit` keeps the procedure as data, computes the stage with a CLI and leaves skills as thin entry points: stages, exit conditions and gates are declared in a workflow definition, and the CLI evaluates them against the files of a work unit and prints the current stage, what is unmet and what to do next. Procedure written into skill prose leaves stage detection to each host, cannot detect a changed procedure on in-flight work, and holds gates only as well as the host follows long instructions. One per-agent entry skill remains necessary, because no host invokes a CLI on its own.

1. **Procedure is data.** A workflow is a Markdown file whose frontmatter declares `stages[]`. The body carries prose gate rules; the engine MUST NOT parse it.
2. **The CLI decides the stage.** `devkit workflow next` evaluates every stage's exit checks in order and reports the first unmet stage. Agents SHOULD treat `[STAGE]` as the diagnosed stage rather than re-deriving it.
3. **Gates are enforced by policy, not prose.** Under `ask` a gated stage MUST pass only with a recorded approval or an explicit `--given <gate>` for one run. The project lowers a gate in configuration and SHOULD NOT edit the workflow to lower a gate.
4. **Bindings follow current definitions.** A work unit records its workflow ID; `next` MUST evaluate the current definition, so changed stages and checks apply without rebinding.
5. **Layout is a template.** Where work units live and how their directories are named is a configured path template; the engine assumes only "a directory containing an anchor file".
6. **Agent-neutral.** Definitions, CLI output and entry skills MUST be identical bytes for every host. Only subagent role projection and each host's native skill invocation setting differ per host, and `devkit_dist.features.distribution` owns both.

The engine is a library with a thin CLI on top and uses `devkit_core`, distribution project support, `devkit.advisory` and `devkit_agt.features.rules`; the module map is in [the reference](../../../reference/development/reference/workflow.md#structure).

A proposal definition uses `docs/work/proposals` for creation and listing.
Apply `CAP-DOCS-docs-bundle#conflicting-writes` before creating a proposal. Other templates keep their
declared directories.

## 2. Work Units and Layout

A **work unit** is one directory holding the artifacts of one piece of work: the anchor file, optional `tasks.md`, review envelopes under `envelopes/`, decision records under `decisions/`, and whatever else the bound workflow names in `artifacts`. One path template in the project configuration both creates a unit directory from a slug and a date and discovers existing ones:

```toml
# .devkit/config.toml
[workflow]
work_dir = ".devkit/transient/work"   # root of all work units, workspace-relative
unit_path = "{slug}"                  # directory of one unit under work_dir
anchor = "task.md"                    # file that identifies a unit and carries its binding
definitions_dir = ".devkit/workflows" # where workflow definition files live
default = "direct-delivery"           # workflow id used by `new` when --workflow is omitted, and for unbound units
```

- `unit_path` is a Python `str.format` template with the placeholders `{slug}` and `{date}`; `{date}` accepts a `strftime` spec such as `{date:%Y%m%d}`, and a `/` inside the spec (`{date:%Y/%m}`) creates directory levels. `unit_path` MUST contain `{slug}`. Absolute paths, `..` and backslashes MUST be rejected, also when a `{date}` spec would render them (`{date:/abs/%Y}`); `new` MUST refuse a unit directory that resolves outside `work_dir` through a symbolic link (`LAYOUT_INVALID`).
- Discovery replaces each placeholder with `*` (one per directory level it renders), globs under `work_dir` and keeps directories that contain the anchor file. The engine MUST NOT parse anything back out of a path; identity lives in the anchor's frontmatter.
- The layout of devkit-development's `sdd-spec-*` definitions, for example, is `work_dir = "specs"`, `unit_path = "{date:%Y-%m}/{date:%Y%m%d}-{slug}"`, `anchor = "spec.md"`.
- The default `work_dir` is under `.devkit/transient/`, which consumer repositories SHOULD ignore in Git. WHERE review envelopes and approval evidence must travel with pull requests and across machines, the project SHOULD choose a tracked path.

`TemplateLayout` (`new_unit`, `discover`) is the only layout; plugin layouts are not supported.

### Per-Definition Layout

A workflow definition may override any of `work_dir`, `unit_path` and `anchor` in its frontmatter `layout` mapping, so the units of different workflows (proposal bundles under `docs/work/proposals/`, spec bundles under `specs/`) live in different places and are identified by different anchor files:

```yaml
# .devkit/workflows/plan-proposal.md
layout:
  work_dir: docs/work/proposals
  unit_path: "{slug}"
  anchor: proposal.md
```

The complete path from `work_dir` and `unit_path` determines where the proposal lives.
In a project or package docs root, `list` skips units under the previous `proposals/` path.
Direct access to such a unit reports the manual move to `work/proposals/`.
Writes under `work/proposals/` require the root check in `CAP-DOCS-docs-bundle#conflicting-writes`.

- `new --workflow plan-proposal` creates the unit under the definition's layout and writes its anchor; `[UNIT: ...]` names the anchor.
- `list` discovers units under every distinct layout in use (the project default plus each discovered definition's) and prints the anchor per row.
- `next` (also `next --view requests`), `bind`, `handoff`, `answer`, `return`, `show --unit` and `envelope` take a unit directory. With `bind --workflow`, that definition's anchor MUST exist there. Without it, the engine looks for the project anchor and then every anchor a discovered definition declares: exactly one MUST be present. None is `UNIT_NOT_FOUND`; more than one is `ANCHOR_AMBIGUOUS`, resolved by passing `--anchor FILE` (every command above except `envelope check`, which only needs some anchor to be present). The binding (or the configured default) then selects the workflow, whose anchor MUST be the file that was found; otherwise `ANCHOR_MISMATCH` names both, and its fix is renaming the anchor or `bind --workflow <id>` with a workflow whose anchor is the found file.
- Aliases such as `anchor-exists` resolve against the definition's own anchor, in validation and in evaluation. Layout changes apply on the next evaluation.
- `handoff` MUST refuse a candidate whose anchor differs from the unit's (`HANDOFF_LAYOUT_MISMATCH`). Moving a unit into another layout and renaming its anchor is the caller's job (a methodology layer such as devkit-development's `devkit spec proposal handoff`); `bind --workflow <id>` then records the new binding.

### The Anchor File

The anchor is Markdown with YAML frontmatter. `devkit workflow new` writes:

```markdown
---
id: <slug>
status: planned
created: 2026-10-12
workflow: direct-delivery
---
# <slug>
```

`status` is read by frontmatter checks and reported by `next`. `workflow` is the binding (`CAP-DLV-workflow-definitions`).

## 3. Approval Gates

A stage declares `human_gate: true` (gate named after the stage id) or `human_gate: "<gate>"` (a shared gate name such as `direction` or `integration`). Each gate is governed by project policy:

```toml
[workflow.approvals]
integration = "auto"
```

| Policy | Behavior in `next` |
| --- | --- |
| `ask` (default) | The gate is an implicit human check, asked once the stage's own exit checks hold. The stage then stays current with `[WAITING: human gate:<gate>]` and an `approve` request until the approval is recorded (or `next --given <gate>` asserts it for one run). |
| `auto` | The gate is satisfied by policy. The stage passes once its other exit checks hold; while it is current, `[GATE: <gate> policy=auto satisfied=yes source=policy]` makes the delegation visible. |
| `off` | The stage is skipped and reported as `[SKIPPED: <id> reason=approvals.<gate>=off]`. |

Under `ask` the answer is a decision record under `<unit>/decisions/`, written by `devkit workflow answer` or by a host UI; `--given` is an assertion for the current invocation and is not stored. A definition may mark a gate `answer: given` (`CAP-DLV-workflow-definitions`): its approval is passed as `--given <gate>`, the executor SHOULD NOT record it, and its request says so (`answer=given`). The CLI MUST NOT infer approval from conversation. An approval belongs to the workflow segment and the stage it was given in (a gate shared by two stages is asked in each), and a `return` to an earlier stage voids the approvals of that stage and later ones (`CAP-DLV-human-interaction`). Raising or lowering a gate is a change to this table only; the workflow definition does not change, except that a definition may narrow the policies a gate accepts (`gates.<gate>.policies`, `CAP-DLV-workflow-definitions`). A configured policy outside that list MUST be refused before evaluation (`WORKFLOW_GATE_POLICY`) by `next` (also `next --view requests`), `answer`, `return` and `handoff`, so configuration never passes or skips such a gate.

### Stage Policy

A stage, gated or not, can be switched off by the project by stage id:

```toml
[workflow.stages]
collect-feedback = "off"   # on (default) | off
```

The stage policy MUST be applied before any check or gate is evaluated, so `stages.<id>=off` wins over `approvals.<gate>`. `next` reports `[SKIPPED: <id> reason=stages.<id>=off]`, and a skipped stage MUST NOT block completion or handoff. Stage ids match `[a-z][a-z0-9-]*` and are shared across definitions, so an id that no selected workflow uses MUST be accepted. `show` marks the affected stages with `[SKIPPED: <id> reason=stages.<id>=off]` and lists them under `stages_off` in JSON.

### The `handoff` Gate

Workflows are segments: a definition's `next` list names the workflows that may continue a completed unit (`CAP-DLV-workflow-definitions`). The reserved gate name `handoff` governs who picks:

| Policy | Behavior |
| --- | --- |
| `ask` (default) | `next` lists every candidate with its eligibility and recommendation, emits a `choose` request (`id=handoff`) and reports `[WAITING: human handoff]`. The person's choice is recorded with `answer --request handoff --action accept --value <id>`, or passed as `handoff --workflow <id>`, which records the same decision; the choice must be an eligible candidate. |
| `auto` | The first candidate whose `when` checks all hold is `chosen=`; `handoff --unit DIR` rebinds to it without a choice. With no eligible candidate the engine waits for a person, and `handoff` without `--workflow` fails with `HANDOFF_UNDECIDED`. |
| `off` | No handoff is offered; the unit is finished when its workflow completes. |

`handoff` records the finished segment in the anchor's `workflow_history` and binds the unit to the chosen workflow, whose stages are then evaluated from the start against the same unit directory. Decision records and envelopes of finished segments MUST NOT count again.

## 4. Integration with the Rule Engine and Distribution

- **Lint check.** `lint-clean` runs `devkit_agt.features.rules` in the `linter` phase on the files of the work unit through `run_project_rules` (the entry point of `devkit rules check`), honoring the project's `[rules]` policy (phase and severity overrides, typed settings, `exclude`) and the rules `devkit sync` recorded in the installation receipt. Violations are reported in the check detail; a rule execution or loading error MUST fail the command.
- **Definitions as assets.** A bundle declares `kind = "workflow"` assets (one Markdown definition each); `devkit sync` places them under `.devkit/managed/<bundle>/` and records them in the receipt under `entrypoints`. Definitions are discovered from the project's `definitions_dir` and from every workflow asset in `.devkit/installation.json`; a project definition with the same `id` MUST shadow the synchronized one, so a repository adapts a distributed workflow without editing managed files. A recorded definition missing from disk is `WORKFLOW_ASSET_MISSING` (run `devkit sync`); a malformed receipt is `RECEIPT_INVALID`.
- **Entry skill.** WHEN at least one workflow asset is synchronized, `devkit sync` MUST generate the shared `devkit-workflow` skill and project it into every selected agent's skill directory, as it does `devkit-playbook`. The skill tells the agent to run `devkit workflow next --unit <dir>`, treat `[STAGE]` as the diagnosed stage, open the skill named by `[NEXT_SKILL]`, record an approval with `devkit workflow answer` only after the user's explicit answer, take a `[RETURNS]` path with `devkit workflow return`, and on `[HANDOFF]` present the candidates and run `handoff` only after the user's choice (immediately under `policy=auto`). It is identical for every host; Codex gets `allow_implicit_invocation: true`. Repositories that use no workflow MUST NOT receive the skill.
- **Subagent roles.** A stage `role` other than `developer` or `-` MUST be in the project's role vocabulary: the receipt's `kind = "subagent"` assets (asset id, plus the `role` a managed contract declares), receipt `document` files under `.devkit/managed/<bundle>/roles/` (or their override) whose frontmatter declares `role` and `subagent`, and the project's `[workflow] roles_dir` (`<role>.md`, shadowing the receipt). A role file wins over a `subagent` asset of the same name. A role name shipped as a role file by two selected bundles (`ROLE_FILE_CONFLICT`), or a role file whose `subagent` names no receipt `subagent` asset and no full `roles_dir` contract (`ROLE_SUBAGENT_UNKNOWN`), fails validation. A `roles_dir` file is a full contract spawned under its own name unless it declares `subagent:`, which makes it an overlay. A bundle ships a role as native files per agent or as one host-neutral contract that `devkit sync` renders for each selected agent (`CAP-DIST-agent-projections`). `validate`, `show`, `next` and `bind` report `unknown role '<role>' (no subagent contract found)` for a role outside it. `[DELEGATE: role=<role> isolation=<level> contract=<path>]` cites the managed or overridden contract, else the first projected file; for a role file it cites the role file as `contract` and adds `subagent=<name>` with the generic subagent. With neither a receipt nor `roles_dir`, roles are not checked and `validate` returns a `WORKFLOW_ROLES_UNCHECKED` notice (`roles_checked: false`), so definitions can be authored before any bundle is synced. Tests: `packages/devkit-agt/tests/integration/features/workflow/test_parity.py`.

## 5. Relationship to devkit-development

devkit-development, the paired methodology layer, embeds the engine through the library (`Workspace`, `evaluate_unit`, the structured `UnitEvaluation`) rather than parsing CLI output. Proposal relocation (moving a bundle from `docs/work/proposals/` to `specs/` with link rewriting), the scope registry and the feedback counter are devkit-development methodology and stay out of the engine, which provides the layout, binding, role and skip primitives such a layer needs. The task worktree lifecycle is generic and lives in `devkit_agt.features.worktree` (`CAP-WT-task-worktrees`); which routes use a worktree stays devkit-development's.

1. **Anchor eligibility**: WHEN a methodology excludes an anchor, the engine MUST refuse selection and mutation before writes, including explicit binding, defaults and handoff. Check the selected path, each file link through its resolved directory and identities shared with protected anchors there. Recheck at handoff application. Independent custom anchors retain their existing behavior, including missing and ambiguous anchor diagnostics.
