# devkit Installation Guide (for AI coding agents)

You are an AI coding agent asked to install devkit into the repository you are working in. Follow this guide and
the documents it links in order, run the commands yourself and stop only where a step says to ask the user.

devkit distributes agent assets (instructions, skills, playbooks, rules, commit gates) from installed Python
packages into a repository, records every file it writes in `.devkit/installation.json`, and keeps a managed block
in the root `AGENTS.md`. It runs from the project's own `uv` environment as `uv run devkit ...`. Two packages provide
it: `devkit-dist` (asset distribution: sync, context, playbooks, native hooks, the `devkit` executable) and
`devkit-agt` (the developer harness on top: repository rules, commit gates, delivery workflows, task worktrees and
`devkit run`), which depends on `devkit-dist`.

## Reading these guides

If you were given a GitHub page link, fetch the raw files instead of the rendered HTML:

```text
https://raw.githubusercontent.com/mjkimR/devkit/main/guides/INSTALL_GUIDE.md
https://raw.githubusercontent.com/mjkimR/devkit/main/guides/install/<document>.md
```

Resolve relative links against the same base, and read a linked document only when its step comes up.

## Ground rules

1. **Ask before changing the repository.** Present the plan (route, packages, agents, bundles) and wait for the
   user's approval before the first write. Read-only analysis needs no approval.
2. **Never commit or push.** When the installation is verified, list the files to commit and stop.
3. **Preserve what exists.** Never overwrite or delete files devkit did not create. devkit edits only the block
   between `<!-- DEVKIT:START -->` and `<!-- DEVKIT:END -->` in `AGENTS.md`; leave everything outside it alone.
4. **Act on codes, not prose.** devkit reports problems on stderr as blocks such as `[ERROR]  (SYNC_CONFLICT) ...` with
   `[ACTION]` and `[FIX]` lines. Follow those directives; when a directive says to ask the user, ask.
5. **Do not install tools silently.** If `git` or `uv` is missing, tell the user and ask before installing it.

## Step 1: Preflight

Run from the directory you were asked to install into:

```bash
git rev-parse --show-toplevel   # the repository root; work from there
uv --version                    # uv must be available
git status --porcelain          # uncommitted changes, if any
```

- Not a Git repository: an empty directory follows the new-repository route, which initializes Git after approval;
  for a non-empty one, ask the user whether to run `git init` first (commit gates and `--locked` restores need Git).
- Uncommitted changes: suggest committing or stashing first, so the installation is a separate, reviewable change.
  Continue only with the user's agreement.
