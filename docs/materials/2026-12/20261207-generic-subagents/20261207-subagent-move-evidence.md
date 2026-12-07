---
id: MAT-subagent-move-evidence
created_at: 2026-12-07
---

# [MAT-subagent-move-evidence] Evidence for moving subagents into the docs bundle

Planning turn 1 evidence, read at worktree HEAD `113290f8d` (three read-only scouts, recorded as
historical Git `e36a6175993f6d832fd06cfa42d3de65b97b406f:docs/proposals/PROP-generic-subagents/envelopes/scout-01.yaml` to `scout-03.yaml`). Paths are workspace-relative.

## 1. Names, envelope kinds and role resolution

- An envelope kind is a free identifier (`packages/devkit/src/devkit_agt/features/workflow/models/ids.py:7`,
  `services/envelope/model.py:515-523`); no code ties a kind to a subagent file. The literal `challenger` is an
  envelope kind in `models/envelope.py:15` (`CLOSABLE`), `services/envelope/model.py:44-45` (`REVIEW_REF`) and
  reverify messages; `ADR-reverify-closes-challenger-rounds` and `CAP-DLV-workflow-envelopes` name it.
- No committed parsed `challenger-NN.yaml` or `scout-NN.yaml` exists under `docs/` or `specs/` (handoff removes
  proposal envelopes); renaming the subagent needs no record migration as long as the envelope kinds stay.
- A workflow stage names a `role`; `services/definition/validation.py:197-199` requires it in the role vocabulary,
  which `repositories/project/roles.py:51-81` builds from receipt `subagent` assets (asset id and frontmatter
  `role:`) plus project `<roles_dir>/<role>.md` files. Stage bindings today: `sdd-proposal.md:36` `role: scout`;
  `sdd-spec-*.md` `role: code-reviewer` and `role: reconcile-reviewer`. `[DELEGATE: role=... contract=...]`
  (`cli/render.py:84`) cites the resolved contract path.
- The `skill:` frontmatter field (`code-reviewer: spec-review`, `reconcile-reviewer: spec-sync`,
  `ux-reviewer: spec-ux-review`) only adds a "Procedure: skill `<x>`." projection header
  (`packages/devkit-dist/src/devkit_dist/features/distribution/services/bundles/subagents.py:189-190`).
- Read-only roles share one Claude Code block (Read, Grep, Glob, Bash; Write and Edit disallowed). On Codex,
  `challenger`, `reconcile-reviewer` and `ux-reviewer` set `sandbox_mode: read-only`; `code-reviewer` sets none and
  inherits the parent sandbox for test caches and probes.
- `devkit-adaptive` ships no subagent named `scout`, `challenger`, `implementer`, `critique` or `reviewer`.
  Catalog skill-local role files use `critic`, `design-critic` and `idea-challenger`. "critique" appears in 30
  `docs/` and `specs/` files as an ordinary word (for example `ADR-optional-design-critique-response`).

## 2. Projection and migration

- Native projections are keyed by role, not bundle: `.claude/agents/<role>.md`, `.codex/agents/<role>.toml`,
  `.agents/agents/<role>.md` (`features/distribution/models/settings.py:8-12`, `services/bundles/subagents.py:153-157`).
- Two selected bundles claiming one projection path raise `BUNDLE_CONFLICT` even with equal bytes
  (`services/installation/inventory.py:98-111`); covered by `packages/devkit-adaptive/tests/integration/bundles/test_adaptive_dev.py:298-320`.
- A move inside one sync is a clean rewrite: the desired inventory is rebuilt from the selected bundles, the old
  managed file is removed when unedited, and an edited one is reported as an orphan or blocks as an edited conflict
  (`usecases/sync.py` plan, about lines 300-340).
- The managed path embeds the bundle: `.devkit/managed/spec/subagents/scout.md` becomes
  `.devkit/managed/docs/subagents/scout.md`. Overrides (`.devkit/overrides/<bundle>/...`) and per-role model
  settings (`[subagents.roles."<bundle>:<asset>"]`, `services/subagents.py:140-161`) are bundle-keyed: a project
  identity `spec:scout` stops validating after the move. This repository's `.devkit/config.toml` sets no
  `subagents.roles` entry and has no `.devkit/overrides/`.
- Version skew cannot pair an old and a new owner: `devkit-docs` pins `devkit-agt==`, which pins `devkit-dist==`,
  and `devkit-spec` pins `devkit-docs==` exactly (each `pyproject.toml`), so one release moves all owners together.
- `bundle.toml` has a closed key set with no dependency key (`services/bundles/manifest.py:156-161, 432-446`).
  `devkit-spec` needs docs only through its package dependency; `devkit-catalog` has `dependencies = []`;
  `docs` is `auto_select = true`, and a project may still opt out with `[presets] docs = false`.
- Literal managed-path references: `spec-delegate/SKILL.md:19` (fallback `.devkit/managed/spec/subagents/<role>.md`);
  projected "Role contract:" lines regenerate at sync.

## 3. Tests pinning current locations

