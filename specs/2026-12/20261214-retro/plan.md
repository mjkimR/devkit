---
id: PLAN-retro
spec: SPEC-retro
---
<!-- devkit:skeleton -->

# Technical Plan: `SPEC-retro` Review tool and skill use with a global retro

## 1. Constitution & Invariant Review

No conflict with `ADR-essential-delegation-package` or `ADR-pilot-debrief-conversation-first`. The optional
project audit keeps its own log and feedback routing. A standalone skill can use the same conversation-first
approach without those integrations.

## 2. Architecture Overview & Impact

Add a content-only asset to the existing package. Update the inventories in `ARCH-05-1-containers` and
`ARCH-05-2-components` against the manifest. `CAP-DIST-essential-bundle` owns the invocation and report.
No design, domain or operations document changes are needed. The skill adds no runtime mechanism,
persistent entity or installation procedure to `CAP-DIST-global-scope`.

## 3. Component & Interface Design

```text
essential:skills -> retro/SKILL.md -> conversational recommendation
```

US-1 and AC-01 use invocation = "user" and global_eligible = true. For US-2 and AC-02 through AC-04,
`$retro [focus]` grades only evidenced observations. `$retro start [focus]` retains a conversational focus.
Choose the smallest useful intervention and omit unsupported suggestions.

## 4. Storage & State Management

Conversation only. Preserve existing pilot logs by leaving project assets untouched.

## 5. Error Handling & Edge Cases

State gaps when evidence is missing, including after compaction. End on a P3-only or empty result.

## 6. Verification & Test Plan

Exercise projection and eligibility with the essential tests, inspect the prompt contracts and walk through
focused, mixed, minor-only, empty and missing-context examples. Run lint, type and affected tests and
verify the installed copy after integration. Text checks cannot establish model compliance.
