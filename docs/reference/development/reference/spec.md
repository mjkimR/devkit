# devkit_spec

Commands, configuration and structure of the `devkit-development` distribution: the `devkit spec` command group and the
`development` bundle. `CAP-HARN-command-mount` owns how the group mounts, `CAP-DLV-proposal-planning` and
`CAP-DLV-proposal-handoff` own the proposal lifecycle, `CAP-DLV-delivery-workflows` owns wave and worker checks and
`CAP-DLV-project-policy` owns the configuration; this page lists their surface.

## Usage

### Adopt a queued request

Before selecting a task, use `devkit docs list proposal spec --all-namespaces -n 0` and the
`shared-backlog` instructions. Upgrade older readers before editing this tree.
For an exact committed request and an SDD continuation, run
`uv run devkit spec proposal new import --from-queue --task-kind feature --task-context "$task_context"`.
Omit other creation options. Inspect `materials/pickup.yaml`, then publish as `shared-backlog` describes.
`INV-request-ownership` owns the publication and retry rules, `CAP-DLV-proposal-authoring` the command.

```bash
uv run devkit spec --version                                     # [VERSION: devkit-spec <version>]
uv run devkit spec policy
uv run devkit spec proposal new my-change --task-context "$task_context"
uv run devkit spec proposal accept-plan my-change --by user --mode accept_only
uv run devkit spec proposal accept my-change --by user --direct --note "eligible draft"
uv run devkit spec proposal handoff my-change
uv run devkit spec proposal settle-conflicts
uv run devkit spec wave check --unit specs/2026-12/20261211-my-change
uv run devkit spec worker inspect --format json
```

Every command takes `-w/--workspace-root` (default: the devkit project containing the current directory),
`--format text|json` and the shared output options `-q`, `-v` and `--strict`.

| Command | Effect |
| --- | --- |
| `devkit spec proposal new <slug>` | Scaffold `docs/work/proposals/PROP-<slug>/`. `--decomposed-from PROP-<parent>` preserves the original draft's identity. |
| `devkit spec proposal check <slug>` | Check the recorded draft status. A local or fetched Planning branch is informational. Before manual edits or deletion, compare the affected files with what you read. If they changed, reread and reconsider. |
| `devkit spec proposal accept-plan <slug> --by user --mode accept_only\|accept_and_handoff` | Record the user's acceptance after Planning and merge the Planning branch |
| `devkit spec proposal accept <slug> --by user --direct --note <reason>` | Accept an eligible draft on the base checkout without Planning; `accept` without `--direct` is refused |
| `devkit spec proposal handoff <slug>` | Hand an accepted proposal off to a spec bundle (`CAP-DLV-proposal-handoff`) |
| `devkit spec proposal settle-conflicts` | In the task worktree while a base merge is stopped: settle and stage the conflicts that only handoff ID rewrites caused and list the rest |
| `devkit spec wave check --unit <dir>` | Validate a Unit's task graph and handoff headings before dispatch |
| `devkit spec worker inspect` | Collect compact committed worker evidence; writes and repairs nothing |
| `devkit spec new`, `policy`, `scope`, `entrypoints` | Spec bundles, effective policy, the work-scope registry (`CAP-COLL-work-scope-registry`) and derived code entrypoints |

### Milestones

Repository roadmaps keep `MS-<slug>.md` at the milestone's docs root (global `docs/` or a registered namespace's
`docs/packages/<name>/`): in its `work/roadmap/` for planned/active milestones and in its `_archive/work/roadmap/` for
done/dropped history.

After creating a proposal, add its exact anchor ID to the milestone's frontmatter, for example
`proposals: [PROP-my-change]`. To find its owner, run `uv run devkit docs refs PROP-my-change --direction in -n 0`
and check the referring milestone's `proposals` list. Handoff removes that entry. Specs have no membership.

Close, drop and reopen combine the user's decision, applicable assertions or disposition and the move in
one commit. Identities stay unchanged. The Backlog and spec-next skills own lifecycle decisions and
next-work ordering. GitHub issue integration is excluded.

