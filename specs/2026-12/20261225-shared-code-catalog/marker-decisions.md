---
id: MAT-shared-code-marker-decisions
title: Marker decisions for shared code
summary: The decision for each reviewed owner of an earlier consolidation and each trial candidate, with 72 symbols marked and 68 left unmarked.
created_at: 2026-12-25
---

# [MAT-shared-code-marker-decisions] Marker decisions for shared code

## 1. Scope

The review covers the owners that these changes created or extended to new callers and that still exist:

- the commits `4539847e8`, `b967f06e0`, `cfeb971af`, `ce093e231`, `69f18d3bd`, `0a6ff65c1`, `3e66e5e6f` and `12124b0dd`;
- the other commits of `SPEC-small-helper-consolidations`, `SPEC-code-cleanup`, `SPEC-apply-code-sweep-findings` and
  `SPEC-close-sweep-follow-ups`, among them `9e1fbadc1` for the viewer;
- `32cfaf972`, which merged two groups of equal functions.

It also covers the 45 Python symbols of `MAT-shared-code-catalog-trial`. A constant or type that serves only one listed owner
shares the decision of that owner. Symbols that were only moved, renamed or made public merged no copies and are left out. So are tests and
`extensions/devkit-dispatch`.

In the reasons, **C** stands for a consolidated symbol, decided by the table for consolidations, and **O** for observed reuse by at least
two features or packages.

## 2. Marked

44 consolidated symbols and 28 by observed reuse.

