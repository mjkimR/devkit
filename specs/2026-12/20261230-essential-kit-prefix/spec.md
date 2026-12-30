---
id: SPEC-essential-kit-prefix
title: Prefix essential skill names with kit-
summary: Rename all eight user-invoked essential skills and update their consumers and upgrade instructions.
status: completed
created: 2026-12-30
related_capabilities: [CAP-DIST-essential-bundle, CAP-DLV-maintenance-sweep]
related_usecases: [UC-run-a-maintenance-sweep]
workflow: sdd-spec-feature
---

# [SPEC-essential-kit-prefix] Prefix essential skill names with kit-

## 1. Problem Statement & Motivation

Eight unrelated names make the optional essential skills hard to find together in a host's skill list.

## 2. User Stories

- **US-1**: As a developer, I want to type `kit-` to find all eight essential skills together.

## 3. Non-Goals

1. **Scope Excluded**: Keep the presets, role names, shared guidance paths, invocation policy and skill behavior intact.

## 4. Acceptance Criteria & Behavioral Contracts

### [AC-01] Select essential skills
- **Given** a project or global installation with the skills preset
- **When** the user syncs the bundle
- **Then** the eight skill IDs, directory names and frontmatter names gain exactly one `kit-` prefix and remain user-only, with no context prerequisite or unprefixed alias (`CAP-DIST-essential-bundle#skills-preset`).

### [AC-02] Upgrade existing projects
- **Given** a project with the previous eight managed skills
- **When** it syncs the updated bundle
- **Then** the host receives the eight new paths, the old managed skills disappear, and callers and migration guidance use the new names.
