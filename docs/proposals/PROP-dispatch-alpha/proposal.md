---
id: PROP-dispatch-alpha
title: Dispatch work and collect results through acpx
summary: "Add an opt-in devkit dispatch alpha for one or several agents, including Pi. Keep each answer, artifact and session tied to the attempt that produced it."
status: reviewing
created_at: 2026-12-12
target_area: capabilities/delivery/
priority: high
size: L
planning_effort: medium
dev_effort: high
milestone: MS-oss-agent-dispatch
boundaries:
  owns:
    - extensions/devkit-dispatch/
    - .devkit/architecture.toml
    - docs/capabilities/delivery/
    - docs/architecture/
    - docs/development/reference/
    - docs/decisions/
    - guides/
    - README.md
  excludes:
    - extensions/devkit-dispatch/src/devkit_dispatch/features/codex/
    - extensions/devkit-dispatch/src/devkit_dispatch/bundles/
    - bundles/
    - scripts/releases/
task_kind: feature
workflow: sdd-proposal
---

# [PROP-dispatch-alpha] Dispatch work and collect results through acpx

## 1. Background & Hypothesis

An operator wants several independent opinions on one screenshot and the original artifacts from each agent.
A later turn may need only one participant. The optional dispatch extension already hosts a Codex-specific
command (`CAP-DLV-codex-dispatch`, lines 18–34). Give the general command its own contract.
Use acpx for communication with installed agents and include Pi as a selectable peer alongside Codex,
Antigravity and Claude. Let upstream tools own authentication, model catalogs and provider-specific tools.

`MAT-pi-ui-review-results` lines 48–108 and 196–219 show why the caller must distinguish a startup message
from an answer, retain partial results and check artifact bytes. Its synthetic completions establish no
live account or generator guarantee. Ship the alpha against reproducible local fixtures.

## 2. Technical Spike Questions

- How can a named profile select agents and models without trusting project-controlled executable commands?
- Which acpx calls and events identify one attempt, its answer and its resumable session across interruption?
- How can the caller deliver identical images, bound concurrent work and keep partial answers after failure?
- Which inline and saved artifacts can be recovered without reading arbitrary paths or accepting stale files?

## 3. Proposed Design & Impact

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

## 4. Lifecycle & Retirement Criteria

Complete the alpha when a caller can compare screenshots, retain each result, inspect a failed or interrupted
attempt and independently continue a supported session. Verify successful, degraded and interrupted runs,
machine-readable errors, artifact handling and compatibility of the existing commands. Record live gaps by
agent. Removing the optional entry point and its owned implementation reverses the alpha without migrating
Codex state. Adoption in other workflows and retirement of the original command remain separate decisions.
