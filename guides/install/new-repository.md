# Route: New Repository

For an empty directory or a repository with only boilerplate (README, LICENSE, `.gitignore`). There is no code to
analyze, so the user's intent replaces the analysis. Entry point: [Installation Guide](../INSTALL_GUIDE.md).

## 1. Ask the user

Ask these in one message, with the defaults stated so the user can answer "defaults":

1. **Agents**: which coding agents will work here? devkit projects skills and subagents for `codex`,
   `claude-code` and `antigravity`. Default: the agent you are, plus any others the user names.
2. **Project kind**: what will the repository hold (language, a library or a service, documentation only)? This
   decides whether the root `pyproject.toml` is only devkit's tooling manifest or the project's own. Default: a
   tooling manifest only (`uv init --bare`); the project's own files come later.
3. **Workflow and documents** — Offer the harness by default. Ask whether they need document
   navigation, Cypher queries, or the paired Adaptive and SDD workflows. Include the selected
   runtime, extras and [bundle recommendations](bundle-recommendations.md) in one plan.
   If the runtime includes `devkit-docs`, include the [initial project documents](../INSTALL_GUIDE.md#create-the-initial-project-documents).
   If the user wants a draft, ask who needs to do what and how they will know it worked.
   Ask about Conventional Commits, skill authoring and optional checks only where relevant.

Then present the plan (the steps below with the chosen values) and wait for approval.

## 2. Initialize

```bash
git init -b main                                      # only when the directory is not a Git repository
uv init --bare --python 3.12 --no-workspace --name <repository-name>
```

- `uv init --bare` writes only a minimal `pyproject.toml`, devkit's tooling manifest. For a Python project the user
  wants scaffolded, use the layout they ask for (`uv init --lib` or `--app`) with `--python 3.12` or newer instead.
- `--no-workspace` keeps the new project out of a uv workspace that happens to contain the directory.

Create or extend the root `.gitignore` with at least:

```gitignore
.venv/
__pycache__/
```

## 3. Install devkit

Run [step 3](../INSTALL_GUIDE.md#step-3-package-sources) for the approved packages and verify
the runtime. Preview sync with the approved agents, then apply the same selection. This example targets Codex alone.

```bash
uv run devkit sync --dry-run --agent codex
uv run devkit sync --agent codex
```

- Repeat `--agent` per target. On first sync, omit it for all supported agents.
- Review `agents` in `.devkit/config.toml`, `.devkit/installation.json`, `.devkit/.gitignore`
  and the managed block in `AGENTS.md`. With the harness, check the hook dispatchers in step 5.
- For Claude Code, offer to add `@AGENTS.md` to `CLAUDE.md` if the import is missing.
  Sync leaves that file to the project.

## 4. Ignore the native projections

Check the warnings on first sync and again after bundle or agent changes. A successful sync can still
leave native skills and subagents visible to Git. Keep the project-owned files beside them visible.

- For `PROJECTION_NOT_IGNORED`, include the proposed root `.gitignore` changes in the plan.
  With approval, use the exact root-anchored patterns from the warning. A Codex example follows.

  ```gitignore
  /.agents/skills/devkit-playbook/SKILL.md
  /.agents/skills/devkit-playbook/agents/openai.yaml
  ```

  Inspect `git check-ignore -v -- <path>` for overriding rules. The warning lists at most ten
  paths at a time. Run `uv run devkit sync --check` again to see any remaining paths.
- For `PROJECTION_TRACKED`, report the indexed paths and leave the index alone. Adding ignore
  patterns cannot untrack them.
- For `PROJECTION_GIT_CHECK_FAILED`, report that Git coverage is unverified and inspect the
  diagnostic before claiming the projections are ignored.

## 5. Continue

1. Select bundles with [Bundle Recommendations](bundle-recommendations.md), using the approved plan.
   With docs, [verify the initial project documents](../INSTALL_GUIDE.md#create-the-initial-project-documents)
   and, if approved, [draft the first documents](#draft-the-first-documents) to the agreed extent.
2. With the harness, the `rules-check` commit gate (on by default) already runs `devkit-agt`'s built-in rules on every
   commit (Markdown links, secrets, committed binaries and logs, `devkit` command citations); rules from selected bundles
   join it. When the project has fast verification commands, offer to run them before every commit too:

   ```toml
   # .devkit/config.toml
   [gates.settings.verify-commands]
   commands = ["just lint-check"]
   ```

   Call tools through `uv run` or a recipe runner; Git hooks do not have `.venv/bin` on `PATH`.
3. Verify and report as in [Installation Guide, step 5](../INSTALL_GUIDE.md#step-5-verify-and-report). Suggest adding
   the [group-aware restore commands](../INSTALL_GUIDE.md#keep-the-projects-dependency-group) to the project's README or setup recipe.

### Draft the first documents

1. Start with the user's answers. In `ARCH-01-introduction-and-goals`, record the problem, intended
   outcome, success criteria and explicit non-goals. If the user names a lasting project goal, capture
   it in a short file under `docs/direction/steering/`. For example, create `access.md` with “Keep
   checkout usable with a keyboard.” Sync leaves Steering to the project.
2. Sketch the actors and external systems in `ARCH-03-context`. Define project terms in
   `docs/reference/background/glossary.md` as they come up.
3. Draft one use case and its capability from the [templates](../INSTALL_GUIDE.md#create-the-initial-project-documents).
   For example, the use case describes how a merchant downloads the selected orders.
   The capability specifies which rows and columns appear in the CSV.
4. Keep unbuilt behavior and proposed architecture at `status: planned`. Fill in the remaining chapters
   as the design takes shape. Add setup and verification commands to `docs/reference/development/`
   once you can run them successfully.

### Development entries

If the user approved SDD or Adaptive, follow [Select development](../INSTALL_GUIDE.md#select-development)
for both entries. Keep the [project default](../INSTALL_GUIDE.md#adaptive-development) separate.

## 6. Optional task recipes

The example below assumes the harness. Omit its rules command for distribution only.
Keep an existing task interface. When the project needs a justfile, add only recipes for real commands.
For a Node project that already defines `test`, `format` and `lint` scripts, this is one possible composition;
verify those scripts and their prerequisites first:

```just
# Run the project's tests
test:
    npm test

# Apply the project's formatter
fix:
    npm run format

# Run full local verification
verify:
    npm run lint
    npm test
    uv run devkit rules check
```

`test`, `fix` and `verify` are examples, not required names. Omit recipes the project does not need. If it uses
rules autofixes, add `uv run devkit rules fix` to its repair task explicitly. Run these examples from the Git
root. The full local `verify` recipe includes rules for a manual run; commit gates already run `rules-check`,
so select only suitable fast native checks there as shown in
[Existing Repository, native verification](existing-repository.md#reuse-native-verification-commands).
Selecting a recipe for a gate is explicit and independent of the presence of a justfile.

For delegated work or verification-guidance upgrades, apply [Verification ownership](verification-ownership.md).
Keep the project's native commands and CI requirements; sync does not rewrite project-owned verification prose.
