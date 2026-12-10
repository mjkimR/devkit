---
id: FB-partial-marker-removal-draft-form
title: Planning gives no form for a change that only removes a [partial] marker
scope: repo
kind: friction
category: spec-ambiguity
target: .devkit/managed/spec/skills/spec/references/planning.md
origin: agent
severity: workaround
recurring: false
status: resolved
created_at: 2026-12-10
---

# [FB-partial-marker-removal-draft-form] Planning gives no form for a change that only removes a [partial] marker

## 1. Friction / Question (friction, question)

- **Context**: A Planning turn whose capability change is only dropping `[partial]` and its Limit sentence from an
  existing rule.
- **Expectation**: `planning.md` step 3 says to write each capability rule the proposal adds or changes as a rule
  draft in `target-docs.md`, a change under a new bold name opening `Replaces **<current name>**.`.
- **Actual**: Following it produced a `Replaces` draft whose text equals the current rule once the marker goes; the
  `challenger` flagged it as malformed (no `[planned]`) and redundant. `capability-writing` covers `[partial]` entry,
  not its removal as a planned change.
- **Workaround (or Interpretation Chosen)**: The blueprint lists the marker removal as a landing edit under
  "Rule changes" with no draft.
- **Suggestion**: State in `planning.md` step 3 (or `capability-writing`) that removing only a `[partial]` marker and
  its Limit sentence is a landing edit named in `target-docs.md`, not a rule draft.

## Evidence

```text
PROP-remark-link-autofix-boundary envelopes/challenger-01.yaml finding 5: the rule draft lacks [planned] and equals
the current rule once the marker and Limit go (capability-writing.md:39-47).
```

## Disposition

- **Disposition**: `capability-writing` (Planned and Partial Rules) now states that a change which only lifts a
  `[partial]` limit writes no planned rule and removes the marker and its limit sentence when it lands.
