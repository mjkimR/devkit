---
title: PROP-dist-global-scope scout evidence - projection, eligibility and notices
created_at: 2026-12-11
scope: spike Q2 (code side), Q3 (eligibility half), Q4
worktree_head: 995a37a8124bc179ee9ce3b4a8047b11b4070644
---

# Scout evidence: projection, eligibility and notices

Read-only evidence for `SPEC-dist-global-scope`. Paths are relative to the worktree root
`/Users/mj/workspace/workbench/repos/devkit-wt-plan-dist-global-scope`. Document IDs are cited in full beside `path:line`.

## 1. Host to native directory map (Q2, code side)

Source: `packages/devkit-dist/src/devkit_dist/features/distribution/models/settings.py:8-12`

| Host | Skill directory | Subagent directory | Notes |
| --- | --- | --- | --- |
| `codex` | `.agents/skills` | `.codex/agents` | subagent file `.toml` (`HOST_FILES`) |
| `claude-code` | `.claude/skills` | `.claude/agents` | subagent file `.md` |
| `antigravity` | `.agents/skills` | `.agents/agents` | subagent file `.md` |

- Codex and Antigravity share `.agents/skills`. Comment at `settings.py:6-7` says identical skill projections are written once.
- Derived constants: `AGENT_NAMES` (`settings.py:14`), `NATIVE_ROOTS` (`settings.py:16`), `PROTECTED_ROOTS` (`settings.py:19`).
- Consumers of `NATIVE_DIRS`: `services/bundles/subagents.py:22,153` (`SUBAGENT_DIRS`), `services/installation/inventory.py:11,324,415-416,435`, `services/installation/workspace.py:21,51` (`OWNED_PREFIXES`), `services/installation/receipt.py:26,49,72`, `repositories/projection_git.py:18,22`.
- Only `NATIVE_DIRS` and its derivatives hold host paths. No `HOME`, `~/` or global path exists in `packages/devkit-dist/src` (rg for `HOME|expanduser|Path.home|XDG` finds only `features/project/repositories/project.py:73-76`, the nested-project home lookup, and the `_home()` walk stop at `project.py:112,131-133`).

Normative rules (`CAP-DIST-agent-projections`, `docs/capabilities/distribution/CAP-DIST-agent-projections.md`):

- Projection matrix, `CAP-DIST-agent-projections` §1, lines 27-34: maps each agent and kind to a repository-relative destination.
- Shared directory bullet, lines 62-65: "Codex and Antigravity both read `.agents/skills/`. Identical projections ... are written once ... differing bytes for one path are a collision error." This is an unnumbered bullet, so it has no addressable rule ID.
- Native subagents bullet, lines 66-69: native variants copied verbatim, no conversion.
- Host configuration boundary bullet, lines 76-80: "devkit never touches other host settings, credentials, trust configuration or user-level instruction files." Also: "Outside `.devkit/` and the agent directories it writes only the guidance block of the root `AGENTS.md` and seeded files (`CAP-DIST-workspace-ownership`); `CLAUDE.md` is never written."
  - This bullet has no `<CAP>#<slug>` rule ID (resolve attempt for a host-boundary slug returned `DOCS_RULE_UNRESOLVED`). Cite it as `CAP-DIST-agent-projections` §2, lines 76-80.
- Architecture principle, `ARCH-05-4-distribution-components` (`docs/architecture/ARCH-05-4-distribution-components.md:17-19`): native subagent definitions MUST be copied verbatim. Principle 4 at lines 27-28: managed, override, seeded and foreign files are kept apart.

## 2. Asset kinds and `context_prerequisite` (Q2)

