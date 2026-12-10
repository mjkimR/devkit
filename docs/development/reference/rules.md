# devkit_agt.features.rules

A sequential Python rule engine for repository governance: deterministic checks
over a workspace, with autofix, project policy and Git snapshot gates. The engine
carries no document model of its own; rules for identifier grammars, frontmatter
schemas or cross-references ship in bundles (`kind = "rule"`) and load through
the installation receipt. Part of the `devkit-agt` distribution (`devkit rules` CLI);
requires Python 3.12 or later.

Semantics: `CAP-GOV-rules-engine` (architecture, layout),
`CAP-GOV-evaluation-lifecycle` (phases, targets, autofix,
policy, snapshot gates), `CAP-GOV-rule-authoring` (rule
protocol, workspace API, rule sources), `ARCH-08-2-resource-taxonomy`.

## CLI usage

```bash
devkit rules check [-w DIR] [-p linter|hygiene] [--rules-dir DIR] [--format text|json] [TARGETS]...
devkit rules check --staged [-w DIR] [--rules-dir DIR] [--format text|json]
devkit rules check --ci [--base REF] [-w DIR] [--rules-dir DIR] [--format text|json]   # --base defaults to origin/main
devkit rules context FILE [-w DIR] [--rules-dir DIR] [--session TOKEN] [--format text|json]

devkit rules fix [-w DIR] [-p linter|hygiene] [--rules-dir DIR] [--dry-run] [--format text|json] [TARGETS]...
devkit rules phases [-w DIR] [--rules-dir DIR] [--format text|json]
devkit rules explain RULE-ID [-w DIR] [--rules-dir DIR] [--format text|json]
devkit rules test [RULE-ID]... [-w DIR] [--rules-dir DIR] [--format text|json] [-- PYTEST-ARGS...]
```

`phases` and `test` are authoring commands: callable with their own `--help`, hidden from `devkit rules --help`
(`CAP-GOV-rules-engine`).

In another project: `uv add "devkit-agt @ git+https://github.com/mjkimR/devkit.git#subdirectory=packages/devkit"`,
then `uv run devkit rules check`. In this monorepo, `just rules-check`,
`just rules-fix`, `just rules-phases`, `just rules-explain` and `just rules-test`
pass their arguments through.

Without `-w`/`--workspace-root` the commands use the devkit root of the current
directory: the Git work tree's top level, or outside Git the nearest directory
with a `.devkit/` folder, else the current directory
([core reference](core.md)). An explicit `-w` below the top level of
a Git work tree is `ARGUMENT_INVALID`. A `.devkit/` below the top level of a Git
work tree whose top level has none is `DEVKIT_ROOT_NESTED` (`INPUT_ERROR`), with
or without `-w`, rather than a check that loads no managed rules and passes.

- `check` never writes files. Targets, target scoping (a run naming files or
  evaluating a snapshot skips the rules whose declared `inputs` no candidate
  path matches), exclusions and phases: `CAP-GOV-evaluation-lifecycle`.
- `check --staged` evaluates the Git index (the built-in `rules-check`
  commit gate runs the same evaluation before every commit); `check --ci --base <ref>` evaluates `HEAD` against its merge base with
  `<ref>`. Both run the linter phase over the changed files of the tree,
  `--staged` in the working tree when it holds exactly the staged content and
  otherwise, like `--ci`, in a materialized copy, and refuse file arguments,
  `--phase hygiene` and `fix`
  (`CAP-GOV-evaluation-lifecycle`).
- `fix --dry-run` reports the initial findings, marking fixable ones
  `status=fixable`, without running any fixer.
- `phases` prints each rule's default and effective phase without evaluating.
- `explain <RULE-id>` prints a rule's phase, severity, declared `inputs`,
  effective settings, the instructions and playbooks it names as `related`
  (resolved to the file agents read) and its guide document.
