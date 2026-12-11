---
id: FB-orchestrate-handoff-owner-ambiguous
title: spec-orchestrate names both the Host and git-operator as the handoff runner
scope: repo
kind: change-request
category: instruction-conflict
target: packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec-orchestrate/SKILL.md
origin: agent
severity: noise
recurring: false
status: resolved
created_at: 2026-12-11
---

# [FB-orchestrate-handoff-owner-ambiguous] spec-orchestrate names both the Host and git-operator as the handoff runner

## 2. Suggestion / Change Request (suggestion, change-request)

- **Current Procedure**: SKILL.md step 4 has the Host run spec-review-proposal's acceptance, landing and handoff steps itself, while references/git-operator-operations.md defines a `handoff` operation and git-operator-dispatch.md accepts `handoff` results.
- **Proposed Procedure**: Choose one owner: either the Host runs the handoff (remove the `handoff` operation and its dispatch handling) or step 4 delegates the handoff to git-operator (say so in step 4).
- **Expected Benefit**: No guess at a step that creates the Development worktree and Unit.
- **Cost & Risk**: Removing the operation may break a caller or test that uses it; delegating changes the authority path for proposal-handoff.
- **Attempted**: Hypothesis.

## Diagnostic Details

- **Reproduction**: Read SKILL.md step 4 and the two references.
- **Expected / Actual**: Expected one runner for the handoff; actual two.
- **Versions**: revision 6c0ba69e7 (main).
- **Conditions**: In-repository spec/catalog bundle sources at the revision; observed by an independent skill-polish critique.
- **Workarounds Attempted**: Not attempted.
- **Related Assets**: skills/spec-orchestrate/SKILL.md; references/git-operator-operations.md; references/git-operator-dispatch.md.

## Evidence

```text
SKILL.md:27: "you run its acceptance, landing and handoff steps yourself."
git-operator-operations.md:9: | `handoff` | ... Run `uv run devkit spec proposal handoff <slug> --effort <level>` ...
git-operator-dispatch.md:25: "Before starting a worker on a `prepare-worktree` or `handoff` result, ..."
```
- **Disposition**: session (`spec-orchestrate` `SKILL.md` step 4, `spec-review-proposal` `SKILL.md` step 6): the `git-operator` `handoff` operation stays delegated execution; in `orchestrated` mode the Host runs acceptance and landing itself and, once the landed head passes and `proposal-handoff` authority is current, dispatches the handoff as one `handoff` job and verifies the result before starting the Development worker; in `direct` mode the Host runs the handoff command itself; verified by the spec bundle tests and `just test-affected`.
