# Spec-Driven Delivery

For deferral or backlog lookup, follow `shared-backlog` from `devkit get-context docs` without selecting a delivery task.
Before intake, resolve a new request once with `uv run devkit config task-approach` per the `spec` skill. Ordinary
new work inherits `configuration.development.approach` (default `sdd`). A user's new `/spec` selects SDD under
either default. To inspect the default without starting a task, run `uv run devkit config show`. Apply this lifecycle
to the resolved SDD task through completion, even after a project default change.
Under `adaptive-dev` task selection, follow the project's adaptive-dev guidance with independent project and document
checks and no implicit Unit, SDD stage, approval, envelope or immutable iteration history. Explicitly bound SDD
artifacts keep their lifecycle checks and stay inspectable. Installing or selecting assets never chooses a task.

For each new task intake, follow the `spec` skill's intake step first, including playbook discovery and its exceptions.
Before an SDD operation check `devkit-development`, development/docs sync and the required skills and roles.
If any are missing, stop and report the repair. Keep the original task on retry.

Start SDD development with the `spec` skill (`/spec <intent>`); `/spec-next` orients in work under way. Explicit user
instructions take precedence. Never end the user's session on your own.

## 1. Context

- At the start of each proposal Planning turn, read project Steering in full before framing options.
  For direct specification or Development, read before framing options for any new or reopened design,
  including during a repair. Follow “Read project Steering” in `.devkit/managed/development/context/project-steering.md`.
  Early Scout evidence can still run independently.

- Read this guide once per agent context before development work, including work started without a skill, and each
  relevant instruction listed with it before the action it governs. If an instruction conflicts with a mandatory
  check, follow the check and report the conflict.
- Add a rule or check only for an identifiable failure or a reusable practice, at proportionate cost.
- Run a bare `devkit ...` command from bundle text or skills in the project's documented form (`uv run devkit ...`).

### Task evidence

- Keep the original `task` object, project, request, live work identity and assigned Unit and worktree in
  conversation, resume notes and worker and Git operator payloads. A session needs the same evidence without files.
- Before dispatch, retry, resumption, workflow writes, Git actions and final checks, match active work independently
  and run `devkit spec policy --task-context JSON` in the participating checkout. Use the `spec` skill's continuation
  request with every attributable reference. Require a matching SDD task. Stop on missing or conflicting evidence.
- In all SDD command examples, supply that same `--task-context JSON` for identified work on either default to
  `devkit spec policy`, `devkit spec new` and `devkit spec proposal` subcommands `new` (including extension and adoption),
  `padr`, `accept` (including preview), `accept-plan` and `handoff`. Leave generic command arguments unchanged.
- Follow existing approvals and scope. Task selection grants no authority. Retire the reference at task completion.

## 2. Living Spec and Scope

- `docs/` is the Living Spec: the current capabilities, invariant documents, use cases, architecture and decisions, and
  the accepted direction on rules of capability and invariant documents marked `[planned]` and documents with
  `status: planned`. An SDD feature spec is
  `specs/<YYYY-MM>/<YYYYMMDD>-<slug>/` (`spec.md`, `plan.md`, `tasks.md`). A spec with `status: completed` stays in
  place as history. Start a later behavior change in a new spec.
- In the same dated directories, leave Adaptive workspaces to their original tasks. Keep `returned` attempts as
  history. For contradictory ownership evidence, report the conflict before any workflow operation.
- A `[planned]` rule names no work item. Treat it, and a `status: planned` document, as intended direction new work
  stays compatible with where practical, never as live runtime behavior; implement it only when the current task's
  scope or acceptance criteria name it. A `[partial]` rule is current behavior within its stated limit, and the body
  of an `active` document other than a capability or invariant document is current state.
- When a planning, review or implementation decision depends on whether documented behavior is live, check the code,
  the document's `entrypoints` or `devkit docs show <ID>` instead of the document text alone.
- Before document work, run `uv run devkit get-context docs` once per agent context and apply it.
- Read current contracts and active specs (`devkit docs list spec`) before drafting new work. In a package namespace
  (`docs/packages/<name>/`), `list` and `search` cover it plus global documents; `--all-namespaces` adds
  cross-package impact.