- Kinds: `packages/devkit-dist/src/devkit_dist/features/distribution/services/bundles/manifest.py:40-53` (`KINDS`): `skill`, `subagent`, `instruction`, `playbook`, `rule`, `workflow`, `gate`, `document`, `guidance`, `hook`.
- Kind classes: `PLUGIN_KINDS = {rule, gate}` (`manifest.py:55`); `VARIANT_KINDS = {skill, subagent}` (`manifest.py:57`); `TEMPLATE_KINDS` in `services/bundles/templates.py:15`.
- Kind list documented in `CAP-DIST-manifest-spec` §2, `docs/capabilities/distribution/CAP-DIST-manifest-spec.md:32`.
- Field name: exactly `context_prerequisite` (`manifest.py:75` dataclass field; `manifest.py:317` allowed-keys set; `manifest.py:345-349` validation). Default `True`. Only `skill` may declare it (`manifest.py:346-347`). Non-bool is `BundleError`.
- Documentation: `CAP-DIST-manifest-spec` line 41 (optional boolean, default `true`), and rule `CAP-DIST-manifest-spec#skill-context-switch` (line 226-227, "only `skill` assets MAY declare `context_prerequisite`").
- Projection effect: `services/installation/inventory.py:176-190` builds `context_files` only from skills where `asset.context_prerequisite` is true. Subagents never receive the prerequisite (`_context` at `inventory.py:212-213` only matches `context_files`).
- Context-source gate: `inventory.py:176-190` applies only when `requires_context(...)` is true (constitution, selected instruction, or declared context documents). Otherwise skills get no prefix even when the flag is default `true`.
- Rule `CAP-DIST-agent-projections#skill-context-opt-out` (`CAP-DIST-agent-projections.md:205-212`, resolves through the docs index at line 207).

Kind usage per bundle (manifest counts; `kind = "..."` entries in each `bundle.toml`):

- `packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/bundle.toml`: 1 skill, 5 subagent, 11 instruction, 11 rule, 3 document, 1 guidance.
- `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/bundle.toml`: 15 skill, 5 subagent, 5 playbook, 5 rule, 5 workflow, 2 document, 1 guidance.
- `packages/devkit-catalog/src/devkit_catalog/{response_style,deep_research,design_explore,app_uiux_improve}/bundle/bundle.toml`: 1, 2, 1, 1 skills; no subagents.
- `packages/devkit-adaptive/src/devkit_adaptive/bundles/adaptive_dev/bundle/bundle.toml`: 1 skill.
- Other built-in bundles (`devkit-dist` advisory, devkit, git_commits; `devkit-starter`; `devkit` authoring and harness; `devkit-dev`; catalog `cli_tool`, `command_design`, `maintenance`): no skill or subagent entries.

The only `context_prerequisite = false` in the repo is `packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/bundle.toml:188` (`skills/orchestration`).

Subagent dependency on other assets:

- Projection source is the contract `source` (`CAP-DIST-agent-projections` §2, "Role contracts" bullet, lines 70-75). The contract file lives at `.devkit/managed/<bundle>/subagents/<role>.md` (the managed copy is written there, e.g. `.devkit/managed/docs/subagents/scout.md`). Bundle role files live at `.devkit/managed/<bundle>/roles/<role>.md` (rule 5, `CAP-DIST-agent-projections#bundle-role-files`, line 162-165).
- Model level: `level` in the contract plus `[subagents]` config. Resolved by `services/subagents.py:124` `resolve_settings(...)`. Config key `subagents` is read at `services/installation/config.py:96` and `:388` (`parse_subagents`). Policy table at `CAP-DIST-agent-projections` §3, lines 214-246, and `CAP-DIST-sync-and-transactions` "Shared subagent model policy" at line 168.
- Overrides: `.devkit/overrides/<bundle>/subagents/<subagent>.md` for host settings, `.devkit/overrides/<bundle>/roles/<role>.md` for role files (`CAP-DIST-agent-projections` lines 171-172).
- Runtime dependencies in subagent bodies (spec bundle): `devkit-spec/.../subagents/{git-operator,planning-worker,decomposer,development-worker,triage}.md` call `uv run devkit get-context spec` or read `.devkit/managed/spec/...` paths (counts 3, 5, 4, 10, 3 `.devkit/`/`get-context`/`devkit ` mentions). Docs subagents (`role-worker`, `scout`, `reviewer`, `implementer`, `moonshot`) contain no `.devkit/`, `get-context` or `devkit ` references.
- Generic docs subagents name a role file at spawn time (`CAP-DIST-agent-projections#role-file-assignment`, lines 146-152).

Eligibility counts (standalone = no `context_prerequisite` prerequisite and no bundle-context dependency in the body):

