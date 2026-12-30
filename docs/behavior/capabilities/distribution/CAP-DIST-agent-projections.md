---
id: CAP-DIST-agent-projections
title: "Native Agent Projections"
summary: "Projects role contracts and opt-in model levels into native Claude Code, Codex and Antigravity files, with inherited defaults and project mappings. Covers generic role limits and conditional Knowledge discovery by Scouts."
area: distribution
status: active
entrypoints:
  - packages/devkit-dist/src/devkit_dist/features/distribution/services/subagents.py
  - packages/devkit-dist/src/devkit_dist/features/distribution/services/installation/inventory.py
  - bundles/devkit-essential/src/devkit_essential/bundles/essential/bundle/subagents/role-worker.md
  - bundles/devkit-essential/src/devkit_essential/bundles/essential/bundle/subagents/scout.md
  - bundles/devkit-essential/src/devkit_essential/bundles/essential/bundle/subagents/reviewer.md
  - bundles/devkit-essential/src/devkit_essential/bundles/essential/bundle/subagents/implementer.md
  - bundles/devkit-essential/src/devkit_essential/bundles/essential/bundle/subagents/moonshot-designer.md
created_at: 2026-10-17
---

# [CAP-DIST-agent-projections] Native Agent Projections

Skills and subagents are projected into each selected agent's own directories. Every supported agent
(`codex`, `claude-code`, `antigravity`) is a target unless `agents` in `.devkit/config.toml` narrows the list; the
flags that set it are in the [reference](../../../reference/development/reference/distribution.md#sync-options), and `devkit bundle plan <source> --agent <name>`
previews the projections of a bundle before it is installed. User-global destinations and what may be installed
there are owned by `CAP-DIST-global-scope`.

## 1. Projection Matrix

| Agent | Kind | Destination | Source |
| --- | --- | --- | --- |
| `codex` | `skill` | `.agents/skills/<asset-id>/` | `source` or `variants.codex` directory |
| `codex` | `subagent` | `.codex/agents/<asset-id>.toml` | `variants.codex` `.toml` file, or the contract's `hosts.codex` block |
| `claude-code` | `skill` | `.claude/skills/<asset-id>/` | `source` or `variants.claude-code` directory |
| `claude-code` | `subagent` | `.claude/agents/<asset-id>.md` | `variants.claude-code` `.md` file, or the contract's `hosts.claude-code` block |
| `antigravity` | `skill` | `.agents/skills/<asset-id>/` | `source` or `variants.antigravity` directory |
| `antigravity` | `subagent` | `.agents/agents/<asset-id>.md` | `variants.antigravity` `.md` file, or the contract's `hosts.antigravity` block (rendered with `subagent: true`, `mainAgent: false`) |

Instructions, playbooks, documents and role contracts are not projected; they stay under `.devkit/managed/<bundle>/`
and are reached through `get-context`, playbook search or their paths.

## 2. Projection Rules

- **Skills**: the whole directory, supporting files and executable bits (`0755`) included. A skill with `variants`
  and no `source` gets no projection for an agent it has no variant for, reported like a subagent below
  (`ASSET_UNPROJECTED`). One skill directory has one owner: two bundles shipping a skill of the same id are a
  `BUNDLE_CONFLICT` even when their files agree.
- **Skill context prerequisite**: WHEN the synchronized bundle has a constitution, selected instructions or a
  declared `context_documents` directory, sync MUST prefix every deployed skill with its context-loading
  prerequisite, except a skill whose manifest entry sets `context_prerequisite = false`. A declared directory counts
  even when absent or empty. Without sources, skills receive no generated prerequisite; source bytes remain
  unchanged. The shared source-presence criterion is defined by `CAP-DIST-context-and-playbooks`
  (`packages/devkit-dist/tests/integration/features/distribution/test_guidance_block.py`).
- **Skill templates**: `.md.jinja` files, including `SKILL.md.jinja`, render with resolved bundle variables to
  `.md` before context prerequisites and native invocation settings are inserted. Projections contain rendered
  files only; plain Markdown stays literal. Rendered entry frontmatter and project overrides follow
  `CAP-DIST-manifest-spec`.
- **Skill invocation**: a skill declared with `invocation = "user"` gets each agent's native "explicit invocation
  only" setting in its projections; the managed copy omits native invocation settings. Claude Code: `SKILL.md` gains
  `disable-model-invocation: true` as the last frontmatter key (a frontmatter block is added when the file has
  none). `.agents/skills/` (Codex, shared with Antigravity): `agents/openai.yaml` gains
  `policy.allow_implicit_invocation: false`, appended to a shipped file that has no `policy` (its bytes are kept),
  written into its `policy` mapping otherwise (the file is re-serialized), or generated when the skill ships none.
  Antigravity has no such setting and follows the skill body. `auto` skills receive no native invocation setting.
- **Shared directory**: Codex and Antigravity both read `.agents/skills/`. Identical projections for both
  (including the generated `devkit-playbook` and `devkit-workflow` skills) are written once and stay while either
  agent is selected; differing bytes for one path are a collision error, so `codex` and `antigravity` skill
  variants of one asset must be identical (checked by `devkit bundle validate`).
- **Native subagents** (`variants`): one native file per supported agent, copied verbatim (`.toml` for Codex, `.md`
  for Claude Code and Antigravity). Native variants do not support templates. No conversion or key stripping: an agent without a variant gets no projection,
  and `devkit sync` reports it under `unprojected` and as an `ASSET_UNPROJECTED` notice (remedies: add the
  variant, ship a role contract, or narrow `agents`).
- **Role contracts** (`source`): one host-neutral Markdown file, optionally an explicit `.md.jinja` template, whose `hosts` table holds an explicit block per agent. Templates render and validate before any projection, including with no selected agents. Managed output and cited contract paths use final `.md` names; overrides retain raw template provenance. The projection is rendered deterministically from that block and its resolved model level (frontmatter keys for Claude Code and
  Antigravity, TOML keys plus `developer_instructions` for Codex), and the prompt is prefixed with the contract's
  managed path, its procedure skill and the host status. Only the host's allowlisted keys are accepted, a host with
  `status: unsupported` gets no file, and a contract that does not name every agent is invalid (`BUNDLE_INVALID`
  from `devkit bundle validate` and discovery). `emulated` and `unverified` projections tell the agent that the host
  does not enforce the boundaries itself.
- **Host configuration boundary**: selected `hook` assets manage only their receipt-recorded matcher groups in
  `.codex/hooks.json` (`CAP-HOST-lifecycle-observation`); foreign entries are
  preserved. devkit never touches other host settings, credentials, trust configuration or user-level instruction files. Outside `.devkit/` and the agent directories it writes only the guidance block of the root
  `AGENTS.md` and seeded files (`CAP-DIST-workspace-ownership`), and at global scope only the global state directory
  and the user asset directories of `CAP-DIST-global-scope`;
  `CLAUDE.md` is never written.

### Role Contract Format

```markdown
---
role: reviewer                      # equals the asset id and the projected file name
title: Reviewer
description: Reviews a change against its specification and returns findings with evidence.
skill: review                       # optional: the procedure the role executes
level: deep                         # optional: inherit | minimal | compact | lean | standard | deep | maximal; conflicts with native model/effort
hosts:
  claude-code:
    status: native                  # native | emulated | unsupported | unverified
    tools: [Read, Grep, Glob]       # allowed: tools, disallowedTools, model, permissionMode, maxTurns,
                                    #   skills, memory, background, omitClaudeMd, effort, isolation, color
  codex:
    status: emulated
    sandbox_mode: read-only         # allowed: model, model_reasoning_effort, sandbox_mode
  antigravity:
    status: native
    tools: [view_file, grep_search] # allowed: tools, model, commandExecutionPolicy, skills, plugins
    commandExecutionPolicy: "off"
---
# Reviewer
... the prompt, verbatim ...
```

Values are strings, integers, booleans or lists of strings. The rendered `description` (`<title>. <description>`)
is a quoted scalar whose line breaks are escaped, never folded. Because every supported agent is a target by
default, a contract names all three hosts (`status: unsupported` for a host that gets no file). The contract
stays under `.devkit/managed/<bundle>/` and may be overridden like any asset; its cited path follows
`CAP-DIST-workspace-ownership` §3, and at global scope `CAP-DIST-global-scope#global-contract-citation`.

Keys of the form `x-<name>` (`x-[a-z][a-z0-9-]*`, any YAML value) are extension keys for tools built on devkit
(for example `x-model-profile`, `x-git-actions`). devkit validates only their shape, never renders or interprets
them; they stay readable in the managed copy and in `read_contract(...).extensions`. Any other unknown key is
rejected.

### Generic Development Subagents

The auto-selected `essential` bundle's `subagents` preset ships the generic development subagents `role-worker`,
`scout`, `reviewer` and `implementer` (`ADR-generic-subagents-in-docs-bundle`, `ADR-essential-delegation-package`;
`CAP-DIST-essential-bundle`): neutral subagents whose names and descriptions name no skill, bundle or role, one per
host permission set. Each workflow specializes them with role files the caller names at spawn time; no generic body
runs `devkit get-context` for a bundle.

| Subagent | Agent | Status | Native settings |
| --- | --- | --- | --- |
| `role-worker` | `claude-code` | `native` | `tools: [Read, Grep, Glob, Bash, Edit, Write, WebSearch, WebFetch, Agent]` |
| `role-worker` | `codex` | `emulated` | `sandbox_mode: workspace-write`; Codex has no tool allowlist |
| `role-worker` | `antigravity` | `unverified` | `tools: [view_file, grep_search, replace_file_content, run_command]`, `commandExecutionPolicy: sandbox` |
| `scout` | `claude-code` | `native` | `tools: [Read, Grep, Glob, WebSearch, WebFetch, Bash]` |
| `scout` | `codex` | `emulated` | `sandbox_mode: read-only` |
| `scout` | `antigravity` | `native` | `tools: [view_file, grep_search, run_command]`, `commandExecutionPolicy: sandbox` |
| `reviewer` | `claude-code` | `native` | `tools: [Read, Grep, Glob, Bash]`, `disallowedTools: [Write, Edit]` |
| `reviewer` | `codex` | `emulated` | no `sandbox_mode`: the parent session's sandbox applies |
| `reviewer` | `antigravity` | `native` | `tools: [view_file, grep_search, run_command]`, `commandExecutionPolicy: sandbox` |
| `implementer` | `claude-code` | `emulated` | `tools: [Read, Grep, Glob, Write, Edit, Bash]` |
| `implementer` | `codex` | `emulated` | `sandbox_mode: workspace-write`; the no-delegation limit rests on the contract text |
| `implementer` | `antigravity` | `unverified` | `tools: [view_file, grep_search, replace_file_content, run_command]`, `commandExecutionPolicy: sandbox` |

Roles that run on one generic subagent share its model level (§3): the four spec reviewers share `essential:reviewer`.

1. **Generic subagents**: WHEN a project syncs the `essential` bundle's `subagents` preset, devkit MUST project
   `role-worker`, `scout`, `reviewer` and `implementer` for each selected agent with the status and native settings of
   the table above. `scout` keeps `level: compact`; the others author no `level`, model or effort field and follow §3.
   `bundles/devkit-essential/tests/integration/bundles/essential/test_generic_subagents.py`.
2. **Role-file assignment**: Each generic subagent contract MUST direct the child to read the role file its prompt
   names before acting and follow it as the assignment contract, to stop and return the cause without acting when
   that file is missing or unreadable, and to treat the prompt as the assignment when it names none. The
   `role-worker` contract MUST also direct it to delegate only independent work, except as the lead of a task, whose
   parts it hands off and integrates and whose further nesting the assignment may allow, and to prefer `role-worker` or a fitting dedicated subagent over
   `general-purpose`.
   `bundles/devkit-essential/tests/integration/bundles/essential/test_generic_subagents.py`.
3. **Overlay precedence**: A generic subagent contract MUST state that its host tool block and fixed limits bind
   before any text, that a role file and the payload may narrow its read and write boundaries and set its return
   fields but never widen them, and that the child returns `needs_input` when the payload contradicts the role file.
   `bundles/devkit-essential/tests/integration/bundles/essential/test_generic_subagents.py`.
4. **Fixed variant limits**: A generic subagent contract MUST state its fixed limit: `reviewer` modifies, stages and
   commits nothing except throwaway probes inside the probe path class its role file permits, at the instance the
   payload names; `scout` writes only inside the artifact path class its role file permits, at the instance the
   payload names; and `implementer` edits only its assigned paths and never delegates.
   `bundles/devkit-essential/tests/integration/bundles/essential/test_generic_subagents.py`.
5. **Bundle role files**: WHERE a bundle specializes a generic subagent, it MUST ship each role file as a managed
   document at `.devkit/managed/<bundle>/roles/<role>.md`. The six Adaptive kernel overlays alone use
   `.devkit/managed/development/adaptive/roles/<role>.md` with overrides at
   `.devkit/overrides/development/adaptive/roles/<role>.md`, outside workflow discovery.
   In either location the frontmatter names `role`, `subagent` (a generic
   subagent) and an optional `skill`; a skill-local role stays in its skill's `roles/` directory.
   `packages/devkit-development/tests/integration/bundles/spec/test_role_contracts.py`.
6. **Reviewer host settings**: The `reviewer` contract MUST set no Codex `sandbox_mode`, so it runs in the parent
   session's sandbox, and MUST state that its write boundary rests on the caller's before/after snapshot comparison
   on every host.
   `bundles/devkit-essential/tests/integration/bundles/essential/test_generic_subagents.py`.
7. **Scout Knowledge discovery**: WHERE project docs support is available and the assignment permits
   discovery, the generic Scout contract MUST direct the reader to start with the project's Knowledge
   search under `CAP-DOCS-docs-bundle#knowledge-lookup-guidance` before scanning files.
   This includes open questions about unfamiliar terms, patterns, methods, symptoms and prior observations
   or experiments even in repository-only assignments. Keep role limits and early returns.
   Project decisions use metadata. The project supplies the command when available.
   When docs support is unavailable or the search stays empty, the Scout reports the gap and continues
   permitted independent work under `CAP-DOCS-docs-bundle#evidence-gaps`.
   Test: `bundles/devkit-essential/tests/integration/bundles/essential/test_generic_subagents.py`.

A role file is overridable like any managed document (`.devkit/overrides/<bundle>/roles/<role>.md`); host settings are
overridden on the generic subagent (`.devkit/overrides/essential/subagents/<subagent>.md`). A project without the
`essential` bundle receives no generic subagent; a skill that assigns one then stops that delegation and reports the
cause (`CAP-DLV-deep-research`), except `kit-orchestrate`, which replaces it
(`CAP-DIST-essential-bundle#missing-generic-subagent-in-orchestrate`). A generic subagent's role key is
`essential:<subagent>`: the `docs:<subagent>` role keys and `.devkit/overrides/docs/subagents/` overrides of releases
that shipped it in the `docs` bundle map to `essential:<subagent>` and `.devkit/overrides/essential/subagents/` with
no alias (`ADR-essential-delegation-package`). A user-global skill of the same name can shadow a projected
`essential:skills` skill; `CAP-DIST-essential-bundle` states the check to make before selecting that preset.

### Moonshot Subagent

The `essential` bundle's `subagents` preset also ships `moonshot-designer`, a subagent with a fixed stance outside the generic
role-file set: from the brief in its prompt alone it designs at least one complete alternative and raises any further
alternatives, variants or ideas (`ADR-moonshot-design-plus-ideas`). Its body is its whole contract, because a child
without file reads cannot read a role file (`ADR-brief-only-moonshot-subagent`). Any workflow spawns it by name with
its own brief; spec Planning's use is in `CAP-DLV-proposal-planning`.

| Subagent | Agent | Status | Native settings |
| --- | --- | --- | --- |
| `moonshot-designer` | `claude-code` | `native` | `tools: [WebSearch, WebFetch]`, `omitClaudeMd: true`; Claude Code v2.1.271 or later |
| `moonshot-designer` | `codex` | `emulated` | no tool allowlist and no per-child instruction switch: isolation rests on the brief |
| `moonshot-designer` | `antigravity` | `unsupported` | no validated tool set without file reads |

On Claude Code, `native` means the host withholds repository instruction files (`CLAUDE.md`, `AGENTS.md`), memory,
repository documents, skills and MCP instructions, and file and shell tools. Claude Code's appended environment block
(a git status snapshot with the branch and recent commit subjects, the working directory, the platform, the date and
the model id) is accepted residue: no per-subagent setting removes it. A live probe of the projected child confirmed
this criterion (`MAT-moonshot-live-isolation-probe`, beside the documented settings in
`MAT-moonshot-isolation-evidence`). A later probe that finds repository instructions, documents, memory or file tools
in the child's context turns the row `emulated`.

7. **Moonshot subagent**: WHEN a project syncs the `essential` bundle's `subagents` preset, devkit MUST project
   `moonshot-designer` for each selected agent with the status and native settings of the moonshot host table and
   `x-git-actions: [read]`, its contract directing the child to design only from the brief in its prompt, read no
   repository content, and return at least one ambitious alternative design and any further alternatives, variants or
   ideas, each with its assumptions, while modifying nothing. The designer accounts for displaced work and
   explores different mechanisms even when success looks improbable. It returns a reusable mechanism, a test that could
   disprove its riskiest assumption and a plan for the smallest end-to-end candidate and next experiment
   if that assumption survives. A requested challenge
   to a binding decision stays separate from the compliant design and names the authority needed and consequences.
   `bundles/devkit-essential/tests/integration/bundles/essential/test_moonshot_subagent.py`.

### Skill Context Opt-out

8. **Skill context opt-out**: WHEN a synchronized skill's manifest entry sets `context_prerequisite = false`, sync
   MUST write its managed copy and each agent's projection without the context-loading prerequisite and with every
   other byte as rendered (native invocation settings included), and MUST keep the prerequisite on the other skills
   of the same bundle and the bundle in the root block's context line
   (`CAP-DIST-workspace-ownership#host-guidance-block-root-agents-md`).
   `packages/devkit-dist/tests/integration/features/distribution/test_guidance_block.py`.

## 3. Subagent Model Levels

1. **Default inheritance**: WHEN a common contract has no explicit level or project selection, devkit MUST retain
   authored native model/effort fields; contracts without those fields inherit through the host's native rules.
   `packages/devkit-dist/tests/integration/features/distribution/test_subagent_contracts.py`.
2. **Source conflicts**: IF an explicit source `level` is combined with native `model`, `effort` or
   `model_reasoning_effort` in any host block, THEN validation MUST reject it with `BUNDLE_INVALID`.
   `packages/devkit-dist/tests/integration/features/distribution/test_subagent_contracts.py`.
3. **Explicit resolution**: WHEN a level is explicitly selected, devkit MUST replace only model/effort fields
   with its resolved settings; `inherit` removes both fields. `level` is not emitted as a native field.
   `packages/devkit-dist/tests/unit/features/distribution/test_subagent_levels.py`.
4. **Variant boundary**: WHERE a subagent ships native variants, devkit MUST preserve their bytes and skip global
   level selection; a role-specific override in a selected bundle is `CONFIG_INVALID`, including an excluded asset.
   Unsupported host blocks still emit no file. `packages/devkit-dist/tests/integration/features/distribution/test_subagent_contracts.py`.

| Subagent model level | Claude Code model / effort | Codex model / effort | Antigravity model / effort |
| --- | --- | --- | --- |
| `inherit` | omit / omit | omit / omit | omit / omit |
| `minimal` | `haiku` / `low` | `gpt-6-luna` / `low` | omit / omit |
| `compact` | `haiku` / omit | `gpt-6-luna` / omit | `flash` / omit |
| `lean` | `sonnet` / `medium` | `gpt-6.1-terra` / `medium` | `flash` / omit |
| `standard` | `sonnet` / omit | `gpt-6.1-sol` / omit | omit / omit |
| `deep` | `opus` / omit | `gpt-6-astra` / omit | omit / omit |
| `maximal` | `opus` / `high` | `gpt-6-astra` / `high` | omit / omit |

Omitted effort follows native runtime inheritance. The six opt-in names are distinct from native effort tokens;
`inherit` is the implicit default outside those presets. `light` is invalid rather than an alias.

**Native fallback**: WHEN an Antigravity built-in preset cannot express its intended model/effort pair, devkit
MUST use only supported native fields without warnings. Compact and lean select Flash and omit effort;
other built-in presets omit both fields. Lean does not guarantee Flash high effort. No preset substitutes Pro for Argon,
and no unsupported native effort field is emitted. Explicit project mappings remain subject to strict native
validation. `packages/devkit-dist/tests/integration/features/distribution/test_subagent_contracts.py`.

Mappings are resource presets, not quality or compute equivalences. Host defaults, provider alias resolution,
invocation settings and organization policy can override requested runtime behavior. Omission does not guarantee
the parent's exact effort on Antigravity. Model/effort inheritance is independent of conversation history.

`CAP-DIST-sync-and-transactions` defines shared project overrides, validation and precedence. Delivery
`activity-effort` remains procedural depth. Bundle plan uses built-in mappings and source levels without reading
project config. `ADR-subagent-levels` records the mappings, their native-runtime limitations and the later lean
level, added without changing existing levels; lean is not a guaranteed quality ranking below standard.
