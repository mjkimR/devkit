---
id: FB-accept-plan-guidance-omits-effort
title: Composed acceptance guidance omits the --effort that accept_and_handoff requires
scope: repo
kind: friction
category: instruction-conflict
target: packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec-review-proposal/SKILL.md.jinja
origin: agent
severity: noise
recurring: false
status: resolved
created_at: 2026-12-07
---

# [FB-accept-plan-guidance-omits-effort] Composed acceptance guidance omits the --effort that accept_and_handoff requires

## 1. Friction / Question (friction, question)

- **Context**: Accepting a reviewed proposal with handoff in `local-orchestrated` mode, after the user approved
  acceptance with handoff at medium effort.
- **Expectation**: `spec-review-proposal` step 4 and `spec-orchestrate` step 4 give the command as
  `devkit spec proposal accept-plan <slug> --by user|policy --mode accept_only|accept_and_handoff`.
- **Actual**: run as written with `--mode accept_and_handoff`, the command refused with
  `SPEC_PROPOSAL_APPROVAL_REPLY_INVALID` ("choose low, medium or high Development effort"); it needs `--effort`.
- **Workaround (or Interpretation Chosen)**: reran with `--effort medium`; the refusal wrote nothing.
- **Suggestion**: write `--mode accept_only|accept_and_handoff [--effort low|medium|high]` (effort required with
  `accept_and_handoff`) in both skills and in `spec-next` `workflow-signals.md`.

## Evidence

```text
$ uv run devkit spec proposal accept-plan parallel-review-fanout --by user --mode accept_and_handoff
[ERROR]  (SPEC_PROPOSAL_APPROVAL_REPLY_INVALID) choose low, medium or high Development effort
[TARGET] --effort
Same command form in spec-review-proposal SKILL.md.jinja step 4, spec-orchestrate SKILL.md.jinja step 4 and
spec-next references/workflow-signals.md.
```

- **Disposition**: session dev-feedback-guidance-fixes (spec-review-proposal and spec-orchestrate skills, git-operator operations, spec-next workflow signals): the composed acceptance command now shows `[--effort low|medium|high]` and states it is required with `accept_and_handoff`; verified by `devkit sync` projection and the bundle guidance tests.
