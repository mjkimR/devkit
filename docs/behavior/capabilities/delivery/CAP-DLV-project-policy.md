---
id: CAP-DLV-project-policy
title: Project Policy
summary: "Effective SDD approval, stage, Git, routing and feedback policy retains three later decision boundaries, ignores retired intent settings visibly and preserves retained-base lifecycle authority."
area: delivery
status: active
created_at: 2026-10-13
usecases:
  - UC-route-development-intent
  - UC-run-parallel-work-safely
  - UC-drive-development-to-integration
entrypoints:
  - packages/devkit-development/src/devkit_spec/features/policy/services/config.py
  - packages/devkit-development/src/devkit_spec/features/policy/cli/commands.py
  - packages/devkit-agt/src/devkit_agt/features/integration/cli.py
  - packages/devkit-development/src/devkit_spec/bundles/development/bundle/skills/spec-feedback/SKILL.md
---

# [CAP-DLV-project-policy] Project Policy

## 1. Summary

A project decides how delivery runs: which approval gates wait for a person, which stages are switched off, whether
worktrees and pull requests are used when a task needs them or always, and how repository-first feedback is recorded. Policy
devkit already models stays in devkit's tables
(`[workflow.approvals]`, `[workflow.stages]`, `[worktree]`, `[integration]`); devkit-development adds only what is specific to spec-driven
development, under the `[tool.spec]` extension table that devkit passes through unread. Agents read the effective
policy with one command, `devkit spec policy`, before routing, gate and Git decisions. Rationale:
`ADR-document-system`; the Git policy levels: `ADR-worktrees-and-scope`; integration authority and scoped cleanup: `SPEC-hook-driven-integration-cleanup`.

Scope: sdd
Applies: global/intent/human-interaction

## 2. Scope & Boundary

- **In-Scope**: `devkit spec policy` (text and JSON), the `[tool.spec]` table and its validation
  (`devkit_spec.features.policy.services.config.read_spec_config`), the defaults the command reports, and the `[tool.spec]` tables of devkit's
  commented config template (`devkit_spec.features.policy.services.config.template`), and the
  feedback capture policy agents apply under those settings.
- **Out-of-Scope**:
  - Document namespaces, the `[[tool.docs.namespaces]]` table devkit-docs reads and validates: `CAP-DOCS-namespaces`.
  - The meaning of `[tool.spec.scope]`: `CAP-COLL-work-scope-registry`. This capability owns their validation only.
  - How gates and stage switches act on a workflow: `CAP-DLV-delivery-workflows` and devkit's workflow engine.
  - Executing worktree and integration steps (`CAP-HARN-agent-guidance`): devkit's `devkit worktree`, `devkit_agt.features.integration`, and the `spec`
    skill's worktree procedure.
- **Non-Goals**:
  - **Scope Excluded**: writing policy. The command only reads; the project edits `.devkit/config.toml`.
  - **Scope Excluded**: granting commit, publication or host permission authority. Explicit retained-base auto grants only the verified local integration CLI and exact cleanup authority defined by `CAP-INT-mcp-services`.

## 3. Business Rules & Policies

1. **Read through the command**: Agents MUST read policy through `devkit spec policy` with the continuation
   request for identified work. Never parse `.devkit/config.toml` directly. A policy error stops dependent work.
2. **devkit tables first**: a policy devkit models (approvals, stage switches, pull requests, branch cleanup, merge method, worktree
   setup) MUST live in devkit's table; `[tool.spec]` holds only keys devkit has no table for.
3. **Defaults**: a gate the project does not set is `ask` with `source=default` (devkit's default for every gate);
   `[tool.spec] worktree` and `depth_escalation` default to `"auto"`; `[worktree]` values are devkit's defaults (`pull_request = "auto"`,
   `delete_branch = true`, `merge = "no-ff"`, no `setup`); integration needs no provider selection, and `[integration]` accepts no keys (`CAP-INT-mcp-services`).
