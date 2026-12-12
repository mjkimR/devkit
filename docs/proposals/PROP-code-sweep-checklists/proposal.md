---
id: PROP-code-sweep-checklists
title: Expand code-sweep checklists for list-detail separation and sweep findings
summary: Add list-versus-detail payload separation checks and expand code-sweep area checklists based on gaps observed across prior devkit maintenance sweeps.
status: reviewing
created_at: 2026-12-12
target_area: capabilities/delivery/
priority: medium
size: M
planning_effort: medium
dev_effort: medium
boundaries:
  owns:
    - capabilities/delivery/
    - bundles/devkit-essential/src/devkit_essential/bundles/essential/bundle/skills/code-sweep/
    - bundles/devkit-essential/tests/integration/bundles/essential/
  excludes:
    - docs/decisions/
    - packages/devkit-spec/
    - bundles/devkit-essential/src/devkit_essential/bundles/essential/bundle/subagents/
    - bundles/devkit-essential/src/devkit_essential/bundles/essential/bundle/orchestration.md
task_kind: feature
workflow: sdd-proposal
---

# [PROP-code-sweep-checklists] Expand code-sweep checklists for list-detail separation and sweep findings

## 1. Background & Hypothesis

The `essential` bundle's `code-sweep` skill (`bundles/devkit-essential/src/devkit_essential/bundles/essential/bundle/skills/code-sweep/SKILL.md`) routes eight area checklists under `references/`, each bounded by `RULE-skill-document-size` (`MAX_BYTES = 12288`) and self-containment checks (`bundles/devkit-essential/tests/integration/bundles/essential/test_code_sweep.py:14-15,186-190`). Reviewing those checklists alongside the findings of recent `devkit` sweeps surfaces two sets of gaps:

1. **Missing list-versus-detail payload separation check**:
   - `references/performance.md:61` (`Query minimization`) checks `full objects or SELECT * where a few fields are used; unbounded list queries`, and `:83-84` proposes `defer` for architecture-level fixes. It does not check endpoints, queries, or commands whose list payload embeds large per-item bodies, raw blobs, or deep nested trees when list callers only need metadata/summaries—where the fix is separating list retrieval (summary/metadata) from detail retrieval (on-demand body).
   - `references/mcp-surface.md:54-57` (`Responses`) checks `Oversized` payloads, `Unbounded lists`, and adding a `response_format` parameter, while `:34` (`Tools`) flags `Fragmented: several thin tools an agent must chain for one task (list, then get, then filter)` as a consolidation candidate. It does not distinguish unwarranted thin-tool chaining from warranted list/detail separation when list items carry large bodies.
   - `references/cli-surface.md:20-21` (`Output volume`) asks whether a frequent command echoes inputs or prints file contents, without calling out list commands that dump full item bodies instead of summaries with an on-demand detail view.

2. **Checklist gaps observed across recent `devkit` sweep runs**:
   - **Tests (`references/tests.md:65-76`)**: `SPEC-test-sweep` (`specs/2026-12/20261208-test-sweep/materials/findings.md`) surfaced high-value findings that current smells either omit or under-specify:
     - *Imported-binding mock target mismatch*: patching a symbol at its defining module while the caller imports it by name, leaving the patch dead (`F6.1` at `:16`, `P1`; `F4a.2` at `:66`).
     - *Tier and package ownership misplacement*: pure in-memory tests parked in `e2e`/`integration` where fast affected-test loops skip them, slow real-subprocess tests in `unit`, or tests asserting another package's internal contract (`F5.15` at `:35`, `F4a.4`/`F4a.5` at `:68-69`, `F1.7` at `:77`, `F9.9` at `:46`, `F4b.14` at `:93`).
     - *Vacuous or inverted assertion conditions*: `all()` on a possibly empty iterable (`F4b.8` at `:87`), fallback `or` conditions that pass unconditionally (`F4a.1` at `:65`, `P1`), and inverted or over-broad guard tests (`specs/2026-12/20261211-essential-package/envelopes/review-01.yaml:27-30,69-73`).
     - *`autouse` fixture cost and parametrized subprocess/build amplification*: `autouse` fixtures paid by tests that never use them (`F1.4` at `:74`) and repeated wheel builds or CLI subprocesses per parametrized case (`F2.1` at `:2`, `F6.2` at `:17`, `F5.5` at `:25`).
     - *Inherited process/VCS environment leakage*: tests invoking `git` without isolating `GIT_*` variables or `GIT_CEILING_DIRECTORIES` (`F8.5` at `:61`, `F8.7` at `:63`).
   - **Docs drift (`references/docs-drift.md:19-28`)**: `SPEC-docs-drift-sweep` (`specs/2026-12/20261209-docs-drift-sweep/materials/findings.md`) and `SPEC-docs-compress-sweep` (`specs/2026-12/20261209-docs-compress-sweep/materials/findings.md`) surfaced drift outside ordinary Markdown prose:
     - Stale CLI `--help` text, code docstrings, and runtime error remediation hints (`D4` at `:5`, `U3` at `:67`, `W4` at `:72`, `S2` at `:75`, `S5` at `:78`; `specs/2026-12/20261209-docs-drift-sweep/feedback/docs-drift-sweep-follow-up-drift.md:23-29`).
     - Cross-layer status/enum vocabulary drift between client/UI filters and backend models (`G8`, `G9` at `:42-43`, causing items to vanish silently).
     - Undeclared/unused dependency drift between package manifests and architecture declarations (`Q-A` at `:18,99`), and broken/lost Markdown link labels (`DP1` at `docs-compress-sweep/materials/findings.md:62,169`).
   - **Docs compress & split (`references/docs-compress.md:10-47`, `references/docs-split.md:36-43`)**: `SPEC-docs-compress-sweep` (`materials/findings.md`) repeatedly hit two patterns:
     - Leftover spec/PR transition sentences (`"existing ... unchanged"`, `DG13` at `:114`) and link-only stub sections left by earlier moves (`DA9` at `:51`, `DP2` at `:63`).
     - Proposed compressions or splits colliding with tests or contract markers pinning exact headings, counts, or phrases (`K3`–`K5` at `:11-13`, `S7` at `:32`, `DB16` at `:142`, `BS4` at `:149`), turning `auto` proposals into test-modifying `ask` decisions.

