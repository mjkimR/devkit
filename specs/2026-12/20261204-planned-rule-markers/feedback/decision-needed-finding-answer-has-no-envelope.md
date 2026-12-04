---
id: FB-decision-needed-finding-answer-has-no-envelope
title: An answer to a challenger Decision needed finding that no worker question carried has no answer envelope
scope: repo
kind: friction
category: instruction-conflict
target: devkit workflow envelope answer
origin: agent
severity: workaround
recurring: false
status: resolved
created_at: 2026-12-03
---

# [FB-decision-needed-finding-answer-has-no-envelope] An answer to a challenger Decision needed finding that no worker question carried has no answer envelope

## 1. Friction / Question (friction, question)

- **Context**: A Planning turn left a challenger `Decision needed:` finding open for `plan-accept` and ended with a
  `worker` envelope without questions. The Host brought the user's decision on that finding to the next worker and
  asked it to record the answer per `worker-records` §2 in a commit of its own before folding it.
- **Expectation**: The user's decision is recorded as an `answer` envelope, like an answer to a worker question.
- **Actual**: `devkit workflow envelope answer` accepts only `--answers-to` a `worker` envelope with questions
  (`ENVELOPE_REFERENCE_INVALID`) and question IDs matching `[a-z][a-z0-9-]*`. No form records a decision on a
  finding. `worker-records` §2 says direction that answers no recorded question goes into the documents and the next
  worker summary, while `planning.md` step 2 speaks of an answer settling a `Decision needed:` finding.
- **Workaround (or Interpretation Chosen)**: The fold commit carries the decision into the documents, and the
  `reverify` envelope that resolves the finding names the user's decision in its summary; the worker summary repeats
  it.
- **Suggestion**: State in `planning.md` step 2 that a decision on a finding is recorded by the resolving `reverify`
  envelope's summary and the worker summary, or tell Planning to raise each `Decision needed:` finding as a worker
  question so the answer envelope can carry it.

## Resolution

- **Disposition**: SPEC-planning-citation-guidance: Planning step 2 records a Decision needed finding settled without a worker question in the reverify and worker summaries, with no answer envelope; a bundle guidance test verifies it.