| Bundle | Skills | Skills with `context_prerequisite = false` | Subagents | Subagents with no `.devkit`/`get-context` body reference |
| --- | --- | --- | --- | --- |
| docs | 1 | 1 (`orchestration`) | 5 | 5 |
| spec | 15 | 0 | 5 | 0 |
| adaptive-dev | 1 | 0 | 0 | 0 |
| catalog (4 bundles with skills) | 5 | 0 | 0 | 0 |
| **Total** | **22** | **1** | **10** | **5** |

Caveat: the flag is the only manifest-level eligibility input. A default-`true` skill in a bundle with no constitution, instruction or context document gets no prefix (`inventory.py:176-190`), so practical standalone eligibility is wider than the flag count. Constitution presence per bundle was not verified.

## 3. `Role contract:` header (Q3, header half)

- Header code: `packages/devkit-dist/src/devkit_dist/features/distribution/services/bundles/subagents.py:187-196` (`header = [f"Role contract: `{contract_path}`.", f"Host projection: {block.status}."]`).
- `contract_path` is passed in (`render_projection` signature at `subagents.py:160-170`). Call site: `services/installation/inventory.py:367-369`, with `cited` from `resolve_source` (`services/installation/overrides.py:70-75`). For a managed file the cited path is `f"{MANAGED_PATH}/{bundle}/{rel}"` (`overrides.py:75`), `MANAGED_PATH = ".devkit/managed"` (`features/project/models/receipt.py:15`). For an override it is `.devkit/overrides/<bundle>/<rel>`.
- Rendered text, in order:
  1. Line 1 of body: `Role contract: `<workspace-relative path>`. Host projection: <status>.`
  2. If the contract has a skill: `Procedure: skill `<skill>`.` inserted as the second element (`subagents.py:189-190`).
  3. If status is `emulated` or `unverified`: appended sentence "The host does not enforce the contract's boundaries itself; state the substitute measures explicitly and never claim a native guarantee." (`subagents.py:191-195`).
  4. Blank line, then the contract body verbatim (`subagents.py:196`).
- Observed in worktree: `.claude/agents/scout.md:7` reads `Role contract: `.devkit/managed/docs/subagents/scout.md`. Host projection: native.` The projected Claude file has frontmatter at lines 1-6 (`name: scout`, `description`, `tools: [...]`, `model: haiku`), then the header, then the body.
- Codex example: `.codex/agents/scout.toml:6` carries the same header inside `developer_instructions`; its status is `emulated`.
- Contract source: `.devkit/managed/docs/subagents/scout.md`, frontmatter at lines 1-22 (`level: compact`, `hosts:` for claude-code, codex, antigravity). Body begins after the frontmatter.

Does the projected body depend on the contract file? No. The body is the contract prompt inlined verbatim (`subagents.py:196` joins header and `contract.body`). The header is a provenance citation. The child agent does not read the file automatically. A child in a non-devkit repo therefore gets a dangling citation, not a missing procedure. The body still depends on:
- the caller's role file that the prompt names (`CAP-DIST-agent-projections#role-file-assignment`), and
- for spec subagents, `devkit get-context spec` and `.devkit/managed/spec/...` paths (section 2 above).

Fact for the proposal Background item 3: the header is the only place the workspace path is cited. Confirmed at `subagents.py:188`.

## 4. Notice and advisory mechanism (Q4)

