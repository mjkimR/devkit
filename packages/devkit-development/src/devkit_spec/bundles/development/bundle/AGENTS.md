# Development

- Inspection, deferral and backlog lookup select no task. For shared backlog work read `shared-backlog` from `uv run devkit get-context docs`.
- Before intake, resolve a new request once with `uv run devkit config task-approach` using JSON on stdin. Reuse any existing result.
- Ordinary new work inherits `configuration.development.approach` (default `sdd`). Under either default, only the user's explicit new `/spec` or `/adaptive-dev` supplies `entry`.
- Retain the original `task`. On resume, verify the project, request and active work against all original evidence. Never switch approaches on a default change.
- Before work, including direct skill and playbook execution and delegated roles, read the document for `task.approach` once per agent context and again after context loss.
  - `sdd` → `.devkit/managed/development/context/sdd.md`. For each new task intake, follow the `spec` skill's intake step first.
  - `adaptive-dev` → `.devkit/managed/development/context/adaptive-dev.md`. Use the `adaptive-dev` skill with independent checks and without implicit SDD records.
- As Host, see `.devkit/managed/development/context/working-context.md` §Recover for optional long-task notes or interrupted work.
  On context loss, with read access on a distinct thread, run `uv run devkit context refresh` without input in the retained checkout without a hook or remembered task ID. Verify original evidence before acting.
- On change, notify affected delegates or hold affected work. Check any result, even late returns, against current instructions, scope, assumptions and evidence.
  If a premise changes, flag dependent conclusions from open or closed work as uncertain before reuse or handoff until rechecked. Keep independently valid evidence.
- As a delegate, after context loss have the Host confirm or reissue the brief before acting.
  On change reconcile the current brief, edits and external effects before the next affected action.
- Preserve decisions, sources and open checks in the ordinary handoff.
- When setting direction, follow “Read project Steering” in `.devkit/managed/development/context/project-steering.md` at the triggers in your approach context. This timing binds in both approaches.
- An experiment resolves uncertainty to choose a method. A test verifies expected behavior.
- In SDD and Adaptive, if the method is uncertain, read `.devkit/managed/development/context/reference-first.md` as Host or delegate, even during implementation. Do this before starting or delegating an optional experiment.
- In either approach, if an unfamiliar term, symptom, method or pattern leaves a question open about an internal or external finding, search Knowledge first, before `rg`, grep or listing files.
  With docs available and within your assignment and permissions, run `uv run devkit docs search "<neutral English rewrite>" --query "<distinct English alternative>" --kind knowledge --limit 5 --explain`.
  Follow `knowledge-usage` in `uv run devkit get-context docs`, including for prior observations or experiments in this repository alone.
  Skip discovery for settled questions, known addresses and direct checks of current state (such as the installed version).
  Use metadata for project decisions.
- In either approach, keep findings read-only even after an investigation, comparison, experiment or diagnosis. Apply `knowledge-writing` from `uv run devkit get-context docs` only on explicit user request for curation or when the workflow explicitly enables automatic curation. Keep SDD Planning within the authorized proposal, Development within assigned paths and Adaptive within the current iteration at the Host’s discretion.
- If the work leaves a choice that a person could care about, read `.devkit/managed/development/context/settled-decisions.md` before you decide how to do it, brief an agent or ask the user. For early SDD Scout evidence, use its open question brief before completing that lookup. Work without such a choice, like fixing a typo, needs no read. In adaptive development this read and its steps are recommendations outside the project Steering requirement.
- As a delegate, take the decisions under **Do not re-ask** in your brief as the user's and serve its **Purpose**. Say in your return if the assignment as written would miss it. Before you return a question, read "Act on a brief" there. In adaptive development the report and the read are recommendations; the user's decisions bind there as before.
- Loading another entry for inspection grants no authority. If evidence or prerequisites are missing, stop and report how to restore them. Check `devkit-development`, bundle selection and sync.
