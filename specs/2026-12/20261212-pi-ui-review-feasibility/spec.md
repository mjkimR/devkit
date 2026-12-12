---
id: SPEC-pi-ui-review-feasibility
title: Evaluate Pi for parallel UI reviews
summary: "Compare Pi as an acpx reviewer, a shared agent harness and a model API for independent screenshot reviews. Test what acpx and Pi preserve of Codex imagegen and Antigravity Nano Banana access, and who maintains each route."
status: in-progress
created: 2026-12-12
related_capabilities: []
related_usecases: []
workflow: sdd-spec-feature
---

# [SPEC-pi-ui-review-feasibility] Evaluate Pi for parallel UI reviews

## 1. Problem Statement & Motivation

`MAT-oss-dispatch-results` demonstrated concurrent delivery to synthetic ACP peers. It left open
whether Pi reduces maintenance or preserves the native tools of independent agents. The handoff at
`900d0ed1` preserves `MAT-pi-ui-review-evidence` and `MAT-pi-ui-review-feasibility-moonshot`.
The baseline still lacks measured comparisons for all three Pi routes.

## 2. User Stories

- **US-1** As a UI review lead I want to distinguish independent agents from multiple models so I
  can judge how much orchestration and isolation I must maintain.
- **US-2** As a CLI subscriber I want to know which route can use my agent's image tool and
  return the image, what needs a key and which claims require a live test.

## 3. Non-Goals

**Scope Excluded** Live or paid requests, real agents, credentials, user profiles, actual generation,
extension installation, adoption, reusable runners, workflow or runtime changes and new dependencies.

## 4. Acceptance Criteria & Behavioral Contracts

### [AC-01] Matched review

- **Given** the historical randomized 128 × 128 PNG recipe, hidden quadrant key, rubric and three scripts,
- **When** three peers launch before joining through each of acpx exec, Pi SDK and direct pi-ai,
- **Then** one report records each attempt's role, requested and forwarded model, received hash and
  rubric, histories, instructions, tools, status and original answer where observable. It tests latest
  receipt before earliest finish, canary denial and unchanged inputs. It distinguishes substitutes
  from real adapters and probes pi-acp against a fake backend if isolatable.

### [AC-02] Partial and late completion

- **Given** those three routes,
- **When** peer three is unavailable and separately delayed past a stated deadline,
- **Then** each case checks for two attributed answers (`low contrast` and `adequate`), one explicit
  failure, cancellation behavior and rejection of obsolete results after retry.

### [AC-03] Native tools and recovered output

- **Given** Codex imagegen and Antigravity Nano Banana across the three routes,
- **When** inspecting pinned sources including both extensions and replaying synthetic completions,
- **Then** the report traces six tool paths through launch, authentication, invocation and result
  ownership. It compares ACP events and JSON for inline, saved, truncated and absent outputs.
  It counts fetches and images for data URLs, links and missing auth on both named OpenRouter IDs.
  Only matching output bytes count, with files restricted to fresh private attempt directories.

### [AC-04] Decision and limits

- **Given** baseline, source and offline evidence,
- **When** comparing independent agents, shared sessions and model calls with and without native tools,
- **Then** the report separates recommendations, dated maintenance and upgrade checks, billing and
  quota, repeated requests, retry, upload and retention risks. Each unresolved cell names evidence
  that would change the assessment. Include versions, commands and reproducible fixture code.

## 5. Security and privacy

Use private disposable state, clean environments, synthetic keys and network denial during probes.
Keep generation separate from review. If isolation fails, record the boundary before launch.
Never follow external URLs or out-of-scope paths from fixture output.