4. **Decision boundaries and task intent**: `plan-accept`, `proposal-handoff`, and `dev-integration` are the three
   main decision boundaries, followed in policy output by configured custom gates. Each boundary
   permits `ask` or `auto`, default `ask`; `off` is `SPEC_CONFIG_INVALID`. `proposal-handoff` is
   declared by no workflow stage: `devkit spec proposal accept-plan --mode accept_and_handoff` and
   `devkit spec proposal handoff --effort` read it (`CAP-DLV-proposal-acceptance`, `CAP-DLV-proposal-handoff`). The plain
   `devkit spec proposal handoff <slug>` in a `dev-<slug>` checkout is the Host-run step after the `proposal-handoff`
   decision. It validates task context when supplied and makes no handoff authority decision itself.
   An explicit task instruction MUST authorize only its stated scope; no intent approval record is created. An uninstructed Backlog item does
   not become authorized merely because an agent discovers it. Main boundaries are independent: direction acceptance
   may wait in Backlog before Development starts. The Host may carry one conversational decision across acceptance and handoff when the exact effects are presented together.
   Owning base auto, also retained by the prospective source, delegates only that boundary's verified local effects.
   A task branch cannot authorize itself; revocation stops remaining effects. Authority is reported as `policy`, never
   as a human approval. The Planning acceptance merge belongs to `plan-accept`, not Development's `dev-integration`.
   Host permissions, required PR policy and publication authority remain separate (`ADR-delivery-approval-and-lifecycle-authority`).
   `exception` is a resolution stage, not a gate: its key emits `SPEC_APPROVAL_KEY_IGNORED` and is not listed.
   A configured retired `plan-intent` key (ask, auto or off) MUST emit the same warning with removal advice and
   MUST NOT appear in active policy output; generic configured custom gates remain unchanged.
   Tests: `packages/devkit-development/tests/integration/features/policy/test_cli_policy.py`.
5. **Strict table**: `[tool.spec]` MUST be a table with only the keys `worktree`, `depth_escalation`, `scope` and
   `feedback`; anything else is `SPEC_CONFIG_INVALID`, raised by every command that reads the table.
   `worktree` is `"auto"` or `"required"`, `depth_escalation` `"auto"` or `"ask"`; a boolean is `SPEC_CONFIG_INVALID`, with no mapping (devkit rejects a boolean `pull_request` the
   same way, `WORKTREE_CONFIG_INVALID`).
