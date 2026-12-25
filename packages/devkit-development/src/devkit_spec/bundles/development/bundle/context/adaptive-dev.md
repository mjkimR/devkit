# Adaptive Development

Advance the agreed product by its next useful discovery, research, implementation or verification action.
Adaptive development can stay the project's approach; product size or elapsed time never forces graduation.

- Read this context once per agent context. `/adaptive-dev` is the only orchestration entry: a domain bundle selected beside it extends it through `uv run devkit adaptive extensions show`, never through its own entry.
- Preserve the original `task` on follow-up, delegation and resume. As a role, return missing or inconsistent task evidence to the Host before acting.
- Selecting this bundle changes assets only: never implicitly switch approach, remove SDD assets or reopen SDD history.
- Before authoring a document, read `uv run devkit get-context docs` and the relevant writing instructions.
- Read a `[planned]` capability rule or a `status: planned` document as intended direction, never as live behavior; when a decision depends on whether behavior is live, check the code, the document's entrypoints (`uv run devkit docs list --file <path>` lists the documents that own a code path) or `uv run devkit docs show <ID>`.
- Before you partition or write code that adds a function, class or component, or that merges copies of one, read `.devkit/managed/development/context/shared-code.md` once per agent context.
- Keep independent build, lint, test and actual-usage checks; report skipped or unavailable evidence as unverified.
- Keep decomposition, coordination, integration and final validation with the Host; before you delegate separable work, read the base stance `.devkit/managed/essential/orchestration.md`, and where it differs, follow this bundle's ownership and delegation rules.
- Decide implementation choices inside the agreed goal yourself; return changes to the goal or its constraints to the user.
- Only the Host writes current facts to project-owned `.devkit/adaptive-dev.md`; roles return evidence, drafts or changes and never edit it.
- Roles return only to the Host, never delegate and never address one another; a role that needs another task's output returns `needs_input`.
- Only a `lead`, which the Host starts when the user asks for leads, delegates the parts of its one task. Toward its subagents it stands in for the Host as the recipient of returns and reports, and gains no other Host authority.
- Record each writing task with `uv run devkit adaptive boundary snapshot` before dispatch and audit its return with `uv run devkit adaptive boundary audit`; a batch lands only after its batch tier passes, except for a user-authorized failure reproduced on the batch base.
- Use the project's ordinary Git and host permissions; no per-change SDD Unit, approval, envelope or immutable experiment history is required.
