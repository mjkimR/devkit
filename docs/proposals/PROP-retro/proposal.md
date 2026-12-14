---
id: PROP-retro
title: Review tool and skill use with a global retro
summary: Offer an explicit, context-first retrospective on the last task from any repository. Rank evidenced improvements by impact and recommend leaving things alone when changes would add little value.
status: accepted                         # draft | reviewing | accepted
created_at: 2026-12-14
target_area: distribution/
priority: high                        # critical | high | medium | low
size: M                               # advisory estimate, gates nothing: S | M | L | XL (dependent waves)
planning_effort: low                  # low | medium | high (hint for Planning)
dev_effort: medium                    # low | medium | high (hint for Development)
boundaries:
  owns:
    - distribution/
  excludes:
    - docs/decisions/
task_kind: feature                    # feature | bugfix: the spec follows sdd-spec-<task_kind>
workflow: sdd-proposal
---

# [PROP-retro] Review tool and skill use with a global retro

## 1. Background & Hypothesis

A developer who has just used a skill or tool should be able to ask whether changing it would have helped
without composing a review prompt. The session audit in CAP-DLV-pilot-debrief includes diff inspection,
dispositions and a decision request (bundles/devkit-catalog/src/devkit_catalog/pilot_debrief/bundle/skills/pilot-debrief/SKILL.md:30-60).
An everyday retrospective can often answer from the task already in view.

## 2. Technical Spike Questions

None. The user-invoked global preset in CAP-DIST-essential-bundle already distributes standalone skills
(bundles/devkit-essential/src/devkit_essential/bundles/essential/bundle/bundle.toml:82-93).

## 3. Proposed Design & Impact

Ship retro in essential:skills. Review the latest task by default or accept a skill, tool or free-form focus.
Keep optional advance observation in conversation. Preserve existing project pilot installations and logs.
Show the smallest worthwhile change grounded in actual use. Rank defects P1, clear proportionate improvements
P2 and minor opportunities P3. Prefer no change for P3 alone, discard unsupported ideas and stop without
a decision prompt. Run inline without automatic changes, background work or a project dependency.

## 4. Lifecycle & Retirement Criteria

Deliver one independently installable global entry with usage guidance, contract checks and a smoke check
of focused, P3-only and empty reports. No new runtime, scoring system or automatic follow-up.