- Refer to ID-bearing documents by full ID, never by path (`devkit docs resolve <ID>`, `devkit docs refs <ID>`).
- In SDD, a changed decision from an accepted ADR requires a new ADR with `supersedes`; wording, metadata and reference repairs and ADR consolidation
  may edit an existing ADR without changing its decision.
- Before you plan or write code that adds a function, class or component, or that merges copies of one, read
  `.devkit/managed/development/context/shared-code.md` once per agent context, also in a `session` task.
- Implement no Non-Goal and no unrequested feature, refactor or speculative scope. Apply `decision-writing` to lasting policy changes. An
  exception to a MUST needs an ADR. State a one-off exception within the approved scope in the review or final report.
- A task's `_Boundary:_` is the expected scope; explain a necessary extension in the report. A delegated role's write
  boundaries are strict.

## 3. Classification and Authority

- Classify on three axes; the `spec` skill's `references/classification.md` adds the criteria:
  - `task-kind`: `feature` (default) or `bugfix` (a defect against an agreed contract: reproduce, Red then Green).
  - `planning-depth`, by what must be settled first, not size: `session` (nothing, no Unit), `spec` (the contract,
    with a clear direction) or `proposal` (the direction: Planning, then handoff).
  - `activity-effort`: `low`, `medium` (default) or `high` per activity; it never lowers gates, exit checks or
    `required` policies.
- The workflow is `sdd-<planning-depth>[-<task-kind>]`; `sdd-proposal` hands off to `sdd-spec-<task_kind>`.
- Only the Host raises the depth, never a worker. Lower it only through a proposal's handoff or the session
  reclassification of a queued draft; never lower a proposal in review or accepted, or a spec Unit.
- Approval boundaries, each `ask` (default) or `auto`: `plan-accept` (proposal direction), `proposal-handoff` (start
  Development) and `dev-integration` (land the Development result).
- Follow the stages, checks, gates and returns that `devkit workflow next --unit <dir>` reports, never an ad-hoc
  sequence. A Unit writes `spec.md`, `plan.md` and `tasks.md` before production code.
- Before classification, gate and Git decisions, run `devkit spec policy`. Approaching review or completion, read the
  `spec` skill's `references/completion.md`; before formal worktree work, its `references/worktree.md`.
- An explicit task instruction authorizes its stated scope; no intent approval record is needed. Within approved scope the
  Host chooses sequencing, workers, implementation, review and fixes without further approval; a scope or constraint
  change needs new authority.
- Records name `user` or `policy` and carry decisions, never conversation quotes, paraphrases or dates.
- UX: draft screens before code and offer the optional `ux-reviewer` per the `spec-specify` skill and the `spec` skill's
  `references/effort.md`.

## 4. Verification and Completion

- Before reporting completion, compare the final diff, agreed requirements, check results and Living Spec impact
  (`spec-review`, `spec-sync`). Fix implementation defects; never rewrite documentation to endorse them.
- A `session` task writes no Unit or records; its final response or PR body reports the change, effort, review result,
  verification and remaining constraints. A needed Living Spec change raises it to `spec`, except two cases. Doc-first
  lane: with no production code change, a `session` task MAY add, edit or delete `[planned]` rules of
  capability and invariant documents (`Replaces` replacements included) and create or edit `status: planned` documents,
  changing nothing but `[planned]` rules in a document of another status. A planned rule in the `model` list of a model's manifest is excluded. Lasting answer: when the user settles something for later cases, a `session`
  task MAY, in a commit of its own, add or widen the Intent record and add an ADR only when required. An answer that supersedes an ADR or changes a current rule raises it. Removing a `[planned]` marker or any other Living Spec change raises it.
- Completion, commit, integration and ending the session are separate events.

## 5. Managed Files

- Templates: the docs context lists the document templates; proposal: `.devkit/managed/development/templates/proposal.md`.
- Assess design, domain and operations impact in existing plan/review/reconcile bodies; use core role instructions
  and full IDs, source evidence and bounded unaffected reasons, with no whole-layer update prerequisite.
- Read policy through `devkit spec policy`, never by parsing `.devkit/config.toml`.
- Change `.devkit/managed/` through `devkit override` or the project's own bundle, never by editing it.
