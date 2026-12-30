# Document System

Document formats impose no delivery lifecycle: the project's development approach defines approvals, change
records, decision revision and artifact retention.

- Read this context once before document work, and each relevant instruction before its action.
- Before handling deferred requests, listing mixed work or changing Adaptive workspace ownership, read `shared-backlog`.
- `docs/` describes current behavior, structure and choices; keep it aligned with the implementation being
  retained. Behavior not yet built is stated only in a rule marked `[planned]` of a capability or
  invariant document (`capability-writing`) or in a Living Spec document with `status: planned` (`living-spec-writing`).
- Refer to ID-bearing documents by full ID (`devkit docs resolve <ID>`, `devkit docs refs <ID>`).
- Before changing behavior a capability covers, read the invariant documents its `invariants` field lists.
- Before changing a rule, run `devkit docs show <document ID>#<slug>` for its status, decisions, entrypoints
  and evidence tests.
- `docs/reference/background/` holds project-wide background and `docs/packages/<name>/reference/background/` a registered namespace's package background; `devkit get-context docs` lists each file's title and summary under `documents`, the namespace directory when the working directory is inside that package, and names the other packages' background directories under `documents_elsewhere`. Read a file's body before a wording, naming, interface or content decision its summary covers. If `documents_elsewhere` names the package you are deciding about, run `uv run devkit get-context docs --for <dir>` with that package's directory.
- For project direction use `docs/direction/steering/` as described in “Steering documents” in `living-spec-writing`.
- Use grouped paths in every project and package docs root.
- If an old path blocks a write, move the file manually to the reported destination without overwriting existing files, then retry.

- Read the glossary before naming a domain concept; use `devkit docs list` before writing another document. For duplicate prevention outside decision discovery also use `devkit docs search`.
- Run `devkit rules check` for document identity, frontmatter, structure and reference checks.
- Templates: `.devkit/managed/docs/templates/{capability,invariant,usecase,ux,decision,intent,milestone,design,domain,operations,reference}.md`.
- For an open question about an internal or external finding, search Knowledge first, before `rg`, grep or listing files.
  Run `uv run devkit docs search "<neutral English rewrite>" --query "<distinct English alternative>" --kind knowledge --limit 5 --explain`.
  Follow `knowledge-usage` within scope, including for prior observations or experiments in this repository alone.
  Skip discovery for settled questions, known addresses and direct checks of current state (such as the installed version).
  Use metadata for project decisions. Keep lookup and reuse read-only.
- Apply `knowledge-writing` to create, supplement or correct Knowledge only on explicit user request or when the workflow explicitly enables automatic curation. Follow its timing and scope. Read it also before organizing materials (see `living-spec-writing` for placement and `.devkit/managed/docs/templates/{knowledge,knowledge-glossary}.md` for formats).
- For backlog work use `.devkit/managed/docs/templates/{queued-proposal,adaptive-spec}.md`.