6. **Git policy levels**: `[tool.spec] worktree` applies to `direct` mode only (`orchestrated` always runs each
   worker in a worktree): `"required"` runs every `spec` and `proposal`
   activity on its activity branch in a separate worktree; `session` depth is never required to. `"auto"` leaves the choice to the agent: a worktree when the
   checkout holds changes unrelated to the task (the user's uncommitted work must stay put), another task is in flight
   in the checkout, or the user asks; otherwise the current checkout, on the activity branch started with
   `devkit worktree start <branch> --no-worktree`.
   Switching branches in that checkout changes the branch seen by every session using its directory; another
   session can commit to the checked-out task branch. The direct user coordinates shared sessions and may choose
   a separate worktree for a session task. The orchestrated-mode Host coordinates workers, which still run
   in their own worktrees.
   `pull_request = "required"` integrates every task, `session` depth included, through a pull request (local
   integration, `IntegrationService.prepare`, is refused with `WORKTREE_PR_POLICY`); `"auto"` uses one when the task needs platform review or CI, the base branch refuses
   direct pushes, or the user asks, otherwise a local merge. The integration path does not choose the worktree: a task integrating
   through a pull request may run on its branch in the current checkout. Each `auto` choice and its reason are reported in the final change report's
   assumptions; an explicit user request naming the checkout or the integration path overrides the policy for that
   task only, recorded there too.
7. **Template at the defaults**: `template()` MUST describe every `[tool.spec]` key at the default
   `read_spec_config` applies (an example for a key unset by default), so the commented
   tables `devkit config template` writes read back as the defaults once uncommented.

8. **Feedback defaults**: `[tool.spec.feedback]` defaults to `capture = "observed"`, `coverage = "repo"`,
   `detail = "standard"` and `reminder = "contextual"`. Repository-owned rules, skills, instructions, workflows,
   tools, templates, overrides and documents are the base targets; `repo-and-upstream` adds upstream tools used
   during work. Explicit feedback requests override autonomous capture, coverage and stage restrictions.
9. **Feedback consumption**: agents read effective feedback settings through `devkit spec policy`. Capture,
   detail and reminder behavior is defined under Feedback capture policy below; a workflow stage switch remains in
   devkit's `[workflow.stages]` rather than a second feedback enable flag.
10. **Autonomy between boundaries** (`CAP-DLV-project-policy#decision-boundaries-and-task-intent`): within agreed intent
    and existing authority, agents SHOULD choose implementation details, run commands, inspect failures, correct
    defects, revalidate and retry without asking the user; a routine negative result alone needs no user input. Helper
    commands and validation procedures MUST NOT add a human approval or acknowledgment solely to process routine
    findings; they SHOULD report completed work, failures or unknown outcomes with stable codes and deterministic next
    actions. A required check MAY still block an invalid transition; the agent resolves its cause within scope. Agents
    MUST escalate when a defined human decision is due, the agreed goal, scope or contract must change, necessary
    authority is missing, an explicit stop rule applies, or the problem cannot be resolved within the agreement; they
    MUST preserve and report actual partial state. In orchestrated mode a worker escalates to the Host, which brings
    only necessary decisions to the user.
11. **Project inspection compatibility**: WHEN no task context is supplied, `devkit spec policy` MUST preserve
    its project-only text and JSON interfaces.
12. **Task policy inspection**: WHEN given a valid continuation, `devkit spec policy` MUST report the shared task
    result separately from the current project approach and source.
13. **Invalid task policy**: IF project or task resolution fails, THEN policy inspection MUST exit 2 with the
    applicable advisory and no policy output.

## 4. Interfaces & Data Contracts

### 4.1 Command

```bash
uv run devkit spec policy [--task-context JSON] [-w/--workspace-root DIR] [--format text|json] [-q] [-v] [--strict]
```

For an explicit SDD task in an Adaptive project, the output begins with the two distinct approaches.

```text
[DEVELOPMENT_APPROACH: approach=adaptive-dev source=.devkit/config.toml]
[TASK_APPROACH: task_id=api7 approach=sdd origin=/spec]
[GATE_POLICY: plan-accept policy=ask source=default]
[GATE_POLICY: proposal-handoff policy=ask source=default]
[GATE_POLICY: dev-integration policy=auto source=config]
[STAGE_POLICY: collect-feedback state=off]
[GIT_POLICY: worktree=required pull_request=auto delete_branch=yes setup="uv sync"]
[ROUTING_POLICY: depth_escalation=auto]
[FEEDBACK_POLICY: capture=observed coverage=repo detail=standard reminder=contextual]
```

- `GATE_POLICY`: one line per gate; `policy` is `ask` or `auto` for the three boundaries
  (`CAP-DLV-project-policy#decision-boundaries-and-task-intent`), and `ask`, `auto` or `off` for a configured custom
  gate (`CAP-DLV-workflow-orchestration`); `source` is `config` when `.devkit/config.toml` sets it, else `default`.
- `STAGE_POLICY`: one line per stage the project switched off (`state=off`), sorted.
- `GIT_POLICY`: `worktree` (`[tool.spec] worktree`, `auto` or `required`), then devkit's `[worktree]` settings
  `pull_request` (`auto` or `required`), `delete_branch` and `setup` (`-` when unset).

- `ROUTING_POLICY`: `depth_escalation` (`auto`: the Host raises `planning-depth` on its own judgment; `ask`: the user
  confirms each raise; a worker never raises it).
- `FEEDBACK_POLICY`: one line with effective `capture`, `coverage`, `detail` and `reminder`, including defaults.

JSON includes `development` and, for a verified continuation, `task` as described under
Development approach inspection. The remaining fields include `notices` and
`{"approvals": {<gate>: {"policy", "source"}}, "stages_off": [...], "git": {"worktree", "pull_request",
"delete_branch", "setup"}, "routing": {"depth_escalation"}, "feedback": {"capture", "coverage", "detail",
"reminder"}}` (`worktree` and `pull_request`
are the level strings, `setup` is `null` when unset).

### 4.2 Configuration

```toml
# .devkit/config.toml
[workflow.approvals]
dev-integration = "ask"     # one approval per integration unit (PR); "auto" after review, checks and reconcile
plan-accept = "ask"         # proposal direction; auto delegates checked acceptance and Planning merge
proposal-handoff = "ask"    # start Development; auto uses the accepted dev_effort hint

[workflow.stages]
collect-feedback = "off"    # switch a stage off by id

[worktree]
pull_request = "required"   # always integrate through pull requests (default "auto": as the task needs)
delete_branch = true        # delete the merged local branch; also select leased remote deletion on the native PR route
merge = "no-ff"             # a merge commit per task (default); "ff-only" keeps linear history
setup = "uv sync"           # run in each new worktree

[tool.spec]
worktree = "required"       # direct mode: spec and proposal activities always run in a worktree (default "auto")
depth_escalation = "ask"    # the user confirms each planning-depth raise (default "auto")

[tool.spec.feedback]
capture = "observed"        # observed | requested-only
coverage = "repo"           # repo | repo-and-upstream
detail = "standard"         # brief | standard | detailed
reminder = "contextual"     # contextual | off

[tool.spec.scope]           # the work-scope registry (devkit spec scope); every key is optional
shared_path = "/srv/scope"  # absolute or starting with ~; default: devkit-spec-scope/ in the Git common directory
namespace = "team"          # default: a hash of the Git common directory
timeout = 10                # whole seconds per registry command, 1 to 300
```

| Key | Type | Default | Validation |
| --- | --- | --- | --- |
| `tool.spec.worktree` | string | `"auto"` | `auto` or `required`; a boolean is rejected. |
| `tool.spec.depth_escalation` | string | `"auto"` | `auto` or `ask`. |
| `tool.spec.scope.shared_path` | string | Git common dir `devkit-spec-scope/` | Absolute after `~` expansion. |
| `tool.spec.scope.namespace` | string | common-dir hash | Letters, digits, `.`, `_`, `-`, not starting with `.`. |
| `tool.spec.scope.timeout` | integer | `10` | Whole seconds from 1 to 300 (a boolean is rejected). |
| `tool.spec.feedback.capture` | string | `"observed"` | `observed` or `requested-only`. |
| `tool.spec.feedback.coverage` | string | `"repo"` | `repo` or `repo-and-upstream`. |
| `tool.spec.feedback.detail` | string | `"standard"` | `brief`, `standard` or `detailed`. |
| `tool.spec.feedback.reminder` | string | `"contextual"` | `contextual` or `off`. |

`devkit config template` writes the `[tool.spec]` tables into `.devkit/config.toml` as comments, from
`devkit_spec.features.policy.services.config.template`, the `devkit.config_template` entry point `spec`: every key at its default, an example
for `shared_path` and `namespace`, uncommented in place to change a value. devkit adds only the
tables the file does not mention yet and never changes a line.

`collect-feedback = "off"` makes the delivery workflows skip the feedback sweep; the
executor reports it as skipped.

### 4.3 Library

```python
from devkit_spec.features.policy.services.config import read_spec_config

config = read_spec_config(root)  # SpecConfig with worktree, depth_escalation, scope and feedback
tables = template()  # list[devkit_dist.features.project.services.config_template.TemplateTable]: [tool.spec], its scope and feedback tables
```

`ScopeConfig` has `shared_path` (`Path` or
`None`), `namespace` (`str` or `None`) and `timeout`. `FeedbackConfig` has the four validated string choices
`capture`, `coverage`, `detail` and `reminder`.

### 4.4 Codes

| Code | Level | Class | Condition |
| --- | --- | --- | --- |
| `SPEC_CONFIG_INVALID` | `ERROR` (`INPUT_ERROR`) | `SpecConfigError` | `[tool.spec]` is not a table, has an unknown key, `worktree` is not `auto` or `required`, `depth_escalation` is not `auto` or `ask`, or `[tool.spec.feedback]` has an invalid table, unknown key, type or choice, or `[tool.spec.scope]` is not a table, has an unknown key, a relative `shared_path`, a `namespace` that is not a plain name, or a `timeout` outside 1 to 300 whole seconds. |

devkit's own errors pass through: `CONFIG_INVALID` (an unreadable file), `WORKFLOW_CONFIG_INVALID`,
`WORKTREE_CONFIG_INVALID`.

On the pull-request route (`CAP-INT-mcp-services`), `delete_branch` selects local and remote branch deletion in the
report the Host presents before conversational approval; it grants no authority. GitHub automatic branch deletion
is separately disclosed. Required PR policy restricts route selection without granting push, merge or cleanup
permission.


## Feedback capture policy

`spec-feedback` reads `FEEDBACK_POLICY` from `devkit spec policy` (`CAP-DLV-project-policy#feedback-consumption`). Repository-owned
rules, skills, instructions, playbooks, workflows, roles, script/CLI tools, templates, overrides and Living Spec
documents are the base targets. `coverage=repo-and-upstream` additionally covers upstream tools used in the
session, including devkit and devkit-development. Users describe the observation; agents never require tool ownership
classification or frontmatter from them.

- `capture=observed` records concrete observations autonomously; `requested-only` records only explicit requests.
  Enabled workflow sweeps under requested-only write a passing policy-skip envelope without recording observations;
  A `session` task reports the skip without an envelope. Stages switched off produce no sweep envelope.
- Explicit observation and session sweep requests override autonomous capture, coverage and stage restrictions;
  requested sweeps write no envelope.
- `detail=brief` keeps context, observed result or proposed change, assessment and Evidence; `standard` fills the
  kind-specific template. `detailed` adds reproduction, expected/actual results, versions, conditions, attempted
  workarounds and related assets. Missing information is `unknown`; facts are never invented. Detailed capture
  is not constrained by the brief/standard one-minute writing budget.
- `reminder=contextual` suggests an optional sweep when reusable observations warrant it; `off` disables optional
  reminders without changing required stages.

Planning feedback lives at `docs/work/proposals/PROP-<slug>/feedback/<name>.md`, inside the existing worker boundary;
Development uses its spec's `feedback/<name>.md`, and work without a Unit uses the month-level backlog.
Under observed capture, direct executors and both workers record concrete observations before each run's last work
commit, including runs ending on questions or problems. Capture does not depend on the sweep stage being on.

Before each Planning return to the user, an enabled sweep covers that run plus committed accumulated records,
looks up every candidate in the feedback of every status and writes a `feedback` envelope on the run's first return,
whenever it records an observation or incomplete coverage and when the latest `feedback` envelope is not PASS;
otherwise a later enabled sweep that completes with no observation records `swept=PASS recorded=0` on its single
worker record instead. A prior PASS does not cover later
work without that check. Requested-only writes policy-skip PASS, zero observations passes, stage-off writes no sweep
envelope and incomplete coverage records FAIL with its gap. Explicit user sweeps write no envelope. Rejection uses
recorded coverage/skip/gap (the latest `feedback` envelope or the latest `worker` record's `swept` check) and starts no new worker; it claims no sweep of a later conversation.

Handoff carries only `status: open` files into the spec and settled files into materials
(`CAP-DLV-proposal-planning`). Decomposition-return feedback stays with the proposal until deletion; a rejection
moves it in the rejection commit, reading the Planning branch's copy.
The Host then preserves open files in the month-level backlog in the deletion commit, updates links and historical
references with Git context, validates current references, and keeps the proposal on invalid input, collision or an
unresolved live dependency. Capture and relocation never change feedback status. The procedure is
`spec/references/feedback-retirement.md`; the category table is in `spec-feedback/references/template.md`.

Feedback uses `scope: repo | upstream | unknown`, determined by ownership rather than product name. An asset
developed in this repository is `repo`, even if it is shipped to other repositories; an installed upstream copy
is `upstream`. Uncertain ownership or cross-tool causes use `unknown` and stay eligible for recording. The
observed `target` is separate from the eventual resolution destination.

Before writing, every recording, direct or in a sweep, MUST look up existing feedback of every status with
`devkit docs search "<symptom and asset words>" --kind feedback --history -n 5` (a sweep adds `--all-namespaces`) and
act on the matched status (`ADR-feedback-lifecycle-ledger`). The recorder judges a hit
the same observation when it describes the same symptom of the same asset or behavior, whatever its `target` wording;
no search score decides. A consolidated record hit is decided by its entry that matches the observation. `open` records
nothing and names the existing ID (new evidence goes into that file inside the write scope, otherwise into the
report); `dismissed` records nothing unless evidence contradicts the recorded reason; `resolved` records a fresh observation, citing an existing resolved ID with `recurring: true` when available; `promoted` and `forwarded` record nothing while the destination is live and a new
item citing the ID once it ended or no longer resolves. A sweep deduplicates by this lookup, not by equal
`target`, and reports the matched IDs as duplicates. Source guidance checks:
`packages/devkit-development/tests/integration/bundles/spec/test_feedback_lookup_guidance.py`.

Hygiene determines ownership and proposes local fixes or upstream report drafts; one observation may link several
resolution destinations. External submission requires explicit authorization, and `forwarded` requires an actual
report location. Pending ownership or submission leaves feedback open.

Under `ADR-feedback-lifecycle-ledger`, promoted and resolved feedback are terminal. Promotion hands tracking to
follow-up work; resolution records a direct verified fix without promotion, in a session or spec. Only open feedback
needs action. Preserve source FB IDs and received scope for traceability through handoff and drafting. Terminal
sources require no completion disposition or re-verification, and follow-up completion never converts them to resolved.

The common completion procedure checks only explicit open direct-fix sources against implementation and verification:
spec work records outcomes in reconciliation, session work updates source files before its commit and reports them
without a new artifact. Resolutions name the destination, outcome and evidence; partial/deferred/unverified direct
fixes stay open with remaining scope reported. Include only source files needing these updates in task/delegation
boundaries, or have the Host apply dispositions. Recheck this task's new resolutions if later changes invalidate
evidence; do not revisit pre-existing terminal feedback. Unrelated capture stays open. Direct-fix completion applies
even under requested-only capture or a disabled collect-feedback stage, without a separate hygiene invocation.

## Development approach inspection

`devkit spec policy` consumes the common `CAP-DIST-sync-and-transactions` development approach; it owns no second
setting. Text begins with `[DEVELOPMENT_APPROACH: approach=sdd source=default]` (or explicit `adaptive-dev`/shared source).
JSON includes `development: {approach, source}`. With one optional `--task-context JSON` continuation
(library keyword `task_context`), the next text line reports the task, for example
`[TASK_APPROACH: task_id=api7 approach=sdd origin=/spec]`. JSON adds a separate
`task: {task_id, approach, origin}` object. Other fields are unchanged. Both approaches can be inspected.
The input and resolution errors follow `CAP-DLV-delivery-workflows`, Adaptive development applicability.

WHILE the resolved task is `adaptive-dev`, ordinary work MUST NOT acquire implicit SDD Units, stages, approvals
or envelopes. Document-format and independent project checks remain active. The spec router and pointer resolve a
new request once with `devkit config task-approach` before applying SDD routing. `devkit config show` inspects the project
default without starting a task. Existing deliberately bound SDD artifacts keep their applicable
checks, and inspecting older artifacts remains available.
`packages/devkit-development/tests/integration/features/policy/test_adaptive_dev.py` checks the runtime boundary.
