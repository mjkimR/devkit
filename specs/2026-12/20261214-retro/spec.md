---
id: SPEC-retro
title: Review tool and skill use with a global retro
summary: Offer an explicit, context-first retrospective on the last task from any repository. Rank evidenced improvements by impact and recommend leaving things alone when changes would add little value.
status: planned
created: 2026-12-14
related_capabilities: []
related_usecases: []
workflow: sdd-spec-feature
---
<!-- devkit:skeleton -->

# [SPEC-retro] Review tool and skill use with a global retro

## 1. Problem Statement & Motivation

Handed off from proposal PROP-retro on 2026-12-14.

### 1. Background & Hypothesis

A developer who has just used a skill or tool should be able to ask whether changing it would have helped
without composing a review prompt. The session audit in CAP-DLV-pilot-debrief includes diff inspection,
dispositions and a decision request (bundles/devkit-catalog/src/devkit_catalog/pilot_debrief/bundle/skills/pilot-debrief/SKILL.md:30-60).
An everyday retrospective can often answer from the task already in view.

## 2. User Stories

- **US-1**: As a developer/agent, I want to implement Review tool and skill use with a global retro so that system capabilities are extended.

## 3. Non-Goals

1. **Scope Excluded**: <what this change will not do>

## 4. Acceptance Criteria & Behavioral Contracts

### [AC-01] <scenario>
- **Given** <precondition>
- **When** <action>
- **Then** <expected result>

## 5. Carried Proposal Notes

Sections of the proposal that did not map to a spec section. Trim or promote them while drafting; they are not contracts.

### 2. Technical Spike Questions

None. The user-invoked global preset in CAP-DIST-essential-bundle already distributes standalone skills
(bundles/devkit-essential/src/devkit_essential/bundles/essential/bundle/bundle.toml:82-93).

### 3. Proposed Design & Impact

Ship retro in essential:skills. Review the latest task by default or accept a skill, tool or free-form focus.
Keep optional advance observation in conversation. Preserve existing project pilot installations and logs.
Show the smallest worthwhile change grounded in actual use. Rank defects P1, clear proportionate improvements
P2 and minor opportunities P3. Prefer no change for P3 alone, discard unsupported ideas and stop without
a decision prompt. Run inline without automatic changes, background work or a project dependency.

### 4. Lifecycle & Retirement Criteria

Deliver one independently installable global entry with usage guidance, contract checks and a smoke check
of focused, P3-only and empty reports. No new runtime, scoring system or automatic follow-up.

