# Bundle Recommendations

Use this list when planning the installation. Select bundles after installing their providers.
See the [runtime table](../INSTALL_GUIDE.md#choose-the-runtime) for packages and automatic selections.
A package supplies commands. A bundle preset selects assets. An extra adds runtime dependencies.

Recommend `uv run devkit add deep-research` as an optional addition. For local Codex CLI on POSIX,
also recommend [the compaction reminder](../INSTALL_GUIDE.md#codex-compaction-reminder) on new installs
and upgrades. For other choices, give repository evidence or the user's stated need.
Obtain approval for any extra packages and selections.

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
| `docs` (`devkit-docs`) | The user needs document rules, graph navigation or UX matrices. | Auto-selected `core` provides writing instructions, templates, document rules and `doc-writer`. Core also [creates missing project documents](../INSTALL_GUIDE.md#create-the-initial-project-documents). [Cypher](../INSTALL_GUIDE.md#document-graphs-and-optional-extras) uses a Python extra. |
| `context-reminder` (`devkit-dist`) | The project selects local Codex CLI on POSIX. Offer it even without SDD or Adaptive. | Optional `core` prompts the Host to refresh after compaction. With approval, run `uv run devkit add context-reminder` and [verify the hook](../INSTALL_GUIDE.md#step-5-verify-and-report). Manual [Host notes](../../docs/reference/development/reference/working-context.md) work without it. |
| `development` (`devkit-development`) | The user wants SDD or Adaptive. | Explicit `uv run devkit add development` supplies `/spec`, delivery workflows, `/adaptive-dev`, `/steer`, roles and templates together. Keep the [project default](../INSTALL_GUIDE.md#adaptive-development) separate from installation and [SDD adoption](adaptive-dev-sdd-adoption.md). |
| `harness:run` (built in, `devkit-agt`) | The repository has tests, linters or type checks that agents run. | Adds one `AGENTS.md` line sending agents to `devkit run` for bounded command output. |
| `harness:shared-code` (built in, `devkit-agt`) | Several features or packages share helpers or components, and agents keep writing second versions of them. | Adds rules for the markers that `devkit shared map` reads and a warning for equal Python functions. Needs `[tool.shared]` in `.devkit/config.toml` ([reference](../../docs/reference/development/reference/shared.md)). |
| `git-commits` (built in) | `git log --format=%s -n 50` shows mostly `type(scope): subject`, or the user wants Conventional Commits. | Default `core`: the convention and an `AGENTS.md` pointer to it. |
| `authoring` (built in, `devkit-agt`) | The repository contains agent skills (`SKILL.md`) or playbooks. | `skill-authoring`: the `agent-asset-writing` instruction, the restructuring playbook, the size rule and the wording rule. |
| `authoring` (built in, `devkit-agt`) | The root `AGENTS.md` or `CLAUDE.md` is long or grows often. | `agent-guide-authoring` |
| `authoring` (built in, `devkit-agt`) | Both of the above. | Default `all` |
| `advisory:python` (built in) | The project depends on `devkit-advisory` at runtime, or builds Python CLIs that agents consume. | Adds the Python library guide and `RULE-advisory-unique-code` (run by `devkit-agt`). |
| `command-design` (`devkit-catalog`) | The project is creating or extending justfile recipes, CLI commands or MCP tools and needs to keep entry points purposeful. | Default `core`: one conditional instruction; no runtime code, automatic registration or always-loaded guidance. Works with devkit-dist alone. |
| `cli-tool` (`devkit-catalog`) | The repository builds, or the user plans, a Python command-line tool that agents run. | Default `all`: the `cli-tool-structure` instruction (click, `devkit-cli`, the required feature layout, import budget) and five structure rules run by `devkit-agt`; `guide`: the instruction only (the preset to take with `devkit-dist` alone). |
| `deep-research` (`devkit-catalog`) | Strongly recommend during installation as an optional addition for idea discovery and bounded research; no prior research request is needed. | Explicit `core`: discovery interviews, explores and pressure-tests half-formed ideas in conversation; research retains one indexed material per investigation under `docs/reference/materials/`. Both entries require explicit user invocation, with optional local roles and no always-loaded guidance or registered research subagents. Install devkit-catalog with a runtime providing devkit-docs, then `uv run devkit add deep-research`; devkit-docs brings the harness. It works under either development approach and needs no devkit-development. |
| `app-uiux-improve` (`devkit-catalog`) | The user asks for an explicitly invoked UI/UX improvement entry for a software interface (web or desktop application, dashboard, admin tool, settings or responsive views). | Explicit `core`: proportionate object framing from the project's OOUX documents when present, local optional design/research/critique roles and, on the user's selection, a briefed session of a separately installed Impeccable; requested implementation and checks follow the consumer workflow. Dist and catalog suffice; `uv run devkit add app-uiux-improve` selects assets without starting work, installing Impeccable or changing development approach. |
| `design-explore` (`devkit-catalog`) | The user asks for an explicit general solution design entry for architecture, models, module boundaries or workflows. | Explicit `core`: optional local premise explorers, researcher and critic; useful mechanisms and tradeoffs in conversation unless another destination is requested. Dist and catalog suffice; `uv run devkit add design-explore` starts no work, changes no policy and grants no implementation authority. |
| `pilot-debrief` (`devkit-catalog`) | The user pilots a workflow, skill or tool change, or wants to debrief a troubled agent session. | Explicit `core`: one user-invoked skill with an optional start-mode observation log under the ignored `.devkit/transient/pilot-debrief/` and a conversation-first, root-cause-grouped debrief; no subagent or always-loaded guidance. Dist and catalog suffice under either development approach; selected feedback goes through `spec-feedback` when it is projected under SDD. `uv run devkit add pilot-debrief` starts no work. |
| `essential` (`devkit-essential`, brought by devkit-docs or devkit-catalog) | The user wants explicitly invoked orchestration, a comparison of conventional and ambitious designs, decision briefs, a periodic code sweep, code review with P1, P2 and trivial P3 fixes, skill polishing, a task retrospective, a product review, capture of a task as a repository skill, Knowledge curation on request or a focused review of missing documentation with an optional Intent interview about choices that affect future work. Answer freely or skip a question, a topic or the whole interview without authorizing edits. A user-global skill of the same name can shadow the project copy, so first make the check in [`CAP-DIST-essential-bundle`](../../docs/behavior/capabilities/distribution/CAP-DIST-essential-bundle.md). | Opt-in `skills`, selected next to the default as `essential = ["subagents", "skills"]` under `[presets]`: the user-invoked `kit-orchestrate`, `kit-moonshot`, `kit-decision-brief`, `kit-code-sweep` (MCP and CLI surface, cleanup, performance, tests, docs drift, docs compress and docs split, up to one decision round; the caller applies agreed findings), `kit-review-triage`, `kit-polish-skill`, `kit-retro`, `kit-product-review`, `kit-skillify`, `kit-knowledge` and `kit-docs-enrich` skills. Selection runs nothing. User-global installation is left to the explicit global add call of `SPEC-dist-global-scope`; no preset installs globally by default. |
| `orchestrate-codex` (`devkit-dispatch`) | The user leads from Antigravity and wants to hand bounded work to Codex. | One user-invoked skill, projected for the Antigravity host only and marked `global_eligible`. Its runs call `devkit codex`, so the user needs the global devkit tool with `devkit-dispatch` (the release `tool` installation carries it). Default: install it globally with `devkit add --global orchestrate-codex` through that tool ([Installation Guide, user-global installation](../INSTALL_GUIDE.md#user-global-installation)). If the project declares `devkit-dispatch`, select it per project with `uv run devkit add orchestrate-codex` instead. Selection runs nothing. |

With `devkit-dist` alone, recommend no `devkit-agt` bundle, no `development` and no rule asset (`advisory:python`, `cli-tool` other than
`cli-tool:guide`): nothing runs them.
For other bundles, do not recommend one without evidence for it. When a signal is weak (for example a few Conventional Commits
among many free-form messages), mention it as optional.

## 3. Present and select

Show the recommendations as a short table: bundle and preset, evidence, what it adds. Then, for the approved ones:

```bash
uv run devkit add --dry-run <bundle>[:<preset>]
uv run devkit add <bundle>[:<preset>]         # one command may name several bundles
```

- `devkit add` merges presets into what a bundle already deploys. To replace a bundle's presets instead, use
  `uv run devkit sync --preset <bundle>:<preset>`.
- Selections are recorded by preset name in `.devkit/config.toml`, so later upstream changes to a default preset
  never change them.
- Check the new native skills and subagents for Git ignore coverage as described in
  [New Repository, section 4](new-repository.md#4-ignore-the-native-projections).
- Removing later: `uv run devkit remove <bundle>`. For `context-reminder`, first check
  [registration ownership in each checkout](../../docs/reference/development/reference/host.md#remove-the-reminder-in-each-checkout).

## 4. Beyond the listed bundles

- **Project-specific assets**: when the analysis shows conventions that recur but no bundle covers (a release
  procedure, a domain rule), do not write them during installation. Tell the user devkit can ship them as an
  in-repository bundle and point to the `in-repo-bundle` instruction: `uv run devkit get-context devkit`.
- **Changing a deployed asset**: `uv run devkit override create <bundle>:<asset>` copies it to
  `.devkit/overrides/` for editing.