| Test | Pins | Needed change |
| --- | --- | --- |
| `packages/devkit-dist/tests/integration/features/distribution/test_guide_bundle.py` (28, 41-48, 60-114) | `role-worker` is the devkit bundle's only subagent, its managed path and three host projections | Drop subagent assertions from the devkit bundle; move projection and contract assertions to a docs bundle test |
| `packages/devkit-spec/tests/integration/bundles/spec/test_role_contracts.py` (18-30, 43-60, 86-126, 187-220, 375, 489, 601-606) | `ROLES` includes `scout`, `challenger`, `implementer` and the four reviewers; spec managed paths; scout model family | Shrink to spec-kept roles (workers, `git-operator`, `triage`, `decomposer`); re-home generic-role checks; check role files, including the `code-reviewer` probe path |
| `packages/devkit-spec/tests/integration/bundles/spec/test_workflows.py` (28, 67-76, 513) | Stage roles projected at `.devkit/managed/spec/subagents/{role}.md`; `subagents/challenger.md` text | Resolve stage roles through the new vocabulary; read role files |
| `packages/devkit-spec/tests/integration/bundles/spec/test_effort_procedure.py` (100, 185) | Reviewer and challenger contract text | Read the spec role files |
| `packages/devkit-spec/tests/integration/bundles/spec/test_steering_guidance.py` (15-16, 39) | Every spec subagent's contract text by glob | Glob shrinks; re-home moved checks |
| `packages/devkit-spec/tests/integration/bundles/spec/test_bundle_budgets.py` | Budget lists (not read) | Verify in Development |
| `packages/devkit-spec/tests/integration/bundles/spec/test_isolated_execution_guidance.py` (79-81) | `development-worker` Codex projection under `.devkit/managed/spec/subagents/` | None (the worker stays); recheck any moved-role path |
| `packages/devkit-docs/tests/integration/bundles/docs/test_distribution.py` (49, 63-75, 99) | No `.devkit/managed/spec/` marker in docs assets; instruction count | Add subagent and role assertions; moved text cites no spec path |
| `packages/devkit-docs/tests/e2e/bundles/docs/test_installed_consumer.py` (43-50) | Docs-only consumer has no spec assets | Add generic subagent projections |
| `packages/devkit/tests/integration/bundles/authoring/test_bundle.py` (80-85) | Authoring names `role-worker` | Text unchanged |
| `packages/devkit-catalog/tests/integration/bundles/test_deep_research.py` (143-149, 167-175) | Catalog skills name `role-worker`; unknown role identities | Update the "deselected devkit bundle" cause text if asserted |

## 4. Living Spec inventory

| Document | Location | Change |
| --- | --- | --- |
| `ADR-role-worker-subagent` | Decision Outcome, placement clauses | Superseded in part by `ADR-generic-subagents-in-docs-bundle` |
| `ADR-package-ownership-and-release-version` | Supersession note (line 21) | Pointer only, by the supersession ledger |
| `ADR-skill-local-research-roles` | Supersession note pointing to `ADR-role-worker-subagent` | No change expected |
| `CAP-DLV-workflow-orchestration` | **Subagent roles** bullet (line 128) | Role vocabulary adds bundle role files |
| `CAP-DLV-cli-and-output` | `[DELEGATE]` row (line 149) | Adds `subagent=` |
| `CAP-DIST-agent-projections` | §Shared General Subagent, rules 1-2, entrypoint, devkit=false sentence | Owner becomes the docs bundle |
| `CAP-DIST-content-packages` | §4 table, `devkit` row (line 140) | Drop `role-worker` |
| `CAP-DOCS-document-model` | Document asset distribution (534-544) | `docs:core` adds subagents and role files |
| `CAP-DLV-delivery-roles` | Sources, implementer table, body/caller split | Spec roles become role files on generic subagents |
| `CAP-HARN-agent-guidance` | Line 55, line 141 inventory, lines 200-215 | Scope `get-context spec` to spec role files; inventory; role-worker owner |
| `ARCH-04-1-ecosystem-boundaries` | Rule 1, rows 69, 70, 96 | Distribution layer ships no development assets; generic subagents owned by devkit-docs |
| `ARCH-05-4-distribution-components` | Lines 102-104 | Devkit bundle content narrowed |
| `ARCH-08-2-resource-taxonomy` | `agent-subagent`, mechanized row | No change |
| `CAP-DLV-deep-research`, `-uiux-improvement`, `-design-exploration`, `-idea-discovery` | Rules naming `role-worker` | No change; name kept |
| `docs/development/reference/distribution.md` | Lines 282-295 | Mirror the devkit bundle change |

## 5. Codex sandbox for folded reviewers (Planning turn 2)

Recorded for Q5, where the user folded all four spec reviewers into `reviewer`.

- Current OpenAI Codex documentation ("Subagents", <https://learn.chatgpt.com/docs/agent-configuration/subagents>,
  read 2026-12-07 by the Host) states that a subagent inherits the parent session's sandbox and that an agent file's
  `sandbox_mode` does not override it. This is documentation evidence only; no live Codex run checked it.
- devkit already projects `challenger`, `reconcile-reviewer` and `ux-reviewer` to Codex as `emulated`: the projected
  `.codex/agents/challenger.toml` line 5 says "The host does not enforce the contract's boundaries itself", the
  meaning `CAP-DIST-agent-projections` gives `emulated` (lines 70-71).
- So `sandbox_mode: read-only` in today's read-only reviewer contracts gives no Codex-enforced guarantee, and dropping
  it for `reviewer` (the `code-reviewer` setting, which `code-reviewer.md` lines 15-17 leave unset so tests can write
  caches) weakens nothing. The guard on every host stays the caller's before/after snapshot comparison
  (`spec-delegate/SKILL.md` lines 31-33), which misses ignored paths. On Claude Code, Bash can still write unless the
  project's `permissions.deny` blocks it, as with each read-only reviewer today.
- `code-reviewer` writes throwaway probes under the ignored probe path the payload names (`code-reviewer.md`
  Procedure step 4); the `reviewer` fixed limit therefore allows probes inside the probe path class a role file
  permits, and only the `code-reviewer` role file permits one.
- Folded roles share the `docs:reviewer` model level: a project `[subagents.roles."spec:<reviewer>"]` entry stops
  validating after upgrade, a release-note item.
