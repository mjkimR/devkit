---
id: CAP-GOV-rules-engine
title: "Governance Rules Engine"
summary: "Deterministic static verification, nonblocking change-scoped considerations, convergence rechecks and rule-owned extraction reuse."
area: governance
status: active
entrypoints:
  - packages/devkit-agt/src/devkit_agt/features/rules/__init__.py
  - packages/devkit-agt/src/devkit_agt/features/rules/usecases/project.py
created_at: 2026-10-17
---

# [CAP-GOV-rules-engine] Agent Rule Engine: Architecture Overview

`devkit_agt.features.rules` (`devkit rules` CLI) is a deterministic governance engine: repository-level checks, relative Markdown link validation and repair, hygiene checks, and execution of the rules that bundles distribute for their own document models.
Related: `CAP-GOV-evaluation-lifecycle`, `CAP-GOV-rule-authoring`, [Rules Reference](../../../reference/development/reference/rules.md),
`CAP-GATE-commit-gates`, `CAP-DIST-in-repo-bundles`, `ARCH-08-2-resource-taxonomy`.

Scope: all
Applies: global/intent/deterministic-checks

## 1. Principles

1. **Deterministic checks**: repository invariants (relative links, file sizes, committed secrets) are enforced by parsing, not by prompt instructions.
2. **No built-in document model**: the engine does not know what a specification, use case or decision record is. Identifier grammars, frontmatter schemas, target directories and cross-reference semantics belong to the bundle that defines those documents and arrive as `kind = "rule"` assets; the engine provides the cache, the Markdown file catalog, policy and execution. Built-in rules cover only what holds for any repository.
3. **Session caching**: one in-memory cache per evaluation session holds file lists, bytes, text, frontmatter, links, parsed Python (one shared, read-only tree or remembered parse error per file) and indexed AST nodes by type, arbitrary computed run-scoped objects (`get_or_compute`), and resolves each path argument once until an invalidation.
4. **Convergent autofix**: one repair pass followed by one recheck, never a repair loop (`CAP-GOV-evaluation-lifecycle`).
5. **One evaluation path**: the CLI, the `rules-check` commit gate and the workflow engine's `lint-clean` check both call `run_project_rules`, so they cannot disagree on policy; target scoping lives in `evaluate_rules`, so they also agree on which rules explicit targets and snapshot diffs can affect (`CAP-GOV-evaluation-lifecycle`).

6. **Persistent extraction**: rule-owned per-file Python facts reuse syntax extraction across processes; discovery, current configuration and cross-file judgments run on every evaluation (`ADR-rules-run-workspace-cache`).

A loaded rule can supply `relocated_markdown_target(ctx, source, target)` for a historical link.
It receives workspace-relative paths and returns one exact replacement path or `None`. For a missing
destination the engine accepts only a single agreed regular file inside the workspace without symlinks.
It checks deletions at the replacement too. The docs bundle maps old independent evidence links in
completed or returned work outside feedback. Current authors use the physical destination.

## 2. Subsystem Layout

The engine lives in `packages/devkit-agt/src/devkit_agt/features/rules/`, whose modules are the file inventory: `models`
(rule and context contracts, settings, phases, snapshots, facts descriptors), `repositories` (rules policy, rule
discovery, workflow ownership and the `workspace/` cache, facts stores, catalog, Git changes, link
relocation and snapshots), `services` (evaluator, registry, rule-test helpers, built-in rules), `usecases` (project
assembly, snapshot capture, rule operations) and `cli` (command adapters, text/JSON output).

Library callers import the public API from `devkit_agt.features.rules`; built-in rule classes are exported by `devkit_agt.features.rules.services.builtins`. The opt-in `authoring` bundle (size and wording rules with their tests, playbooks and the `agent-asset-writing` instruction) lives outside this module, in the data-only `devkit_agt.bundles.authoring` (`src/devkit_agt/bundles/authoring/bundle/`): its rules use only the public API and are loaded from the synchronized copies like any bundle rule, and discovering the bundle never imports the engine.

## 3. Integration with Content Wheels and devkit

- **Content wheels**: bundles ship rules as `kind = "rule"` assets; `devkit sync` records each deployed file in `.devkit/installation.json`, and `devkit rules` loads them from the receipt without any flag (`CAP-GOV-rule-authoring`).
- **Project policy**: a consumer changes a distributed rule's phase, severity or settings only through `[rules]` in `.devkit/config.toml`; managed rule files are hash-checked and never edited in place.
- **Command help**: `devkit rules --help` lists the operating commands `check`, `fix` and `explain`. The authoring commands `phases` (`CAP-GOV-evaluation-lifecycle`) and `test` (`CAP-GOV-rule-authoring`) stay callable with their own `--help` but are hidden from the group help, as the workflow authoring commands are (`CAP-DLV-cli-and-output`).
- **Pre-commit and CI**: the built-in `rules-check` commit gate evaluates what `devkit rules check --staged` evaluates on every commit, on by default once the hooks are installed (`CAP-GATE-commit-gates`); CI runs `devkit rules check --ci --base <ref>`. Both evaluate the exact Git tree, so the result cannot depend on unstaged or ignored files (`CAP-GOV-evaluation-lifecycle`).

