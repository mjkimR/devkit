---
id: PROP-oss-dispatch-feasibility
title: Evaluate open-source runners for agent dispatch
summary: "Test whether upstream tools can handle delegated development and parallel UI critique with less devkit maintenance. Recommend a path for each use case based on observed behavior and remaining risks."
status: reviewing
created_at: 2026-12-12
target_area: capabilities/delivery/
priority: high
size: M
planning_effort: medium
dev_effort: medium
milestone: MS-oss-agent-dispatch
boundaries:
  owns:
    - docs/materials/
  excludes:
    - extensions/devkit-dispatch/
    - packages/
    - bundles/
    - scripts/releases/
    - docs/capabilities/
    - docs/decisions/
task_kind: feature
workflow: sdd-proposal
---

# [PROP-oss-dispatch-feasibility] Evaluate open-source runners for agent dispatch

## 1. Background & Hypothesis

An Antigravity lead delegates development to one Codex session (`SPEC-dispatch-package`, lines 24–29,
and `CAP-DLV-codex-dispatch`, lines 18–34). Subagent model levels select host settings during projection
(`CAP-DIST-agent-projections`, lines 221–246). Choosing several external reviewers for one task is a separate
runtime decision.

An upstream runner could absorb provider CLI changes and collect independent critiques while devkit retains
role instructions, workspace ownership, approvals and verification. The maintenance benefit depends on how
much local setup, recovery and compatibility work remains. Development and critique can have different answers.

## 2. Technical Spike Questions

- **Q1.** Can a Neon lead delegate to Astra and resume the same Codex session after interruption while preserving
  the safeguards in `CAP-DLV-codex-dispatch`, lines 38–103?
- **Q2.** Can Neon, Codex and Claude independently critique the same screen in parallel with evidence that each
  model saw the image?
- **Q3.** Can a maintainer assign a model to an additional role or change only the UI reviewers through upstream
  configuration? What must the maintainer repeat after a provider upgrade?

## 3. Proposed Design & Impact

Produce one reproducible comparison report under `docs/materials/`. Start with MCO using upstream defaults,
configuration, official skills, CLI or MCP. Use the candidate survey in `MAT-oss-dispatch-candidates`
to select another runner only for a specific observed gap. Compare against the existing dispatch path for development.

Use disposable checkouts and synthetic inputs. Keep setup local to the experiment. For each trial, record versions,
the invocation, requested models, evidence of the models actually used and sanitized outcomes. Mark a blocked trial
or an unverifiable model selection inconclusive. Never count an automatic substitution as a successful assignment.

| Trial | Evidence to collect |
| --- | --- |
| Delegated development | Interrupt a write after an edit. Restart the runner and verify the session ID, model, prior context and writable roots on resume. Check that the lead relays an approval request unchanged and waits for the user's answer. |
| Workspace and recovery | Attempt an overlapping writer and an out-of-scope write. Force a timeout and check process termination and lock release. Compare the reported worktree, HEAD and fingerprint against actual changes, including partial work. Check status for synthetic prompt and output markers and inspect raw log retention. |
| Parallel UI critique | Give three fresh read-only sessions the same screenshot and rubric. Keep the Neon reviewer separate from the lead. Record overlapping execution times and ask each reviewer to describe a detail present only in the pixels. Withhold peer responses until all have finished. Preserve attributed findings and disagreements. Repeat with one reviewer unavailable and verify the missing result is visible. |
| Role configuration | Add a reviewer role and change its model without changing the development assignment. Record the files, manual steps, services and upgrade checks each path requires. Check whether an optional skill can convey any remaining instructions while native SDD review and approval paths stay intact. |

**Scope Excluded**: Building adapters, introducing a configuration schema, changing global settings, shipping
a skill, replacing native SDD roles or changing the dispatch package, release contents or supported contracts.

## 4. Lifecycle & Retirement Criteria

Complete the spike when the report links each finding to reproducible evidence or a specific blocker and a
retest condition. For each use case, prefer the passing route with the least ongoing local work. Distinguish
upstream use alone from a route that needs brief optional skill guidance. Name who maintains each remaining
dependency or instruction.

If only critique passes, retain native development dispatch. If a required safeguard fails or remains unverified,
keep the affected path unchanged and name the upstream gap. Any adoption, reduction or retirement of
`devkit-dispatch` requires a separate decision after the comparison.
