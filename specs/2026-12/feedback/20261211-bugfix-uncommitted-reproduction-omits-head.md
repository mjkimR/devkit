---
id: FB-bugfix-uncommitted-reproduction-omits-head
title: bugfix.md lets an uncommitted reproduction omit --head, weakening reproduction-before-fix
scope: repo
kind: change-request
category: instruction-conflict
target: packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec-specify/references/bugfix.md
origin: agent
severity: noise
recurring: false
status: resolved
created_at: 2026-12-11
---

# [FB-bugfix-uncommitted-reproduction-omits-head] bugfix.md lets an uncommitted reproduction omit --head, weakening reproduction-before-fix

## 2. Suggestion / Change Request (suggestion, change-request)

- **Current Procedure**: bugfix.md records Red evidence with `--head $(git rev-parse HEAD)`, but allows a reproduction on uncommitted work to omit `--head` and declare it with `--assume`.
- **Proposed Procedure**: Require the reproduction test to be committed before Red evidence is recorded, so the evidence names the commit that precedes the fix; drop or narrow the uncommitted exception.
- **Expected Benefit**: The rule to commit the reproduction test before its fix becomes checkable from history.
- **Cost & Risk**: A run that cannot commit (sandbox, denied commit) loses its fallback; it would need to stop and report instead.
- **Attempted**: Hypothesis.

## Diagnostic Details

- **Reproduction**: Read bugfix.md lines 28-33.
- **Expected / Actual**: Expected evidence tied to a committed reproduction; actual an allowed uncommitted path.
- **Versions**: revision 6c0ba69e7 (main).
- **Conditions**: In-repository spec/catalog bundle sources at the revision; observed by an independent skill-polish critique.
- **Workarounds Attempted**: Not attempted.
- **Related Assets**: skills/spec-specify/references/bugfix.md; workflows/sdd-spec-bugfix.md.

## Evidence

```text
bugfix.md:28: --base <ref> --head $(git rev-parse HEAD)
bugfix.md:33: "If the reproduction ran on uncommitted work, omit `--head` and say so with `--assume`."
```

- **Disposition**: session (spec-specify `references/bugfix.md`): the reproduction test is committed before the fix and Red evidence names `--head`; `--head` is omitted, with the refusal stated in `--assume`, only when that commit is refused, matching the Evidence contract of `sdd-spec-bugfix`; verified by the spec bundle tests and `just test-affected`.
