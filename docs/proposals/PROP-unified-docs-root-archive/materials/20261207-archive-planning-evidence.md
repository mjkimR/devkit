---
id: MAT-archive-planning-evidence
created_at: 2026-12-07
---

# [MAT-archive-planning-evidence] Planning evidence for docs-root archives

Evidence gathered in the first Planning turn of `PROP-unified-docs-root-archive`. Every location below was read at HEAD `c603a6ee9` of `plan-unified-docs-root-archive`. The scout envelopes `scout-01` to `scout-03` hold the findings. This file keeps the inventories and option tables Development needs.

## Inventory at HEAD

| Item | Count | Source |
| --- | --- | --- |
| Retired capability, use case, UX, architecture, design, domain or operations documents | 0 | `devkit docs list --history --status retired`; frontmatter scan of the seven kind directories |
| Done milestones under `docs/roadmap/_archive/` | 10 | `git ls-files 'docs/roadmap/_archive/MS-*.md'` |
| Dropped milestones | 0 | same |
| Planned milestones at `docs/roadmap/` | 2 | `MS-catalog-and-context-scaling`, `MS-living-spec-status-simplification` |
| Registered namespace docs roots (`docs/packages/<name>/`) | 0 | no `docs/packages/` directory |
| Completed reconcile targets naming a path that moves | 4, all milestones | `specs/2026-10/20261028-milestone-archive/reconcile.md:17-23` |

The 10 archived milestones: `MS-adaptive-development-runtime`, `MS-backlog-subagent-roles`, `MS-capability-contract-status`, `MS-documentation-system-evolution`, `MS-git-operator-lifecycle-refinement`, `MS-idea-incubation`, `MS-maintenance-operations`, `MS-maintenance-run-history`, `MS-monorepo-namespace-support`, `MS-ux-documentation`.

Milestones are not entrypoint-bearing (`packages/devkit-docs/src/devkit_docs/features/documents/models/kinds.py:339`), so `devkit spec entrypoints derive` already skips the four milestone targets. Moving them changes no derive output.

## Readers that hardcode the layout

| Reader | Location | Current treatment of `docs/_archive/...` |
| --- | --- | --- |
| `RULE-id-convention` targets | `packages/devkit-docs/src/devkit_docs/features/governance/usecases/id_convention.py:397-467` | Not targeted. A misplaced DESIGN/DOMAIN/OPS file is reported as outside its docs root. A milestone is reported as misplaced. |
| `RULE-spec-format` scope | `packages/devkit-docs/src/devkit_docs/features/governance/usecases/spec_format.py:252,267-271,331-360` | Not visited |
| `living_path` / `unnamespaced` | `packages/devkit-docs/src/devkit_docs/features/documents/services/namespaces.py:109-119`; `packages/devkit-docs/src/devkit_docs/base/layout.py:40-46` | `_archive` kept as a path segment |
| Entrypoint eligibility | `packages/devkit-docs/src/devkit_docs/features/governance/services/entrypoint_paths.py:27-47` | Not eligible |
| Milestone placement | `packages/devkit-docs/src/devkit_docs/features/documents/models/milestones.py:8-15` | Rejected |
| Derive target lookup | `packages/devkit-spec/src/devkit_spec/features/entrypoints/services/derive.py:89-105` | Exact path only. A missing file is recorded as `missing-doc`. |
| Proposal roadmap reader | `packages/devkit-spec/src/devkit_spec/features/proposals/usecases/roadmap.py:26` | Uses the milestone path predicate |
| Viewer roadmap (Python) | `packages/devkit-viewer/src/devkit_viewer/features/browse/repositories/worktree.py:190-222` | Dropped silently |
| Viewer roadmap (TS) | `packages/devkit-viewer/frontend/src/api/milestones.ts:10-11` plus the discovery code that follows | Rejected |
| Viewer classifiers | `packages/devkit-viewer/frontend/src/api/identity.ts:13-29`, `documents.ts:341-366` | `localDocsPath`, `isArtifactPath`, `formalArea` and `bookGroup` misclassify. `supportRoot` works on the physical path. |
| Built viewer asset | `packages/devkit-viewer/src/devkit_viewer/static/assets/` (tracked bundle) | Regenerated with the frontend build |