- The top level differs from the directory you were asked to install into, or it holds several projects (a
  monorepo): devkit still installs at the top level. Follow
  [Monorepo or nested project](install/existing-repository.md#monorepo-or-nested-project) when you reach the install
  step.
- `.devkit/` already exists: devkit is already installed. Follow the maintenance section of the
  [existing-repository route](install/existing-repository.md#already-installed) instead of installing again.

## Step 2: Choose the route

| Situation | Route |
| --- | --- |
| No commits, or only a README, LICENSE, `.gitignore` or other boilerplate, and no source or build files | [New repository](install/new-repository.md) |
| Source code, build files, CI or agent configuration already present | [Existing repository](install/existing-repository.md) |

When unsure, take the existing-repository route: its analysis is read-only and costs nothing. A monorepo, or a
request to install into a subdirectory, always takes the existing-repository route and its
[Monorepo or nested project](install/existing-repository.md#monorepo-or-nested-project) section.

## Step 3: Package sources

Install from Git. uv resolves `devkit-dist`, `devkit-core`, `devkit-cli` and `devkit-advisory` from the same commit
automatically, and `uv.lock`
pins the commit. Declare exactly one devkit requirement:

```bash
# the full harness (the default): distribution plus rules, commit gates, workflows, worktrees and devkit run
uv add --no-build-package pyyaml --dev "devkit-agt @ git+https://github.com/mjkimR/devkit.git#subdirectory=packages/devkit-agt"
# or document formats, rules and guidance without the SDD lifecycle
uv add --no-build-package pyyaml --dev "devkit-docs @ git+https://github.com/mjkimR/devkit.git#subdirectory=packages/devkit-docs"
# or the harness plus spec-driven delivery (brings devkit-docs and devkit-agt from the same commit; declare it instead of devkit-agt)
uv add --no-build-package pyyaml --dev "devkit-spec @ git+https://github.com/mjkimR/devkit.git#subdirectory=packages/devkit-spec"
# or distribution only, when the user wants agent assets without rules, gates or workflows
uv add --no-build-package pyyaml --dev "devkit-dist @ git+https://github.com/mjkimR/devkit.git#subdirectory=packages/devkit-dist"

uv add --dev "devkit-catalog @ git+https://github.com/mjkimR/devkit.git#subdirectory=bundles/devkit-catalog"
uv add --dev "devkit-adaptive @ git+https://github.com/mjkimR/devkit.git#subdirectory=packages/devkit-adaptive"
uv run python -c "import yaml; assert hasattr(yaml, 'CSafeLoader'), 'PyYAML LibYAML binding is unavailable'"
```

- `devkit-agt` (the default) brings `devkit-dist`, the CLI and every built-in bundle (`devkit`, `advisory` and the
  auto-selected `harness`); never declare `devkit-dist` next to it. Take `devkit-dist` alone only when the user asks
  for distribution without the harness: it deploys the `devkit` and `advisory` bundles and has no `devkit rules`,
  `devkit gate`, `devkit workflow` or `devkit run` (they fail with `HARNESS_COMMAND_UNAVAILABLE`). Adding the harness
  later replaces the `devkit-dist` requirement with the `devkit-agt` one in the same dependency group.
- `devkit-docs` brings the harness and the auto-selected `docs` bundle (`docs:core`) without the SDD lifecycle. It
  also brings `devkit-essential`, whose auto-selected `essential` bundle (`essential:subagents`) deploys the generic
  `role-worker`, `scout`, `reviewer`, `implementer` and `moonshot` subagents and the orchestration stance document.
  `uv run devkit remove spec` removes lifecycle assets and routing guidance, but installed devkit-spec extensions
  remain active: a document-only runtime omits devkit-spec. Restore docs after an explicit opt-out with
  `uv run devkit add docs`.
- `devkit-spec` brings `devkit-docs` (the `devkit docs` commands and the document model), `devkit-agt` and the
  auto-selected `docs` and `spec` bundles: the `/spec` entry skill, the spec-driven delivery workflows (with the generated
  `devkit-workflow` skill) and the `devkit spec` commands. Declare it only when
  the user wants spec-driven delivery ([Bundle Recommendations](install/bundle-recommendations.md) lists the
  evidence); never declare `devkit-agt` next to it.
- `devkit-adaptive` (optional) owns the opt-in `adaptive-dev` kernel bundle and the `devkit adaptive` extensions, plan, boundary and context commands, and brings the document system and harness without devkit-spec; install it for adaptive development or for a domain bundle built on the kernel.
- `devkit-catalog` (optional) adds opt-in bundles that deploy nothing until selected; add it only when a
  [recommended bundle](install/bundle-recommendations.md) comes from it. It requires `devkit-essential` too, so the
  `essential` bundle deploys even with devkit-dist alone.
- Both packages require Python 3.12 or newer; the project's `requires-python` must allow 3.12 (the route documents
  cover a project that does not).
- `--no-build-package pyyaml` prevents a new source build; after installation, check the runtime binding because uv
  can reuse a cached wheel. Compatible binary wheels do not require local LibYAML headers.
- A local integration or composed proposal acceptance whose target moved since the branch was cut (`devkit-agt`)
  builds its merge with `git merge-tree --write-tree` at preparation and again at integration, which needs Git 2.38
  or newer; older Git refuses only that case (`WORKTREE_GIT_UNSUPPORTED`).
- Release wheels are an alternative only when `gh release view --repo mjkimR/devkit` lists `devkit_dist-*.whl` and
  `devkit_agt-*.whl` (and `devkit_catalog-*.whl` when needed); a `devkit-agt` wheel installation also names the
  `devkit-dist`, `devkit-core`, `devkit-cli` and `devkit-advisory` wheels of that release. Never mix Git and wheel sources for these packages.
- Upgrading later, when the requirement names no ref (the commands above): `uv lock --upgrade-package devkit-agt
  --upgrade-package devkit-dist --upgrade-package devkit-core --upgrade-package devkit-cli --upgrade-package
  devkit-advisory` (plus `--upgrade-package devkit-spec --upgrade-package devkit-docs` when `devkit-spec` is declared, and
  `--upgrade-package devkit-catalog` when declared, and `--upgrade-package devkit-adaptive --upgrade-package devkit-docs` when devkit-adaptive is declared,
  and `--upgrade-package devkit-essential` with any of devkit-docs, devkit-spec, devkit-adaptive or devkit-catalog), then
  `uv sync` and `uv run devkit sync`.
- Upgrading from a release whose `docs` bundle carried the generic subagents: one `uv run devkit sync` deploys them
  from the `essential` bundle. Rename each `[subagents.roles."docs:<subagent>"]` entry to `"essential:<subagent>"`,
  because a remaining `docs:<subagent>` key fails `devkit sync`, and move each override under
  `.devkit/overrides/docs/subagents/` to `.devkit/overrides/essential/subagents/`
  (migration table in `CAP-DIST-essential-bundle`). `doc-writer` stays in
  the `docs` bundle.
- The catalog's `maintenance` bundle is removed: before upgrading devkit-catalog, drop a `maintenance` selection with
  `uv run devkit remove maintenance`. Its sweep is the `code-sweep` skill of `essential:skills`; select
  `essential:skills` only after the `SPEC-dispatch-package` cutover removes same-name user-global skills, because a
  same-name user-global skill can shadow the project copy
  ([Bundle Recommendations](install/bundle-recommendations.md) states when to select it).
- Upgrading a pinned requirement: when `pyproject.toml` pins a ref (`rev = ...` under `[tool.uv.sources]`, or
  `@<ref>` in the Git URL), `uv lock --upgrade-package` keeps the pinned commit and changes nothing. Re-declare each
  pinned devkit requirement with the new ref instead, for example
  `uv add --no-build-package pyyaml --dev "devkit-agt @ git+https://github.com/mjkimR/devkit.git@<new-ref>#subdirectory=packages/devkit-agt"`,
  then `uv sync` and `uv run devkit sync`.
- Upgrading across 0.2.0: the moved packages' Git URLs change their `subdirectory=` path
  ([0.2.0 path migration](#020-path-migration)). Re-declare each requirement whose path changed with the new path.
- devkit has no MCP server. A project that set up devkit's MCP server with an earlier version removes it by hand when
  upgrading, because no devkit command does:
  - before relocking, drop a `devkit-mcp` requirement and the `mcp` extra of `devkit-agt` (`devkit-agt[mcp]` becomes
    `devkit-agt`) from `pyproject.toml`;
  - delete an `[mcp]` table from `.devkit/config.toml` and `.devkit/config.local.toml`: devkit now rejects it as an
    unknown key (`CONFIG_INVALID`, or `CONFIG_LOCAL_KEY_FORBIDDEN` in the local file);
  - delete the `devkit` server entry from `.mcp.json`, `.codex/config.toml` or `.agents/mcp_config.json` and keep every
    other entry.
- When upgrading, list bundles with `devkit status --bundles`, read host hook reports in `devkit status` and roll back
  an interrupted sync with `devkit sync --recover`; the shared store and maintenance run record commands are gone.
  A leftover `[shared]` or `[maintenance]` table in `.devkit/config.toml` is ignored with a
  `CONFIG_TABLE_DEPRECATED` notice; delete it.
- `devkit-docs` (installed with `devkit-spec` or `devkit-adaptive`) brings the pytest plugin `devkit-contract`, which
  every pytest run of that environment loads and which validates `@pytest.mark.contract` markers as capability rule
  IDs. An invalid marker now warns and its test still runs; `--contract-strict` (or the ini option
  `contract_strict = true`) restores the collection error, and under `filterwarnings = error` an invalid marker fails
  its module's collection. A test carrying the project's own `contract` marker warns too: add `-p no:devkit-contract`
  to the project's pytest `addopts` and keep `contract` in its own `markers`. Managed rule tests that
  `devkit rules test` runs carry devkit's own rule IDs, so in a consumer project they warn as unresolved and need no
  action. After upgrading, run `uv sync` before testing.
- Evidence sources are optional: `devkit docs evidence` reads the pytest collection alone until the project declares
  a suite pytest does not collect in `[[tool.docs.evidence.sources]]` of `.devkit/config.toml` (`name`, `command`,
  optional `cwd`, `setup` and `capabilities`). A source with `capabilities` runs only when the report or lookup
  selects one of them, and a key it writes outside them never counts. A source that exits `69`, or whose bare
  command is not on `PATH`, is unavailable: the report continues with the warning `EVIDENCE_SOURCE_UNAVAILABLE` and
  its `setup` as the fix. An invalid, unresolved or out-of-scope key warns `EVIDENCE_MARKER_INVALID` and is dropped;
  every other failure of a source stops the report with `EVIDENCE_SOURCE_FAILED`.

### 0.2.0 path migration

Release 0.2.0 moved these packages in the repository, so a Git URL or `[tool.uv.sources]` entry written for an
earlier release names a `subdirectory` that no longer exists. Replace the old path with the new one; the distribution
names stay the same. `devkit-dist`, `devkit-docs`, `devkit-spec` and `devkit-adaptive` keep their paths.

| Distribution | Old `subdirectory=` | New `subdirectory=` |
| --- | --- | --- |
| `devkit-agt` | `packages/devkit` | `packages/devkit-agt` |
| `devkit-advisory` | `packages/devkit-advisory` | `libs/devkit-advisory` |
| `devkit-cli` | `packages/devkit-cli` | `libs/devkit-cli` |
| `devkit-core` | `packages/devkit-core` | `libs/devkit-core` |
| `devkit-essential` | `packages/devkit-essential` | `bundles/devkit-essential` |
| `devkit-catalog` | `packages/devkit-catalog` | `bundles/devkit-catalog` |
| `devkit-starter` | `packages/devkit-starter` | `bundles/devkit-starter` |
| `devkit-dispatch` | `packages/devkit-dispatch` | `extensions/devkit-dispatch` |
| `devkit-viewer` | `packages/devkit-viewer` | `extensions/devkit-viewer` |

### Adaptive development

For a user-approved adaptive development path, declare devkit-adaptive, which brings devkit-docs and the harness using the package commands above;
no devkit-spec requirement is needed. Select `uv run devkit add adaptive-dev` and inspect
`uv run devkit get-context adaptive-dev`.

Try `/adaptive-dev Cut test time in half without losing coverage` even under SDD.
The Host uses `uv run devkit config task-approach` to select this request once and validate its
original choice on follow-up and resume. The next ordinary request inherits the shared default.
Inspect it with `uv run devkit config show`. Only to make adaptive development the project default,
set the following in shared `.devkit/config.toml`.

```toml
[development]
approach = "adaptive-dev"
```

`/adaptive-dev` handles adaptive discovery, research, implementation and
actual-usage verification. Kernel roles are delegated where useful and are not mandatory phases. The coordinator keeps
`.devkit/adaptive-dev.md` current with the template's headings and a `Source:` line, which
`uv run devkit adaptive context check` checks. Leave that project-owned file available to normal version control and preserve
its bytes during installation. No complete backlog or SDD Unit is needed before the first useful action.

During an active adaptive task, mentioning caching leaves the current work running.
Use `/steer consider caching` to request a decision or `/steer converge` to finish existing results
and leave follow-ups as notes. Restoring a session keeps convergence until `/steer resume`.
See [the steering controls](../packages/devkit-adaptive/README.md#steering-an-active-task).

The absent approach defaults to `sdd` and has no local or environment override; selecting the adaptive-dev bundle
never changes that value. Adaptive development requires no eventual graduation or reconstructed delivery history. Do
not implicitly remove existing SDD assets or reopen its history. An adaptive task creates no SDD lifecycle records. Independent SDD work keeps its approvals and bound artifact checks. The Host independently verifies the
branch, integrates its explicit name under ordinary approval, route and cleanup safeguards, then verifies the
synchronized landed runtime before completion. Retain project checks and use a separately requested verified
[baseline procedure](install/adaptive-dev-sdd-adoption.md) for voluntary SDD adoption; installing assets or changing
the approach establishes no verified SDD baseline.

Recommend selecting discovery and research with `uv run devkit add deep-research` during installation; follow
[Bundle Recommendations](install/bundle-recommendations.md) for its optional packages and selection approval.

## Step 4: Recommend bundles

After the base installation, follow [Bundle Recommendations](install/bundle-recommendations.md): match the repository
against each opt-in bundle, present the recommendations with their evidence, and select the approved ones.
Strongly recommend selecting `uv run devkit add deep-research` as an optional addition, even before the user asks
for research or idea discovery. Explain that it requires devkit-catalog and devkit-docs, which brings the harness.
Its two entries require explicit user invocation; selection starts no research and adds no always-loaded guidance
or registered research subagents. Declining it does not block installation.

## Step 5: Verify and report

```bash
uv run devkit sync --check   # readiness: exit 0 means the workspace matches the selection
uv run devkit gate status    # hooks installed (devkit-agt in Git repositories only)
git status --short           # what the installation changed
```

If `sync --check` fails, run `uv run devkit status` to diagnose: it lists every problem in the installed state at
once. It is a report, not a second readiness check.

Then report to the user:

- the route taken and anything you skipped or that needs their decision;
- installed packages and selected bundles with presets;
- every warning devkit printed (`[WARN]   (<CODE>) ...`) and what it means for them;
- the files to commit: `pyproject.toml`, `uv.lock`, `.devkit/config.toml`, `.devkit/installation.json`,
  `.devkit/.gitignore`, `AGENTS.md`, `.gitignore` changes and any seeded files;
- how a fresh clone restores the generated files: `uv sync`, then `uv run devkit sync --locked`.

Ask whether to commit. Do not commit on your own.

## Upgrading a project that used response-style

The catalog no longer provides `response-style`. The orchestration stance gives direct user replies a short
format preference. Host and project instructions govern the conversation language.

- If `[presets]` selects the bundle, run `uv run devkit remove response-style` before upgrading when possible.
  The same command works after upgrading.
- If you deleted the preset but `.devkit/installation.json` still records the deployment, check the provider.
  While it still loads, run `uv run devkit sync`. Removal would refuse an unselected bundle.
  If the provider is gone, the receipt keeps the selection and sync fails with `SELECTION_INVALID`.
  Run `uv run devkit remove response-style` to clear it.
- If the bundle is explicitly deselected or neither selected nor deployed, skip removal.

Keep the catalog package, other selections, `[presentation]` and user overrides. You can prune unused
`[bundles.response-style.variables]` settings. After upgrading, run `uv run devkit sync` and
`uv run devkit sync --check`. Inspect conflicts and any `ORPHAN_LEFT`, `OVERRIDE_RETAINED` or
`OVERRIDE_ORPHANED` warnings before reporting cleanup. Confirm that unchanged managed and projected skills,
the root pointer and the deployment record are gone.

## Personal checkout preferences

Keep personal settings in ignored `.devkit/config.local.toml`, for example:

```toml
[presentation]
language = "ko"
```

This sets the approval text preference. Run `uv run devkit sync` to update any selected templates that
inherit `presentation.language`. Explicit bundle variables take precedence. Personal output must be ignored and
untracked, including affected native projections. Shared receipt and root guidance remain canonical. Inspect the
result with `uv run devkit config show`. Governance and selection keys cannot be local.

`devkit worktree start` copies local preferences before setup into each new worktree; later edits
are independent and attach preserves an existing file or intentional absence. Raw Git worktrees and clones need
explicit provisioning. Do not commit the local file or render ledger.

## User-global installation

Only when the user asks for personal skills or subagents in every repository, outside any project: install devkit
once as a uv tool with the harness and the content package (`uv tool install <devkit-dist requirement> --with
<devkit-agt requirement> --with <content package requirement>`, each the Git requirement or wheel path of Step 3,
never a bare package name), then run `devkit add --global <bundle>[:<preset>]` (bare `devkit`: no project runs it). It
writes `~/.config/devkit/` and each host's user asset directories (`~/.claude/skills/`, `~/.agents/skills/`,
`~/.gemini/config/skills/` and their agent directories) and nothing in a repository. Only assets a bundle marks
`global_eligible` qualify; `GLOBAL_ASSET_INELIGIBLE` names the rest, so offer another preset instead. Check it with
`devkit status --global`; the [distribution reference](../docs/development/reference/distribution.md#user-global-scope)
has the details. Never move or delete an existing link or file under those directories yourself: report the paths a
`WORKSPACE_UNSAFE` or `SYNC_CONFLICT` names.

## Troubleshooting

| Code or symptom | Meaning | What to do |
| --- | --- | --- |
| `SYNC_CONFLICT` | A file devkit must write already exists with other content | List the named paths to the user; never delete them yourself. |
| `GUIDANCE_BLOCK_INVALID` | `AGENTS.md` has broken or duplicate `DEVKIT` markers | Show the markers to the user and fix them together. |
| `WORKSPACE_UNSAFE` | `AGENTS.md` is a symlink | Ask the user: make `AGENTS.md` the real file, or set `guidance_block = false`. |
| `GATE_HOOK_INSTALL_SKIPPED`, `GATE_HOOKS_PATH_SET` | `core.hooksPath` or a foreign hook layout keeps devkit's hooks out, so no gate runs | Report it; the installation is otherwise complete. |
| `GATE_HOOK_ENTRY_MISSING` from `devkit gate status` | An enabled gate's stage has no devkit hook entry | Run `uv run devkit gate install`, then `uv run devkit gate status` again; if hooks were skipped (`GATE_HOOK_INSTALL_SKIPPED`), report that instead. |
| `GLOBAL_SKILL_OVERLAP` | A skill is installed both in this workspace and globally, so a host sees two copies | Tell the user; removing one installation is their decision. |
| `SELECTION_INVALID` | A selected bundle's package is not installed, or a selected preset does not exist | Run `uv sync`, or remove the bundle with `uv run devkit remove <bundle>`. |
| `HARNESS_COMMAND_UNAVAILABLE`, `HARNESS_ENGINE_MISSING` | A harness command, or deployed rule, gate or workflow assets, with `devkit-dist` only | Tell the user; apply the `[FIX]` (switch to `devkit-agt`) only once they agree. |
| `RECEIPT_STALE` from `devkit sync --locked` | The committed receipt does not match the installed packages | Run a plain `uv run devkit sync` and include its changes in the commit. |
| uv reports `requires-python` incompatible | The project allows Python below 3.12 | Stop and ask the user (see the route document). |

## Verification ownership

When the repository delegates work or upgrades verification instructions, follow
[Verification ownership](install/verification-ownership.md) to separate worker-native checks from Host-owned
post-integration asynchronous verification without changing existing required commands.
