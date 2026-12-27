---
id: SPEC-essential-moonshot
title: Ship moonshot with the essential skills
summary: Make the explicit moonshot skill a peer of orchestrate and rename its independent designer without changing the exploration process.
status: in-progress
created: 2026-12-27
related_capabilities: [CAP-DIST-essential-bundle, CAP-DIST-agent-projections]
related_usecases: []
workflow: sdd-spec-feature
---

# [SPEC-essential-moonshot] Ship moonshot with the essential skills

## 1. Problem Statement & Motivation

The existing designer occupies the skill's name. A separate bundle forces users to make a second selection for a general skill.

## 2. User Stories

- **US-1** As a user of orchestrate I want the same selection to give me /moonshot.
- **US-2** As a caller I want to use the designer and shared guidance without invoking the skill.

## 3. Non-Goals

1. **Scope Excluded** Changes to the search budget, isolation, default skill selection or compatibility aliases.

## 4. Acceptance Criteria & Behavioral Contracts

### [AC-01] Select the skill with its peers
- **Given** an essential installation
- **When** the user selects skills or all in a project or globally
- **Then** moonshot and orchestrate are explicit user skills. No separate moonshot bundle exists.

### [AC-02] Keep independent exploration reusable
- **Given** the default subagents preset
- **When** a caller needs ambitious alternatives
- **Then** it uses moonshot-designer and shared guidance without installing the skill. The standalone skill carries matching guidance.

### [AC-03] Upgrade the role
- **Given** a previous essential installation
- **When** the user updates selections and syncs
- **Then** the old managed agent disappears, the renamed agent resolves and migration guidance covers user overrides.
