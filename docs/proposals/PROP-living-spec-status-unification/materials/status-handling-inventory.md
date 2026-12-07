# Living Spec status handling at the Planning head

Evidence for Planning of `PROP-living-spec-status-unification`, read at worktree HEAD `788fea378` (base
`6862c59bb`). Static reading; no command output is claimed beyond the counts below.

## Status values in use

Frontmatter `status` of every Living Spec document in `docs/` (no namespace docs root is registered with Living Spec
directories in this repository):

| Directory | Documents | Values |
| --- | --- | --- |
| `capabilities/` | 62 | all `active` |
| `usecases/` | 29 | all `active` |
| `architecture/` | 14 | all `active` (each has `id`, `title`, `status`, `summary`, `created_at`) |
| `ux/` | 5 | all `active` |
| `designs/` | 3 | all `active` |
| `domain/` | 4 | all `active` |
| `operations/` | 5 | all `active` |

No document in this repository carries `deprecated`, `draft`, `proposed`, `completed` or `retired`; migration here
is a no-op. Consumer projects may carry the legacy template values below.

## Declared vocabularies (templates and kind table)

- `kinds.py`: CAP, UC, UX, ARCH `terminal_statuses` empty; DESIGN, DOMAIN, OPS `{"retired"}`; every Living Spec
  `default_status="draft"`; ARCH `format_scope=FormatScope.NONE`, the other six `EVERY_ROOT`.
- `spec_format.py`: `DEFAULT_STATUS = "draft"`; only DESIGN/DOMAIN/OPS (`ROLE_KINDS`) get an exact status check
  (`draft | active | retired`, line 187); CAP/UC/UX get presence and type only; ARCH is not checked at all, although
  `CAP-DOCS-namespaces` section 3.4 already says `RULE-spec-format` checks `architecture/` of every docs root.
- Templates (`bundles/docs/bundle/templates/`): capability `draft | active | deprecated`; ux `draft | active |
  deprecated`; usecase `proposed | active | completed | deprecated`; design/domain/operations `draft | active |
  retired`; seed `docs/architecture/README.md` line 33 `draft | active | deprecated`.

## Consumers of status (none read Living Spec status except the handbook script)

- `is_terminal` (`documents/repositories/index.py:279-285`) feeds `is_browsing_historical`, used by `devkit docs
  list` (`browse.py:462,474`), `devkit docs search` (`search.py:178`) and the default selection of `devkit docs
  evidence` (`evidence/usecases/report.py:134`). `resolve`, `refs`, `show` and explicit-ID evidence never filter.
  So adding `retired` to CAP/UC/UX/ARCH rows hides them from those three paths with no further code.
- Governance rules gate only on `is_historical` (completed spec bundles, done/dropped milestones), never on status:
  `code_entrypoints.py:60,98`; `traceability_link.py:71,113,125,145`; `services/ux.py:401-407` (`current()` builds
  the UX model from non-historical UX documents and use cases) with `ux_links.py:73,75`, `ux_coverage.py:59,80,84`.
  A `planned` or `retired` document of any kind is checked like an `active` one.
- `RULE-cli-contract` (`devkit_agt/.../cli_contract/rule.py:69-70`) scans every targeted Markdown file for `devkit`
  invocations; it reads no frontmatter and imports no `devkit_docs`. No capability owns it: its contract is
  `docs/development/reference/rules.md` line 223 and the rule's `guide.md`.
- `scripts/handbook.py:545-547`: a CAP or UC is a `HANDBOOK_GAP` when uncited and `status != "deprecated"` (exact,
  case-sensitive); other kinds are not gap-checked. Fixture:
  `tools/devkit-dev/tests/integration/test_handbook_script.py:213-224`.
- Evidence rule status (`evidence/services/status.py:26-35`) reads the rule marker and counted tests only; the
  capability's own `status` is no input.
- `devkit-viewer` frontend: `KnowledgeViews.svelte:240-243` hides `retired` only for IDs matching
  `^(DESIGN|DOMAIN|OPS)-` while Include retired is off; `KnowledgeSidebar.svelte:79,139` (Include retired toggle,
  ` · retired` label); `FrontmatterHeader.svelte:74-81` has badge styles for `accepted`, `done`, `draft`,
  `reviewing` only. The viewer backend (`src/devkit_viewer`) holds no status logic.
- Tests pinning legacy values: `packages/devkit-spec/tests/integration/bundles/spec/test_ux_guidance.py:17,19` (UX
  template `status: draft`, comment `draft | active | deprecated`);
  `packages/devkit-spec/tests/e2e/bundles/spec/test_formal_document_lifecycle_scenarios.py:389-458` (retired formal
  documents).
