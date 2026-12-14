---
id: PROP-polish-skill-verification
title: Verify skill behavior and delegation during polishing
summary: Review execution order and delegation costs, compare changed instructions by meaning and exercise affected behavior with isolated checks. Automate repeatable structural checks without granting authority to redesign a target skill.
status: accepted                         # draft | reviewing | accepted
created_at: 2026-12-14
target_area: distribution/
priority: high                        # critical | high | medium | low
size: M                               # advisory estimate, gates nothing: S | M | L | XL (dependent waves)
planning_effort: medium               # low | medium | high (hint for Planning)
dev_effort: medium                    # low | medium | high (hint for Development)
boundaries:
  owns:
    - bundles/devkit-essential/src/devkit_essential/bundles/essential/bundle/skills/polish-skill/
    - bundles/devkit-essential/tests/integration/bundles/essential/
    - docs/capabilities/distribution/CAP-DIST-essential-bundle.md
  excludes:
    - docs/decisions/
task_kind: feature                    # feature | bugfix: the spec follows sdd-spec-<task_kind>
workflow: sdd-proposal
---

# [PROP-polish-skill-verification] Verify skill behavior and delegation during polishing

## 1. Background & Hypothesis

At main `69eea9311`, the essential bundle's `polish-skill/SKILL.md` steps 1 and 6 map every inventory
entry to a location. A matching location cannot prove that the same actor still has the same obligation.
The adaptive-dev polish in that commit illustrates the risk in writer checks, Host-only repair and batch order.
`references/behavior-check.md` steps 1–3 sample prompts without first identifying the changed decisions.
The delegation checklist covers handoff completeness but leaves repeated discovery and coordination costs implicit.
`MAT-adaptive-agent-routing` explains why an independent review and a follow-up on the same evidence need different contexts.

## 2. Technical Spike Questions

None. The selected changes form one verification procedure for one skill. The helper supplies facts for the
review and has no independent product interface.

## 3. Proposed Design & Impact

1. Review actual delegation costs, reuse, duplicate searches, parallelism, intermediary value, handoff size
   and independent judgment. Report redesigns separately and leave them unapplied.
2. Trace prerequisites, exceptions, authority and completion through normal and recovery paths across files.
3. Use the snapshot diff to skip unchanged text while tracing moved or changed obligations, their consumers
   and cross-file effects. Compare actor, condition, obligation strength, defaults, order, output and exceptions.
4. Select probes from the affected decisions. Check trigger changes from the listing, exercise routing and
   recovery where changed, preserve fresh comparison contexts and report gaps. Allow static checks for wording alone.
5. Run independent probes concurrently where possible. Reuse applicable check evidence and provide a
   read-only standard-library helper for repeatable size, local link and frontmatter checks with a manual fallback.

Keep the explicit trigger, managed-copy refusal, target write boundary, fresh critique and bounded rounds.
Keep global use independent of a project installation. No new runtime framework, role or permissions.
Align `CAP-DIST-essential-bundle` and test the shipped skill and helper, including negative cases.

## 4. Lifecycle & Retirement Criteria

Deliver together when the skill can distinguish a wording edit from a change in authority or automatic
fallback, report remaining uncertainty and check a standalone target without modifying it during inspection.
Verify the helper on fixtures and the guidance against the example above. Roll back the skill, tests and
capability wording together if it changes a target's behavior or depends on the consuming project.
