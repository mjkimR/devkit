---
id: SPEC-oss-dispatch-feasibility
title: Evaluate open-source runners for agent dispatch
summary: "Compare acpx and Orca for parallel UI critique and long-term maintenance. Retain native development dispatch and record the limits of synthetic evidence."
status: in-progress
created: 2026-12-12
related_capabilities: []
related_usecases: []
workflow: sdd-spec-feature
---

# [SPEC-oss-dispatch-feasibility] Evaluate open-source runners for agent dispatch

## 1. Problem Statement & Motivation

An Antigravity lead delegates development to one Codex session (`SPEC-dispatch-package`, lines 24–29,
and `CAP-DLV-codex-dispatch`, lines 18–34). Subagent model levels select host settings during projection
(`CAP-DIST-agent-projections`, lines 221–246). Choosing several external reviewers for one task is a separate
runtime decision.

An upstream runner could absorb provider CLI changes and collect independent critiques while devkit retains
role instructions, workspace ownership, approvals and verification. The maintenance benefit depends on how
much local setup, recovery and compatibility work remains. The user selected acpx and Orca for UI critique and retained native development dispatch.

## 2. User Stories

- **US-1** As a lead, I need a clear boundary between retained development controls and UI experiments.
- **US-2** As a designer, I need to know whether three separate reviewers saw the same screen at once.
- **US-3** As a maintainer, I need to know which model choices I can save and which checks I must repeat.

## 3. Non-Goals

**Scope Excluded**: Building adapters, introducing a configuration schema, changing global settings, shipping
a skill, requiring an external daemon, replacing native SDD roles or changing the dispatch package, release
contents or supported contracts.

## 4. Acceptance Criteria & Behavioral Contracts

### [AC-01] Retained development control

- **Given** the user decision to retain native dispatch
- **When** a maintainer reads the comparison
- **Then** the report preserves prior native and MCO observations as historical context with their source
  identities and limits. It assigns neither UI candidate a development role.

### [AC-02] Parallel critique

- **Given** one synthetic image and a shared rubric
- **When** agy, Codex and Claude are requested together and again with one unavailable through each candidate
- **Then** the report scores the full and degraded cases against every parallel UI check below.
  Missing live evidence includes the blocked step and retest condition.

### [AC-03] Model assignment and maintenance

- **Given** the two routes and a separate reviewer role
- **When** a maintainer adds that role and changes its model
- **Then** the report scores configuration separately, accounts for setup and recurring work and gives
  one evidence-based UI recommendation under the decision rule below.

## 5. Trial protocol and privacy

Deliver one comparison report under `docs/materials/`. Use pinned upstream releases of acpx and Orca.
Exercise both locally against synthetic provider processes or the closest executable upstream boundary.
Separate runner behavior from harness behavior. Use the prior direct control as context. No further
development or MCO trials are in scope.

Use isolated disposable homes, synthetic tasks and images. Keep credentials, repository content, personal
paths, individual session identifiers and transcripts out of the report. Access no user profiles,
credentials or existing services. Make no paid requests. Record live prerequisites for later verification.
Keep every safeguard in place.

### Evidence required in the report

For each UI route record the upstream source, version, platform, provider assumptions, fixture recipe,
invocation, expected result and observed evidence. Follow the distinction between local and live proof
in `MAT-oss-dispatch-trial-design`.

| Trial | What demonstrates success |
| --- | --- |
| Parallel UI critique | Use three fresh read-only reviewer sessions separate from the lead. Match each input to the same image digest and rubric. Require each to locate a randomized pixel-only detail whose answer is absent from text, metadata and filenames. Record provider execution intervals on a common clock with latest start before earliest finish. Withhold peer output through completion and verify no workspace changes. Preserve all three attributed reviews and disagreements. Repeat with one unavailable and require explicit missing status beside the other two results. |
| Role configuration | Add a role, then switch only its reviewer model. Compare configuration and fresh runtime records before and after, including unaffected peers. Verify the development path by unchanged sources. Distinguish saved role assignments from per-call flags. List setup, recurring actions, services, owners and checks after a provider upgrade. Mark any untested upgrade assumptions. |

## 6. Decision rule

Finish the report when each trial has reproducible evidence or a specific blocker and retest condition. Mark
a demonstrated violation or model substitution as failed. Mark a blocked trial or missing proof as inconclusive.
Only observed success for every required check qualifies the route for that use case. Keep the affected path
unchanged on failure or uncertainty. Score role configuration separately and account for any manual work in
each recommendation.

Compare passing routes by recurring local work per dispatch and provider upgrade, separating one-time setup.
Prefer upstream defaults where costs tie. Identify any brief optional guidance the Host would still need.
Show what moves upstream and what stays with devkit. Adoption requires a separate decision.
