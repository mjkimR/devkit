# devkit_spec

Commands, configuration and structure of the `devkit-spec` distribution: the `devkit spec` command group and the
`spec` bundle. `CAP-HARN-command-mount` owns how the group mounts, `CAP-DLV-proposal-planning` and
`CAP-DLV-proposal-handoff` own the proposal lifecycle, `CAP-DLV-delivery-workflows` owns wave and worker checks and
`CAP-DLV-project-policy` owns the configuration; this page lists their surface.

## Usage

```bash
uv run devkit spec --version                                     # [VERSION: devkit-spec <version>]
uv run devkit spec policy
uv run devkit spec proposal new my-change --milestone MS-my-milestone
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
| `devkit spec proposal new <slug>` | Scaffold `docs/proposals/PROP-<slug>/`; `--milestone MS-<slug>` assigns a milestone (only direct PROP anchors are members); `--decomposed-from PROP-<parent>` preserves the original draft's identity |
| `devkit spec proposal accept-plan <slug> --by user --mode accept_only\|accept_and_handoff` | Record the user's acceptance after Planning and merge the Planning branch |
| `devkit spec proposal accept <slug> --by user --direct --note <reason>` | Accept an eligible draft on the base checkout without Planning; `accept` without `--direct` is refused |
| `devkit spec proposal handoff <slug>` | Hand an accepted proposal off to a spec bundle (`CAP-DLV-proposal-handoff`) |
| `devkit spec proposal settle-conflicts` | In the task worktree while a base merge is stopped: settle and stage the conflicts that only handoff ID rewrites caused and list the rest |
| `devkit spec wave check --unit <dir>` | Validate a Unit's task graph and handoff headings before dispatch |
| `devkit spec worker inspect` | Collect compact committed worker evidence; writes and repairs nothing |
| `devkit spec new`, `policy`, `scope`, `entrypoints` | Spec bundles, effective policy, the work-scope registry (`CAP-COLL-work-scope-registry`) and derived code entrypoints |

### Milestones

Repository roadmaps keep `MS-<slug>.md` at the milestone's docs root (global `docs/` or a registered namespace's
`docs/packages/<name>/`): in its `roadmap/` for planned/active milestones and in its `_archive/roadmap/` for
done/dropped history; `--milestone` accepts a milestone at either root, the legacy `roadmap/_archive/` included.
Close, drop and reopen combine their existing user decision, applicable assertions or disposition and the movement in
one commit; identities stay unchanged. Handoff does not carry milestone metadata into specs, and historical SPEC
metadata is ignored. Direct specs have no milestone creation option. The Backlog and spec-next skills own lifecycle
decisions and next-work ordering. GitHub issue integration is excluded.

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
the bundle with `[presets] spec = false`.

The development approach is shared project policy, `[development] approach` (`sdd`, the absent default, or explicit
`adaptive-dev`; `CAP-DLV-project-policy`), inspected with `uv run devkit config show`; package or bundle selection
does not change it. Its common reader belongs to devkit-dist and the SDD mutation and applicability consumers to
devkit-spec; devkit-agt integration owns Git effects without content readiness (`ARCH-05-2-components`). Removing spec assets does not uninstall its command extensions or disable its
runtime policies.

## Adopting SDD from adaptive development

Use the explicitly invoked or confirmed `sdd-baseline` playbook (`uv run devkit playbook get spec/sdd-baseline`) for a
verified retained-product baseline before SDD activation. Keep `[development] approach = "adaptive-dev"` while
installing and selecting spec assets and preparing current documents and actual check and usage evidence. Package
selection alone does not activate SDD; the ready source, scope and policy effects require matching user authority.
Configuring a missing spec provider or a necessary project-to-spec integration provider change is an explicit effect,
not an implicit settings profile. See the [adaptive-development adoption guide](../../../guides/install/adaptive-dev-sdd-adoption.md)
and `CAP-DLV-sdd-baseline-adoption`. Legacy rule containment remains the separate `brownfield-adoption` path.

## Package structure

Paths are relative to `packages/devkit-spec/src/devkit_spec/`.

- `bundles/spec/bundle/`: the distributable agent assets (instructions, skills, workflows, rules, templates and an
  opt-in docs skeleton). The bundle ships the lifecycle rules (proposal boundaries, reconcile contract, spec lifecycle,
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

SDD reads both `uv run devkit get-context spec` and `uv run devkit get-context docs`; the supported SDD asset
selection includes both bundles. Restore an explicitly removed docs selection with `uv run devkit add docs`.
