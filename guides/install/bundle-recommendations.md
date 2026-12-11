# Bundle Recommendations

How to choose opt-in bundles after the base installation. Entry point: [Installation Guide](../INSTALL_GUIDE.md).

A bundle is a set of assets; a preset selects part of it. `devkit` and `advisory` (and `harness` with `devkit-agt`,
`docs` with `devkit-docs`, `docs` and `spec` with `devkit-spec`, and `essential:subagents` with `devkit-docs` or
`devkit-catalog`, which bring `devkit-essential`) are deployed automatically; every other bundle deploys nothing until `uv run devkit add <bundle>[:<preset>]` selects
it. Strongly recommend `uv run devkit add deep-research` as an optional addition during installation.
Recommend other bundles only on evidence from the repository or the user's answers, and select only what the user
approves.

## 1. See what is available

```bash
uv run devkit status --bundles
```

`devkit status --bundles` prints every installed bundle with its presets, default preset and selection state.
Bundles from `devkit-catalog` appear only once that package is installed (see
[Installation Guide, step 3](../INSTALL_GUIDE.md#step-3-package-sources)); install it only when a bundle you
recommend comes from it.

## 2. Match the repository

Recommend selecting `uv run devkit add deep-research` during installation without waiting for a research request.
It provides explicit discovery and research entries without always-loaded guidance or registered research subagents.
Explain that it requires devkit-catalog and devkit-docs, which brings the harness even to a distribution-only installation.
Selection starts no research; each entry still requires explicit user invocation.
If the user declines the packages or bundle, continue installation without it.

| Bundle (package) | Recommend when | Preset |
| --- | --- | --- |
| `docs` (`devkit-docs`) | The user wants document formats and validation without mandatory SDD. | Auto-selected `core`: writing instructions, document rules, shared templates, steering context and the `doc-writer` role. devkit-docs also brings the auto-selected `essential:subagents`: the generic subagents and the orchestration stance document. Optional `docs:docs-skeleton` seeds absent files. Install devkit-docs instead of devkit-agt. |
| `spec` (`devkit-spec`) | The user wants spec-driven delivery (specs with acceptance criteria, planned and reviewed changes, a Living Spec under `docs/`), or the repository already requires SDD feature delivery. | Not selected with `devkit add`: declare `devkit-spec` instead of `devkit-agt` ([Installation Guide, step 3](../INSTALL_GUIDE.md#step-3-package-sources)) and sync; default `core` deploys the `/spec` entry skill and its stage skills, the spec delivery workflows with the generated `devkit-workflow` skill, lifecycle rules, its own subagents and the role files of its review and research roles; docs:core supplies shared writing instructions and document rules; the auto-selected `essential:subagents`, which devkit-docs brings, supplies the generic `role-worker`, `scout`, `reviewer` and `implementer` subagents those role files run on, the brief-only `moonshot` subagent proposal Planning spawns, and the orchestration stance document the spec orchestration skills build on. `docs-skeleton` (`uv run devkit add docs:docs-skeleton`) seeds absent `docs/` files. |
| `harness:run` (built in, `devkit-agt`) | The repository has tests, linters or type checks that agents run. | Adds one `AGENTS.md` line sending agents to `devkit run` for bounded command output. |
| `git-commits` (built in) | `git log --format=%s -n 50` shows mostly `type(scope): subject`, or the user wants Conventional Commits. | Default `core`: the convention and an `AGENTS.md` pointer to it. |
| `authoring` (built in, `devkit-agt`) | The repository contains agent skills (`SKILL.md`) or playbooks. | `skill-authoring`: the `agent-asset-writing` instruction, the restructuring playbook, the size rule and the wording rule. |
| `authoring` (built in, `devkit-agt`) | The root `AGENTS.md` or `CLAUDE.md` is long or grows often. | `agent-guide-authoring` |
| `authoring` (built in, `devkit-agt`) | Both of the above. | Default `all` |
| `advisory:python` (built in) | The project depends on `devkit-advisory` at runtime, or builds Python CLIs that agents consume. | Adds the Python library guide and `RULE-advisory-unique-code` (run by `devkit-agt`). |
| `command-design` (`devkit-catalog`) | The project is creating or extending justfile recipes, CLI commands or MCP tools and needs to keep entry points purposeful. | Default `core`: one conditional instruction; no runtime code, automatic registration or always-loaded guidance. Works with devkit-dist alone. |
| `cli-tool` (`devkit-catalog`) | The repository builds, or the user plans, a Python command-line tool that agents run. | Default `all`: the `cli-tool-structure` instruction (click, `devkit-cli`, the required feature layout, import budget) and five structure rules run by `devkit-agt`; `guide`: the instruction only (the preset to take with `devkit-dist` alone). |
| `adaptive-dev` (`devkit-adaptive`) | The user wants to discover and build an idea without per-change SDD records, with resumable current product context. | Explicit `core`, its only preset: the orchestration kernel with `/adaptive-dev`, the `planner`, `implementer`, `reviewer`, `documenter` and `clarifier` role overlays on the `essential` bundle's generic subagents, the current-context template and the pointer guidance; no subagent of its own. A domain bundle extends it through its `adaptive/extension.toml`. Install devkit-adaptive, which brings devkit-docs, the harness and the `devkit adaptive` commands, choose shared adaptive-development policy ([Installation Guide, adaptive development](../INSTALL_GUIDE.md#adaptive-development)), then `uv run devkit add adaptive-dev`. No devkit-spec dependency. |
| `deep-research` (`devkit-catalog`) | Strongly recommend during installation as an optional addition for idea discovery and bounded research; no prior research request is needed. | Explicit `core`: discovery interviews, explores and pressure-tests half-formed ideas in conversation; research retains one indexed material per investigation under `docs/materials/`. Both entries require explicit user invocation, with optional local roles and no always-loaded guidance or registered research subagents. Install devkit-docs plus devkit-catalog, then `uv run devkit add deep-research`; devkit-docs brings the harness. It works under either development approach and needs no devkit-spec. |
| `app-uiux-improve` (`devkit-catalog`) | The user asks for an explicitly invoked UI/UX improvement entry for a software interface (web or desktop application, dashboard, admin tool, settings or responsive views). | Explicit `core`: proportionate object framing from the project's OOUX documents when present, local optional design/research/critique roles and, on the user's selection, a briefed session of a separately installed Impeccable; requested implementation and checks follow the consumer workflow. Dist and catalog suffice; `uv run devkit add app-uiux-improve` selects assets without starting work, installing Impeccable or changing development approach. |
| `design-explore` (`devkit-catalog`) | The user asks for an explicit general solution design entry for architecture, models, module boundaries or workflows. | Explicit `core`: optional local premise explorers, researcher and critic; useful mechanisms and tradeoffs in conversation unless another destination is requested. Dist and catalog suffice; `uv run devkit add design-explore` starts no work, changes no policy and grants no implementation authority. |
| `pilot-debrief` (`devkit-catalog`) | The user pilots a workflow, skill or tool change, or wants to debrief a troubled agent session. | Explicit `core`: one user-invoked skill with an optional start-mode observation log under the ignored `.devkit/transient/pilot-debrief/` and a conversation-first, root-cause-grouped debrief; no subagent or always-loaded guidance. Dist and catalog suffice under either development approach; selected feedback goes through `spec-feedback` when it is projected under SDD. `uv run devkit add pilot-debrief` starts no work. |
| `response-style` (`devkit-catalog`) | The user wants answer-first replies that keep decision-critical facts, or a configurable default conversation language. | Default `all`: the `response-style` skill and an `AGENTS.md` line; `[presentation] language = "ko"` supplies an inherited Korean default; an explicit `[bundles.response-style.variables] language` value wins. Run sync after edits. |
| `essential` (`devkit-essential`, brought by devkit-docs or devkit-catalog) | Recommend no selection yet: until the `SPEC-dispatch-package` cutover removes same-name user-global skills, projects do not select `essential:skills`, because a same-name user-global skill can shadow the project copy. After that cutover, recommend it when the user wants explicitly invoked orchestration, decision briefs, a periodic code sweep, review triage or skill polishing. | Opt-in `skills`, selected next to the default as `essential = ["subagents", "skills"]` under `[presets]`: the user-invoked `orchestrate`, `decision-brief`, `code-sweep` (CLI surface, refactoring, performance, test-suite and docs-drift findings up to one decision round; the caller applies agreed findings), `review-triage` and `polish-skill` skills. Selection runs nothing. User-global installation is left to the explicit global add call of `SPEC-dist-global-scope`; no preset installs globally by default. |
| `orchestrate-codex` (`devkit-dispatch`) | The user leads from Antigravity and wants to hand bounded work to Codex. | One user-invoked skill, projected for the Antigravity host only and marked `global_eligible`. Its runs call `devkit codex`, so the user needs the global devkit tool with `devkit-dispatch` (the release `tool` installation carries it). Default: install it globally with `devkit add --global orchestrate-codex` through that tool ([Installation Guide, user-global installation](../INSTALL_GUIDE.md#user-global-installation)). If the project declares `devkit-dispatch`, select it per project with `uv run devkit add orchestrate-codex` instead. Selection runs nothing. |

With `devkit-dist` alone, recommend no `devkit-agt` bundle, no `spec` and no rule asset (`advisory:python`, `cli-tool` other than
`cli-tool:guide`): nothing runs them.
For other bundles, do not recommend one without evidence for it. When a signal is weak (for example a few Conventional Commits
among many free-form messages), mention it as optional.

## 3. Present and select

Show the recommendations as a short table: bundle and preset, evidence, what it adds. Then, for the approved ones:

```bash
uv run devkit add <bundle>[:<preset>] ...     # one command may name several bundles
uv run devkit add --dry-run <bundle>          # preview the files first when unsure
```

- `devkit add` merges presets into what a bundle already deploys. To replace a bundle's presets instead, use
  `uv run devkit sync --preset <bundle>:<preset>`.
- Selections are recorded by preset name in `.devkit/config.toml`, so later upstream changes to a default preset
  never change them.
- New skills and playbooks create native projections: update the root `.gitignore` as described in
  [New Repository, section 4](new-repository.md#4-ignore-the-native-projections).
- Removing later: `uv run devkit remove <bundle>`.

## 4. Beyond the listed bundles

- **Project-specific assets**: when the analysis shows conventions that recur but no bundle covers (a release
  procedure, a domain rule), do not write them during installation. Tell the user devkit can ship them as an
  in-repository bundle and point to the `in-repo-bundle` instruction: `uv run devkit get-context devkit`.
- **Changing a deployed asset**: `uv run devkit override create <bundle>:<asset>` copies it to
  `.devkit/overrides/` for editing.