### `wave check`

Reads `tasks.md` and emits `[WAVE_CHECK: valid]` for an admitted graph or `[WAVE_CHECK: sequential]` for a legacy
checklist; `--format json` prints the status object. The orchestrator accounts for indirect tool outputs before
assigning disjoint work.

| Exit | Meaning |
| --- | --- |
| `0` | Admitted graph or legacy checklist |
| `1` | Invalid graph or unsafe path |
| `2` | Unreadable Unit input |

### `worker inspect`

Collects range and scope information, cleanliness, envelope validation, rules and workflow checks; `--details` adds
full wrapped results and envelope history. Inputs derive from the activity worktree and committed records; these flags
replace individual inputs:

| Flag | Value | Effect |
| --- | --- | --- |
| `--unit` | directory | The committed unit directory |
| `--base`, `--head` | commit | The last accepted commit and the returned commit |
| `--scope` | path, repeatable | Replaces the entire derived scope |
| `--scope-file` | file | The complete scope, one prefix per line; replaces the entire derived scope |
| `--scope-add` | path, repeatable | Appends a literal path to the derived scope with source `host-added`; cannot be combined with `--scope` or `--scope-file` |
| `--rules-base` | commit | Overrides the cumulative rules comparison, whose default is the recorded base-branch merge base, independent of the accepted-turn `--base`; manual inspection without a recorded base uses a labelled audit-base fallback |
| `--base-checkout` | directory | The base checkout to observe |

Absent optional reconciliation adds no scope; malformed present records remain not-run. Results include provenance
and reviewer-ready compared heads and changed paths. Exit `0` means no failed check, `1` a negative check, `2` an
invalid invocation or unresolved required input; unavailable checks are explicitly not-run. The Host retains scope and
acceptance authority.

## Configuration

`uv run devkit config template` writes the supported keys of `.devkit/config.toml` as commented defaults, including
this extension's `[tool.spec]` tables (`worktree`, `depth_escalation`, `scope` and `feedback`; types, defaults and
`SPEC_CONFIG_INVALID` in `CAP-DLV-project-policy`) and devkit-docs' `[tool.docs]` namespaces. A project opts out of
the bundle with `[presets] development = false`.

## Run one SDD task

Project policy `[development] approach` supplies the default (`CAP-DLV-project-policy`).
Inspect the default with `uv run devkit config show`. An absent setting means SDD. A user can start
one task with `/spec` under either default. Check devkit-development installation and the synchronized development and
docs selection before entry. If the skill is missing, report which package, selection or sync needs repair.
Check commands, workflows, roles and templates before use. Stop until the repair is authorized and verified.

