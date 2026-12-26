---
id: CAP-<AREA>-<slug>
title: Capability Title (e.g., Payment Authorization and Cancellation)
summary: "One or two English sentences: what this capability provides and its boundary"   # required, English (RULE-document-summary); quote it, it may contain ": "
area: <area>              # Must match parent directory docs/behavior/capabilities/<area>/ (auth | billing | order, etc.)
status: planned  # planned | active | retired
usecases: []  # Add each UC-<slug> that lists this capability in capabilities.
invariants: []  # Optional: each INV-<slug> document this capability follows.
---

# [CAP-<AREA>-<slug>] Capability Title

## 1. Summary

## 2. Scope & Boundary
- **In-Scope**: Explicit scope and responsibilities handled by this capability.
- **Out-of-Scope**: Responsibilities handled by other capabilities or external systems (Non-Goals: Scope Excluded, with Rationale and When to Reconsider when they help).

## 3. Business Rules & Policies
<!-- Behavior rules only for a subject without an invariant document; otherwise list that document in invariants and keep only rules of the interface here. -->
<!-- One EARS sentence per rule with an RFC 2119 keyword (capability-writing): [WHEN <event> | WHILE <state> | IF <condition> THEN | WHERE <feature>,] <system> MUST <response>. End a checked rule with its RULE-<slug> or test path. Observable contract only; route mechanism, private formats and syntax by living-spec-writing. -->
<!-- The bold rule name derives the rule ID <CAP ID>#<slug> (backticks and apostrophes dropped, accents folded to ASCII and other non-ASCII characters dropped, lower-cased, other character runs as one '-', '-' trimmed at both ends): keep it short and unique in this document; renaming it changes the ID. A name without ASCII letters or digits takes an explicit ID right after the bold span, `**Name** {#ascii-id}: ...`, which replaces the derived slug. Mark a rule not built yet `**Name**: [planned]` (no work ID) and one that holds in part `**Name**: [partial]`. -->
1. **[Rule Name]**: <!-- State a supported guarantee. Omit incidental implementation behavior. -->

## 4. Interfaces & Data Contracts
