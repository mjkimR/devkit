# devkit-essential

The `essential` content bundle for `devkit sync`: the generic development subagents, the orchestration stance and
user-invoked workflow skills. The wheel imports nothing and declares no runtime dependency, so a lightweight or
catalog-only repository gets generic delegation without the document rules. devkit-docs and devkit-catalog require
it with an exact pin.

| Preset | Default | Contents |
| --- | --- | --- |
| `subagents` | yes | The generic subagents `role-worker`, `scout`, `reviewer`, `implementer` and `moonshot`, and the orchestration stance document `.devkit/managed/essential/orchestration.md` |
| `skills` | no | The user-invoked skills `orchestrate`, `decision-brief`, `code-sweep`, `review-triage` and `polish-skill` |

The bundle declares `auto_select = true`: every installation deploys the `subagents` preset with no selection. It
adds no line to the root `AGENTS.md` block and needs no `devkit get-context` load. Until the `PROP-dispatch-package`
cutover removes the same-name user-global skills, do not select `essential:skills`; user-global installation is left
to the explicit global `devkit add` call that `SPEC-dist-global-scope` provides.

```bash
uv add --dev "devkit-essential @ git+https://github.com/mjkimR/devkit.git#subdirectory=packages/devkit-essential"
uv run devkit sync                                   # deploys essential:subagents
```

## Generic subagents

| Subagent | Purpose | Default level | Host notes |
| --- | --- | --- | --- |
| `scout` | Read-only research with internal (`path:line`) or web citations | `compact` | `claude-code` `native` (read-only queries via `Bash` and web tools), `codex` `emulated` (`read-only`), `antigravity` `native` |
| `reviewer` | Read-only critique and verification against stated criteria | `inherit` | `claude-code` `native` (`Write`/`Edit` disallowed, `Bash` enabled), `codex` `emulated` (inherits parent sandbox), `antigravity` `native` |
| `implementer` | Bounded edits within assigned paths without re-delegation | `inherit` | `claude-code` `emulated`, `codex` `emulated` (`workspace-write`), `antigravity` `unverified` |
| `role-worker` | General delegated work with web access and independent re-delegation | `inherit` | `claude-code` `native` (restricted tool list without MCP tools), `codex` `emulated` (`workspace-write`), `antigravity` `unverified` |
| `moonshot` | Brief-only alternative designer isolated from repository rules | `inherit` | `claude-code` `native` (`omitClaudeMd: true`, web tools only), `codex` `emulated` (brief-only isolation), `antigravity` `unsupported` (not projected) |

Each subagent's description tells the caller when to select it and what its brief carries. To narrow target agents
or adjust subagent model levels in `.devkit/config.toml`, set `agents` and `[subagents]` (valid levels: `inherit`,
`minimal`, `compact`, `lean`, `standard`, `deep`, `maximal`; `[subagents.levels]` sets partial per-host mappings),
then re-run `uv run devkit sync`:

```toml
agents = ["claude-code", "codex"]

[subagents]
default_level = "inherit"
roles = { "essential:scout" = { level = "compact" }, "essential:reviewer" = { level = "standard" } }
```

To customize host settings or base prompts, run `uv run devkit override create essential:<subagent>` (writes
`.devkit/overrides/essential/subagents/<subagent>.md`).

- **Role-file specialization**: pass the absolute path of a role file (such as devkit-docs'
  `.devkit/managed/docs/roles/doc-writer.md` on `implementer`, or a project-owned role file) in the prompt; a role
  file and payload can narrow boundaries and set return fields, never widen the host tool block or fixed limits.
- **Caller boundary checks**: on `emulated` or `unverified` hosts (and whenever `Bash` is enabled on `scout` or
  `reviewer`), verify write boundaries with a before/after worktree diff check.
- **`moonshot` briefs**: pass only the goal, success outcomes, hard invariants and settled constraints; omit repository
  paths, rules and conventions so the alternatives stay unanchored.
- **Missing subagent**: a skill that delegates to a generic subagent the host does not provide stops that delegation
  and reports the missing subagent; it substitutes no other subagent type.

## Migration from the docs bundle

The generic subagents and the orchestration stance moved from the `docs` bundle of devkit-docs. One `devkit sync`
after the upgrade moves them: projected subagents stay at their native paths, and the
unmodified `.devkit/managed/docs/subagents/` and `.devkit/managed/docs/skills/orchestration/` copies and the
projected `orchestration` skill are removed. A hand-modified copy stays in place with an `ORPHAN_LEFT` notice, and an
override left at `.devkit/overrides/docs/subagents/<subagent>.md` no longer applies: sync reports `OVERRIDE_ORPHANED`
until you rename it. Rename by hand, with no alias:

| Before | After |
| --- | --- |
| `[subagents.roles."docs:<subagent>"]` | `[subagents.roles."essential:<subagent>"]` |
| `.devkit/overrides/docs/subagents/<subagent>.md` | `.devkit/overrides/essential/subagents/<subagent>.md` |
| `.devkit/managed/docs/skills/orchestration/SKILL.md` (base stance) | `.devkit/managed/essential/orchestration.md` |

A remaining `docs:<subagent>` role key fails `devkit sync` with the unknown-role error.

See `CAP-DIST-agent-projections` and [distribution.md](../../docs/development/reference/distribution.md) for the
projection rules and built-in model-level mappings.

## Modules

- `bundles/essential/bundle/`: the bundle manifest, `subagents/`, `orchestration.md` and `skills/`.
