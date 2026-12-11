# Extensions

A domain bundle selected beside adaptive-dev, and the project's `[tool.devkit-adaptive]` table in `.devkit/config.toml`, extend this skill with roles, role overlays, checks, gates, entry documents, routes and current-context headings. The kernel text stays domain-neutral: domain procedure lives in the documents the extensions name.

1. At the start of product work in each agent context, run `uv run devkit adaptive extensions show`. If it exits `1`, stop product work, report its findings and run `uv run devkit adaptive extensions check` for the full list; never continue on a partial merge.
2. Read every `entry.read` document it prints, in the printed order, before choosing the next action.
3. Follow each `entry.routes` entry whose `when` condition the current work meets: read its document, or run its skill. Re-check the routes when the work changes kind.
4. Use the printed roles when you delegate (`references/delegation.md`): a kernel role with every overlay that extends it, or a domain role on its own subagent with its printed role file, when one is printed. Use the printed `file` path, which already points at a project override when one exists.
5. Treat the printed `boundary.hub_only` paths as yours alone: when one falls under a task's write scope, name it as Host-only in the brief, and `boundary audit` reports a task change to one.
6. Run a gate only on demand: when a route names it or your judgment calls for it, run `uv run devkit adaptive plan --tier gate:<name> --paths <path>...` and dispatch the roles and run the checks it lists; never run a gate per task.
7. Append the printed current-context headings after the kernel headings when you write current context.

Example: a route `when = "usability study"` with `read = "references/study.md"` sends you to read that document, at the path `extensions show` prints, before you plan a usability study.

If a project needs another check or overlay, add it under `[tool.devkit-adaptive]` or disable a domain entry with `disable = ["<id>"]`, then rerun `uv run devkit adaptive extensions check`; never edit kernel or domain bundle files.
