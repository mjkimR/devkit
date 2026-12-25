---
id: CAP-GOV-evaluation-lifecycle
title: "Rule Evaluation Lifecycle"
summary: "Single-pass repairs, exact change-scoped evidence, target scoping, phases, Git snapshots and typed rule settings with byte-budget policies."
area: governance
status: active
entrypoints:
  - packages/devkit-agt/src/devkit_agt/features/rules/services/evaluator.py
  - packages/devkit-agt/src/devkit_agt/features/rules/usecases/project.py
  - packages/devkit-agt/src/devkit_agt/features/rules/services/builtins/file_length/rule.py
created_at: 2026-10-17
usecases:
  - UC-resolve-stale-activity-branches
---

# [CAP-GOV-evaluation-lifecycle] Evaluation Lifecycle and Autofix Convergence

How a run selects targets and rules, applies project policy, repairs and rechecks, and evaluates Git snapshots.
Related: `CAP-GOV-rules-engine`, `CAP-GOV-rule-authoring`,
[Rules Reference](../../../reference/development/reference/rules.md) (commands, output, exit codes, error codes).

## 1. Lifecycle

1. Build the `RuleContext` and `WorkspaceCache`; a Git snapshot gate first materializes the staged or CI tree and uses it as the root (section 6).
2. Load rules (`CAP-GOV-rule-authoring`) and validate the project policy: phase overrides, severity overrides, typed settings and `exclude` patterns, together with every rule's `inputs` declaration. Any loading or policy problem stops the run before a rule executes.
3. Select the active rules for the phase (`linter` or `hygiene`), leave out those explicit targets or snapshot diff candidate paths cannot affect (target scoping, section 3), and run their checks, collecting violations and execution errors.
4. With `fix` (not `--dry-run`) and no execution error, run each selected `Autofixable.fix()` once, sequentially, then recheck once (section 2).
5. After successful working-tree evaluation and final rechecks, flush explicitly enabled per-file facts writers.
6. Return the final violations and errors.

## 2. Autofix and Convergence

- **One repair pass, one recheck.** There is no repair loop, so a run always terminates with a predictable cost. The recheck evaluates the active rules target scoping selects for the targets plus the files the fixes modified, so a fix that writes a skipped rule's input is rechecked by that rule; after a failed fix, whose writes are unknown, it evaluates every active rule.
- **Cache invalidation.** The paths a fixer returns are invalidated in `WorkspaceCache` (bytes, text, frontmatter, links, parsed Python, per-file facts and pending facts writes, and every remembered path resolution) and dependent catalog indexes are refreshed before the recheck. A failed fix clears the whole cache and rechecks disk contents; it does not roll back writes.
- **Convergence.** A fixable finding is marked fixed only when the recheck reports fewer findings with the same rule, file and message (lines may move during a fix); whatever a failed or partial fix left is reported as remaining.
- **No unsafe writes.** A file that is not valid UTF-8 is left untouched, writes keep every other byte (line endings included), and nothing under `.devkit/managed/` or `.devkit/overrides/` (copies pinned by the installation receipt) is written.
- **Malformed frontmatter is not a run failure.** The document catalog records it in `frontmatter_errors` and keeps indexing; a bundle rule that requires valid frontmatter reports it as its own violation.
- **Problems go to stderr.** Rule import or runtime exceptions fail the command as advisories on stderr, so stdout stays parseable.

## 3. CLI Execution and Phases

