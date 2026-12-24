# Extensions

Use the resolved roles, overlays, checks, gates, entry documents, routes and current-context headings from selected domain bundles and the project's `[tool.devkit-adaptive]` table in `.devkit/config.toml`.

1. At the start of product work in each agent context, run `uv run devkit adaptive extensions show`. If it exits `1`, report its findings, run `uv run devkit adaptive extensions check` for the full list and fix them where you may. Meanwhile continue only work that needs no extension.
2. Read every `entry.read` document it prints, in the printed order, before choosing the next action.
3. Follow each `entry.routes` entry whose `when` condition the current work meets: read its document, or run its skill. Re-check the routes when the work changes kind.
4. When you use a kernel role, include all its overlays. For a domain role, use its printed subagent and role file if listed.
   Use the printed `file` path to honor project overrides.
5. Edit the printed `boundary.hub_only` paths yourself: the domain bundle reserves them for the Host. When one falls under a task's paths, say so in the brief; `boundary audit` reports a task change to one.
6. Run a gate only on demand: when a route names it or your judgment calls for it, run `uv run devkit adaptive plan --tier gate:<name> --paths <path>...` and use the roles and checks it lists.
7. Append the printed current-context headings after the kernel headings when you write current context.

Example: a route `when = "usability study"` with `read = "references/study.md"` sends you to read that document, at the path `extensions show` prints, before you plan a usability study.

If a project needs another check or overlay, add it under `[tool.devkit-adaptive]` or disable a domain entry with `disable = ["<id>"]`, then rerun `uv run devkit adaptive extensions check`; never edit kernel or domain bundle files.
