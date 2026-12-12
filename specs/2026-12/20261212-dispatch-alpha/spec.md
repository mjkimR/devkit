---
id: SPEC-dispatch-alpha
title: Dispatch work and collect results through acpx
summary: Add an opt-in devkit dispatch alpha for one or several agents, including Pi. Keep each answer, artifact and session tied to the attempt that produced it.
status: in-progress
created: 2026-12-12
related_capabilities: []
related_usecases: []
workflow: sdd-spec-feature
---

# [SPEC-dispatch-alpha] Dispatch work and collect results through acpx

## 1. Problem Statement & Motivation

A caller needs answers and artifact bytes attributable to individual reviewers even if a peer fails.
A startup message is insufficient evidence of an answer, as shown by `MAT-pi-ui-review-results`.
The accepted `ADR-dispatch-acpx-runtime` applies to this separate optional command.

## 2. User Stories

- **US-1** As an operator I can select an installed agent and requested model without trusting project settings.
- **US-2** As a caller I can compare a screenshot or run different jobs and recover each original result.
- **US-3** As an operator I can inspect, stop and safely continue one participant.

## 3. Non-Goals

**Scope Excluded** Changes to `devkit codex`, automatic installation or workflow integration, authentication
management, provider APIs, a model catalog, a scheduler, screen changes, releases and live or paid calls.

## 4. Acceptance Criteria & Behavioral Contracts

### [AC-01] Installed agent selection

- **Given** trusted binary directories and optional role models alongside hostile project and environment overrides
- **When** a caller runs Pi, Codex, Claude or Antigravity
- **Then** only the selected adapter runs through the pinned runtime with explicit Pi or Codex executable where applicable. A missing executable yields a setup result and exit 1. Unknown selectors, job command fields and conflicting models refuse the command with exit 2 before launch.

### [AC-02] Ordered comparison

- **Given** three selected peers, two disagreeing and one failing
- **When** comparing with repeated selectors or an ordered preset
- **Then** every peer receives the same captured prompt and ordered PNG bytes. Results retain the requested models, both original answers and the failure in input order with exit 1. Up to three attempts overlap by default. Reject mixed selectors, nested or unresolved presets, jobs outside 1–8 and batches outside 1–32 before submission.

### [AC-03] Independent turns

- **Given** separate parallel assignments, unrelated session events and startup or replay text
- **When** a peer times out after sending a chunk
- **Then** each prompt goes only to its assignment. Recover only matching assistant chunks in its prompt window, marking the timeout partial. Bound each attempt by its wall timeout (1–3600 seconds, default 300) plus five seconds. Success requires transport success, matching end_turn and nonblank text or verified bytes.

### [AC-04] Local control

- **Given** a saved run with active attempts
- **When** stopping one attempt or losing its owner
- **Then** stop targets that attempt alone. Status lists active IDs, the last 20 runs on request or ordered evidence for one run without starting Node. Recover interrupted state and partial output. Report cancellation as unknown without matching confirmation. Never signal a saved PID.

### [AC-05] Exact continuation

- **Given** a local session with saved backend ID, model, launcher and working directory
- **When** continuing the idle session
- **Then** issue one fresh attempt with new inputs and output directory only after exact upstream attachment. Send zero prompts for overlapping, uncertain, unknown, changed or unsupported sessions. Never create a replacement.

### [AC-06] Artifact evidence

- **Given** structured inline or saved output including completed tool updates
- **When** requesting a PNG or nonempty opaque file
- **Then** retain a private bounded copy with matching SHA-256 and size. Report invalid base64, malformed PNGs, links, special files, escapes, stale output, remote references, oversize or absent evidence. A missing requirement or invalid artifact prevents success even after end_turn.

### [AC-07] Optional distribution and privacy

- **Given** the installed wheel with or without Node and acpx
- **When** invoking help, status or an isolated synthetic peer
- **Then** help, inspection and existing Codex behavior remain usable without acpx. A successful synthetic turn exits 0. JSON has ordered results, errors and notices. Text has stable facts and private evidence paths. Use 0700 directories and 0600 records. Exclude diagnostics, thoughts, raw events and credentials. Deny ACP permission requests and disable terminal and filesystem callbacks.

## 5. Trust boundary

Only explicitly supplied text and local PNGs are turn input. The caller selects trusted local executables.
An adapter can use its own permissions, login and network. The caller supplies no shell, automatic retry or URL fetch.