Command synopsis, output and exit codes: [Rules Reference, CLI usage](../../../reference/development/reference/rules.md#cli-usage).

- **Phases**:
  - `linter`: relative Markdown links, the safety checks on explicit targets, and every rule declared in this phase. The Git snapshot gates evaluate this phase: `check --staged` (at commit time, the built-in `rules-check` gate of `devkit gate`, `CAP-GATE-commit-gates`) and `check --ci`.
  - `hygiene`: the non-change-scoped `linter` rules plus file length warnings, every rule declared in this phase, and every rule parked there by a project phase override.
- **Hygiene extensions**: a whole-workspace `check --phase hygiene` (no targets, no snapshot) also calls every `devkit.hygiene` entry point of the installed packages, in sorted name order, as `extension(workspace_root)`, after the rules ran, and reports what they return on stderr with the run's notices: a string is a `HYGIENE_NOTICE`, an advisory keeps its code (an `ERROR` lowered to `WARNING`). They check repository state that is not a file rule, such as the stale `plan-*`/`dev-*` branches `devkit_agt.features.worktree` reports as `WORKTREE_STALE_BRANCH` warnings (`CAP-WT-task-worktrees`), or the stale planned Decision Outcome traces devkit-docs' `docs-adr-traces` extension reports as `DOCS_ADR_TRACE_PLANNED_STALE` notices (`CAP-DOCS-document-model#stale-trace-notice`), or the volatile remark signals its `docs-remarks` extension reports as `REMARK_SIGNAL` notices (`CAP-DOCS-volatile-remarks#remark-hygiene`). An extension never fails the run: an exception or a malformed return value is a `HYGIENE_EXTENSION_FAILED` warning, and warnings change the exit code only under `--strict`. The `linter` phase, explicit targets, the Git snapshot gates (commit gate, CI) and `fix` never call them.
- **Targets**: workspace-relative or absolute paths inside the workspace. A file named on the command line is checked as is, by every rule the run evaluates (also those that scan the workspace with `find_files`), even when Git ignores it (for example a workflow unit under `.devkit/transient/`) or it sits in a dependency or cache directory (`.venv/`, `node_modules/`). A directory expands recursively to its regular files with the same discovery as a whole-workspace scan: dependency and cache directories (`.git`, `.venv`, `node_modules`, ...), `.devkit/managed/` and `.devkit/overrides/`, and symlinks resolving outside the workspace are skipped, and inside a Git work tree only files Git does not ignore are listed (tracked plus untracked; names are compared in Unicode NFC, so a file whose on-disk name is decomposed, as macOS may store it, still matches Git's precomposed name). No targets means the whole workspace; a directory without present files checks no ordinary rule; change-scoped rules can still inspect tracked deletions selected by that directory. A target that is neither an existing file nor a directory inside the workspace, including a file or directory symlink that resolves outside it, and a file or directory inside `.devkit/managed/` or `.devkit/overrides/` (receipt-pinned copies rules never read), fails with `RULES_TARGET_INVALID` before any rule runs. Link repair still indexes every Markdown file in the workspace when checking selected files.
- **Target scoping**: a run with explicit targets in the working tree (`devkit rules check FILES`, `devkit rules fix FILES`, the workflow engine's `lint-clean`, a library call of `evaluate_rules` whose context names targets) or a Git snapshot run (`check --staged`, `check --ci`) skips each active rule that declares `inputs` (`CAP-GOV-rule-authoring`) when no candidate path matches one of its patterns. For working-tree runs, candidate paths are the targets as named and expanded from directories, before `[rules] exclude` removes any (Exclusions, below), because a rule that reads the whole workspace does not honor them. For Git snapshot runs, candidate paths are the targets plus `snapshot.deleted` (including typechanges and old paths of renames), while `RuleContext.targets` holds only present files. A candidate that is `.devkit/config.toml` or `.devkit/installation.json` keeps every rule for the run, since `[rules]` policy and rule definitions can change any rule's findings. Undeclared rules always run; whole-workspace runs without targets or snapshot changes evaluate every active rule. A skipped rule reports nothing, so a documentation-only run no longer reports what such a rule finds in files outside the targets, pre-existing or introduced by uncommitted work; full-workspace CI runs (`just rules-check` in `.github/workflows/ci.yml`) and full runs still do. The skipped rule IDs are returned on `EvaluationResult.skipped` and `ProjectRun.skipped` and logged at `INFO` (`-v`); stdout and the JSON result do not change.
- **Exclusions**: `exclude` under `[rules]` lists workspace-relative patterns (the `**` grammar of settings overrides, section 5) that no rule targets. Excluded paths are removed from explicit, directory-expanded and snapshot targets, and `ctx.is_file_targeted` is `False` for them; a run whose explicit targets are all excluded checks nothing rather than falling back to the whole workspace. They stay in the document catalog, so link repair can still resolve to them. An invalid pattern is a policy error.

### Per-file facts lifecycle

- **Read-only contexts**: WHERE evaluation is a dry run, a snapshot or a default library cache, the cache MUST write
  no facts memo. `packages/devkit-agt/tests/integration/features/rules/engine/test_project.py`.
- **Snapshot borrowing**: WHEN the project evaluates an in-place staged, materialized staged or CI snapshot, it MUST
  borrow only the originating worktree's memo directory in read-only mode.
  `packages/devkit-agt/tests/integration/features/rules/engine/test_project.py`.
- **Snapshot identity**: WHEN borrowed facts are considered, reuse MUST match snapshot source bytes and the actual
  executing rule/helper fingerprint after the existing receipt and rule-loading checks.
  `packages/devkit-agt/tests/integration/features/rules/engine/test_project.py`.
- **Recheck identity**: WHEN `invalidate`, `invalidate_many`, `invalidate_all` or `write_text` invalidates input,
  the cache MUST discard affected in-memory facts and pending writes before recheck. Loaded stores stay separate;
  reuse still validates a fresh digest. `packages/devkit-agt/tests/integration/features/rules/workspace/test_file_facts.py`.

A snapshot miss extracts from its evaluation workspace and creates no memo there or in the host. Borrowing changes
neither rule membership nor snapshot policy authority. Git worktrees retain separate memo roots.
`CAP-GOV-rules-engine` and `ADR-rules-run-workspace-cache` define storage and pruning.

## 4. Phase Transitions: Overrides and Promotions

A rule's declared `phase` is its default. The `linter` phase is the gate for hooks and CI; two mechanisms let a rule sit in `hygiene` while existing debt is cleared, without editing the rule.

### Project Phase Overrides (`[rules.phase_overrides]`)

A project parks any `linter` rule (built-in, synchronized or custom) in `hygiene` through its Git-tracked `.devkit/config.toml`:

```toml
[rules.phase_overrides]
RULE-markdown-link = "hygiene"
```

- Only `"hygiene"` is accepted. An override for an unknown rule, or for a rule that already runs in `hygiene`, is a policy error.
- `linter` runs skip the rule. Whole-workspace `hygiene` runs include it and print its remaining violation count:

  ```text
  [PHASE_OVERRIDE: RULE-markdown-link=hygiene default=linter source=.devkit/config.toml remaining=3]
  ```

- At `remaining=0` the run also reports a `RULES_PROMOTION_READY` notice on stderr whose `fix` is to delete the entry, returning the rule to its default phase.
- A `hygiene` run limited to explicit targets evaluates the rule unless target scoping skips it (section 3), and prints no count and no notice: violations in the selected files say nothing about the rest of the workspace.
- Violations report the phase the rule ran in (`phase: "hygiene"`), not its declared default.
- `check` and `fix` count the loaded rules active in the run's phase on their summary (`[SUMMARY: ... rules=N]`), before target scoping, so a skip leaves the output unchanged. A run with none active (every rule parked, say) checked nothing: it still passes, with `rules=0` and a `RULES_NONE_ACTIVE` notice, so that pass is never mistaken for a clean check.

### Rule Promotions (`promote_to`)

A new rule meeting many existing violations is declared `phase=Phase.HYGIENE` with `promote_to=Phase.LINTER` (`CAP-GOV-rule-authoring`) instead of blocking every session at once. Whole-workspace `hygiene` runs print its remaining count:

```text
[PROMOTION: RULE-no-todo=hygiene promote_to=linter remaining=12]
```

At zero, the `RULES_PROMOTION_READY` notice says to flip the declared `phase` to `linter` and drop `promote_to`.

`devkit rules phases` lists every rule's default and effective phase and pending transition without evaluating; its JSON form is the stable surface for deciding whether an override can be retired.

## 5. Project Policy: Severity Overrides and Typed Settings

The `[rules]` table of `.devkit/config.toml` is the only place a project changes a distributed rule's behavior: managed rule files are checked against their receipt hash every time they load (a hand-edited copy is a `RULES_LOAD_FAILED` loading error) and are never edited. `phases` and `explain` validate the whole policy as `check` does.

### Severity Overrides (`[rules.severity_overrides]`)

```toml
[rules.severity_overrides]
RULE-file-length = "error"
```

The value is `error`, `warning`, `info` or `notice`. Violations report the effective severity, and `error` violations fail the command. An entry for an unknown rule, or one equal to the declared severity, is a policy error.

### Typed Settings (`[rules.settings.<RULE-id>]`)

A rule declares typed settings with defaults (`CAP-GOV-rule-authoring`); a project configures them, optionally per path:

```toml
[rules.settings.RULE-file-length]
max_bytes = 49152
extensions = [".md"]

[[rules.settings.RULE-file-length.overrides]]
path = "docs/research/**"
max_bytes = 98304
```

- Every layer is validated before any rule runs: unknown keys, wrong types (`true` is not an integer, `"10"` is not a number), nulls for nonoptional fields and unsupported patterns fail with the rule ID in the message, and so does a rejection by the rule's `validate_settings`. Settings for an unknown rule, or for a rule that declares none, are errors.
- Each override is validated applied to the base values. Overrides valid alone but invalid together (one sets `lo`, another `hi`) are detected only for a file both match: the run then fails with `RULES_SETTINGS_INVALID` (`RULE-id: <file>: the overrides matching this file (...) combine to invalid settings: ...`), exit code 2.
- `path` is workspace-relative. A standalone `**` matches zero or more segments; `*`, `?` and character classes match within one segment. Overrides apply in declaration order to every file they match, so later matching overrides win; keys an override omits keep the earlier value. Arrays replace.
- `ctx.settings(rule, path)` returns the effective dataclass for a file; `devkit rules explain <RULE-id>` prints the defaults, the configured values and each override.

### File byte budget

1. **Raw evaluated bytes.** `RULE-file-length` MUST count `len(ctx.cache.read_bytes(path))` for each targeted
   configured extension, preserving snapshot content, raw newline bytes and undecodable bytes
   (`file_length/tests/test_rule.py`, rules snapshot integration tests).
2. **Ordinary limit.** The builtin MUST default `max_bytes` to 49152, accept positive integers through typed
   settings and reject obsolete `max_lines` and `consolidated_max_lines` keys with `RULES_SETTINGS_INVALID`
   before rule execution (`file_length/tests/test_rule.py`, rules CLI integration tests).
3. **File-level advisory.** WHEN bytes exceed the selected budget, the builtin MUST report a non-fixable finding
   at line 1 with `File exceeds byte budget (<actual> > <limit> bytes)`. Exactly-at-budget files pass. Its default
   phase and severity remain hygiene and warning (`file_length/tests/test_rule.py`, rules evaluator tests).

The metric is raw bytes, normally UTF-8 for Markdown, not characters, normalized lines or tokens.
`ADR-byte-based-file-budgets` records the metric and setting migration.

### Rule-local consolidated record budget

1. **Opt-in budget.** WHERE `RULE-file-length.consolidated_max_bytes` is configured, the rule MUST accept a
   positive integer through the existing typed settings contract; omission defaults to `None` and preserves ordinary
   limits and remediation. Rule-owned `file_length/tests/test_rule.py` and rules CLI integration tests enforce it.
2. **Record selection.** WHERE the option is enabled, WHEN targeted Markdown exceeds its ordinary limit, the rule
   MUST qualify a header with a nonempty string `id` and a list of nonempty string aliases only for an `ADR-` ID
   with at least two distinct aliases or `FB-consolidated-<area>-<status>` with at least one.
   Area is a lowercase alphanumeric slug with optional hyphenated namespace segments; terminal statuses are
   `resolved`, `promoted`, `dismissed` and `forwarded`. Duplicates count once; whitespace-only aliases are empty.
   Missing/malformed headers or aliases and other IDs retain ordinary limits (`file_length/tests/test_rule.py`).
3. **Budget precedence.** WHEN a record qualifies, the rule MUST use
   `max(max_bytes, consolidated_max_bytes)` after existing path overrides (`file_length/tests/test_rule.py`).
4. **Bounded warning.** WHEN an eligible record exceeds its selected budget, the rule MUST warn at line 1 with
   actual/limit bytes and topic-review remediation preserving retained decisions and outcomes (`file_length/tests/test_rule.py`).

ADR selection is a heuristic: repeated renames can produce two aliases without consolidation. It grants no editing
or consolidation authority. `ADR-consolidated-record-budgets` records eligibility and rule-local selection;
`ADR-byte-based-file-budgets` replaces its units and setting names. The rule keeps the hygiene phase, warning
severity and extension filtering. Internal `None` disables the option; TOML has no null literal, so omit the key to disable it. Boolean, string,
zero and negative configured values fail with `RULES_SETTINGS_INVALID`, the rule ID and exit 2.

## 6. Git Snapshot Gates

`check --staged` and `check --ci --base <ref>` evaluate a Git tree instead of the working directory:

| Mode | Tree evaluated | Comparison base | Changed files |
| --- | --- | --- | --- |
| `--staged` | the index (`git write-tree`) | `HEAD` (the empty tree on an unborn branch) | index vs `HEAD` |
| `--ci` | `HEAD` | `git merge-base <base> HEAD` | merge base vs `HEAD` |

`--staged` reads Git's index: `GIT_INDEX_FILE` when set, else, for the repository it belongs to, the `DEVKIT_GIT_INDEX_FILE` that the `rules-check` gate sets while it runs and the `verify-commands` gate passes to its commands, so a check run from either gate evaluates the temporary index of `git commit -a` or `git commit <paths>`.

The workspace root must be the Git work tree top level; a subdirectory is refused because Git reports tree and diff paths from the top level.

**In place.** A `--staged` snapshot is evaluated in the working tree, without materializing anything, when the working tree holds what the commit contains: `git diff` between that index and the working tree is empty (content-wise, submodules included), no index entry is marked skip-worktree (a sparse checkout) or assume-unchanged, which `git diff` does not compare, there is no untracked, non-ignored file under `.devkit/`, and no `--rules-dir` is given. The cost then follows the files the commit changes rather than the size of the repository, which is what keeps the `rules-check` commit gate affordable in large repositories. The targets are the same as below. Discovery is Git-filtered as in a plain `check`, and untracked files outside `.devkit/` are visible to the rules: a link to an untracked file resolves, and a rule that scans the workspace sees them. Partial staging (`git add -p`, an unstaged edit of a tracked file), a skip-worktree or assume-unchanged entry, an untracked `.devkit/config.toml`, receipt or override, a `--rules-dir` and every `--ci` snapshot are materialized instead.

**Materialized.** The tree is materialized into a temporary directory that becomes the workspace root: regular files keep their executable bit, symlinks whose target stays inside the tree are recreated (others are skipped) and each submodule becomes an empty directory, so links to them resolve as in the working tree. Consequences:

- Unstaged edits, untracked files and ignored local files do not exist for the gate (in place, there are no unstaged edits, and untracked files outside `.devkit/` are visible), except a Git-ignored receipt, below.
- `.devkit/config.toml`, `.devkit/installation.json` and synchronized rules are read from the snapshot, so policy must be staged to take effect in a gate; in place they are the same files, and an untracked one under `.devkit/` forces materialization. A receipt the project Git-ignores can never be in a tree: when the snapshot holds no receipt and Git lists the working tree's receipt as untracked and ignored (against the index a `--staged` snapshot was taken from; Git's own index for `--ci`), its content (through a symlink only when the link resolves to a regular file inside the work tree) is copied into the materialized workspace and serves as the snapshot's receipt. A tracked receipt, or an untracked one that is not ignored, is never borrowed: the snapshot's own receipt, or none, applies.
- Managed rule copies under `.devkit/managed/` are normally Git-ignored and absent from the tree. A rule file listed in the snapshot's receipt but missing from the snapshot is read from the working tree only when its SHA-256 matches the receipt's `files` entry, so one rule package may combine tracked overrides from the snapshot with managed modules from the working tree; a missing or drifted file fails the gate (`RULES_LOAD_FAILED`) with the fix to run `devkit sync` and commit the receipt (with a Git-ignored receipt, the sync alone repairs it). A file present in the snapshot is checked against the same entry, as in a plain `check`, so the committed receipt (or the supplied ignored one) pins exactly which rule code a gate runs. It does not pin the package code a rule module imports: a snapshot's rules import the evaluating process's installed code, so a rule whose implementation module that process lacks fails with `RULES_LOAD_FAILED`. Integration does not evaluate source snapshots through the target runtime. The Host runs branch checks with the source runtime and final checks after synchronizing the landed runtime (`CAP-INT-mcp-services`, `ADR-post-merge-verification`).
- The targets are the changed files of the diff, plus every Markdown file in the tree whose relative links point at a deleted path (or into a directory that lost files), so a deletion-only commit still reports the links it breaks. Only regular files are targets. Whole-workspace discovery is not Git-filtered inside a snapshot: the tree holds tracked files only. Unlike targets named on the command line (section 3), the diff's files are not exceptions to discovery: a tracked file in a dependency or cache directory (`node_modules/`, `.venv/`, ...) is still a target (`ctx.changed_files`, `ctx.is_file_targeted`), but a rule that scans with `find_files` does not list it, as in a whole-workspace scan. A snapshot with neither changed nor deleted files passes without loading rules. Target scoping applies to snapshot runs: declared rules whose inputs match no changed or deleted path are skipped, unless `.devkit/config.toml` or `.devkit/installation.json` is modified.
- `--rules-dir` must lie inside the repository and is read from the snapshot, so an unstaged edit of a custom rule cannot change the result. A directory outside the repository, or one that is not in the snapshot (untracked or ignored), fails with `RULES_DIR_INVALID`, exit code 2.
- Snapshot gates run the `linter` phase only and refuse file arguments, `--phase hygiene` and `fix`; `--staged` and `--ci` are mutually exclusive and `--base` applies to `--ci` only.

The built-in safety rules `RULE-secret-leak` and `RULE-clean-artifacts` ([catalog](../../../reference/development/reference/rules.md#built-in-rules)) inspect explicit targets only, so they matter chiefly in these gates: a whole-workspace `check` reports nothing for them, because a working tree scan would flag ignored local files.


## Change-scoped evaluation

1. **Independent selection**: WHERE a rule declares `change_scope=True`, the evaluator MUST select it only for
   linter evaluation and omit it from hygiene. A non-boolean declaration is `RULES_DEFINITION_INVALID`; a hygiene
   phase, promotion or hygiene override is `RULES_POLICY_INVALID`. Severity remains independently selectable.
   Test: rules change-notice unit tests.
2. **Exact source pair**: WHEN change-scoped evaluation runs, the engine MUST capture immutable source evidence per
   pass. Working-tree runs compare the original HEAD tree (empty when unborn) with cached working bytes; staged
   runs compare the captured before/index tree, including alternate indexes; CI compares its selected merge base
   with captured HEAD. Snapshot sides never read unstaged product, config or custom-rule bytes.
   Test: rules change-notice Git integration tests.
3. **Deletion and mode evidence**: WHEN text changes, the engine MUST expose old/new one-based half-open ranges,
   preserving zero-length insertion/deletion anchors. Renames are delete/add, deleted paths retain before text and
   mode-only changes have no textual range. Source exclusions apply before findings. External diff and textconv
   helpers are disabled. Test: rules change-notice Git integration tests.
4. **Unavailable evidence**: IF exact working text is unavailable (Git failure, binary/undecodable data or a capture
   mismatch), THEN affected change-scoped evaluation MUST omit that evidence with `RULE_CHANGE_EVIDENCE_UNAVAILABLE`
   as a NOTICE advisory, without historical whole-file fallback. Independent rules run normally; snapshot capture
   and materialization failures retain existing execution errors. Test: rules change-notice integration tests.
5. **Fresh autofix pass**: WHEN successful fixes return changed paths, the engine MUST refresh after-content and
   ranges against the original before tree before the single recheck. IF a fixer fails with unknown writes, THEN
   it MUST invalidate cached bytes and recapture all working changes. Each pass receives fresh immutable evidence;
   an initial nonrepairable notice does not survive a removed trigger. Test: autofix change-notice integration tests.

Normal rules keep present-file targets and the snapshot discovery of section 6. Change-scoped rules enumerate
`RuleContext.changes`, including selected deletions. Direct library contexts without supplied/captured exact
changes report an explicit omission. `ADR-change-scoped-rule-notices` records this contract.
