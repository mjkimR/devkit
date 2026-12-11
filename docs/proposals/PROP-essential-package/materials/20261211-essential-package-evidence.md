# Planning evidence: PROP-essential-package (first turn)

Three read-only `scout` runs on the worktree at `93f146c2d` (base `24a613285` plus the `reviewing` commit), and on
`../setup-scripts/modules/agents/skills/`. Paths are workspace-relative unless prefixed with `../setup-scripts`.

## 1. Distribution mechanics (devkit-dist, read only)

- `bundle.toml` top-level keys are `schema`, `name`, `version`, `assets`, `presets`, `default_preset`, `auto_select`,
  `variables`, `context_documents` (`packages/devkit-dist/src/devkit_dist/features/distribution/services/bundles/manifest.py:453-463`).
  There is no `requires_context`, `requires` or `dependencies` key.
- `auto_select` is bundle-level and needs `default_preset` (`manifest.py:502-506`); a preset has only `assets`
  (`manifest.py:492-498`); `all` is reserved as the built-in whole-bundle selection (`manifest.py:490-491`,
  `common.py:18`). A `[presets] <bundle> = [...]` entry replaces the default selection (`config.py:294-298`).
- A non-seeded `kind = "document"` asset is copied to `.devkit/managed/<bundle>/` and never projected
  (`inventory.py:255-289`, `_project` returns early for other kinds at `inventory.py:313-314`); precedent: the docs
  `roles` asset (`packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/bundle.toml:190-194`).
- `invocation` and `context_prerequisite` are valid only on skill assets (`manifest.py:340-349`).
- Whether a bundle needs a context load is derived: a root `AGENTS.md`, a selected `instruction` asset or declared
  `context_documents` (`guidance.py:14-16`, `inventory.py:177-185`). A `document` asset adds no context load and no
  managed-block line.
- Cross-bundle references are text only. The one cross-bundle key is `[subagents.roles."<bundle>:<asset>"]`; a key
  naming a bundle that is not installed fails sync (`subagents.py:101-151`). The `devkit-dist` config template help
  text names `"docs:scout"` (`services/installation/config.py:670`).
- A selected bundle no installed package provides fails `devkit sync` with a selection error whose fix is
  `devkit remove <bundle>` (`sync.py:238-242`, `config.py:246-284`); no bundle deprecation or alias mechanism exists
  (`features/project/models/deprecation.py:9` covers removed config tables only).
- Subagent `description` renders as `<title>. <description>` (`subagents.py:187`, `:209`, `:217`) with no length check;
  Claude Code documents only an aggregate warning above 15,000 tokens of custom subagent descriptions.
- Content wheels register under `devkit.bundles`; entry point name equals bundle name (`discovery.py:13`, `:79-82`).
  Only `devkit-dist` and `devkit-agt` bundles are built in (`discovery.py:17`).

## 2. References that move with the assets

- Hardcoded `.devkit/managed/docs/skills/orchestration/SKILL.md`: `spec-orchestrate/SKILL.md:10`,
  `spec-delegate/SKILL.md:10`, `planning-worker.md:29`, `development-worker.md:29` (devkit-spec);
  adaptive-dev `bundle/AGENTS.md:11` and `skills/adaptive-dev/SKILL.md:22` (devkit-adaptive; the draft's `:24` is
  off); tests `test_adaptive_dev.py:194`, `test_orchestration_base.py`; `CAP-HARN-agent-guidance` lines 122-124.
- `.devkit/managed/docs/subagents/`: `packages/devkit/tests/integration/features/workflow/test_parity.py:84-126`,
  `packages/devkit-spec/tests/integration/bundles/spec/test_workflows.py:68,81`.
- adaptive-dev `KERNEL_ROLES` maps kernel roles to the generic subagent names
  (`packages/devkit-adaptive/src/devkit_adaptive/features/extensions/models/schema.py:36-46`); names, not bundles,
  so the move keeps them.
- Catalog delegation: design-explore, app-uiux-improve, deep-research and discovery `references/orchestration.md`
  and `deep-research/SKILL.md:21`; `packages/devkit-catalog/tests/integration/bundles/test_role_worker_source.py`
  asserts the docs-bundle source. `packages/devkit-catalog/README.md:25-27` is generic (names neither skill); README
  `:76` and `CAP-DLV-design-exploration` say design-explore needs only dist and catalog while its
  `references/orchestration.md:9-14` requires `role-worker` (an existing inconsistency).
- `doc-writer` (`bundle/roles/doc-writer.md`) is an `implementer` role file that `CAP-DOCS-docs-bundle#doc-writer-role`
  keeps in the docs bundle.
