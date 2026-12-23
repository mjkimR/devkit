# Development

- Inspection, deferral and backlog lookup select no task. For shared backlog work read `shared-backlog` from `uv run devkit get-context docs`.
- Before intake, resolve a new request once with `uv run devkit config task-approach` using JSON on stdin. Reuse any existing result.
- Ordinary new work inherits `configuration.development.approach` (default `sdd`). Under either default, only the user's explicit new `/spec` or `/adaptive-dev` supplies `entry`.
- Retain the original `task`. On resume, verify the project, request and active work against all original evidence. Never switch approaches on a default change.
- Before work, including direct skill and playbook execution and delegated roles, read the document for `task.approach` once per agent context and again after context loss.
  - `sdd` → `.devkit/managed/development/context/sdd.md`. For each new task intake, follow the `spec` skill's intake step first.
  - `adaptive-dev` → `.devkit/managed/development/context/adaptive-dev.md`. Use the `adaptive-dev` skill with independent checks and without implicit SDD records.
- Loading another entry for inspection grants no authority. If evidence or prerequisites are missing, stop and report how to restore them. Check `devkit-development`, bundle selection and sync.