- `test [RULE-id]...` runs the tests in each rule's folder (`<rule folder>/tests/`;
  every rule when none is named), with rules resolved as for `explain`
  (built-in, synchronized, `--rules-dir`). The rule folder is the directory of
  the module defining the rule class, or for a plugin package its root in the
  tree that module came from (a project override's copy when the class is
  defined there). Each tests directory runs once as
  `python -m pytest <tests> --import-mode=importlib -p no:cacheprovider -p no:devkit-contract -o "markers=contract(...)" -c <null> --rootdir <rule folder> --confcutdir <rule folder> [PYTEST-ARGS]`
  in a subprocess of the interpreter running devkit, from the workspace root but
  isolated from the project: no pytest configuration file is read and no
  `conftest.py` above the rule folder applies, and `contract` markers are declared
  but not resolved against the project's documents, so a rule's tests depend on its
  folder alone (a project's `addopts` or `filterwarnings = error` cannot break
  them), with
  `PYTHONDONTWRITEBYTECODE=1`: nothing is written next to the tests, so a run
  leaves `.devkit/managed/` untouched. The full output goes to a log file, as
  with `devkit run` ([Compact Reference](compact.md)). Arguments
  after `--` are passed to pytest. Loading and policy problems are reported as
  warnings; a rule that fails to load is not available to test. Writing the
  tests: `CAP-GOV-rule-authoring`.

### Exit codes

The devkit convention (`ARCH-08-cross-cutting`):

| Command | `0` | `1` | `2` |
| --- | --- | --- | --- |
| `check`, `fix` | no unresolved error-severity violation (warnings and infos alone do not fail; `fix` repaired every fixable finding) | unresolved error violations remain | the run could not evaluate: usage or argument error, unreadable `.devkit/config.toml` (`CONFIG_INVALID`), invalid `[rules]` table, rule loading, policy or execution problem, invalid target, Git snapshot failure; takes precedence over violations found in the same run |
| `phases` | plan printed | - | usage or argument error, unreadable config or invalid `[rules]` table, any loading or policy problem (printed after the plan) |
| `explain` | rule described (loading and policy problems of other rules are reported as warnings) | - | usage or argument error (an unknown rule ID is `ARGUMENT_INVALID`), unreadable config or invalid `[rules]` table, a policy problem of the described rule |
| `test` | no selected rule's tests failed (`no-tests` is not a failure; loading and policy problems are warnings) | a selected rule's tests failed (any pytest exit code other than `0` and `5`) | usage or argument error (an unknown rule ID is `ARGUMENT_INVALID`), unreadable config or invalid `[rules]` table, pytest not importable (`RULES_TEST_UNAVAILABLE`); a run interrupted by signal `N` exits `128 + N` |

A command that collects loading, policy or execution problems exits with the
highest `exit_code` among them (`2` for every such problem today). Argument
checks beyond click's syntax (`--staged` with `--ci`, `--base` without `--ci`,
file arguments or `--phase hygiene` with a snapshot, a `--rules-dir` or
`--workspace-root` that is not an existing directory, an unknown rule ID) are
`ARGUMENT_INVALID` (`INPUT_ERROR`); a snapshot's refusal targets the file
arguments or `--phase`, whichever was passed, with a `[FIX]` that drops them.
Only click's own syntax errors print a `Usage:` block.

### Output

