---
id: PROP-development-context-routing
title: Verify development context routing with TLA+
summary: Check whether SDD and Adaptive workflows supply the right guidance before each action. Detect missing, stale or unnecessarily mandatory reads and drift from shipped instructions.
status: reviewing                         # draft | reviewing | accepted
created_at: 2026-12-28
target_area: delivery/
priority: high                        # critical | high | medium | low
size: L                               # advisory estimate, gates nothing: S | M | L | XL (dependent waves)
planning_effort: high                 # low | medium | high (hint for Planning)
dev_effort: high                      # low | medium | high (hint for Development)
boundaries:
  owns:
    - delivery/
  excludes:
    - docs/direction/decisions/
task_kind: feature                    # feature | bugfix: the spec follows sdd-spec-<task_kind>
workflow: sdd-proposal
---

# [PROP-development-context-routing] Verify development context routing with TLA+

**Purpose.** Verify that each development path gives agents the context they need when they need it.
Checking only the initial choice between SDD and Adaptive would miss failures later in the work.
Assumed: Maintainers also need to catch unnecessary mandatory reads before shipping guidance changes.

## 1. Background & Hypothesis

A repair can reopen a design. An agent that loaded the right approach guide can still frame options
too early or reuse outdated Steering. The same read can also carry different weight across approaches.

Examples under `packages/devkit-development/src/devkit_spec/bundles/development/bundle/context/`:

- `sdd.md:21-24` requires Steering before framing reopened designs and allows early Scout evidence.
  `adaptive-dev.md:13-17` distinguishes setting direction from implementing a settled design.
- `project-steering.md:3-17` distinguishes a fresh designer from reuse after a revision check.
- For code that adds a function, `sdd.md:66-67` requires the shared-code read.
  `adaptive-dev.md:11` recommends it.

Hypothesis: comparing independently specified obligations with reachable workflow steps will expose
timing and scope errors even when every referenced document exists.

## 2. Technical Spike Questions

- Which parts of installed instructions can tests check directly, and which need human review when
  a source passage changes?
- Which finite bounds preserve interactions among delegation, context loss and guidance revisions
  while keeping TLC runs practical? Measure state counts and runtime for the proposed partitions.

## 3. Proposed Design & Impact

1. **Specify expected obligations independently.** Inventory context triggers across both approaches,
   skills, playbooks and delegated roles. Map each to its authority and classify it as modeled,
   statically checked or dependent on judgment. For every applicable combination of approach, role,
   phase, action and task facts, resolve required, recommended and optional reads plus any explicit
   prohibition. Flag gaps and conflicts. Treat judgments such as reopening a design as inputs.
2. **Model delivery in TLA+.** Derive transitions from workflow instructions independently of the
   expected table. Track task identity, selected approach, per-agent reads, context loss and active
   document revisions. Exercise direct entry, delegation, repair, transfer and resume after a default
   change. Check readiness at each governed action, including actions before implementation.
   Detect stale or cross-agent evidence, forbidden reads and unwarranted gates. Allow voluntary reads.
   Check progress for eligible work under explicit availability and fairness assumptions.
3. **Connect checks to distribution.** Trace cases to source passages and installed assets. Test
   rendered references and availability in a consumer installation. Surface changed or unclassified
   instructions for review with the affected cases. Demonstrate detection by changing a shipped
   trigger in a fixture while keeping the expected policy fixed.

## Non-Goals

Changing development policy, adding runtime gates, interpreting arbitrary prose automatically or
proving that an agent understood and followed the instructions.

## 4. Lifecycle & Retirement Criteria

Deliver a repeatable TLC run, coverage inventory and installed-asset checks. Publish bounds,
assumptions and uncovered judgments alongside the results. Require reachable examples for both
sides of conditional obligations, including routine work that can proceed without a full Steering
read and a repair that must refresh changed guidance before design resumes.

Demonstrate counterexamples by removing a required read, moving it after the action, reusing a
Host read for a fresh Worker and making an Adaptive recommendation mandatory. Report the failing
path and source obligation. When a route changes, update its cases or record why they no longer
apply. Retire a check when its obligation disappears or equivalent coverage replaces it.