## 4. Shared Foundation

`devkit_agt.features.rules` uses the shared foundation and distribution project support without reimplementing them: frontmatter is parsed with `devkit_core.core.frontmatter` (the grammar the workflow engine reads), the installation receipt with `devkit_dist.features.project.repositories.receipt`, Git commands run through `devkit_core.core.git.run_git`, snapshot paths are validated with `devkit_core.core.paths`, and rule packages are loaded with `devkit_core.core.plugins` (atomic per package, classes in module then definition order). `devkit rules test` runs each rule's tests through `devkit_agt.features.compact.run_command` (full log on disk, bounded view in the result), imported only when tests run. The CLI's default workspace root is `devkit_dist.features.project.repositories.project.find_project_root` of the current directory.

## 5. Per-file Rule Facts

1. **Fresh judgment**: WHEN a rule pulls per-file facts, the engine MUST key persistent reuse by logical relative
   POSIX path, digest of the exact cached source bytes, canonical extraction context and executing-source fingerprint.
   `packages/devkit-agt/tests/integration/features/rules/workspace/test_file_facts.py`.
2. **Derived state**: IF a memo is absent, malformed, incompatible or inaccessible, THEN the engine MUST compute
   facts without adding advisories or changing findings, their order or exit status. Extractor programming failures
   retain normal rule execution semantics. `packages/devkit-agt/tests/integration/features/rules/workspace/test_file_facts.py`.
3. **Safe memo paths**: WHEN an explicitly enabled writer flushes, it MUST use atomic per-rule JSON replacement under
   an existing `.devkit/transient/`, on the safe memo path shared with the document parse memo
   (`devkit_core.core.memo`): no symbolic link, non-directory or directory that resolves elsewhere at any component
   from `.devkit/` down, and a regular file or none at the memo path. Readers refuse the same paths.
   `packages/devkit-agt/tests/integration/features/rules/workspace/test_file_facts.py`.
4. **Persistence authority**: WHERE a project runs working-tree checks or fixes without dry run, the project use case
   MUST flush derived facts only after evaluation and rechecks finish without execution problems.
   `packages/devkit-agt/tests/integration/features/rules/engine/test_project.py`.
5. **Bounded pruning**: WHEN a full untargeted working-tree evaluation flushes, it MUST prune only descriptors with
   an explicit complete logical path set. Partial runs and caught source failures preserve unseen entries.
   `tools/devkit-dev/src/devkit_dev/bundle/rules/architecture/tests/test_rule.py`.

The memo format is exactly `version`, `fingerprint` and `entries` (a memo with any other top-level key is discarded);
each logical path maps to `digest`, canonical `context` and rule-codec `payload`. The memo is trusted local derived state, not authenticated execution state.
Unchanged serialized bytes cause no replacement. Concurrent writers use last atomic replacement; lost entries cause
later misses. Stores remain loaded separately from computed judgments across invalidations.
`ADR-rules-run-workspace-cache` owns the storage and writer policy.


## Explicit rule omissions

A rule MAY expose `omission(ctx) -> RuleOmission | None` through the optional applicability contract. A rule
without the hook is never omitted. `RuleOmission(rule_id, code, reason)` identifies a deliberate omission, distinct
from target-scope `skipped` IDs and successful execution. The evaluator calls the hook for check and convergence
recheck candidates; fix writes and failed-fix unknown writes keep all-active rescoping. A finding
of a rule the convergence recheck omits is reported as found, never `fixed`.

WHEN omissions exist, rules JSON MUST include `omissions: [{rule_id, code, reason}]` and text MUST emit one
`[RULE_OMITTED: <id> code=<code> reason=<reason>]` per omission, each value one sentinel field. Without omissions the
optional omissions field is absent. An omission does not suppress document rules or independent project checks.
Applicability errors, including a code that is not `UPPER_SNAKE`, are rule-execution errors, not omissions. `packages/devkit-agt/tests/unit/features/rules/engine/test_scoping.py` enforces rescoping.


## Rule finding severity

1. **Nonblocking consideration**: WHEN an effective finding has `Severity.NOTICE`, the engine MUST retain it as a
   `Violation` with wire value `notice` without blocking ordinary, strict, commit-gate or workflow lint-clean checks.
   Test: `packages/devkit-agt/tests/integration/features/rules/engine/test_change_notices.py`.
2. **No repair obligation**: WHEN NOTICE findings render, text MUST use `status=consider` and summaries MUST include
   the separate `notices` count. NOTICE findings MUST NOT request or claim repair, enter remaining/promotion counts
   or invoke fixers at effective NOTICE severity. Invalid metadata is `RULES_EXECUTION_FAILED`.
   Tests: rules change-notice unit and integration tests.

Rule NOTICE findings and the result's advisory `notices` array are distinct. Rule warning/INFO findings remain
stdout results unaffected by `--strict`; advisory warnings preserve their existing strict behavior.
`ADR-change-scoped-rule-notices` records the NOTICE severity.
