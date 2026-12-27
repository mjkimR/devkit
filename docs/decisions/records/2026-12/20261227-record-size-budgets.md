---
id: ADR-record-size-budgets
title: "Measure file budgets in bytes and account for consolidated records"
summary: "For file hygiene, we count raw bytes and allow a larger rule-local budget for consolidated records to preserve complete topics, accepting that repeated renames can also qualify."
status: accepted
created_at: 2026-12-27
aliases:
  - ADR-consolidated-record-budgets
  - ADR-byte-based-file-budgets
---

# [ADR-record-size-budgets] Measure file budgets in bytes and account for consolidated records

## 1. Context & Problem Statement

A line budget rewards dense formatting and can split one decision across files. A record that preserves the
reasons for several decisions can exceed the ordinary limit even after editorial review. Exact path overrides
need maintenance for every consolidation. The settings resolver has no document content.

## 2. Decision Drivers

- Preserve existing consumer defaults and higher path-specific budgets.
- Keep file reading and record-specific judgment outside the reusable settings model.
- Bound the larger budget while preserving consolidation fidelity.
- Reuse existing fields without requiring document-model changes.

- Measure evaluated content independently of line wrapping.
- Preserve deterministic snapshot evaluation and existing rule identity.
- Preserve consolidated-record fidelity and path-specific budget precedence.
- Make the setting-unit change explicit rather than guessing a conversion.

## 3. Considered Options

### Rule-local budgets for alias-bearing records (ADR-consolidated-record-budgets)

- **Rule-local optional budget (selected):** one typed setting and a cached header lookup only for over-budget
  Markdown. Small implementation, with explicit record-kind knowledge in this builtin and ADR heuristic matches.
- **Generic frontmatter override matching:** reusable predicates for all rules, requiring a new policy grammar,
  injected content loader, validation and caching semantics. No second consumer in this scope justifies that cost.
- **Exact-path overrides (current state):** no implementation but recurring edits per consolidated record.
- **New consolidation marker:** exact provenance, requiring document-kind and authoring changes outside scope.

### Use raw bytes for file hygiene budgets (ADR-byte-based-file-budgets)

- Raise line limits: reduces some warnings but retains formatting bias.
- Add a byte mode beside lines: retains two metrics and ambiguous configuration.
- Replace line limits with byte limits: one metric and explicit migration; selected.

## 4. Decision Outcome

### Eligibility and precedence

- The consolidated budget is optional, omitted by default and positive when set.
  (ADR-consolidated-record-budgets) → `CAP-GOV-evaluation-lifecycle` §5
- Eligible Markdown has `ADR-` identity and at least two distinct nonempty string aliases, or
  `FB-consolidated-<area>-<status>` identity and at least one; absent or malformed headers keep the ordinary
  limit. ADR alias history is a heuristic that can match repeated renames, not evidence of a consolidation
  operation. (ADR-consolidated-record-budgets) → `CAP-GOV-evaluation-lifecycle` section 5
- The effective budget is the larger of the resolved ordinary and consolidated limits; consumers omitting the
  option retain existing behavior. (ADR-consolidated-record-budgets) → `CAP-GOV-evaluation-lifecycle` section 5
- The general settings resolver reads paths alone. The rule checks headers only when needed and warns without
  dropping retained decisions or changing feedback grouping. (ADR-consolidated-record-budgets)

### Measurement

- `RULE-file-length` counts raw evaluated bytes through its workspace cache and reports a file-level finding at
  line 1 with actual/limit bytes. (ADR-byte-based-file-budgets) → `CAP-GOV-evaluation-lifecycle` section 5
- The ordinary default is 49152 bytes; the optional consolidated field remains omitted by default and retains
  its alias eligibility and larger-budget precedence. (ADR-byte-based-file-budgets) →
  `CAP-GOV-evaluation-lifecycle` section 5
- `max_bytes` and `consolidated_max_bytes` replace the line-based keys; obsolete settings fail existing
  validation without conversion. (ADR-byte-based-file-budgets) → `CAP-GOV-evaluation-lifecycle` section 5
- This repository configures 65536 bytes for capabilities and consolidated records. Warnings remain hygiene
  observations and authorize no content deletion or automatic splitting. (ADR-byte-based-file-budgets)

## 5. Consequences

The builtin recognizes two record types independently of the document model. Repeated renames can qualify for
the larger budget. Revisit exact provenance if that causes harm. A warning invites topic review without
discarding outcomes. Feedback grouping stays a separate decision. Byte counts approximate loaded volume but
cannot prove cohesion or measure tokens. Existing line settings need an explicit byte value. Rule identity,
phase, severity and targeting stay stable.

Eligibility and resolver ownership stay the same. Historical specs retain the original units.

## 6. Confirmation

Check `packages/devkit-agt/src/devkit_agt/features/rules/services/builtins/file_length/tests/test_rule.py`, the
rules CLI tests and the project settings against `CAP-GOV-evaluation-lifecycle` §5. Review only for topic
cohesion and preservation of retained decisions.
