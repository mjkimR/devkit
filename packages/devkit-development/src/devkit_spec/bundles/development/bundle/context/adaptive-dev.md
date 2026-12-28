# Adaptive Development

Advance the agreed product by its next useful discovery, research, implementation or verification action.
Adaptive development can stay the project's approach; product size or elapsed time never forces graduation.

- Read this context once per agent context. `/adaptive-dev` is the only orchestration entry: a domain bundle selected beside it extends it through `uv run devkit adaptive extensions show`, never through its own entry.
- Preserve the original `task` on follow-up, delegation and resume. As a role, return missing or inconsistent task evidence to the Host before acting.
- Selecting this bundle changes assets only: never implicitly switch approach, remove SDD assets or reopen SDD history.
- Before authoring a document, read `uv run devkit get-context docs` and the relevant writing instructions.
- Read a `[planned]` rule of a capability or invariant document, or a `status: planned` document, as intended direction, never as live behavior; when a decision depends on whether behavior is live, check the code, the document's entrypoints (`uv run devkit docs list --file <path>` lists the documents that own a code path) or `uv run devkit docs show <ID>`.
- Before you partition or write code that adds a function, class or component, or that merges copies of one, you should read `.devkit/managed/development/context/shared-code.md` once per agent context. Its steps are recommendations here.
- Keep independent build, lint, test and actual-usage checks; report skipped or unavailable evidence as unverified.
- After verifying the task, if you set direction for a delegated outcome, read project Steering in full at the outset
  before defining success, framing options or choosing the first experiment.
- For an outcome or a specific action, repeat the check before framing any new or reopened design.
  Follow “Read project Steering” in `.devkit/managed/development/context/project-steering.md`, including on transfer or resume.
  Routine fixes and implementing a settled design add no full read.
- As the Host, reach the user's goal with whatever orchestration you judge best: the pattern, the subagents and their depth, the worktrees and the checks are yours to choose. The only fixed limits on orchestration, including project Steering timing, are in the `adaptive-dev` skill's `references/delegation.md`; where `.devkit/managed/essential/orchestration.md` is stricter, follow this approach.
- Decide implementation choices inside the agreed goal yourself; return changes to the goal or its constraints to the user.
- The Host keeps current facts in project-owned `.devkit/adaptive-dev.md`; a role leaves that file alone unless its brief hands it over.
- As a role, follow your brief: return to the agent that started you, and delegate or contact others only where the brief allows it.
- When a brief leaves the method open, reuse applicable evidence it supplies.
  For an unresolved choice, start with the reliable external references that best answer the question unless only local evidence can settle it.
- Land only content that passed the verification the project requires, or with a failure the user accepted.
- Use the project's ordinary Git and host permissions; no per-change SDD Unit, approval, envelope or immutable experiment history is required.
