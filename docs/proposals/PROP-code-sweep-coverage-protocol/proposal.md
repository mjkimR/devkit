---
id: PROP-code-sweep-coverage-protocol
title: Add mktemp scratchpad, checklist coverage tracking, and run protocol reference to code-sweep
summary: "Extract code-sweep's execution protocol into a dedicated reference and add an mktemp -d scratchpad plan, section-level checklist coverage tracking, and a pre-decision-round coverage gate to prevent omissions on large sweeps without over-constraining execution."
status: draft
created_at: 2026-12-12
target_area: capabilities/delivery/
priority: medium
size: M
planning_effort: medium
dev_effort: medium
boundaries:
  owns:
    - capabilities/delivery/
    - docs/usecases/governance/
    - bundles/devkit-essential/src/devkit_essential/bundles/essential/bundle/skills/code-sweep/
    - bundles/devkit-essential/tests/integration/bundles/essential/
  excludes:
    - packages/devkit-spec/
    - bundles/devkit-essential/src/devkit_essential/bundles/essential/bundle/subagents/
    - bundles/devkit-essential/src/devkit_essential/bundles/essential/bundle/orchestration.md
task_kind: feature
workflow: sdd-proposal
---

# [PROP-code-sweep-coverage-protocol] Add mktemp scratchpad, checklist coverage tracking, and run protocol reference to code-sweep

## 1. Background & Hypothesis

The `essential` bundle's `code-sweep` skill (`bundles/devkit-essential/src/devkit_essential/bundles/essential/bundle/skills/code-sweep/SKILL.md`) routes eight area checklists across `Find`, `Verify`, `Classify`, `Decision round`, and `Report and completion`. Reviewing how the skill executes and tracks progress surfaces four structural gaps:

1. **Tight `SKILL.md` size budget**: `SKILL.md` is `11207` bytes against the `12288`-byte limit (`MAX_BYTES = 12288` in `bundles/devkit-essential/tests/integration/bundles/essential/test_code_sweep.py:14`), leaving `1081` bytes of headroom. Adding scratchpad, batch-planning, and coverage-gate instructions inline risks exceeding `RULE-skill-document-size`, while `test_code_sweep.py:31-37` currently enforces that `references/` contains only the eight `AREAS`.
2. **Path-only coverage tracking**: `SKILL.md:89-93` and `SKILL.md:161` track reviewed roots, read paths, dropped candidates, and `P3` counts, but neither `scout` returns nor the run report's `Coverage per area` record which checklist groups/sections were checked versus skipped as `N/A` or `gap`. On large scopes, a reader cannot verify whether every section of an area checklist ran.
3. **In-context-only run state**: `SKILL.md:27`, `CAP-DLV-maintenance-sweep#exit-without-application` (`docs/capabilities/delivery/CAP-DLV-maintenance-sweep.md:86-91`), and `test_code_sweep.py:99` require the run report to be the only file `code-sweep` writes. Consequently, batch partitions, completion status, and intermediate finder returns stay only in conversation memory, making large sweeps vulnerable to missed batches or context compaction.
4. **Global-eligible scratchpad constraint**: `code-sweep` is `global_eligible = true` (`bundles/devkit-essential/tests/integration/bundles/essential/test_global_eligibility.py:21,34-37`), and `bundles/devkit-essential/tests/integration/bundles/essential/test_explicit_skills.py:88,106-127` forbids `~/` or `$HOME` paths and requires every `.devkit/` mention to be conditional. Sibling skill `polish-skill` (`bundles/devkit-essential/src/devkit_essential/bundles/essential/bundle/skills/polish-skill/SKILL.md:28-29,50-51`, verified by `test_explicit_skills.py:163-165`) already establishes creating an out-of-repo `<scratch>` directory once per run via `mktemp -d`.

This proposal is separate from `PROP-code-sweep-checklists` (currently `status: draft` on `main`, with no `dev-code-sweep-checklists` branch). `PROP-code-sweep-checklists` expands area checklist items, whereas this proposal addresses execution reliability, scratchpad state, and coverage verification; neither blocks the other, though both edit files under `code-sweep/` and `test_code_sweep.py`.

Our hypothesis is that extracting the execution protocol into a dedicated reference and adding an out-of-repo `mktemp -d` `<scratch>` plan, section-level checklist coverage summaries, and a single pre-decision-round reconciliation gate reduces silent omissions on large sweeps while staying lightweight, avoiding per-bullet bureaucracy, and preserving both global/non-devkit compatibility and the repository `git status --short` invariant.

## 2. Technical Spike Questions

