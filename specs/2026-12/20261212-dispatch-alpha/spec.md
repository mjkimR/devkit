---
id: SPEC-dispatch-alpha
title: Dispatch work and collect results through acpx
summary: Add an opt-in devkit dispatch alpha for one or several agents, including Pi. Keep each answer, artifact and session tied to the attempt that produced it.
status: planned
created: 2026-12-12
related_capabilities: []
related_usecases: []
workflow: sdd-spec-feature
---
<!-- devkit:skeleton -->

# [SPEC-dispatch-alpha] Dispatch work and collect results through acpx

## 1. Problem Statement & Motivation

Handed off from proposal PROP-dispatch-alpha on 2026-12-12.
- **Preserved Materials**: `docs/materials/2026-12/20261212-dispatch-alpha`
- Target Docs Blueprint: `PROP-dispatch-alpha-target` (Living Spec targets for this plan and reconcile.md)

### 1. Background & Hypothesis

An operator wants several independent opinions on one screenshot and the original artifacts from each agent.
A later turn may need only one participant. The optional dispatch extension already hosts a Codex-specific
command (`CAP-DLV-codex-dispatch`, lines 18–34). Give the general command its own contract.
Use acpx for communication with installed agents and include Pi as a selectable peer alongside Codex,
Antigravity and Claude. Let upstream tools own authentication, model catalogs and provider-specific tools.

`MAT-pi-ui-review-results` lines 48–108 and 196–219 show why the caller must distinguish a startup message
from an answer, retain partial results and check artifact bytes. Its synthetic completions establish no
live account or generator guarantee. Ship the alpha against reproducible local fixtures.

## 2. User Stories

- **US-1**: As a developer/agent, I want to implement Dispatch work and collect results through acpx so that system capabilities are extended.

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

- How can a named profile select agents and models without trusting project-controlled executable commands?
- Which acpx calls and events identify one attempt, its answer and its resumable session across interruption?
- How can the caller deliver identical images, bound concurrent work and keep partial answers after failure?
- Which inline and saved artifacts can be recovered without reading arbitrary paths or accepting stale files?

### 3. Proposed Design & Impact

Add `devkit dispatch` to the installed `devkit-dispatch` extension. Implement one shared execution and
result contract across these operations.

- **Single run.** Select a target directly or through a reusable role profile. Support Pi through acpx.
  Show how to select the installed Codex and Antigravity CLIs. Explain missing prerequisites and failures.
- **Parallel and compare.** Run distinct assignments concurrently or send one prompt and the same images
  to several reviewers. Return attributable original responses in predictable order, including disagreement,
  missing answers and explicit failures. Keep successful peers when one fails.
- **Multimodal input and output.** Send text and images. Collect verifiable image and file results privately
  per attempt. Report missing or unusable artifacts explicitly. Avoid implicit uploads and resubmission.
- **Lifecycle.** Inspect status, stop active work, recover from interruption and resume one known session.
  Bound waiting and distinguish stopped local work from confirmed upstream cancellation. Prevent overlapping
  writes and stale results. Fail explicitly where an agent cannot resume.

Keep one identity for each target, attempt, session and artifact throughout. Document alpha limits, safe
defaults, opt-in setup and commands with copyable examples. Cover the public CLI with local fake executables
and exercise the actual acpx interface against isolated peers where feasible.

**Scope Excluded**: Changing `devkit codex`, automatic workflow or skill integration, provider-specific API
clients, authentication stores, model registries, a resident scheduler, automatic tool installation and live
or paid requests. No external service is a prerequisite for verification.

#### Planning decisions

Use one foreground runner in the optional extension. The CLI fans out to one short-lived Node process per
active assignment. The wheel ships a thin bridge to the installed public `acpx/runtime` export.
`ADR-dispatch-acpx-runtime` covers the choice and `MAT-dispatch-runtime-contract` gives the package evidence.
The shared contract keeps one implementation for attribution, interruption and validation across all operations.

- **Select.** An operator configures trusted binary directories in `~/.config/devkit/dispatch.toml`.
  Resolve Node, the installed acpx npm link and explicit adapter argv there, independent of project settings.
  A role profile names an agent and optional model. A compare preset selects an ordered set of agents or
  profiles in one command. Direct selection uses the same four launcher recipes.
  Select installed Pi through `pi-acp` with explicit `PI_ACP_PI_COMMAND`,
  Codex through `codex-acp` with explicit `CODEX_PATH`,
  Antigravity through `agy acp` where available, and Claude through `claude-agent-acp`.
  Use the operator's existing upstream login. Document separate subscriber, adapter and model requirements.
- **Run.** Capture the prompt and required local images once. Use private per-session working directories.
  Deny ACP permission requests and disable filesystem and terminal callbacks. Providers can still use their own
  tools or network. Only trusted adapters and explicitly supplied inputs belong here. No checkout access is
  promised or needed. Use one bounded pool with an ordered result per assignment, even on setup failure.
- **Observe.** Issue fresh run, attempt and local session IDs. Publish each attempt before launch, checkpoint
  answer chunks and preserve partial and completed results after interruption. A local status query lists active
  IDs without prompts. A run-specific query retrieves ordered results. One attempt's stop request targets only
  its owner. A dead owner leaves an interrupted attempt with cancellation unknown.
- **Continue.** Retain the exact ACP backend session ID and original launcher, model and cwd binding.
  Resume creates one more attempt with fresh inputs and output directory. Require an idle known session,
  the same binding and positive upstream load or resume. Refuse uncertain in-flight work. Never replay old
  submissions automatically. Recovery of partial results remains available even if continuation is unsafe.
- **Collect.** Accept bounded inline bytes and fresh files from explicit structured updates. A successful
  tool status alone proves nothing. Record digest, size, kind and local copy, or a reason for rejection.
  Require byte-level evidence for an explicitly requested artifact. Show every original response in JSON
  without ranking or synthesizing agreement.

The first version adds no screen, routing policy, release or migration. Development effort is medium because
removing the optional command leaves existing consumers and saved Codex state untouched.

### 4. Lifecycle & Retirement Criteria

Complete the alpha when a caller can compare screenshots, retain each result, inspect a failed or interrupted
attempt and independently continue a supported session. Verify successful, degraded and interrupted runs,
machine-readable errors, artifact handling and compatibility of the existing commands. Record live gaps by
agent. Removing the optional entry point and its owned implementation reverses the alpha without migrating
Codex state. Adoption in other workflows and retirement of the original command remain separate decisions.