- Documents naming the docs bundle as owner: `CAP-DOCS-docs-bundle`, `CAP-DIST-agent-projections`,
  `CAP-DIST-sync-and-transactions`, `CAP-DLV-delivery-roles`, `CAP-DLV-adaptive-development`,
  `CAP-DLV-proposal-planning`, `CAP-DLV-delivery-workflows`, `CAP-DLV-uiux-improvement`,
  `CAP-DLV-design-exploration`, `CAP-DLV-deep-research`, `CAP-DLV-idea-discovery`, `CAP-HARN-agent-guidance`,
  `ARCH-04-1-ecosystem-boundaries`, `ARCH-05-2-components`, `UC-plan-and-hand-off-a-proposal`,
  `UC-extend-adaptive-development`, `DESIGN-adaptive-extension-schema`, reference pages `distribution.md` and
  `adaptive.md`.
- Accepted decisions the move changes: `ADR-generic-subagents-in-docs-bundle` (it rejected "a new development bundle
  or package"), `ADR-orchestration-stance-as-docs-skill` (auto-invoked skill in `docs:core`),
  `ADR-brief-only-moonshot-subagent` (placement in the docs bundle).

## 3. Release and repository wiring

- Root `pyproject.toml`: workspace members auto-discover; `[tool.pyright] extraPaths` and `[tool.pytest] testpaths`
  are explicit lists.
- `scripts/_lib.sh:52-65` `module_short_names` is hardcoded; `tests/e2e/smoke.sh:48-58`, `:192`, `:222-227` name
  wheels and bundle sets explicitly (catalog set includes `maintenance`); `scripts/releases/install.py:12-22`
  lists closure roots only (no docs or catalog).
- `scripts/releases/pending.json` is generated (`just version-sync`).
- `.devkit/architecture.toml` declares each package (`[[packages]]`; catalog `kind = "content"` with `data_roots`
  including `maintenance` at `:192-197`); `tools/devkit-dev` architecture rule fails source without a declared owner.
- `tools/devkit-dev/tests/integration/test_bundle_citations.py:19-35` imports each bundle package explicitly.
- `devkit-spec` and `devkit-adaptive` depend on `devkit-docs==0.1.7`; `devkit-catalog` declares `dependencies = []`.

## 4. Maintenance bundle and setup-scripts skills

- `maintenance` references: catalog entry point and bundle, `.devkit/architecture.toml:196`, smoke `:226`, catalog
  tests (`test_bundles.py:100-136`, `test_sweep_playbook.py`, `test_verification_ownership.py`),
  `packages/devkit/tests/e2e/package/test_affected_tests.py:853,894`,
  `packages/devkit-spec/tests/integration/bundles/spec/test_playbook_discovery_guidance.py:18`,
  `test_milestone_completion_guidance.py:161` (`devkit playbook get maintenance/sweep`), `CAP-DLV-maintenance-sweep`,
  `UC-run-a-maintenance-sweep`, `UC-keep-the-living-spec-consistent`, `CAP-DIST-content-packages` §6,
  `CAP-DIST-context-and-playbooks`, `CAP-DLV-delivery-workflows`, `CAP-DLV-sdd-baseline-adoption`,
  `CAP-HARN-agent-guidance`, `CAP-HARN-command-design`, `CAP-TRACE-code-entrypoints`, `ARCH-05-2-components`,
  `ARCH-04-delivery-strategy`, `guides/install/bundle-recommendations.md:47`.
- The sweep playbook totals 35,872 bytes (router 9,236). `../setup-scripts` `code-sweep/SKILL.md` is 236 lines,
  11,408 bytes (93% of the 12,288-byte `RULE-skill-document-size` cap), with 8 area references, about 60 KB.
- Posture conflict: setup-scripts `code-sweep` has `audit`/`apply` modes and applier subagents
  (`SKILL.md:30-31`, `:171-181`) and forbids a report file (`:235-236`); `CAP-DLV-maintenance-sweep` puts applying out
  of scope, routes agreed findings through the development workflow (`ADR-maintenance-sweep`) and writes a local
  report.
- Area overlap: CLI surface, performance, tests, docs drift and cleanup/refactor overlap; setup-scripts alone has
  `mcp-surface`, `docs-compress`, `docs-split` and AI-slop cleanup; devkit alone has `.devkit/managed/` protection,
  `/spec` routing, provenance dispositions, `P3` counting, a measurement protocol with a noise floor and the run report.
- All five setup-scripts skills declare `disable-model-invocation: true`, which a bundle `SKILL.md` may not carry
  (`CAP-DIST-manifest-spec`); `invocation = "user"` in `bundle.toml` replaces it. Only `polish-skill:41` depends on
  `agentkit` (with a `mktemp -d` fallback); `code-sweep/references/docs-compress.md:54-55` defers to `polish-doc`
  when installed. No absolute paths, `.devkit` or `/spec` terms appear in the five skills.
- setup-scripts `orchestrate` (26 lines) is explicit-only; the docs `orchestration` skill (19 lines) is model-invocable
  and adds the nested-agent "Who orchestrates" section.
- `../setup-scripts/modules/agents/skills/install.sh` symlinks skills into `~/.claude/skills`, `~/.codex/skills` and
  `~/.gemini/config/skills` per `meta.yaml` targets.
