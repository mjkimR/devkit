---
id: PROP-code-sweep-coverage-protocol-target
title: Target Living Spec Structure for PROP-code-sweep-coverage-protocol
status: draft
proposal: PROP-code-sweep-coverage-protocol
created_at: 2026-12-12
targets:
  - file: docs/capabilities/delivery/CAP-DLV-maintenance-sweep.md
  - file: docs/usecases/governance/UC-run-a-maintenance-sweep.md
---

# [Blueprint] PROP-code-sweep-coverage-protocol: Code sweep coverage

## 1. System Capabilities Plan

### `CAP-DLV-maintenance-sweep`

Keep the original names and IDs when applying replacements. Extend the summary and scope to include
reconciliation and explain that the shared reference holds the execution and report details.

1. **Router and run protocol**: Replaces **One code-sweep skill**. The `essential` bundle's `skills` preset
   MUST ship one directory-form `code-sweep` skill whose router requires `references/run-protocol.md`
   before Start and selects one checklist per area in order (`mcp-surface`, `cli-surface`, `cleanup`,
   `performance`, `tests`, `docs-drift`, `docs-compress`, `docs-split`).
   Test: `bundles/devkit-essential/tests/integration/bundles/essential/test_code_sweep.py`.
2. **Evidence at every cited location**: Replaces **Verified findings**. WHEN considering a candidate for
   the decision round, the main agent MUST confirm the evidence at every cited location including both
   sides of a cross-module claim, rerun any verification, reachability or measurement command a finder
   reports, record the evidence and named cost, and drop and count a candidate that fails these checks.
   Test: `bundles/devkit-essential/tests/integration/bundles/essential/test_code_sweep.py`.
3. **Report and temporary writes**: Replaces **Exit without application**. The skill MUST end when every
   verified finding is decided or pending and the local report is written, write only that report and the
   main agent's private temporary notes outside the repository, apply no change and leave application
   entirely to the caller without prescribing an applier, mode or workflow.
   Test: `bundles/devkit-essential/tests/integration/bundles/essential/test_code_sweep.py`.
4. **Temporary plan**: WHEN a safe private temporary directory outside the repository is available, the
   main agent MUST create it once with `mktemp -d` for the current run's plan and sanitized evidence,
   restrict its use to that agent and attempt cleanup of only its own files and empty directory on exit.
   Test: `bundles/devkit-essential/tests/integration/bundles/essential/test_code_sweep.py`.
5. **Inline fallback**: IF safe temporary storage is unavailable, THEN the main agent MUST disclose the
   fallback and maintain the same plan inline with any lost evidence recorded as a gap.
6. **Cross-batch evidence**: WHEN an area spans multiple batches, the agent MUST complete a read-only
   comparison before area verification or report the missing comparison as a gap, using applicable shared
   probes and bounded surface summaries as leads alongside findings and checking both cited locations
   before raising a cross-module candidate.
7. **Coverage reconciliation**: WHEN preparing the single decision round even on an unattended or empty
   run, the main agent MUST account for each selected area's assigned paths, batch results, checklist groups,
   shared checks, required cross-batch review and evidence freshness against intake, identifying each
   remaining gap and its reason before decisions.
   Test: `bundles/devkit-essential/tests/integration/bundles/essential/test_code_sweep.py`.
8. **Independent coverage**: The agent MUST report coverage separately from decision outcomes and
   claim an area complete only with every applicable check covered, current evidence and no pending decisions.
   Test: `bundles/devkit-essential/tests/integration/bundles/essential/test_code_sweep.py`.

Extend Interfaces & Data Contracts with the per-area batch scope, reviewed paths, exclusions, per-group
`checked N` with finding keys, `clean`, reasoned `N/A` or reasoned `gap`, evidence references, review status
and stale evidence. A gap can coexist with finding keys. Retain dropped and P3 counts and the three
decision outcomes. Zero presentable findings gives `decided` with zero decisions needed.
For post-change proof, record whether the finding carries its evidence requirements and explain why
execution belongs to the caller. Check freshness against the evidence presented for decision, even
when rechecked after intake. Keep the existing report location and omit private paths, secrets and raw logs. The report is the only
repository write. Check the intake dirty set again at exit.

## 2. Use Cases Plan

### `UC-run-a-maintenance-sweep`

Expand steps 2–3 to plan selected scope and check across batches. At step 4 the developer sees gaps before
deciding. At step 5 the report separates coverage from outcomes. Retain the step numbers and cite
`CAP-DLV-maintenance-sweep`. Update 3a for a zero-finding run, 4b to finish with the report and 5a to
mark changes since presentation as stale. Add extensions for unavailable scratch and unfinished work that resume with explicit
coverage limitations. Update the success guarantee and add scenarios.

- Given a decided sweep with only static performance inspection, when the developer reads the report,
  then measurement remains a gap with zero decisions pending.
- Given two locally clean batches that disagree on a documented default, when the reviewer and main
  agent confirm both sites and cost, then the developer sees a single cross-batch finding.
- Given an unavailable temporary directory and an unfinished batch, when no one answers the presented
  findings, then the report shows the fallback, named gap, pending findings and unattended outcome.

## 3. Architecture & Decision Impact

`PADR-code-sweep-coverage` records the change to the capability's report-only write restriction.
At handoff promote it and at reconciliation convert draft traces in that promoted ADR to delivered rule IDs.
`ADR-maintenance-sweep` keeps the entry gate, unattended stop and decision round in the router.
`ADR-essential-delegation-package` keeps the user invocation, checklist and exit remit and caller ownership
of application. Neither decision prescribes the temporary storage mechanism.

Searches for code sweep, maintenance sweep, scratchpad, mktemp, checklist coverage and cross-batch in
architecture found only the existing caller routing in `ARCH-04-delivery-strategy`, distribution in
`ARCH-05-1-containers` and `ARCH-05-2-components`, and stale-direction detection in the latter.
All remain unchanged. No feature dependency, runtime, delivery workflow or screen changes.

## 4. Development Conventions & Governance

Update the source skill and integration checks under `devkit-essential`. Keep conditional tooling, no user
home paths, global eligibility and the existing generic subagent contracts. Check installed projections
through normal sync. No new repository rule.

## 5. System Before & After Comparison

A path list and disposition totals become an evidence-backed comparison with planned groups and batches.
A single repository report remains the output. Temporary state belongs only to the current invocation.

## 6. Formal Responsibility Impact and Maintenance

| Responsibility | Owner and boundary | Verification |
| --- | --- | --- |
| Domain | The report fields in `CAP-DLV-maintenance-sweep` distinguish coverage from the existing decision outcomes. No independent identity or lifecycle is introduced. | Check the decided-with-gaps scenario in `UC-run-a-maintenance-sweep`. |
| Design | `code-sweep/references/run-protocol.md` owns the local plan mechanics. Only the main agent reads back private notes during one invocation. There is no interprocess or persisted format to document. | Walk the inline fallback and private-storage examples. |
| Operations | The same skill handles blocked checks and stale evidence in its report. No service, separate triage path or recovery owner changes. | Exercise missing evidence and a concurrent edit. |
