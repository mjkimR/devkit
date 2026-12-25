# Document System

Document formats impose no delivery lifecycle: the project's development approach defines approvals, change
records, decision revision and artifact retention.

- Read this context once before document work, and each relevant instruction before its action.
- Before handling deferred requests, listing mixed work or changing Adaptive workspace ownership, read `shared-backlog`.
- `docs/` describes current behavior, structure and choices; keep it aligned with the implementation being
  retained. Behavior not yet built is stated only in a capability rule marked `[planned]`
  (`capability-writing`) or in a Living Spec document with `status: planned` (`living-spec-writing`).
- Refer to ID-bearing documents by full ID (`devkit docs resolve <ID>`, `devkit docs refs <ID>`).
- Before changing a capability rule, run `devkit docs show <CAP ID>#<slug>` for its status, decisions, entrypoints
  and evidence tests.
- `docs/reference/background/` holds project-wide background and `docs/packages/<name>/reference/background/` a registered namespace's package background; `devkit get-context docs` lists each file's title and summary under `documents`, the namespace directory when the working directory is inside that package, and names the other packages' steering directories under `documents_elsewhere`. Read a file's body before a wording, naming, interface or content decision its summary covers. If `documents_elsewhere` names the package you are deciding about, run `uv run devkit get-context docs --for <dir>` with that package's directory.
- Select each docs root independently. Keep an existing ungrouped tree in its current layout until explicit migration. For that layout omit the purpose prefix, use `steering/` for background and `decisions/` for records. If both layouts occur in one root, report both paths and reconcile before writing. Ignore empty directories, the root README, remarks and other package roots when selecting.

- Read the glossary before naming a domain concept; find existing documents with `devkit docs list` and `devkit docs search` before writing another.
- Run `devkit rules check` for document identity, frontmatter, structure and reference checks.
- Templates: `.devkit/managed/docs/templates/{capability,usecase,ux,decision,milestone,design,domain,operations,reference}.md`.
- For backlog work use `.devkit/managed/docs/templates/{queued-proposal,adaptive-spec}.md`.
