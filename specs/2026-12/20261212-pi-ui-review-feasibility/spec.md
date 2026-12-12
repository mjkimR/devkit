---
id: SPEC-pi-ui-review-feasibility
title: Evaluate Pi for parallel UI reviews
summary: Compare Pi as an acpx reviewer, a shared agent harness and a model API for independent screenshot reviews. Test what acpx and Pi preserve of Codex imagegen and Antigravity Nano Banana access, and who maintains each route.
status: planned
created: 2026-12-12
related_capabilities: []
related_usecases: []
workflow: sdd-spec-feature
---
<!-- devkit:skeleton -->

# [SPEC-pi-ui-review-feasibility] Evaluate Pi for parallel UI reviews

## 1. Problem Statement & Motivation

Handed off from proposal PROP-pi-ui-review-feasibility on 2026-12-12.
- **Preserved Materials**: `docs/materials/2026-12/20261212-pi-ui-review-feasibility`

### 1. Background & Hypothesis

The offline acpx and Orca trials left live visual review and reviewer isolation unverified
(`MAT-oss-dispatch-results`, lines 10–32). Pi could reduce provider-specific maintenance if reviewers
only need different models. A shared harness changes what the comparison measures when each reviewer
must retain its own agent's tools, instructions and session behavior.

## 2. User Stories

- **US-1**: As a developer/agent, I want to implement Evaluate Pi for parallel UI reviews so that system capabilities are extended.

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

- **Q1.** Can [acpx](https://github.com/openclaw/acpx) run Pi alongside other agents with the same
  screenshot and rubric? Which adapter and version does that require?
- **Q2.** What does the [Pi SDK](https://pi.dev/) add over direct
  [pi-ai](https://github.com/earendil-works/pi/tree/main/packages/ai) calls for a tool-free review?
  Which routes support existing subscriptions, and which require separate API billing?
- **Q3.** Who maintains parallel execution, read-only access, timeouts, result attribution and recovery
  when a reviewer fails? Compare upstream release activity, adapter ownership and upgrade checks.
- **Q4.** Can acpx or Pi retain the native Codex imagegen and Antigravity Nano Banana tools?
  Which component uses which account, and what can the caller recover after the turn?

### 3. Proposed Design & Impact

Produce one offline comparison report under `docs/materials/`. Use `MAT-pi-ui-review-evidence`
for starting versions and `MAT-oss-dispatch-results` for the historical acpx and Orca controls.
Assess generation as another requirement on the same routes. Keep the review runs tool-free.

#### Planning decisions

Use real local clients with synthetic peers. A source-only comparison misses dropped bytes and partial
results. The per-attempt checks from `MAT-pi-ui-review-feasibility-moonshot` expose those failures.
Do not build a reusable runner. Record exact versions, source pins, commands and enough fixture code
in the report to reproduce each measurement.

| Review route | Experiment | Limit of the result |
| --- | --- | --- |
| Pi alongside Codex and Antigravity through acpx | Run three concurrent `exec` calls with JSON input blocks, denied permissions and no ACP filesystem or terminal. Use local ACP stand-ins. Trace the real `pi-acp` conversion in pinned source and exercise that adapter with a fake backend when it can be isolated. | Mark which adapters actually ran. A substituted server tests only acpx. Compare the built-in Antigravity helper with the explicit `agy acp` route. |
| Pi SDK | Create three fresh sessions with in-memory state, disabled tools and discovery, and injected synthetic model responses. Record effective histories, system instructions and tools. | Distinct sessions share a harness. Measure any required caller overrides. |
| Direct pi-ai | Issue three fresh chat requests with image input to an injected fake transport. Inspect serialized payloads and parsed replies. | Attribute session, scheduling and recovery work to the caller where applicable. |

Use disposable homes, private temporary state, an explicit clean environment and synthetic keys only.
Disable live network access for fixtures. Avoid ambient configuration, auto-installers and real agent
launches. If a component cannot be isolated, stop before invoking it and document the observed boundary.
Use public documentation and source separately. Never install the third-party image extensions.

1. Reuse the randomized 128 × 128 PNG, hidden quadrant key, common rubric and three scripted answers
   from `MAT-oss-dispatch-results`. Launch before joining. Withhold peer histories, answers and key.
   Compare decoded SHA-256 and exact rubric at each receiving fixture. Record role, attempt,
   requested and forwarded model, status and unsynthesized answer. State where receipt is unobservable.
2. Measure overlap after receipt on one monotonic clock. Require latest start before earliest finish.
   Record an attempted canary create and compare input trees before and after. Identify the denying
   layer. A shared OS identity and separate histories leave adversarial isolation unverified.
3. Repeat with the third peer unavailable. Require two attributable answers retaining the contrast
   disagreement and one explicit failure. Assign `low contrast` and `adequate` to the survivors.
   Exercise a bounded timeout with a delayed synthetic reply. Record the deadline, cancellation,
   surviving outputs and whether a stale result can replace a later attempt.

#### Native image generation and recovery

Cross both tools with acpx and each Pi route. Identify built-in, extension, external CLI and separate
model API paths. Trace the launcher, adapter, underlying agent, tool name or schema where exposed,
auth owner, execution mode, invocation event, result and final file owner. Include source-only checks
of `pi-everyday` and `pi-antigravity`. Record unavailable, unadvertised, blocked by authentication and
unknown separately. An image-capable prompt, a matching brand or OAuth login cannot prove tool access.

- Replay a synthetic tool completion through acpx JSON output. Test an inline PNG, a saved-path-only
  result and a completion with no artifact. Compare raw events with caller-visible output.
- Check pi-ai `generateImages` with injected data-URL, URL-only and missing-auth fixtures for both
  OpenRouter IDs in `MAT-pi-ui-review-evidence`. Count fetches and decoded images. Compare bytes with
  a distinct known output PNG. Treat these as API parser tests.
- For both decoded inline bytes and saved files, require the SHA-256 of the known output PNG.
  Accept only fresh files inside this attempt's private output directory. Replay a saved path with
  truncated bytes and require a reported path with failed recovery. Never follow remote links or paths
  outside the fixture. Record lost output, automatic resubmission, upload risks and retention separately.
  Keep generation fixtures away from read-only review inputs.

**Scope Excluded**: Live or paid provider requests, account or credential access, real generation,
adoption, shipping dependencies or adapters, and runtime or workflow changes.

#### Living Spec impact

Measurements belong to the report. No production mechanism or persisted interface changes
(`ARCH-05-2-components`, `ARCH-07-deployment`). This adds no domain identity or lifecycle to
`MS-oss-agent-dispatch`. Fixture failures introduce no operational recovery procedure.
`CAP-DLV-uiux-improvement` and `CAP-DLV-codex-dispatch` retain their review and dispatch boundaries.
Verify a materials-only deliverable alongside Unit records. No screen, rule or architectural decision changes.

### 4. Lifecycle & Retirement Criteria

For each cell distinguish historical evidence, source claims, offline observation and unverified live
behavior. Give the evidence or blocker, next check and condition that would change the conclusion.
Only a separately authorized trial could verify actual account access, tool execution and model identity,
visual accuracy against the hidden key, live overlap or peer isolation.

Recommend separately for independent agents and for multiple models in a shared harness. Explain how
requiring each native tool changes eligibility. Allow no qualifying route. Compare required launches,
adapter ownership, dated upstream releases, upgrade checks and retained code for scheduling, permissions,
timeouts, attribution, recovery and storage. Separate subscriptions and quota from API billing. Count
requests, repeated inputs and possible generation retries without inferring entitlement or spend.
Leave adoption and any live trial undecided.

