---
id: PROP-adaptive-orchestration-kernel
title: Recast adaptive-dev as a thin orchestration kernel
summary: 'Recast adaptive-dev as a thin orchestration kernel that domain bundles build on: lift the generic parts g-producer proved, remove the unused ledger, roles and templates, and tier verification and document sync.'
status: draft                         # draft | reviewing | accepted
created_at: 2026-12-10
target_area: delivery/
priority: high                        # critical | high | medium | low
size: M                               # advisory estimate, gates nothing: S | M | L | XL (dependent waves)
planning_effort: high                 # low | medium | high (hint for Planning)
dev_effort: medium                    # low | medium | high (hint for Development)
boundaries:
  owns:
    - delivery/
  excludes:
    - docs/decisions/
task_kind: feature                    # feature | bugfix: the spec follows sdd-spec-<task_kind>
workflow: sdd-proposal
---

# [PROP-adaptive-orchestration-kernel] Recast adaptive-dev as a thin orchestration kernel

## 1. Background & Hypothesis

The only adaptive-dev consumer found, `g-workshop-mercenary` (approach `adaptive-dev`), installs no `adaptive-dev`
bundle asset. Its delivery runs on the `g-producer` bundle of `g-foundation`, which replaces adaptive-dev's routing
and roles and was designed to work without adaptive CLI or role assets (its adaptive-production-entry decision record).
Observed on 2026-12-10, read-only:

- The `devkit adaptive assignment` ledger has no records in either repository; g-producer tracks dispatch with its
  own `wave_boundary.py` (dirty-at-assign record, write-path audit) and `check_handoff_links.py`.
- The swarm roles (planner, worker, verifier), the product roles (clarifier, researcher, usage-reviewer), the
  current-context template, `adaptive-import` and `agent-asset-conversion` are not installed anywhere reviewed.
- The consumer's `.devkit/adaptive-dev.md` was last updated 125 commits ago and names a deleted branch: a
  hand-maintained context file goes stale.
- Meanwhile the SDD path gained orchestrated mode (units in worktrees, waves of leaves, tiered wave checks), so
  "orchestration" no longer distinguishes adaptive-dev; "no per-change records" still does.

Hypothesis: adaptive-dev is most useful as a thin orchestration kernel that a domain bundle (such as g-producer)
builds on: the approach switch, doc-first direction, a tiered verification contract and a deterministic document-sync
step, plus the generic dispatch safeguards g-producer proved. Everything no consumer uses is removed. Breaking
changes on upgrade are accepted (user decision); the consumer is a pilot.

## 2. Technical Spike Questions

- **Q1 Identity**: should adaptive-dev stay a repository-level approach, become a kernel that domain bundles
  require, or be reduced to the approach value alone (with the bundle deleted)? Compare all three, with the
  per-task alternative (record-free batches inside an SDD repository) as an explicit option.
- **Q2 Lift**: which g-producer parts are domain-neutral (dispatch boundary and write-path audit, handoff link
  check, planner/implementation-worker/reviewer/documenter contracts) and what shape should they take in devkit
  (CLI, rule, role overlay)? Game-specific critics and probes stay in g-producer.
- **Q3 Remove**: confirm removal of the assignment ledger CLI (~1.1k LOC + tests), swarm and product roles,
  current-context template; decide where `adaptive-import` and `agent-asset-conversion` go (authoring bundle,
  own bundle, or deletion).
- **Q4 Verification**: tiered contract — cheap deterministic checks per returned task, expensive checks (e2e,
  full suite, review) once per batch — aligned with ADR-wave-check-tiers; this changes CAP-DLV-adaptive-development
  rule 9 and needs an ADR.
- **Q5 Document sync**: replace the hand-maintained context file with a deterministic step at batch end (changed
  paths → `devkit docs list --file` → documents to review), and decide what, if anything, of the context file stays.
- **Q6 Consumer migration**: what g-foundation/g-producer must change to build on the kernel (out of this
  repository; record as a follow-up for that repository, not work here).

## 3. Proposed Design & Impact

To be settled in Planning. Expected impact: `packages/devkit-adaptive` (bundle and CLI), `CAP-DLV-adaptive-development`,
`CAP-DLV-adaptive-assignments` (likely retired), adaptive ADRs superseded in part, and the approach-routing text in
the spec bundle. Out of scope: the SDD spec path, g-foundation sources.

## 4. Lifecycle & Retirement Criteria
<!--
- Preliminary decisions: devkit spec proposal padr adaptive-orchestration-kernel "<title>" --summary "<Y-statement: For <context>, we <decision>, to <quality>, accepting <downside>.>" records a PADR in decisions/.
- Research: collect benchmarks and references in materials/ (created with its first file).
- On acceptance (plan-accept): devkit spec proposal accept-plan adaptive-orchestration-kernel --by user --mode accept_only, run from the base
  checkout, records gate:plan-accept and status: accepted and merges the Planning branch; an eligible draft may
  instead be accepted with devkit spec proposal accept adaptive-orchestration-kernel --by user --direct --note on the base, without Planning.
  Development starts with devkit spec proposal handoff adaptive-orchestration-kernel.
- On rejection: no worker runs and status: rejected is never written on the base. One base commit deletes this
  proposal and keeps what is still useful (the rejection ADR when the rejection is lasting, research, open feedback,
  the prerequisite disposition), with the user's decision and reason as a decision sentence in its message (no quote);
  then devkit worktree finish plan-adaptive-orchestration-kernel --discard deletes the Planning branch unmerged.
-->