Our hypothesis is that adding explicit checklist items for list-versus-detail separation and the empirically observed test/docs gaps—while keeping every reference self-contained and within the `12288`-byte limit—increases `code-sweep`'s recall on real maintenance debt and reduces unactionable or test-colliding proposals without bloating router load cost.

## 2. Technical Spike Questions

- **Q1. Placement and boundary of list-versus-detail separation**: Across `references/performance.md`, `references/mcp-surface.md`, and `references/cli-surface.md`, where should list-versus-detail separation live, what concrete trigger signals qualify (e.g., list items embedding large body/blob/nested fields unused during listing, vs. mere field projection or MCP `response_format`), and how should `mcp-surface.md` reconcile it with the `Fragmented` (`list` + `get` chaining) rule and `performance.md`'s `contract change` / `defer` classification?
- **Q2. Selecting high-signal checklist additions without checklist bloat**: Which of the empirical gaps from `SPEC-test-sweep`, `SPEC-docs-drift-sweep`, `SPEC-docs-compress-sweep`, and `SPEC-essential-package` yield generalizable, low-noise findings across arbitrary repositories (for example, dead imported-binding mocks, vacuous empty-iterable assertions, `autouse`/subprocess amplification, tier misplacement, VCS env leakage, stale `--help`/remediation text, cross-layer enum drift, leftover transition prose, and test-pinned prose guards), and which are too `devkit`-specific and should stay excluded?
- **Q3. Byte budget and `CAP-DLV-maintenance-sweep` impact**: Current reference sizes leave `2365`–`9940` bytes of headroom under the `12288`-byte cap (`performance.md` is `9042` B, `tests.md` is `8223` B, `mcp-surface.md` is `5965` B, `docs-drift.md` is `5130` B, `cli-surface.md` is `4421` B, `docs-compress.md` is `2705` B, `docs-split.md` is `2348` B). Can every addition fit cleanly inside the existing reference files without adding new areas or exceeding `12288` bytes, and does any addition require updating `CAP-DLV-maintenance-sweep` rules or `test_code_sweep.py` contract checks?

## 3. Proposed Design & Impact

- **List-versus-detail separation (`performance.md`, `mcp-surface.md`, `cli-surface.md`)**:
  - In `references/performance.md`, extend `Query minimization` (`:61`) to flag list queries/endpoints/serializers that embed heavy per-item bodies or blobs unused in list views, distinguishing column/field projection from separating summary-only list retrieval and on-demand detail retrieval (classified as `contract change` or `defer` when public response contracts change).
  - In `references/mcp-surface.md`, clarify under `Tools` (`:34`) and `Responses` (`:54-57`) when separating summary list and on-demand detail tools (or `response_format`) is preferable to returning large per-item bodies in list responses, vs. flagging thin `list` + `get` chaining when items are already small.
  - In `references/cli-surface.md`, note under `Output volume` (`:20-21`) list commands that emit full item bodies by default instead of concise summaries with an on-demand detail command or flag.
- **Empirical checklist expansions (`tests.md`, `docs-drift.md`, `docs-compress.md`, `docs-split.md`)**:
  - In `references/tests.md`, refine `§3` and `§5` smells: add `autouse` fixture cost and repeated build/subprocess setup across parametrized cases; add dead imported-binding patches under `mocks`; add vacuous empty-iterable (`all([])`) and unconditional fallback `or` checks under `assertions`; add inherited VCS/process environment leakage (`GIT_*`, `GIT_CEILING_DIRECTORIES`) under `isolation`; and add a `tier & ownership` smell for in-memory tests in slow tiers or cross-package contract tests.
  - In `references/docs-drift.md`, extend `§2` checks to cover CLI `--help` text, public docstrings, runtime error remediation hints, broken/lost link labels, and cross-layer vocabulary/enum drift between clients/UI and backend contracts.
  - In `references/docs-compress.md` and `references/docs-split.md`, flag leftover spec/transition sentences (`"existing ... unchanged"`) and link-only stub sections, and add a guard requiring an `rg` check for tests or contract markers pinning exact wording, counts, or paths before proposing an `auto` compression or split.
- **Tests & Living Spec**:
  - Keep every file under `bundles/devkit-essential/src/devkit_essential/bundles/essential/bundle/skills/code-sweep/` self-contained (no repository document IDs) and at most `12288` bytes, verified by `bundles/devkit-essential/tests/integration/bundles/essential/test_code_sweep.py`.
  - Evaluate during Planning whether `CAP-DLV-maintenance-sweep` (`docs/capabilities/delivery/CAP-DLV-maintenance-sweep.md`) needs rule additions in `target-docs.md` or stays satisfied by existing `#area-checklists` rules.

## 4. Lifecycle & Retirement Criteria

- **Completion**: Hand off to `sdd-spec-feature` once `Q1`–`Q3` are settled in Planning (scaffolding `target-docs.md` if `CAP-DLV-maintenance-sweep` changes) and `plan-accept` passes.
- **Rejection**: If Planning concludes that existing projection, `response_format`, and test/docs items already cover these cases without checklist additions, delete this proposal on the base checkout and discard `plan-code-sweep-checklists`.
