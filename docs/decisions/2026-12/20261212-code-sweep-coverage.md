---
id: ADR-code-sweep-coverage
title: Reconcile code sweep coverage independently of decisions
summary: "For code sweeps, we reconcile checklist coverage independently of finding decisions using a private temporary plan outside the repository, to expose skipped work even with zero pending decisions, accepting temporary storage and one reconciliation per run."
proposal: SPEC-code-sweep-coverage-protocol
status: accepted
created_at: 2026-12-12
---

# [ADR-code-sweep-coverage] Reconcile code sweep coverage independently of decisions

## 1. Context & Problem Statement

A sweep can decide every verified finding with work still unexamined. A list of read paths cannot identify
missing checklist groups or show whether two locally consistent batches contradict each other.
The report-only write restriction leaves no local copy of the plan while multiple batches return.

## 2. Decision Drivers

- Expose unchecked work before the user decides, even when no finding survives.
- Keep the checkout unchanged apart from the report and preserve read-only finders.
- Keep one source for checklist groups, including in repositories without devkit.

## 3. Considered Options

- **Report-only accounting** adds the least text but loses the expected scope if conversation state is lost.
- **Private temporary plan with inline fallback (selected)** adds a storage check and cleanup but keeps a
  same-run copy when permitted and preserves checkout boundaries.
- **Persistent project register** allows later recovery but adds a repository write, retention policy and
  reader contract unused by this single-run task.

## 4. Decision Outcome

We chose a temporary plan because the agent needs the expected scope while reconciling batch results.
The report remains the only repository change.

- A single shared reference governs execution across the eight area checklists.
  → `CAP-DLV-maintenance-sweep` the **Router and run protocol** draft (MUST).
- The main agent can keep private notes outside the repository for one invocation and attempts cleanup.
  → `CAP-DLV-maintenance-sweep` the **Report and temporary writes** and **Temporary plan** drafts (MUST).
- Unsafe or unavailable temporary storage leads to the same accounting inline.
  → `CAP-DLV-maintenance-sweep` the **Inline fallback** draft (MUST).
- Cross-batch comparison uses summaries as leads and checks both sources.
  → `CAP-DLV-maintenance-sweep` the **Cross-batch evidence** and **Evidence at every cited location** drafts (MUST).
- The agent reconciles coverage before decisions and reports it separately from disposition counts.
  → `CAP-DLV-maintenance-sweep` the **Coverage reconciliation** and **Independent coverage** drafts (MUST).

## 5. Consequences

- **Positive**. Users can distinguish no findings from insufficient evidence without maintaining a second checklist.
- **Risk**. A blocked host loses the resilience of external notes. Interrupted cleanup can leave private residue.
- **Follow-ups**. No persistent register or later-run reader is planned.

## 6. Confirmation

Check `bundles/devkit-essential/tests/integration/bundles/essential/test_code_sweep.py` for instruction coverage.
Review only for agent behavior, using the partial-run, cross-module and scratch scenarios of
`MAT-code-sweep-coverage-evidence`.