- Core type: `AdvisoryError` at `packages/devkit-advisory/src/devkit/advisory/error.py:32`. Class docstring at `error.py:32-49`: a `WARNING` or `NOTICE` instance is "returned with the result (under `notices`), never raised, and its `exit_code` is `OK`".
- Levels: `packages/devkit-advisory/src/devkit/advisory/types.py:14-19` (`ERROR`, `WARNING`, `NOTICE`).
- Distribution base: `packages/devkit-dist/src/devkit_dist/features/distribution/models/errors.py:30-35` (`DistributionError`, code `DISTRIBUTION_FAILED`). Module docstring at lines 1-17 defines `SyncNotice` (never raised).
- `SyncNotice`: `errors.py:208-213`, default `level = Level.NOTICE`, `brief = True`.
- Existing codes (all in `errors.py`):
  - `PROJECTION_NOT_IGNORED` (216-220, WARNING), `PROJECTION_TRACKED` (223-229, WARNING, actor USER), `PROJECTION_GIT_CHECK_FAILED` (231-235, WARNING).
  - `ORPHAN_LEFT` (238-244, WARNING), `MANAGED_FILE_STRAY` (246-255, WARNING).
  - `POST_SYNC_EXTENSION_FAILED`, `STATUS_CHECK_EXTENSION_FAILED`, `CONFIG_TEMPLATE_EXTENSION_FAILED`, `CONTEXT_DOCUMENTS_EXTENSION_FAILED` (257-292, WARNING).
  - `ASSET_UNPROJECTED` (294-299, brief NOTICE): a skill or subagent has no variant for a selected agent.
  - `BUNDLE_UNSELECTED` (302-305), `BUNDLE_AUTO_SELECTED` (308-312), `TOOL_VERSION_CHANGED` (315-319), `POST_SYNC_NOTICE` (322-326).
  - `HARNESS_ENGINE_MISSING` (329-338, WARNING, with `fix`).
  - `OVERRIDE_RETAINED` (341-346), `OVERRIDE_ORPHANED` (349-362, WARNING), `OVERRIDE_SYNC_DEFERRED` (365-370).
  - `OVERRIDE_DRIFT` (`errors.py:128-135`, lowered to WARNING by `override_drift()` at `errors.py:149-168`).
- Error codes for refusal (raised): `SYNC_CONFLICT` (`ConflictError`, `errors.py:89-94`), `BUNDLE_CONFLICT` (`errors.py:97-101`), `WORKSPACE_UNSAFE` (`UnsafeWorkspaceError`, `errors.py:171-176`), `BUNDLE_INVALID` (`errors.py:38-42`), `SELECTION_INVALID` (`errors.py:52-56`), `TRANSACTION_PENDING` (`errors.py:190-196`), `RECOVERY_BLOCKED` (`errors.py:199-205`).
- Assembly sites:
  - `usecases/sync.py:851` `notices=[ ... ]` in the sync result, which includes `_state_notices`, `unusable_notices`, `language_notices`, `deprecated_table_notices`, `engine_notices` (`sync.py:50-52,95,111`).
  - `usecases/status.py:435-441` builds the status result with `drift_warnings`, `warnings`, `language_notices(root)`, `deprecated_table_notices(root)`, `engine_notices(...)`, `status_check_notices(root)`. `status.py:475-511` builds the bundle listing notices.
- Existing overlap-style code in another package: `ADAPTIVE_SCOPE_OVERLAP` at `packages/devkit-adaptive/src/devkit_adaptive/base/errors.py:38`, a finding, not dist. No `GLOBAL_*` or `OVERLAP` code exists in `packages/` or `docs/capabilities/`. `GLOBAL_SKILL_OVERLAP` is new.
- Placement: a new `SyncNotice` subclass in `models/errors.py` (pattern of `UnprojectedNotice` at `errors.py:294-299`), appended in `usecases/sync.py:851` and `usecases/status.py:435-441`. Global receipt reading would be new input. Whether `status` lists bundles separately (`status.py:475-511`) is open.

## 5. Tests and independence (Q5)

- `justfile:37-38`: `test-dist *args:` runs `bash scripts/dist_only.sh "$@"`.
- `scripts/dist_only.sh`:
  - line 14: `UV_PROJECT_ENVIRONMENT="$env_dir" uv sync --no-active --frozen --exact --package devkit-dist --all-extras --no-default-groups --group dist-test --quiet`. The environment is in a `mktemp` directory, removed on exit (`dist_only.sh:11`).
  - lines 17-32: a Python check refuses to run when `devkit_agt` is importable or the `devkit-agt` distribution exists, or when `devkit_dist.features.distribution` is missing.
  - lines 34-36: pytest on `packages/devkit-dist/tests`.
