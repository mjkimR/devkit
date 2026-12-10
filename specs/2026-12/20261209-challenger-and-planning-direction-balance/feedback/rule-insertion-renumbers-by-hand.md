---
id: FB-rule-insertion-renumbers-by-hand
title: Writing a rule draft placed after an existing rule renumbers every later rule by hand
scope: repo
kind: friction
category: missing-capability
target: the spec-sync skill (Rule drafts step) and capability-writing
origin: agent
severity: workaround
recurring: false
status: resolved
created_at: 2026-12-09
---

# [FB-rule-insertion-renumbers-by-hand] Writing a rule draft placed after an existing rule renumbers every later rule by hand

## 1. Friction / Question (friction, question)

- **Context**: `spec-sync` step 1 wrote seven `target-docs.md` rule drafts, each placed "after" a named rule, into four
  delivery capabilities.
- **Expectation**: Placing a delivered draft where the blueprint says is a mechanical step with tool support or a
  stated convention (insert and renumber, or append at the end of the list).
- **Actual**: No command writes or renumbers rules and no instruction says whether to insert mid-list or append.
  Inserting after the anchor shifted up to 12 later rules per document; renumbering 9 to 10 also changes the
  continuation indentation of every wrapped line, and a first scripted attempt flattened nested bullets.
- **Workaround (or Interpretation Chosen)**: A throwaway script inserted the rules and renumbered, shifting only the
  number-width prefix of continuation lines; `devkit rules check` confirmed no citation broke (all cite rule IDs).
- **Suggestion**: Either state in `capability-writing` that a new rule is appended at the end of its list unless the
  blueprint requires a position, or have `devkit rules fix` renumber a numbered rule list and re-indent its
  continuation lines.

## Diagnostic Details

- **Reproduction**: Insert a rule after rule 15 of `CAP-DLV-delivery-workflows`; rules 16-27 renumber and rule 9 to 10
  transitions re-indent.
- **Expected / Actual**: expected a supported step; actual a hand or script edit with a formatting pitfall.
- **Versions**: worktree at the head of this spec.
- **Conditions**: blueprint drafts placed "after" an anchor rule.
- **Workarounds Attempted**: scripted insertion; first attempt broke nested indentation and was reverted, second
  passed `devkit rules check`.
- **Related Assets**: `spec-sync` skill step 1, `capability-writing` (Rule IDs, Planned and Partial Rules).

## Evidence

```text
git diff --stat docs/capabilities/delivery/: CAP-DLV-delivery-workflows.md 33 lines changed for one added rule,
most of them renumbered rule lines.
```

- **Disposition**: dev-docs-guidance-hygiene (`packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/instructions/capability-writing.md`): Rule IDs now says a new rule is appended at the end of its section's numbered list unless the change requires another position; no renumbering command was added; verified by `devkit sync` projection and `devkit rules check`.
