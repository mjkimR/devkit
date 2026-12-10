---
id: FB-superseded-question-closure-unnamed
title: worker-records names no closure for questions a re-plan supersedes
scope: repo
kind: question
category: spec-ambiguity
target: packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec/references/worker-records.md (section 2 Answers)
origin: agent
severity: workaround
recurring: false
status: resolved
created_at: 2026-12-09
---

# [FB-superseded-question-closure-unnamed] worker-records names no closure for questions a re-plan supersedes

## 1. Friction / Question (friction, question)

- **Context**: A Planning turn re-planned a proposal after a changed challenger procedure landed; the Host settled
  one of the previous turn's five questions with the user's answer and directed that the other four be closed as
  superseded by the re-plan, not answered.
- **Expectation**: Section 2 names how a question the Host withdraws or a re-plan supersedes is closed, and who
  records it in `by`.
- **Actual**: Section 2 names `choice: null` only for an answer outside the options and for the Backlog-return
  closure; `by` is `user`, `host` or `policy`, with no case for a withdrawn question.
- **Workaround (or Interpretation Chosen)**: Wrote the four as `choice: null` with the decision "Not answered:
  superseded by the re-plan" and `by: host` (the Host's decision within approved scope) in the same `answer`
  envelope as the user's answer.
- **Suggestion**: Add one line to section 2: a question the Host withdraws or a re-plan supersedes is closed with
  `choice: null`, the reason as its decision and `by: host`, never `by: user`.

## Evidence

```text
envelopes/answer-01.yaml of PROP-host-only-delivery-model: q2 by user; q1, q3, q4, q5 choice null, by host.
worker-records.md section 2: "choice: null for an answer outside the options"; Backlog return closes "choice: null".
```

- **Disposition**: dev-spec-guidance-hygiene (`packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec/references/worker-records.md`): section 2 closes a question a re-plan supersedes with `choice: null`, the reason as the decision and `by: host`; verified by review of the diff.