- Workspace-environment tests (`scripts/affected_tests.py:35`, `HOMES = {DIST: "devkit_dist", DEVKIT: "devkit_agt"}`) run in the shared workspace environment, where all packages are installed. The dist-only check is the only guard against `devkit-agt` leakage.
- `justfile:81-82`: `smoke:` runs `bash scripts/smoke.sh`, which execs `tests/e2e/smoke.sh` (`scripts/smoke.sh:1-6`).
- `tests/e2e/smoke.sh` structure:
  - header comment lines 1-16 (wheel scenarios).
  - line 22: `cd "$(dirname "${BASH_SOURCE[0]}")/../.."`.
  - line 26: `work=$(mktemp -d "${TMPDIR:-/tmp}/devkit-smoke.XXXXXX")` with `trap 'rm -rf "$work"' EXIT` (line 27).
  - line 35 builds every workspace package into wheels, then creates a fresh consumer project in `$work`.
  - scenarios: foundation-only consumer (`smoke.sh:60`), toolkit-only (`:75`), distribution-only (`:101`; asserts `devkit_agt` absent, `devkit` entry point owned by `devkit-dist`), tool installation (`:177-183`; `UV_TOOL_DIR`, `UV_TOOL_BIN_DIR` pointed at `$work`), consumer project (`:187`), runtime-only (`:428`).
- Temp HOME: `tests/e2e/smoke.sh` does not set or override `HOME`. Its only isolation is `TMPDIR`-based work dirs and `UV_TOOL_*` overrides. `rg -n HOME tests/e2e scripts` returns nothing. The smoke project therefore runs against the real `$HOME`.
- Existing unit-level HOME isolation in dist tests: `packages/devkit-dist/tests/integration/features/distribution/test_sync_reporting.py:133-134` (`monkeypatch.setenv("HOME", ...)` and `CODEX_HOME`); `packages/devkit-dist/tests/integration/features/project/test_project.py:94,274` (`HOME`). `CODEX_HOME` is set only in that test; no source reads it.
- `tests/e2e/README.md`: no `HOME` reference.

## 6. Inbound references (Q6)

Command: `uv run devkit docs refs <ID> --direction in --limit 100` (run with `unset VIRTUAL_ENV`).

`CAP-DIST-agent-projections`: 94 inbound (total 94, all returned). Capabilities and architecture (non-spec):
- `CAP-DIST-manifest-spec` (3 `CAP-DIST-manifest-spec` references, see below), `CAP-DIST-sync-and-transactions`, `CAP-DIST-workspace-ownership`.
- ADRs: `ADR-adaptive-extension-points`, `ADR-brief-only-moonshot-subagent`, `ADR-generic-subagents-in-docs-bundle`, `ADR-moonshot-design-plus-ideas`, `ADR-role-worker-subagent`, `ADR-skill-context-prerequisite-switch`, `ADR-subagent-levels`.
- Architecture and capabilities: `ARCH-07-deployment` (`docs/architecture/ARCH-07-deployment.md`), `CAP-DLV-adaptive-development`, `CAP-DLV-adaptive-kernel`, `CAP-DLV-deep-research`, `CAP-DLV-delivery-roles`, `CAP-DLV-delivery-workflows`, `CAP-DLV-design-exploration`, `CAP-DLV-idea-discovery`, `CAP-DLV-proposal-planning`, `CAP-DLV-uiux-improvement`.
- Proposal: `SPEC-dist-global-scope` (`docs/proposals/PROP-dist-global-scope/proposal.md`, status reviewing, 3 references).
- Other `PROP-*` target-docs (draft), `PLAN-*`, `REC-*` (resolved), `SPEC-*` (completed), `TASKS-*`: all reference the capability under `specs/` or `docs/`.

`CAP-DIST-manifest-spec`: 66 inbound (all returned). Includes `ADR-skill-context-prerequisite-switch` (`docs/decisions/2026-12/20261208-skill-context-prerequisite-switch.md`), `ARCH-05-4`-adjacent `ARCH-08-2-resource-taxonomy` (`docs/architecture/ARCH-08-2-resource-taxonomy.md`), `CAP-DIST-context-and-playbooks`, `CAP-DIST-in-repo-bundles`, `CAP-DIST-content-packages`, `CAP-DIST-sync-and-transactions`, `CAP-DIST-workspace-ownership`, `CAP-DOCS-docs-bundle`, `DOMAIN-bundle-selection-and-installation`, `CAP-HARN-agent-guidance`, `ARCH-05-4-distribution-components`, `ARCH-07-deployment`, and `MAT-*`, `PLAN-*`, `SPEC-*`, `REC-*`, `FB-spec-templates-only-preset` (dismissed).

Note: `SPEC-dist-global-scope` does not appear in the `CAP-DIST-manifest-spec` inbound list.

