---
id: FB-effort-session-high-hand-over-undefined
title: effort.md says a session task's review loop reports a hand-over without defining it
scope: repo
kind: change-request
category: spec-ambiguity
target: packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec/references/effort.md.jinja
origin: agent
severity: noise
recurring: false
status: resolved
created_at: 2026-12-11
---

# [FB-effort-session-high-hand-over-undefined] effort.md says a session task's review loop reports a hand-over without defining it

## 2. Suggestion / Change Request (suggestion, change-request)

- **Current Procedure**: For `high` on a `session` task the user keeps at `session`, effort.md says the work runs at `high` and its review loop reports a hand-over in the conversation.
- **Proposed Procedure**: State what the hand-over contains (for example the open findings, the depth advice the user declined and what remains unverified) and when it is reported (after the review loop ends, before the final response), or drop the phrase if the final session report already covers it.
- **Expected Benefit**: A Host running a high-effort session task knows what to emit and when, instead of guessing.
- **Cost & Risk**: Small text change; a guidance test may pin the current sentence.
- **Attempted**: Hypothesis; text read only.

## Diagnostic Details

- **Reproduction**: Read effort.md.jinja line 14.
- **Expected / Actual**: Expected a defined content and moment; actual neither is stated anywhere in the reference.
- **Versions**: revision 6c0ba69e7 (main).
- **Conditions**: In-repository spec/catalog bundle sources at the revision; observed by an independent skill-polish critique.
- **Workarounds Attempted**: Not attempted.
- **Related Assets**: skills/spec/references/effort.md.jinja; skills/spec/references/review-loop.md.

## Evidence

```text
effort.md.jinja:14: "If the user keeps `session`, the work runs at `high` and its review loop reports a hand-over in the conversation."
```

- **Disposition**: session (spec `references/effort.md.jinja`, `workflows/sdd-session-feature.md`): the undefined hand-over is replaced by a reference to the Session column of section 4 "Bounded recovery" in `references/review-loop.md`, which states what is reported and that the change is not integrated; verified by the spec bundle tests (`test_effort_procedure.py`) and `just test-affected`.