| Symbol (path#symbol) | Decision | Reason |
| --- | --- | --- |
| `libs/devkit-core/src/devkit_core/core/git.py#run_git` | Mark, `git` | C: raw runners in `devkit-dist` and `devkit-agt` were merged into it; another runner drops its environment and timeout |
| `libs/devkit-core/src/devkit_core/core/git.py#run_git_result` | Mark, `git` | O: used in `devkit-agt`, `devkit-docs` and `devkit-development`; without it a conflict exit of Git reads as a failure |
| `libs/devkit-core/src/devkit_core/core/git.py#run_git_text` | Mark, `git` | O: used in `devkit-agt` and `devkit-development`; a local `strip()` damages paths with spaces |
| `libs/devkit-core/src/devkit_core/core/git.py#is_ancestor` | Mark, `git` | O: used in `devkit-agt` and `devkit_adaptive`; a copy that treats every nonzero exit as no hides an unknown revision |
| `libs/devkit-core/src/devkit_core/core/git.py#worktree_records` | Mark, `git` | C: merged from `devkit_adaptive` and the viewer; a second parser loses paths with unusual names |
| `libs/devkit-core/src/devkit_core/core/git.py#status_records` | Mark, `git` | C: the gates adopted it in the 2026-11 pass; a second parser misreads renames |
| `libs/devkit-core/src/devkit_core/core/git.py#dirty_paths` | Mark, `git` | C: merged from `devkit_adaptive` and `devkit_spec`; write-scope checks must agree on the changed files |
| `libs/devkit-core/src/devkit_core/core/git.py#changed_paths` | Mark, `git` | C: merged from the same two packages and `devkit-agt`; a copy with rename detection hides the old name of a file |
| `libs/devkit-core/src/devkit_core/core/git.py#tracked_paths` | Mark, `git` | C: merged from five places in `devkit-dist`; other packages write files too and a glob character in a name would match others |
| `libs/devkit-core/src/devkit_core/core/git.py#ignored_paths` | Mark, `git` | C: merged with `tracked_paths`; exit 1 of `check-ignore` is an answer that a copy easily reports as an error |
| `libs/devkit-core/src/devkit_core/core/git.py#git_config` | Mark, `git` | C: merged from five queries in three features of `devkit-agt`; exit 1 means unset and other exits are failures |
| `packages/devkit-agt/src/devkit_agt/features/worktree/repositories/gh.py#run_gh` | Mark, `git` | C: merged from two features; a second runner can prompt or act on the repository of an inherited variable |
| `packages/devkit-development/src/devkit_adaptive/utils/git.py#common_dir` | Mark, `git` | O: used by `boundary` and `plan`; state stored per worktree instead would diverge |
| `packages/devkit-development/src/devkit_adaptive/utils/git.py#revision` | Mark, `git` | O: used by `boundary` and `plan`; the trials copied it again, and a copy without `--end-of-options` reads a value as an option |
| `libs/devkit-core/src/devkit_core/core/files.py#atomic_write_bytes` | Mark, `files` | C: merged from the MCP registrations and the maintenance history; written again in `plan` after that without `fsync` |
| `libs/devkit-core/src/devkit_core/core/files.py#atomic_write_text` | Mark, `files` | O: used in four packages; a plain write leaves a half file after a crash |
| `libs/devkit-core/src/devkit_core/core/paths.py#normalize_relpath` | Mark, `files` | O: used in four packages; a copy that forgets backslashes or NUL accepts an escape |
| `libs/devkit-core/src/devkit_core/core/paths.py#is_safe_relpath` | Mark, `files` | O: used in three packages; a second check accepts other paths than the readers do |
| `libs/devkit-core/src/devkit_core/core/paths.py#resolve_within` | Mark, `files` | O: used in three packages; a check of the spelling alone follows a symlink outside the root |
| `libs/devkit-core/src/devkit_core/core/paths.py#display_path` | Mark, `files` | C: merged from three features of `devkit-agt`; other packages name files in messages too |
| `packages/devkit-docs/src/devkit_docs/utils/paths.py#normalize` | Mark, `files` | O: used in seven features of three packages; entrypoints that are normalized differently do not match |
| `packages/devkit-docs/src/devkit_docs/utils/paths.py#covers` | Mark, `files` | C: merged from `devkit_adaptive`; a prefix test without the separator matches a sibling directory |
| `libs/devkit-core/src/devkit_core/core/locks.py#file_lock` | Mark, `locks-and-caches` | O: used in four packages; a second lock that follows a symlink or waits forever breaks the first |
| `libs/devkit-core/src/devkit_core/core/locks.py#flock_fd` | Mark, `locks-and-caches` | C: merged from four polling loops in four packages whose error handling had drifted |
| `libs/devkit-core/src/devkit_core/core/memo.py#safe_memo_path` | Mark, `locks-and-caches` | O: used by `rules` and `documents`, which kept the path checks twice; a copy can write through a symlink |
| `libs/devkit-core/src/devkit_core/core/memo.py#envelope_problem` | Mark, `locks-and-caches` | O: used by `rules` and `documents`; a copy that forgets the fingerprint reuses a stale cache |
| `libs/devkit-core/src/devkit_core/core/frontmatter.py#locate` | Mark, `frontmatter` | O: used in five packages; a second search disagrees on where the body begins |
| `libs/devkit-core/src/devkit_core/core/frontmatter.py#load_header` | Mark, `frontmatter` | O: used in three packages; the plain YAML loader accepts duplicate keys |
| `libs/devkit-core/src/devkit_core/core/frontmatter.py#parse` | Mark, `frontmatter` | O: used in three packages; same problem as `load_header` |
| `libs/devkit-core/src/devkit_core/core/frontmatter.py#scalar` | Mark, `frontmatter` | C: the projection quoting was merged into it; an unquoted `off` or `A: B` changes the value |
| `libs/devkit-core/src/devkit_core/core/frontmatter.py#set_field` | Mark, `frontmatter` | C: merged from four copies in three packages, each wrong for some comment or line ending |
| `libs/devkit-core/src/devkit_core/core/yaml.py#safe_load` | Mark, `yaml-and-json` | O: used in four packages; the default loader is slower and its errors differ |
| `libs/devkit-core/src/devkit_core/core/yaml.py#safe_compose` | Mark, `yaml-and-json` | O: used by `documents` and the governance of `devkit_spec`; same loader problem as `safe_load` |
| `packages/devkit-dist/src/devkit_dist/features/project/models/strict_json.py#strict_json_loads` | Mark, `yaml-and-json` | C: merged from four hooks in three features; `task_approach.py` wrote the hook again on 2026-12-18 |
| `libs/devkit-cli/src/devkit_cli/output.py#is_json` | Mark, `cli-commands` | O: used by the commands of every package; the option value may be missing or an enum |
| `libs/devkit-cli/src/devkit_cli/output.py#echo_json` | Mark, `cli-commands` | O: used by the commands of every package; escaped output costs context and breaks on odd paths |
| `libs/devkit-cli/src/devkit_cli/output.py#render_json` | Mark, `cli-commands` | O: used in `devkit-dist` and `devkit-docs`; a budget measured on other bytes is wrong |
| `packages/devkit-dist/src/devkit_dist/adapters/cli.py#sentinel` | Mark, `cli-commands` | C: merged from equal copies in `devkit-docs` and `devkit_spec`; the format of `ARCH-08-1-agent-output` has one owner |
| `packages/devkit-dist/src/devkit_dist/adapters/cli.py#fields_line` | Mark, `cli-commands` | C: merged with `sentinel` |
| `packages/devkit-dist/src/devkit_dist/adapters/cli.py#version_option` | Mark, `cli-commands` | C: merged from four commands; a new application would otherwise print another form |
| `packages/devkit-development/src/devkit_spec/adapters/cli.py#TASK_CONTEXT` | Mark, `cli-commands` | C: merged from `delivery` and `policy`; a plain option drops all but the last value silently |
| `packages/devkit-docs/src/devkit_docs/utils/paging.py#page` | Mark, `paging` | O: used in `devkit-docs` and `devkit_spec`; the meaning of limit 0 must agree |
| `packages/devkit-docs/src/devkit_docs/utils/paging.py#check_page` | Mark, `paging` | C: merged from `documents` and `evidence`; a similar check appeared in `graph.py` after that |
| `packages/devkit-dist/src/devkit_dist/adapters/cli.py#echo_page` | Mark, `paging` | C: merged from `devkit-docs` and `devkit_spec`; the next command must be quoted |
| `libs/devkit-advisory/src/devkit/advisory/error.py#as_advisory_error` | Mark, `diagnostics` | O: used by `gate`, `workflow` and `devkit-cli`; a copy lets a raised warning pass as success |
| `packages/devkit-development/src/devkit_spec/utils/advisory.py#restore_advisory` | Mark, `diagnostics` | O: used by `delivery` and `worker`; a copy that drops a field loses the fix or the retry policy |
| `libs/devkit-core/src/devkit_core/core/logs.py#get_logger` | Mark, `diagnostics` | O: used in five packages; a logger outside the devkit root does not appear with `-v` |
| `packages/devkit-dist/src/devkit_dist/base/invocation.py#devkit_command` | Mark, `diagnostics` | C: hard-coded prefixes in four packages were replaced; a fix that lacks `uv run` cannot be run |
| `libs/devkit-core/src/devkit_core/core/extensions.py#call_extensions` | Mark, `plugins-and-extensions` | C: merged from eight loaders in several packages whose isolation had drifted |
| `libs/devkit-core/src/devkit_core/core/extensions.py#run_extensions` | Mark, `plugins-and-extensions` | C: rebuilt on `call_extensions` for the notices of three features |
| `libs/devkit-core/src/devkit_core/core/plugins.py#load_subclasses` | Mark, `plugins-and-extensions` | O: used by `gate` and `rules`; a copy shares module names between plugins or stops at the first failure |
| `libs/devkit-core/src/devkit_core/core/plugins.py#plugin_module_name` | Mark, `plugins-and-extensions` | O: used by `project` and `distribution`; if the receipt and the loader disagree, unchecked code can load |
| `packages/devkit-docs/src/devkit_docs/utils/text.py#foreign_letters` | Mark, `documents` | O: used in `devkit-docs` and `devkit_spec`; the language checks must agree |
| `packages/devkit-docs/src/devkit_docs/features/documents/models/supersession.py#supersedes_ids` | Mark, `documents` | C: merged from `proposals` into `documents`; the field may be a string or a list |
| `packages/devkit-docs/src/devkit_docs/features/documents/models/kinds.py#definition` | Mark, `documents` | C: `proposals` and `governance` derive the feedback statuses from it; the lists had been written by hand |
| `packages/devkit-docs/src/devkit_docs/features/documents/models/milestones.py#MILESTONE_ARCHIVED_STATUSES` | Mark, `documents` | C: merged from six lists in `devkit-docs` and `devkit_spec` |
| `packages/devkit-docs/src/devkit_docs/features/documents/models/parse.py#body_references` | Mark, `documents` | C: the extraction in `devkit_spec` was a copy; the rules and the rewriting must see the same references |
| `packages/devkit-docs/src/devkit_docs/features/documents/repositories/index.py#is_document_path` | Mark, `documents` | C: merged from three places; a rule had accepted a hidden document that the lookup refused |
| `packages/devkit-development/src/devkit_spec/base/units.py#proposal_anchor` | Mark, `documents` | C: merged from `proposals` and `scope`; a reader that knows one layout misses the other |
| `packages/devkit-development/src/devkit_spec/base/axes.py#is_sdd_owned` | Mark, `documents` | C: merged from eight tests in four modules of two features |
| `packages/devkit-agt/src/devkit_agt/features/worktree/repositories/config.py#worktree_policy` | Mark, `delivery` | C: merged from five readers in two features; the defaults must agree |
| `packages/devkit-development/src/devkit_spec/base/branches.py#is_activity_branch` | Mark, `delivery` | C: merged from the prefix tests of several features |
| `packages/devkit-development/src/devkit_spec/base/branches.py#is_retained_base` | Mark, `delivery` | C: merged from four copies in `delivery`, `proposals` and `policy` |
| `packages/devkit-agt/src/devkit_agt/features/workflow/repositories/unit/decisions.py#parse_record` | Mark, `delivery` | C: the governance of `devkit_spec` checked the fields itself and accepted a timestamp that the engine refuses |
| `extensions/devkit-viewer/frontend/src/api/repository.ts#decodeBlobText` | Mark, `viewer` | C: merged from three copies; `atob` alone damages text that is not ASCII |
| `extensions/devkit-viewer/frontend/src/api/repository.ts#readBlobs` | Mark, `viewer` | C: merged from the read loops of `api` and `dashboard`; a copy can keep reading after an abort |
| `extensions/devkit-viewer/frontend/src/api/identity.ts#isProposalPath` | Mark, `viewer` | C: merged from five expressions in `api`, `dashboard` and `knowledge` |
| `extensions/devkit-viewer/frontend/src/api/identity.ts#isFeedbackPath` | Mark, `viewer` | C: merged from two expressions; a copy counts the README of a feedback directory |
| `extensions/devkit-viewer/frontend/src/features/document/links.ts#plainLink` | Mark, `viewer` | C: merged from `document` and `knowledge`; a copy breaks opening a link in a new tab |
| `extensions/devkit-viewer/frontend/src/features/document/images.ts#articleAssets` | Mark, `viewer` | C: merged from three views; a new view would leave images unloaded or never release them |
| `extensions/devkit-viewer/frontend/src/features/document/bundle-files.ts#fileLabel` | Mark, `viewer` | C: merged from the views of `knowledge`; the same file must have the same label |
| `extensions/devkit-viewer/frontend/src/features/document/ErrorBanner.svelte#ErrorBanner` | Mark, `viewer` | C: merged from two views; `AreasView.svelte` still has its own two |

## 3. Left unmarked

| Symbol (path#symbol) | Decision | Reason |
| --- | --- | --- |
| `libs/devkit-core/src/devkit_core/core/frontmatter.py#trailing_comment` | Unmarked | It is the part of `set_field` that keeps a comment; code that edits a field calls `set_field` |
| `libs/devkit-core/src/devkit_core/core/plugins.py#plugin_modules` | Unmarked | One importer, the receipt reader; trial candidate |
| `libs/devkit-core/src/devkit_core/core/yaml.py#require_libyaml` | Unmarked | One importer outside its package; `safe_load` covers the use; trial candidate |
| `libs/devkit-core/src/devkit_core/core/frontmatter.py#BOM` | Unmarked | A second literal of the byte order mark does no harm |
| `libs/devkit-cli/src/devkit_cli/boundary.py#utf8_output` | Unmarked | The command boundary calls it for every command, and the one entry that bypasses the boundary uses it |
| `packages/devkit-dist/src/devkit_dist/base/invocation.py#AGENT_INVOCATION` | Unmarked | It stands beside the marked `devkit_command`, which covers the use |
| `packages/devkit-dist/src/devkit_dist/features/project/models/receipt.py#SYNC_COMMAND` | Unmarked | A second spelling through `devkit_command` gives the same text |
| `packages/devkit-dist/src/devkit_dist/features/project/models/settings.py#SLUG` | Unmarked | Only `devkit-dist` may import it, and every manifest reader there uses it already |
| `packages/devkit-dist/src/devkit_dist/features/project/models/settings.py#playbook_value` | Unmarked | Only the three readers of `[playbooks]` can need it |
| `packages/devkit-dist/src/devkit_dist/features/project/repositories/local_config.py#read_shared_config` | Unmarked | Only the readers of the effective configuration can need it; others call `read_effective_config` |
| `packages/devkit-dist/src/devkit_dist/features/project/repositories/local_config.py#effective_config` | Unmarked | Same as `read_shared_config` |
| `packages/devkit-dist/src/devkit_dist/features/project/services/config_template.py#render_key` | Unmarked | Other packages register a table under `devkit.config_tables` and get this form without a call |
| `packages/devkit-dist/src/devkit_dist/features/project/services/config_template.py#prose` | Unmarked | Same as `render_key` |
| `packages/devkit-dist/src/devkit_dist/features/distribution/models/content.py#is_by_product` | Unmarked | Only the readers of bundle sources and snapshots can need it |
| `packages/devkit-dist/src/devkit_dist/features/distribution/models/settings.py#NATIVE_DIRS` | Unmarked | Only `distribution` writes native agent files, and a new host is added in this table |
| `packages/devkit-dist/src/devkit_dist/features/distribution/models/settings.py#NATIVE_ROOTS` | Unmarked | Derived from `NATIVE_DIRS` in the same file |
| `packages/devkit-dist/src/devkit_dist/features/distribution/models/settings.py#PROTECTED_ROOTS` | Unmarked | Derived from `NATIVE_DIRS` in the same file |
| `packages/devkit-dist/src/devkit_dist/features/distribution/services/installation/overrides.py#copy_overrides` | Unmarked | A one-line copy of a mapping; a second version does no harm |
| `packages/devkit-dist/src/devkit_dist/features/distribution/services/installation/overrides.py#drift_advisory` | Unmarked | Only `sync` and `status` report override drift |
| `packages/devkit-dist/src/devkit_dist/features/distribution/services/installation/reading.py#read_playbook` | Unmarked | Only the two playbook commands can need it |
| `packages/devkit-dist/src/devkit_dist/features/distribution/usecases/override_commands.py#deployed_drift` | Unmarked | Only `sync` and `status` report override drift |
| `packages/devkit-dist/src/devkit_dist/features/distribution/usecases/sync.py#_read_transient` | Unmarked | Private and used only in its file |
| `packages/devkit-agt/src/devkit_agt/features/rules/models/markdown.py#closing_run` | Unmarked | Only the two inline scanners can need it and both use it; other code reads prose through `visible_lines` |
| `packages/devkit-agt/src/devkit_agt/features/rules/models/markdown.py#closes_later` | Unmarked | Same as `closing_run` |
| `packages/devkit-agt/src/devkit_agt/features/rules/models/contracts.py#rule_file` | Unmarked | Only the rules engine asks for the source file of a rule |
| `packages/devkit-agt/src/devkit_agt/features/rules/repositories/workspace/cache.py#is_pinned` | Unmarked | The workspace cache applies it for every rule |
| `packages/devkit-agt/src/devkit_agt/features/rules/services/builtins/base.py#managed_workspace` | Unmarked | Used only in its file |
| `packages/devkit-agt/src/devkit_agt/features/workflow/models/envelope.py#EnvelopeFlags` | Unmarked | The parameter object of one command family |
| `packages/devkit-agt/src/devkit_agt/features/workflow/models/checks.py#GATE_PREFIX` | Unmarked | Only the workflow engine reads gate requests, and the next author edits its models |
| `packages/devkit-agt/src/devkit_agt/features/workflow/models/errors.py#workflow_command` | Unmarked | Only the workflow errors need it; other code calls the marked `devkit_command` |
| `packages/devkit-agt/src/devkit_agt/features/workflow/cli/app.py#GIVEN` | Unmarked | Only the workflow commands take `--given` |
| `packages/devkit-agt/src/devkit_agt/features/workflow/services/envelope/authoring.py#check_head` | Unmarked | Only the envelope commands take `--head` |
| `packages/devkit-agt/src/devkit_agt/features/workflow/services/envelope/model.py#_unique_items` | Unmarked | Private and used only in its file |
| `packages/devkit-agt/src/devkit_agt/features/workflow/usecases/envelopes.py#_scope_definition` | Unmarked | Private and used only in its file |
| `packages/devkit-agt/src/devkit_agt/features/workflow/usecases/answers.py#_check_action` | Unmarked | Private and used only in its file |
| `packages/devkit-agt/src/devkit_agt/features/gate/models/contracts.py#more_line` | Unmarked | Another wording of the closing line does no harm |
| `packages/devkit-agt/src/devkit_agt/features/gate/repositories/config.py#declared_settings` | Unmarked | Only the gate configuration reads the settings of a gate |
| `packages/devkit-agt/src/devkit_agt/features/gate/usecases/gates/commands.py#hook_environment` | Unmarked | Only the two gate runners start commands inside a hook |
| `packages/devkit-agt/src/devkit_agt/features/generated/models/listing.py#unlisted` | Unmarked | Same as `more_line` |
| `packages/devkit-agt/src/devkit_agt/features/integration/services/providers.py#revalidate_cleanup` | Unmarked | Only the two landing routes can need it |
| `packages/devkit-agt/src/devkit_agt/features/integration/services/providers.py#runtime_in` | Unmarked | Only the two landing routes can need it |
| `packages/devkit-agt/src/devkit_agt/features/worktree/models/merging.py#merge_message` | Unmarked | Only the local route and the pull request route write a merge commit, and both call it |
| `packages/devkit-agt/src/devkit_agt/features/worktree/models/errors.py#refuse_linked` | Unmarked | Only the worktree commands can need it |
| `packages/devkit-agt/src/devkit_agt/features/worktree/models/errors.py#rerun_from_base` | Unmarked | Only the commands of `worktree` and `integration` that must run in the base checkout need it, and their files use it |
| `packages/devkit-agt/src/devkit_agt/features/worktree/repositories/config.py#invalid_policy_keys` | Unmarked | It stands beside the marked `worktree_policy`, whose documentation names it |
| `packages/devkit-agt/src/devkit_agt/features/worktree/repositories/gh.py#http_response` | Unmarked | It stands beside the marked `run_gh`, and one module calls the HTTP interface |
| `packages/devkit-agt/src/devkit_agt/features/worktree/services/extensions.py#GROUP` | Unmarked | One name of an entry-point group |
| `packages/devkit-agt/src/devkit_agt/features/worktree/usecases/lifecycle.py#_carrying` | Unmarked | Private and used only in its file |
| `packages/devkit-docs/src/devkit_docs/base/layout.py#FEEDBACK` | Unmarked | A directory name; a second literal does no harm while the layout is a published contract |
| `packages/devkit-docs/src/devkit_docs/base/layout.py#PROPOSAL_PREFIX` | Unmarked | Same as `FEEDBACK` |
| `packages/devkit-docs/src/devkit_docs/features/documents/cli/commands.py#HISTORY_HELP` | Unmarked | One help sentence of the document commands |
| `packages/devkit-docs/src/devkit_docs/features/documents/models/milestones.py#MILESTONE_STATUSES` | Unmarked | It stands beside the marked `MILESTONE_ARCHIVED_STATUSES` |
| `packages/devkit-docs/src/devkit_docs/features/documents/models/milestones.py#MILESTONE_CURRENT_STATUSES` | Unmarked | It stands beside the marked `MILESTONE_ARCHIVED_STATUSES` |
| `packages/devkit-docs/src/devkit_docs/features/documents/repositories/index.py#TERMINAL_STATUSES` | Unmarked | Derived from the kind table that the marked `definition` reads |
| `packages/devkit-docs/src/devkit_docs/features/evidence/services/marks.py#rule_id_problem` | Unmarked | Only the evidence readers can need it |
| `packages/devkit-docs/src/devkit_docs/features/evidence/services/marks.py#shown_parts` | Unmarked | Only the evidence problems show a mark |
| `packages/devkit-development/src/devkit_spec/adapters/cli.py#single_context` | Unmarked | The summary of the marked `TASK_CONTEXT` names it |
| `packages/devkit-development/src/devkit_spec/base/axes.py#SDD_WORKFLOW_PREFIX` | Unmarked | It stands beside the marked `is_sdd_owned` |
| `packages/devkit-development/src/devkit_spec/base/branches.py#PLANNING_PREFIX` | Unmarked | It stands beside the marked `is_activity_branch` |
| `packages/devkit-development/src/devkit_spec/base/branches.py#DEVELOPMENT_PREFIX` | Unmarked | It stands beside the marked `is_activity_branch` |
| `packages/devkit-development/src/devkit_spec/base/units.py#spec_bundle_dir` | Unmarked | Only the entrypoint commands take `--spec` |
| `packages/devkit-development/src/devkit_spec/features/entrypoints/repositories/bundle.py#NOT_APPLICABLE` | Unmarked | Only the two readers of `_Boundary` entries can need it |
| `packages/devkit-development/src/devkit_spec/features/governance/services/applicability.py#_in_unit` | Unmarked | Private and used only in its file |
| `packages/devkit-development/src/devkit_spec/features/governance/services/ownership.py#_deletions` | Unmarked | Private and used only in its file |
| `packages/devkit-development/src/devkit_adaptive/features/extensions/repositories/worktree.py#repository` | Unmarked | Only the features of `devkit_adaptive` can need it, and the function names of the package show it |
| `extensions/devkit-viewer/frontend/src/api/repository.ts#decodeBlobBytes` | Unmarked | It stands beside the marked `decodeBlobText`, and `readSupportingFile` covers binary files |
| `extensions/devkit-viewer/frontend/src/features/document/bundle-files.ts#fileRank` | Unmarked | It stands beside the marked `fileLabel` |
| `extensions/devkit-viewer/frontend/src/features/document/links.ts#REPOSITORY_LINK` | Unmarked | The default argument of the marked `plainLink` |
