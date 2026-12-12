---
id: PROP-pi-ui-review-feasibility
title: Evaluate Pi for parallel UI reviews
summary: "Compare Pi as an acpx reviewer, a shared agent harness and a model API for independent screenshot reviews. Identify which approach reduces ongoing maintenance and what each can prove."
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
    - docs/capabilities/
    - docs/decisions/
task_kind: feature
workflow: sdd-proposal
---

# [PROP-pi-ui-review-feasibility] Evaluate Pi for parallel UI reviews

## 1. Background & Hypothesis

The offline acpx and Orca trials left live visual review and reviewer isolation unverified
(`MAT-oss-dispatch-results`, lines 10–32). Pi could reduce provider-specific maintenance if reviewers
only need different models. A shared harness changes what the comparison measures when each reviewer
must retain its own agent's tools, instructions and session behavior.

## 2. Technical Spike Questions

- **Q1.** Can [acpx](https://github.com/openclaw/acpx) run Pi alongside other agents with the same
  screenshot and rubric? Which adapter and version does that require?
- **Q2.** What does the [Pi SDK](https://pi.dev/) add over direct
  [pi-ai](https://github.com/earendil-works/pi/tree/main/packages/ai) calls for a tool-free review?
  Which routes support existing subscriptions, and which require separate API billing?
- **Q3.** Who maintains parallel execution, read-only access, timeouts, result attribution and recovery
  when a reviewer fails? Compare upstream release activity, adapter ownership and upgrade checks.

## 3. Proposed Design & Impact

Produce one comparison report under `docs/materials/`. Reuse the synthetic screen and failure case
from `MAT-oss-dispatch-results`. Compare the three Pi routes with the recorded acpx and Orca baselines.
Record versions, invocation steps and any local code needed for each route.

- Give three fresh reviewers identical image bytes and instructions. Withhold peer answers.
- Check overlap, image receipt and attempted writes separately. Preserve disagreement and report
  a missing reviewer alongside the two remaining results.
- Separate requested models from observed serving models. A synthetic reply cannot establish that
  a model identified the hidden visual marker.

**Scope Excluded**: Live provider calls, account changes, shipping dependencies or adapters, and changes
to UI review or native development dispatch under `CAP-DLV-codex-dispatch`.

## 4. Lifecycle & Retirement Criteria

Recommend a route separately for independent agents and for multiple models using one harness.
For each finding, cite reproducible evidence or name the blocker and retest condition.
Identify the maintenance work devkit would retain. Keep adoption and any live trial separate decisions.