The index needs no change: `_files` recurses and skips only dot-directories (`packages/devkit-docs/src/devkit_docs/features/documents/repositories/index.py:137-166`), kind comes from the ID prefix (`features/documents/models/ids.py:113-117`), and namespace comes from the physical root (`features/documents/services/namespaces.py:97-104`).

Guidance and documentation that name `roadmap/_archive`:

- `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec/references/backlog.md.jinja:80,85`
- `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec/references/milestone-completion.md:29`
- `packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/rules/id_convention/guide.md:42`
- `packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/rules/spec_format/guide.md:16`
- `packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/instructions/living-spec-writing.md:23`, which covers Living Spec retirement
- `docs/development/reference/viewer.md`, `docs/roadmap/README.md`, and the READMEs of `devkit-docs`, `devkit-spec` and `devkit-viewer`

Tests that encode the layout:

- devkit-docs: `bundles/docs/bundle/rules/id_convention/tests/test_rule.py`, `rules/spec_format/tests/test_rule.py` and `tests/integration/features/documents/test_milestones.py`
- devkit-spec: `tests/integration/features/proposals/test_roadmap.py:212-291` and `tests/integration/bundles/spec/test_milestone_archive_guidance.py:38-70`
- devkit-viewer: `tests/integration/features/browse/test_worktree.py:153-175`, `tests/integration/features/browse/test_namespace_roadmap.py`, and the frontend tests `api/layout.test.ts`, `features/document/formal.test.ts`, `api/milestones.test.ts`, `api/roadmap.test.ts`, `features/dashboard/*.test.ts` and `features/roadmap/RoadmapView.test.ts`

## Q2: who moves a document

| Option | Evidence | Cost | Risk |
| --- | --- | --- | --- |
| New `devkit docs archive` and `restore` commands | The docs registry is read-only (`packages/devkit-docs/src/devkit_docs/cli.py:25-40`). `CAP-HARN-command-design` forbids placeholder commands for hypothetical tasks. `CAP-DOCS-document-lookup` scopes the docs CLI to lookup. | New use case, CLI contract, error codes and tests for eight kinds | A new write surface for an operation that has run zero times for Living Specs |
| The author renames with `git mv`, guarded by checks (selected) | The milestone close, drop and reopen flow already works this way (`CAP-HARN-agent-guidance`, `milestone-completion.md:29,40`). `git mv` refuses an existing destination without `-f`. `RULE-id-convention` detects misplacement. `RULE-markdown-link` detects broken links. | Guidance and checks only | A forgotten link repair is reported by `RULE-markdown-link` at the commit gate, not prevented |
| `devkit rules fix` moves misplaced files | Contradicts `CAP-GOV-spec-rules` Scope Excluded ("no fix ever moves or renames a file") and the milestone placement contract | Contract change plus code | Silent moves during hygiene |

## Q5: whether the roadmap migration ships with this proposal

| Option | Coupling | Rollback | Cost |
| --- | --- | --- | --- |
| Final wave of this proposal (recommended) | Shares the logical-path helper and the archived-iff-terminal invariant | One migration commit holds the 10 renames and the milestone-specific reader, placement and guidance switch. `git revert` of that commit restores the current layout. | One spec. Avoids a period where two archive conventions are in force. |
| Separate follow-up proposal | Same coupling. The placement contract would state one layout while milestones keep the other until the follow-up lands. | Independent | Extra proposal lifecycle. The two layouts coexist in the contract and in three ADRs. |

The Living Spec part has no content to migrate at HEAD (0 retired documents). Without the roadmap wave, the delivered feature moves nothing in this repository.