For example, the Host resolves a new explicit API change once and retains the returned task with its project,
request and active work. Substitute a unique nonsecret ID for each new request. Omit `entry` for ordinary intake.
Run the creation command on the task branch `dev-api-change` after classification.
See [Task approach](distribution.md#task-approach) for the shared request format.

```sh
printf '%s\n' '{"mode":"new","task_id":"api7","entry":"/spec"}' | uv run devkit config task-approach
context='{"mode":"continue","task_id":"api7","state":"active","evidence":[{"task_id":"api7","approach":"sdd","origin":"/spec"}]}'
uv run devkit spec policy --task-context "$context"
uv run devkit spec new api-change --task-context "$context"
```

Use the same option for proposal new, padr, accept (including --check), accept-plan and handoff.
Revalidate live work with all matching references after fresh final checks before using the emitted handoff
command. Keep the task ID across handoff. The selector grants no approvals.
On an Adaptive default, `uv run devkit spec new api-change` without context returns
`SPEC_LIFECYCLE_INACTIVE`. On either default, the stale continuation below returns
`TASK_APPROACH_UNRESOLVED`. Recover the original evidence and match active work before retrying.
A completed task needs a separate request with a fresh ID.

```sh
uv run devkit spec policy --task-context '{"mode":"continue","task_id":"api7","state":"finished","evidence":[{"task_id":"api7","approach":"sdd","origin":"/spec"}]}'
```

## Retire a retained proposal

For an authorized exit under an Adaptive default, first verify eligibility, user authority, dependencies and
feedback per `CAP-DLV-proposal-planning`. Stage the complete disposition. Use the same declaration for the
pre-commit check and the decision trailer. Preserve the reason and trailer through squash. For example,
when the Planning branch resolved an overlapping observation, carry its verified status on rejection.

```sh
git -c devkit.retirement='reject PROP-api7 FB-example=resolved' commit -m 'User rejected the API change because its consumer retired.' --trailer 'Devkit-Retirement: reject PROP-api7 FB-example=resolved'
```

Omit the feedback token when no exception applies. Repeat the setting and trailer per proposal.
Use `delete`, `session` or `decompose` for other eligible draft exits, `supersede` or `abandon`
for accepted exits. For normal handoff the rule checks the successor and carried approval.
See `CAP-GOV-spec-rules`, Lifecycle applicability during adaptive development.

## Adopting SDD from adaptive development

Use the explicitly invoked or confirmed `sdd-baseline` playbook (`uv run devkit playbook get development/sdd-baseline`) for a
verified retained-product baseline before SDD activation. Keep `[development] approach = "adaptive-dev"` while
installing and selecting development assets and preparing current documents and actual check and usage evidence. Package
selection alone does not activate SDD; the ready source, scope and policy effects require matching user authority.
Integration needs no provider selection (`ADR-post-merge-verification`).
See the [adaptive-development adoption guide](../../../../guides/install/adaptive-dev-sdd-adoption.md)
and `CAP-DLV-sdd-baseline-adoption`. Legacy rule containment remains the separate `brownfield-adoption` path.

## Package structure

Paths are relative to `packages/devkit-development/src/devkit_spec/`.

- `bundles/development/bundle/`: the distributable agent assets (skills, workflows, roles, rules, templates and both approaches’ contexts). The bundle ships the lifecycle rules (proposal boundaries, reconcile contract, spec lifecycle,
  spec progress, task coverage); the document rules ship in the `docs` bundle of devkit-docs (`ADR-document-system`). The spec role files under `roles/` run on the generic `scout`, `reviewer` and
  `implementer` subagents of the `essential` bundle, which devkit-docs brings.
- `features/`: runtime behavior grouped by proposals, scope, entrypoints, worker inspection, delivery integration,
  policy and governance (the lifecycle rules). Each feature keeps its CLI adapter beside its use cases, services,
  repositories and models. Delivery owns cross-feature orchestration: its Host-authorized proposal CLI group
  (acceptance and handoff) combines proposal operations, worktrees and scope registration; the shared handoff
  operation merges registration notices and permits a cancellation guard between the handoff and registry mutation.
  Proposal mutation remains in the proposals feature. Scope repositories own Git observations and token persistence;
  scope models retain the deadline and value contracts. Policy models hold storage-independent scope configuration.
- `cli.py` composes the command group; `base/errors.py` owns shared advisory contracts; `adapters/cli.py` names the
  command prefix the shared `devkit_dist.adapters.cli` sentinels use.
- Tests: `tests/unit/features/` for pure parsing and transformation, `tests/integration/features/` for filesystem, Git
  and component wiring, `tests/integration/bundles/spec/` for bundle rendering and guidance contracts,
  `tests/integration/package/` for installed entry points, `tests/support/spec_support/` for shared fixtures;
  rule-owned tests stay with their rule folders. Repository consumer smoke checks (`just smoke`) exercise wheel
  installation, CLI mounting, bundle deployment and seeded document discovery end to end.

SDD reads `uv run devkit get-context development` and `.devkit/managed/development/context/sdd.md`, then `uv run devkit get-context docs`; the supported SDD asset
selection includes both bundles. Restore an explicitly removed docs selection with `uv run devkit add docs`.