## 7. Normative lines found in `docs/architecture/` and projection-related capability text

Search: `rg -n -i "NATIVE_DIRS|projection|HOME|global|user-level|~/"`.

- `ARCH-05-4-distribution-components.md:17-19` (principle 1): native subagent definitions MUST be copied verbatim; no converted or stripped projections; "Nothing is silently stripped or degraded."
- `ARCH-05-4-distribution-components.md:27-28` (principle 4): managed, override, seeded and foreign files kept apart; an unmanaged collision or a modified deployed file MUST halt the sync before any write.
- `ARCH-05-4-distribution-components.md:68-70`: receipt `.devkit/installation.json` and the MUST-declare-dependencies line (context).
- `ARCH-08-2-resource-taxonomy.md:79`: "Before the first skill ... the agent MUST run `uv run devkit get-context <bundle>` ..., unless the skill's manifest entry sets `context_prerequisite = false`."
- `ARCH-04-1-ecosystem-boundaries.md:109-111`: Codex projection emulated; Claude Code native; Antigravity unverified.
- `ARCH-07-deployment.md:192`: canonical path and projection contracts live in `CAP-WT-task-worktrees` and `CAP-DIST-agent-projections`.
- `ARCH-03-context.md:48`: asset distribution includes native skill and subagent projections.
- Capabilities: `CAP-DIST-agent-projections.md:76-80` host configuration boundary (see section 1). `CAP-DIST-workspace-ownership.md:116-122`: `AGENTS.md` MUST be a regular file; a symlink stops the sync (`WORKSPACE_UNSAFE`); `CLAUDE.md` never written. `CAP-DIST-workspace-ownership.md:134`: "devkit MUST NOT write through a project symlink".
- `CAP-DIST-sync-and-transactions.md:416-417`: atomic replacement by `devkit_core.core.files.atomic_write_bytes` (temp sibling, `os.replace`).
- `CAP-DIST-sync-and-transactions.md:392-415`: pre-flight checks ownership and collisions before any byte; a symlink where a directory must be replaced is `WORKSPACE_UNSAFE` in pre-flight.
- No normative line in `docs/architecture/` mentions `HOME`, `user-level`, `~/`, or a global install scope. The only "global" hits are `GLOBAL` in unrelated docs (`docs/capabilities/documents/CAP-DOCS-namespaces.md:151`). The proposal's `$HOME`, `~/.config/devkit/` and `GLOBAL_NATIVE_DIRS` are new.
- Line 19 of the agent asset consolidation milestone describes the global scope as the milestone intent (not normative for code).

## 8. Rule IDs (`<CAP ID>#<slug>`) verified with `devkit docs resolve`

Resolvable in `CAP-DIST-agent-projections` (numbered rules only):
- `#role-file-assignment` (line 147), `#generic-subagents` (143), `#overlay-precedence` (153), `#fixed-variant-limits` (157), `#bundle-role-files` (162), `#reviewer-host-settings` (166), `#moonshot-subagent` (198), `#skill-context-opt-out` (207), `#default-inheritance` (216), `#source-conflicts` (219), `#explicit-resolution` (223), `#variant-boundary` (225).

Not resolvable (unnumbered bullets): `#shared-directory`, `#host-configuration-boundary`, `#skill-context-prerequisite`, `#native-subagents`, `#role-contracts`, `#projection-matrix`, `#projection-rules`, `#role-contract-format`, `#subagent-model-levels`.

Also resolvable: `CAP-DIST-manifest-spec#skill-context-switch` (`CAP-DIST-manifest-spec.md:226`), `CAP-DIST-workspace-ownership#host-guidance-block-root-agents-md`.

## 9. Assumptions and unverified

- Antigravity global subagent discovery, Codex `~/.codex/agents` and `~/.agents/skills` behavior: not in the worktree; not verified (the proposal's Q2 live check).
- `../setup-scripts/...` legacy links cited by the proposal: outside the worktree; not read.
- Constitution presence per bundle (`requires_context`): not verified for every bundle.
- `CAP-DIST-agent-projections` slugs: only numbered-rule slugs resolve through the docs index.
- Bundle counts use manifest `kind = "..."` strings; the scan did not follow includes or generated manifests.