In text mode every problem is printed on stderr as an Agent Advisory Protocol
block with its code ([Errors](#errors)); problems that do not fail a command are
`[WARN]` blocks after the result. Under `--format json` the JSON object carries
them and nothing is printed on stderr
(`ARCH-08-1-agent-output`).

Text output is one `[KIND: ...]` sentinel line per fact; free text (messages,
remediations, descriptions) is written as a JSON string so every line stays
parseable:

```text
[SNAPSHOT: mode=staged tree=3f2a9c1d0b7e base=9e8d7c6b5a4f changed=2 deleted=0]
[VIOLATION: RULE-markdown-link severity=error file=docs/a.md line=3 status=fixable message="Broken relative link: wrong/setup.md" remediation="..." guide=...]
[SUMMARY: errors=1 warnings=0 infos=0 notices=0 fixed=0 rules=4]
```

- `check` and `fix`: a `[SNAPSHOT: ...]` line first in a snapshot gate; one
  `[VIOLATION: ...]` per finding (`status` is `open`, `fixable` or `fixed`;
  `remediation` and `guide` appear when the rule gives them); a hygiene run's
  `[PHASE_OVERRIDE: ...]`/`[PROMOTION: ...]` lines (whole-workspace runs only)
  (`CAP-GOV-evaluation-lifecycle`)
  and a `RULES_PROMOTION_READY` notice on stderr when one has `remaining=0`;
  a whole-workspace `check --phase hygiene` adds the notices of the `devkit.hygiene`
  extensions (`CAP-GOV-evaluation-lifecycle`);
  then `[SUMMARY: errors=N warnings=N infos=N notices=N fixed=N rules=N]` counting unfixed
  findings per severity and the fixed ones, and `rules` the loaded rules active
  in the run's phase (target scoping does not change it); then `[OK: ...]` when the command
  exits `0`. With `rules=0` the pass checked nothing, and a `RULES_NONE_ACTIVE`
  notice on stderr says so. A run that could not evaluate and found nothing prints no summary.
- `phases`: one `[PHASE: RULE-id default=... effective=... overridden=yes|no promote_to=...]` line per rule.
- `explain`: `[RULE: RULE-id name=... phase=... effective_phase=... severity=...
  effective_severity=... promote_to=... guide=... inputs=<pattern>,<pattern>]`
  (`inputs=-` for a rule that declares none), `[DESCRIPTION: ...]`, one
  `[RELATED: <bundle>:<asset-id> kind=instruction|playbook path=<file>]` per related
  asset (`kind=- path=-` when it is not deployed or the receipt cannot be read, `path=-`
  when it is another kind or has no Markdown file), one
  `[SETTING: key=value default=value]` per setting and one
  `[SETTING_OVERRIDE: path=... key=value ...]` per override (or
  `[SETTINGS: none]`), then the guide document as written.
- `test`: one `[RULE_TEST: RULE-id tests=<dir> result=passed|failed|no-tests|interrupted exit=<n> log=<path>]`
  per rule, in the order named (sorted by ID when none is named); `tests` is
  workspace-relative when inside the workspace, else absolute, and `exit` and
  `log` are `-` when there is no tests directory (`exit=5`, pytest's "no tests
  collected", is also `no-tests`). After a failed run comes compact's failure
  view: `[RULE_TEST_SUMMARY: RULE-id "<pytest summary>"]` lines,
  `[RULE_TEST_FAILURE: RULE-id "<test id>" kind=failed|error message=...]` for
  the failed tests the excerpt cuts out, and
  `[RULE_TEST_OUTPUT: RULE-id shown=N omitted=N filtered=N]` followed by the
  head-and-tail excerpt (pytest's short test summary names every failed test).
  Rules defined in one package share one run, shown once. Last,
  `[SUMMARY: rules=N passed=N failed=N no_tests=N interrupted=N]`. An interrupted run (Ctrl-C, `SIGTERM`,
  `SIGHUP`) ends the command: the rules run so far are printed, the interrupted one `result=interrupted` with the
  log up to the interruption, and the command exits `128 + N`. The advisories of the pytest runs (compact's) are
  reported with the warnings.

```text
[RULE_TEST: RULE-markdown-link tests=packages/devkit/src/devkit_agt/features/rules/services/builtins/markdown_link/tests result=passed exit=0 log=/tmp/devkit-run-501/a8ae3cd8d8a1/20261013-135346-python3-m-uysb0n32.log]
[RULE_TEST: RULE-doc-heading tests=rules/doc_heading/tests result=failed exit=1 log=/tmp/devkit-run-501/a8ae3cd8d8a1/20261013-135346-python3-m-8k9ofwgf.log]
[RULE_TEST_SUMMARY: RULE-doc-heading "1 failed, 1 passed in 0.04s"]
[RULE_TEST_OUTPUT: RULE-doc-heading shown=1188 omitted=0 filtered=4]
...
FAILED rules/doc_heading/tests/test_rule.py::test_fails - AssertionError: expected a ...
========================= 1 failed, 1 passed in 0.04s ==========================
[SUMMARY: rules=2 passed=1 failed=1 no_tests=0 interrupted=0]
```

`--format json` prints exactly one object on stdout:
`{"violations": [...], "errors": [...], "notices": [...]}` (`check`, `fix`; each violation carries `rule_id`,
`file`, `line`, `column`, `message`, `fixable`, `fixed`, `severity`, `phase`, and `remediation` and `guide` when
the rule gives them, as the `[VIOLATION: ...]` line does),
`{"rules": [...], "errors": [...]}` with one object per rule carrying
`rule_id`, `default_phase`, `effective_phase`, `overridden` and `promote_to`
(`phases`), `{"rule": {...}, "notices": [...], "errors": [...]}`
(`explain`; `rule` carries `inputs`, a list of patterns or `null`), or `{"results": [...], "summary": {...}, "notices": [...]}`
(`test`: one result per rule with `rule_id`, `tests`, `result`, `exit_code`
and `log`, `null` without a run, and for a failed run `summaries`, `failures`
(`test`, `kind`, `message`), `output` (the excerpt) and `omitted`
(`failures`, `output`), otherwise empty or `null`; `summary` has `rules`,
`passed`, `failed`, `no_tests` and `interrupted`). `errors` holds the collected problems and `notices` the warnings
and notices, as `to_dict()` objects (each with its `code`, `level`,
`exit_code`, `rule_id` and advisory). A command that fails before it has a
result prints `{"error": {...}}` instead.

## Project configuration

Everything lives in the Git-tracked `.devkit/config.toml` under `[rules]`, the
only place a project changes a distributed rule's behavior. Semantics and
validation: `CAP-GOV-evaluation-lifecycle`, sections 3
(`exclude`), 4 (phase overrides) and 5 (severity overrides, settings).

```toml
[rules]
exclude = ["docs/research/**", "CHANGELOG.md"]   # never targeted by any rule

[rules.phase_overrides]
RULE-markdown-link = "hygiene"          # only "hygiene": park a linter rule while debt is cleared

[rules.severity_overrides]
RULE-file-length = "error"              # error | warning | info | notice

[rules.settings.RULE-file-length]       # typed settings declared by the rule
max_bytes = 49152
extensions = [".md"]

[[rules.settings.RULE-file-length.overrides]]
path = "docs/research/**"               # workspace-relative; ** matches zero or more segments
max_bytes = 98304
```

Entries for unknown rules, redundant overrides, unknown settings keys, wrong
types and invalid patterns fail the run (exit code `2`) before any rule
executes, with the rule ID in the message.

## Built-in rules

| Rule | Module | Phase, severity | Checks | Guide |
| --- | --- | --- | --- | --- |
| `RULE-markdown-link` | `rules.markdown_link` | linter, error | relative Markdown links point at existing files and no link uses a `file:` URL (never fixable); autofix rewrites a broken link when exactly one Markdown file has its basename, outside remark stores | [guide.md](../../../packages/devkit/src/devkit_agt/features/rules/services/builtins/markdown_link/guide.md) |
| `RULE-file-length` | `rules.file_length` | hygiene, warning | raw evaluated bytes above `max_bytes` (49152-byte default; settings `max_bytes`, `extensions`, optional `consolidated_max_bytes`) | [guide.md](../../../packages/devkit/src/devkit_agt/features/rules/services/builtins/file_length/guide.md) |
| `RULE-secret-leak` | `rules.secret_leak` | linter, error | credential file names and private key or token patterns in explicit targets | [guide.md](../../../packages/devkit/src/devkit_agt/features/rules/services/builtins/secret_leak/guide.md) |
| `RULE-clean-artifacts` | `rules.clean_artifacts` | linter, error | compiled binaries, database files and logs above 1 MiB in explicit targets | [guide.md](../../../packages/devkit/src/devkit_agt/features/rules/services/builtins/clean_artifacts/guide.md) |
| `RULE-cli-contract` | `rules.cli_contract` | linter, error | `devkit` invocations in Markdown code name commands and options the running command line has, plugins included; a Markdown file whose frontmatter `status`, trimmed and case-insensitive, is `planned` or `retired` is skipped, while one without frontmatter, with a malformed block or a non-string status is checked (settings `exclude`, `unchecked_commands`) | [guide.md](../../../packages/devkit/src/devkit_agt/features/rules/services/builtins/cli_contract/guide.md) |

The guide of each rule is canonical for its behavior; `devkit rules explain
<RULE-id>` prints it. The safety rules report nothing for a run without
explicit targets.

### Built-in authoring bundle

The opt-in bundle `authoring` (sources in `src/devkit_agt/bundles/authoring/bundle/`, the data-only module `devkit_agt.bundles.authoring`)
is deployed only when a project selects it. Its rules run in the `hygiene`
phase only, so they never block a commit or a CI linter run:

```bash
uv run devkit add authoring                          # both presets (default preset `all`)
uv run devkit add authoring:agent-guide-authoring    # one of them
uv run devkit rules check --phase hygiene
```

| Preset | Rule (warning, hygiene) | Playbook |
| --- | --- | --- |
| `skill-authoring` | `RULE-skill-document-size`: a skill or playbook Markdown file above `max_bytes` (12288 UTF-8 bytes) ([guide](../../../packages/devkit/src/devkit_agt/bundles/authoring/bundle/rules/skill_document_size/guide.md)); `RULE-agent-asset-wording`: a hedge, emphatic capitals or a time-relative word in a skill, playbook, instruction or role contract, outside quotes and code ([guide](../../../packages/devkit/src/devkit_agt/bundles/authoring/bundle/rules/agent_asset_wording/guide.md)) | `skill-authoring`: router structure for new skills, the four restructuring steps, helper-script rules; with the `agent-asset-writing` instruction for sentence-level writing |
| `agent-guide-authoring` | `RULE-agent-guide-size`: an `AGENTS.md` or `CLAUDE.md` above `max_bytes` (8192 UTF-8 bytes), reporting the devkit guidance block's share ([guide](../../../packages/devkit/src/devkit_agt/bundles/authoring/bundle/rules/agent_guide_size/guide.md)) | `agent-guide-authoring`: what stays in an always-loaded guide (no structure trees; module specifics only as links), where the rest moves, per-host loading |

The size remediations name the playbook and its `uv run devkit playbook search`
query; the wording rule relates the `agent-asset-writing` instruction. The rules are bundle assets (one plugin package directory each) loaded
from the receipt, never imported from the package; their guides define the
checked paths and settings.

### Built-in advisory bundle

The auto-selected `advisory` bundle (`devkit_dist.bundles.advisory`, shipped by `devkit-dist`) ships one rule in its `python` preset
(`uv run devkit add advisory:python`), loaded from the receipt like the authoring rules:

| Rule | Phase, severity | Checks |
| --- | --- | --- |
| `RULE-advisory-unique-code` | linter, error | a code is declared by one `AdvisoryError` class and its subclasses, in class bodies or through `code=` at calls; the workspace's Python files are read statically (settings `bases`, `exclude`) ([guide](../../../packages/devkit-dist/src/devkit_dist/bundles/advisory/bundle/rules/unique_code/guide.md)) |

## Library

For project evaluation, link relocation, rule tests and custom-rule examples, see the
[rules library reference](rules-library.md). Rule contracts are defined in
`CAP-GOV-rule-authoring`.

## Errors

Every error the library raises or collects is an `AdvisoryError`
(`devkit.advisory`) and a `RulesError`; branch on `error.code`, never on the
message. Raised errors stop a run before any rule is evaluated; collected
problems (`RuleProblem`, with `rule_id` naming the rule they concern or `None`)
are returned in `RuleRegistry.errors`, `ProjectRun.load_errors` and
`EvaluationResult.errors`, and `str(problem)` is the message.

| Class | Code | Mode | When |
| --- | --- | --- | --- |
| `RulesConfigError` | `RULES_CONFIG_INVALID` | `INPUT_ERROR` | `[rules]` in `.devkit/config.toml` is malformed (raised; a subclass of the core `ConfigError`, which is raised unchanged as `CONFIG_INVALID` when the file itself cannot be read or parsed) |
| `TargetError` | `RULES_TARGET_INVALID` | `INPUT_ERROR` | an explicit target is outside the workspace (directly or through a symlink), does not exist, or lies inside `.devkit/managed/` or `.devkit/overrides/` (raised); `[TARGET]` is the argument and `[FIX]` names it to correct or drop |
| `RulesDirError` | `RULES_DIR_INVALID` | `INPUT_ERROR` | a snapshot run cannot read `--rules-dir` from the snapshot: outside the repository or not in the snapshot (raised) |
| `SnapshotError` | `RULES_SNAPSHOT_FAILED` | `INPUT_ERROR` (not a work tree top level, unknown `--base`) or `MAINTENANCE` (Git failure) | a Git snapshot cannot be taken or materialized (raised) |
| `PinnedWriteError` | `RULES_PINNED_WRITE_REFUSED` | `BLOCKED` | a fixer tried to write a receipt-pinned copy under `.devkit/managed/` or `.devkit/overrides/` |
| `RuleDefinitionError` | `RULES_DEFINITION_INVALID` | `MAINTENANCE` | a rule class declares an invalid `promote_to`, `related` entry or `inputs` (raised at construction; the plugin loader reports it as the package's `RULES_LOAD_FAILED`), or a rule that only satisfies the protocol carries an `inputs` that is not `None` or a non-empty tuple of valid patterns (collected by policy validation with its `rule_id`; `[TARGET]` is the file defining it) |
| `PolicyError` | `RULES_POLICY_INVALID` | `INPUT_ERROR` | a phase or severity override or settings entry names an unknown rule or changes nothing (collected) |
| `SettingsError` | `RULES_SETTINGS_INVALID` | `INPUT_ERROR`, or `MAINTENANCE` for a defect in the rule's settings declaration | settings do not type-check, or the settings class's `__post_init__` or `validate_settings` rejects them (collected; a `PolicyError`). `MAINTENANCE` covers rejected defaults, an unsupported or unresolvable field type, an `init=False` field, and any exception other than `ValueError` from the class or `validate_settings`; its `fix` names the rule, its settings class and the file defining it (fix the declaration, or report it to the rule's author) instead of the `[rules]` table |
| `RuleLoadError` | `RULES_LOAD_FAILED` | `MAINTENANCE`; `AUTO` when missing | a rule package fails to load (or a `.py` file sits directly in `--rules-dir`), or the receipt is malformed or lists a missing or drifted rule (collected; `fix` names `uv run devkit sync`); a missing rule file (a fresh clone or worktree lacks the ignored managed copies) is `AUTO` with the fix `uv run devkit sync` |
| `RuleExecutionError` | `RULES_EXECUTION_FAILED` | `MAINTENANCE` | a rule raised while checking or fixing; `[TARGET]` is the file defining it (collected). An `ERROR` advisory the rule raised keeps its own code, mode, fix, targets and details, with `rule_id` set (a `RULES_PINNED_WRITE_REFUSED` from a fixer stays one) |
| `RulesTestUnavailableError` | `RULES_TEST_UNAVAILABLE` | `MAINTENANCE` | `devkit rules test` (or `run_rule_tests`) cannot import pytest in the interpreter running devkit; `fix`: `uv add --dev pytest` (raised before any test runs) |
| `RulesRunError` | `RULES_RUN_FAILED` | `MAINTENANCE` | raised by `ProjectRun.raise_for_problems()` for callers that need one error for a failed run, such as the workflow engine's `lint-clean`; `problems` keeps the collected problems |

`expand_targets`, `RuleContext` (targets outside the workspace) and
`ctx.settings(rule, path)` raise `TargetError` too. Passing `targets` or
`fix=True` together with a snapshot, or a snapshot taken from another root, is
a programming error and raises `ValueError`. A rule's `validate_settings`
or its settings class's `__post_init__` raises `ValueError`, which the engine
reports as `SettingsError`.

Warnings and notices are returned, never raised, at level `WARNING` or
`NOTICE` (`CAP-ADV-agent-advisory-protocol`):

| Code | Level | When |
| --- | --- | --- |
| `RULES_PROMOTION_READY` | `NOTICE` | a whole-workspace `hygiene` run finds a phase override or promotion with `remaining=0`; `target_files` names the files to edit (`.devkit/config.toml` for an override, the file declaring the rule for a promotion), `fix` the edit (drop the `[rules.phase_overrides]` entry, or switch the declared phase to its `promote_to`) |
| `RULES_NONE_ACTIVE` | `NOTICE` | `check` or `fix` (also `--format json`, under `notices`) completed with no loaded rule active in its phase, so it checked nothing (`[SUMMARY: ... rules=0]`); `fix` names selecting a bundle that ships rules or moving a rule back with `[rules.phase_overrides]` |
| `RULES_RELATED_UNRESOLVED` | `NOTICE` | `explain` of a rule whose `related` entry names an asset that is not deployed (`fix`: `uv run devkit add <bundle>`), is neither an instruction nor a playbook, or is one without a Markdown file (`fix`: add it to the bundle, then `uv run devkit sync`); the entry is printed with `path=-`. A receipt that cannot be read is one notice for all entries carrying the receipt's code (`RECEIPT_INVALID`), target and fix |
| `HYGIENE_NOTICE` | `NOTICE` | a line a `devkit.hygiene` extension returned in a whole-workspace `check --phase hygiene`; its package owns its meaning (an advisory it returns keeps its own code instead, such as `WORKTREE_STALE_BRANCH`) |
| `HYGIENE_EXTENSION_FAILED` | `WARNING` | a `devkit.hygiene` extension raised or returned something other than a list; the run's own result stands |
| any collected problem's code | `WARNING` | `explain` reports a loading or policy problem that does not concern the described rule, `test` any loading or policy problem (`with_level`; the code is unchanged) |

Rule violations of severity `warning`, `info` or `notice` are findings, not advisories:
they are results on stdout and never affect `--strict`.

## Current limits

- Caches live for one evaluation session; parallel workers are future work.
- Markdown links come from a CommonMark inline-link scanner (angle-bracket
  destinations, titles, balanced parentheses, escapes, code spans and fences);
  reference-style links and autolinks are not checked, and links spanning
  several lines are not recognized. A destination is decoded (percent-encoding,
  escapes) and its `?query` and `#fragment` are ignored when resolving the file;
  a repaired destination percent-encodes `%`, `\`, `#`, `?`, `<` and `>` so it
  decodes back to the candidate's path.
- Settings fields are scalars and string lists; nested tables are not supported.
- A materialized snapshot (every `--ci` run, and a `--staged` run whose working
  tree differs from the index) writes the whole tree, so time and disk use grow with
  repository size; blobs are streamed from one `git cat-file --batch` process
  and written as they arrive. Git is stopped (`RULES_SNAPSHOT_FAILED`) only when
  there is no progress reading its output for the Git timeout (60 seconds; each
  object header and chunk read resets it, and time spent writing a file between
  reads counts) or materializing takes more than 30 minutes in all, so a large
  tree is not cut off by the 60 seconds. Only Git's exit status decides the
  result: a Git that exited with status 0 delivered every object, even when the
  timeout expired as it exited.
- Phase overrides can only move a rule to `hygiene`; promoting a rule to
  `linter` is done by editing its declared phase.


### Consolidated Markdown budgets

`RULE-file-length` accepts optional positive integer `consolidated_max_bytes` (omitted by default, internally `None`).
A targeted Markdown header qualifies with a nonempty string `id` and a valid list of nonempty string aliases:
`ADR-` needs two distinct aliases; `FB-consolidated-<area>-<status>` needs one. The area is a lowercase alphanumeric
slug with optional hyphenated namespace segments; status is `resolved`, `promoted`, `dismissed` or `forwarded`.
Duplicates count once. Whitespace-only aliases, malformed/absent headers or aliases, PADRs and other kinds keep the
ordinary limit. Repeated ADR renames can qualify: alias history is a documented heuristic, not provenance.

The selected limit is `max(max_bytes, consolidated_max_bytes)` after path overrides. A path may replace either
setting, so enabling 65536 preserves an ordinary override of 98304. Omit the option to disable it; TOML has no null.
Wrong types (including booleans), zero and negatives fail with `RULES_SETTINGS_INVALID`, the rule ID and exit 2.
Eligible records over the selected byte limit warn at line 1 with actual/limit bytes and advise reviewing the group
by topic while preserving retained decisions/outcomes. Phase and severity remain hygiene/warning. Counts use raw
cache bytes, so UTF-8 multibyte characters and CRLF retain their actual sizes. Exactly-at-budget files pass.
Obsolete `max_lines` and `consolidated_max_lines` keys fail validation; select byte budgets explicitly rather than
converting line counts.
See `CAP-GOV-evaluation-lifecycle` section 5 and the built-in guide for the contract.


### Change-scoped considerations and read context

`Severity.NOTICE = "notice"` adds a consideration without changing `INFO`, warnings or error exits. Effective
NOTICE findings use `status=consider`, no repair metadata, no fixer and no remaining/promotion count.
`check`/`fix` JSON adds a `summary` object with `errors`, `warnings`, `infos`, `notices`, `fixed` and `rules` counts.
The advisory `notices` array remains a separate field.

`devkit rules context a.py --session <opaque-random-token> --format json` returns a single object with `file`,
`change`, `hunks`, `findings`, `suppressed`, `omitted` and `notices`. It compares the working tree with HEAD and runs
only applicable change-scoped NOTICE rules. It is an explicit read companion, never native-read interception.
Change status/identities/ranges return even without matching rules; an unchanged file has no hunks, a deleted
tracked file retains before evidence and an excluded path returns `status=excluded` without source text.
Unknown, outside-workspace and receipt-pinned paths are `RULES_TARGET_INVALID`.

Old/new ranges are one-based and half-open. A zero-length range is an insertion/deletion anchor. At most 20 hunks,
20 lines per side per hunk and 8192 UTF-8 source bytes are shown; `omitted` counts omitted hunks, lines and bytes.
Text emits `RULE_CONTEXT`, `CHANGE_HUNK`, ordinary NOTICE `VIOLATION` lines and `SUMMARY`; free text is escaped.

The optional token suppresses only previously delivered identical relevant considerations; it never hides hunks.
No token means complete output on every call. The derived memo under `.devkit/transient/rules/read-notices/` stores
hashed tokens/fingerprints and metadata only, with atomic updates under the existing project lock. Expiry after
24 hours or 2048 fingerprints returns `RULE_READ_SESSION_EXPIRED`; a corrupt/unavailable/locked memo returns
`RULE_READ_SESSION_UNAVAILABLE`. Both are NOTICE advisories and return unsuppressed findings. A relevant construct
edit reissues its consideration; an unrelated edit does not. A crash after memo update but before display can
suppress a retry, so exactly-once model delivery is not guaranteed.

Change-scoped rule checks compare exact source pairs: HEAD/cached working text, before tree/captured index or
CI merge-base/captured HEAD. Renames are delete/add. Hygiene excludes these rules regardless of severity;
incompatible phase/promotion declarations fail policy validation. A binary/decode/Git/capture failure yields
`RULE_CHANGE_EVIDENCE_UNAVAILABLE` and no guessed historical findings for that evidence; independent rules keep
running. Snapshot capture failures retain exit 2. Source exclusions apply. `CAP-GOV-evaluation-lifecycle` and
`CAP-GOV-rule-authoring` specify author-facing evidence and the single autofix recheck.
