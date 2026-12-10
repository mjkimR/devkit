---
id: FB-builder-role-example-after-kernel-recast
title: Subagent-type guidance still cites the removed adaptive-dev builder role
scope: repo
kind: change-request
category: docs-mismatch
target: packages/devkit/src/devkit_agt/bundles/authoring/bundle/playbooks/skill-authoring/references/roles.md
origin: agent
severity: noise
recurring: false
status: resolved
created_at: 2026-12-10
---

# [FB-builder-role-example-after-kernel-recast] Subagent-type guidance still cites the removed adaptive-dev builder role

## 2. Suggestion / Change Request (suggestion, change-request)

- **Current Procedure**: The authoring bundle's `skill-authoring` roles reference and `CAP-HARN-agent-guidance`
  illustrate "a child that holds commit authority or worktree ownership" with "adaptive-dev's builder role", and the
  authoring bundle test asserts the word `builder`. `SPEC-adaptive-orchestration-kernel` removed that skill-local role;
  kernel roles now run on the docs bundle's generic subagents.
- **Proposed Procedure**: Replace the example in the reference, its test and the capability together (for instance a
  domain role that runs on its own subagent), or drop the example.
- **Expected Benefit**: Authors following the example find an existing role.
- **Cost & Risk**: Low; one example sentence in two documents and one test assertion.
- **Attempted**: Not changed: the asset belongs to another bundle, outside the spec unit's write scope; the reconcile
  record waives it with this follow-up.

## Diagnostic Details

- **Reproduction**: Read the cited lines below.
- **Expected / Actual**: Expected an existing role as the example; the cited role file was deleted.
- **Versions**: Branch `dev-adaptive-orchestration-kernel`.
- **Conditions**: After the adaptive-dev kernel recast.
- **Workarounds Attempted**: not attempted.
- **Related Assets**: `CAP-HARN-agent-guidance`, `packages/devkit/tests/integration/bundles/authoring/test_bundle.py`.

## Evidence

```text
skill-authoring/references/roles.md:21  "such as adaptive-dev's builder role"
CAP-HARN-agent-guidance.md:201         "such as adaptive-dev's builder role"
authoring test_bundle.py:85             assert_rule(text, "commit authority or worktree ownership", "builder", ...)
```

## Disposition

- **Disposition**: Resolved directly by `SPEC-adaptive-kernel-followups`. The authoring bundle's
  `skill-authoring/references/roles.md` and `CAP-HARN-agent-guidance` name adaptive-dev's implementer role on the
  `implementer` subagent as the child that holds commit authority; the authoring bundle test asserts that example and
  the absence of `builder`.
- **Verification**: `test_skill_local_roles_default_to_role_worker` fails before and passes after the change
  (`envelopes/red-01.yaml`, `envelopes/green-01.yaml` of that spec) and its code review (`envelopes/review-01.yaml`).
