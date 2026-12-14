---
id: SPEC-diagram-examples
title: Show architecture and use case diagrams in devkit
summary: Use local SVG and Mermaid examples in devkit and point authors to them from the docs bundle.
status: in-progress
created: 2026-12-14
related_capabilities: []
related_usecases:
  - UC-plan-and-hand-off-a-proposal
  - UC-drive-development-to-integration
workflow: sdd-spec-feature
---

# [SPEC-diagram-examples] Show architecture and use case diagrams in devkit

## 1. Problem Statement & Motivation

Authors need examples of how to make a system boundary or a handoff clear. Copying sample diagrams into each
project leaves authors with files to remove and lets the samples drift from devkit.

## 2. User Stories

- **US-1** As a reader I want to see which packages work together and who acts next during delivery.
- **US-2** As a documentation author I want local advice on choosing a diagram and an optional route to live examples.

## 3. Non-Goals

- **Scope Excluded** — New rules, required diagrams, changes to viewer or delivery behavior, a full conversion of
  existing diagrams and distribution of placeholder graphics.

## 4. Acceptance Criteria & Behavioral Contracts

### [AC-01] Static views

- **Given** a checkout without network access
- **When** a reader opens the root and architecture READMEs and `ARCH-05-2-components`
- **Then** both READMEs embed the same local overview SVG, and the components chapter embeds a second local SVG
  showing subsystem relationships. Both images have descriptive alternatives.

### [AC-02] Delivery interactions

- **Given** the documented worktree lifecycle and delivery scenarios
- **When** a reader follows the architecture and use case indexes
- **Then** the worktree section in `ARCH-06-runtime-view`, `UC-plan-and-hand-off-a-proposal` and
  `UC-drive-development-to-integration` each offer a Mermaid sequence consistent with the prose. The use case
  index identifies both examples and the numbered scenarios retain their meaning.

### [AC-03] Portable authoring guidance

- **Given** the core docs bundle with or without the optional skeleton
- **When** authors consult the instructions, use case template or seeded indexes
- **Then** they can choose SVG for layout or Mermaid for interactions without fetching a file. Optional example
  links target only the two public devkit documentation READMEs on main. No example SVG ships in the bundle.
