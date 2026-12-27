---
id: ADR-devkit-deterministic-checks
title: Put deterministic checks in code
summary: "For recurring development checks, we encode decidable conditions in code and leave contextual judgments to agent review, accepting the cost of maintaining checks and reviewing exceptions."
status: accepted
created_at: 2026-12-27
---

# [ADR-devkit-deterministic-checks] Put deterministic checks in code

## 1. Context & Problem Statement

An agent can miss a step in a written checklist. A program can repeat the same check
reliably, but a precise observation can still leave the conclusion open. For example,
two functions can have identical syntax trees and separate reasons to change.

## 2. Decision Drivers

- Catch concrete mistakes consistently at the operation that can prevent them.
- Give agents room to judge cases where the evidence supports more than one conclusion.

## 3. Considered Options

- Leave all checks in guidance. This keeps implementation costs low but relies on
  every agent remembering and performing each check.
- Block on every detectable signal. This is repeatable but can reject valid work.
- Encode the decidable part and review the rest (selected). This requires maintaining
  the check and explaining what its result establishes.

## 4. Decision Outcome

The project owner chose the following priorities for future safeguards across devkit.

- Put deterministic checks in code, such as an existing CLI operation. Automatically
  block a relevant operation when the check establishes a real violation.
- When a conclusion depends on context, give the evidence to an agent for review.
- Keep recommendations in guidance. Defer speculative checks until a concrete need
  is clear.

Existing severities and review requirements remain in force. Changing a specific
check still calls for the review described in `ADR-verify-loosened-checks` §4
when the change weakens it.

## 5. Consequences

Maintaining checks and reviewing contextual findings both take effort, with no bound
stated. An agent may still need to explain why a reported match is acceptable.

## 6. Confirmation

Review only. Identify the violation a proposed check would prevent. Can a valid
case produce the same signal? If so, identify what an agent still needs to decide.