- **Q1. Protocol reference split and router boundary**: Which sections stay in `SKILL.md` (entry gate, Constraints, area table, high-level phases, completion check) versus move to a dedicated reference (for example, `references/run-protocol.md` holding `<scratch>` lifecycle, batch planning, coverage schema, subagent brief/return templates, pre-decision gate, and report structure) to keep both files well under `12288` bytes, and how should `CAP-DLV-maintenance-sweep#one-code-sweep-skill` (`docs/capabilities/delivery/CAP-DLV-maintenance-sweep.md:40-43`) and `test_code_sweep.py:31-37` reflect the non-area protocol reference?
- **Q2. Out-of-repo `<scratch>` (`mktemp -d`) vs. `#exit-without-application`**: How should `CAP-DLV-maintenance-sweep#exit-without-application` (`docs/capabilities/delivery/CAP-DLV-maintenance-sweep.md:86-91`), `SKILL.md:27`, and `test_code_sweep.py:99` distinguish temporary out-of-repo `<scratch>` files created via `mktemp -d` from repository files so the repository working tree still receives no file other than the run report (`git status --short` delta unchanged), and should the report record or omit the temporary `<scratch>` path and cleanup expectation?
- **Q3. Section-level checklist coverage contract and overhead balance**: What minimal coverage schema per area and batch (for example, mapping each area reference's top-level checklist sections or groups to `N findings`, `clean`, `N/A (<reason>)`, or `gap (<reason>)` in `scout` returns and the report's `Coverage per area`) catches skipped checks without degenerating into per-bullet checklists or token-heavy rubber-stamping, and do any area references need heading normalization to support consistent grouping?
- **Q4. Pre-decision-round reconciliation gate and batch completeness**: What exact checks belong in the single gate right before presenting the Decision round (disjoint and exhaustive batch plan recorded in `<scratch>/plan.md`; every planned area and batch closed as `done` or explicit `gap`; every checklist group accounted for; cross-batch `reviewer` run for multi-batch areas; `HEAD` and dirty-path recheck), and how should an unattended or partial run record unfinished batches?

## 3. Proposed Design & Impact

- **Dedicated protocol reference (`references/run-protocol.md`) and slimmer `SKILL.md`**:
  - Move detailed execution mechanics (scratchpad setup, batch planning, subagent brief and return templates, section-level coverage format, pre-decision gate, and report layout) out of `SKILL.md` into one linked reference read before `Start` and `Areas`, keeping `SKILL.md` as a concise router well below `12288` bytes.
- **Out-of-repo `<scratch>` via `mktemp -d`**:
  - Create `<scratch>` once per run via `mktemp -d` (matching `polish-skill`), holding `plan.md` (selected areas, disjoint and exhaustive batch assignments, and per-batch status `pending`, `done`, or `gap`) and optional per-batch finder or verification notes.
  - Because `<scratch>` lives outside the repository, it works identically under project installation, `--global` installation, and non-devkit repositories without touching `.devkit/transient/` or the repository working tree.
- **Section-level checklist coverage tracking**:
  - Extend `scout` returns and the report's `Coverage per area` section from read paths alone to path coverage plus one compact summary line per checklist group/section (`checked: N findings` or `clean`, `N/A: <reason>`, or `gap: <reason>`).
- **Single pre-decision-round reconciliation gate**:
  - Reconcile `<scratch>/plan.md` once immediately before presenting findings in the Decision round so missing batches, unclosed checklist groups, or skipped cross-batch reviews are resolved or recorded explicitly as `gap`.
- **Living Spec & Tests**:
  - Update `CAP-DLV-maintenance-sweep` (`#one-code-sweep-skill`, `#verified-findings`, `#exit-without-application`) via `target-docs.md` during Planning (and record a PADR if a `MUST` clause changes), and update `UC-run-a-maintenance-sweep` (`docs/usecases/governance/UC-run-a-maintenance-sweep.md`) if its flow steps change.
  - Update `bundles/devkit-essential/tests/integration/bundles/essential/test_code_sweep.py` to cover the protocol reference, out-of-repo `<scratch>` wording, `12288`-byte cap, and self-containment while keeping `test_explicit_skills.py` and `test_global_eligibility.py` passing.

## 4. Lifecycle & Retirement Criteria

- **Completion**: Hand off to `sdd-spec-feature` once `Q1`–`Q4` are settled in Planning (with `target-docs.md` and any required PADR) and `plan-accept` passes.
- **Rejection**: If Planning concludes that the added scratchpad and coverage protocol adds more execution friction than omission protection, delete this proposal on the base checkout and discard `plan-code-sweep-coverage-protocol`.
