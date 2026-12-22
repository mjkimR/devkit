---
id: FB-implementer-sibling-edit-approval
title: Clarify file edits in sibling worktrees for implementer leaves
scope: repo
kind: friction
category: instruction-conflict
target: packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/roles/implementer.md
origin: agent
severity: noise
recurring: false
status: resolved
created_at: 2026-12-22
---

# [FB-implementer-sibling-edit-approval] Clarify file edits in sibling worktrees for implementer leaves

## 1. Friction

- **Context**. An implementer needed to edit its assigned files in a sibling worktree.
- **Expectation**. A permitted editor and the host approval needed for each write would be clear.
- **Actual**. The dispatch requested explicit shell approval for edits. The role restricts the shell
  to read-only checks. One leaf stopped before editing and other leaves requested clarification.
- **Workaround**. The corrected assignment used the file editor with absolute paths.
- **Suggestion**. Include a sibling-worktree editing example in the implementer payload guide.
  Keep the read-only shell boundary and the host approval requirement explicit.

## Diagnostic Details

- **Reproduction**. Compare a brief requiring a shell command for each edit with implementer step 4.
- **Expected / Actual**. One dispatch was expected. The CLI leaf required a corrected brief.
- **Versions**. Development revision 01f504300 on Codex.
- **Conditions**. Emulated host isolation and a linked checkout outside the initial writable root.
- **Workarounds Attempted**. Absolute-path edits succeeded within the four-file assignment.
- **Related Assets**. The implementer role and spec-delegate payload reference.

## Evidence

The initial return reported no edits and requested a compatible editor. The follow-up returned the
four assigned paths and 13 passing E2E tests. The combined tree matched the declared union of paths.

## Disposition

Resolved by `SPEC-close-sweep-follow-ups`. The implementer role and the payload guide name the file editor with absolute paths, also
for a sibling worktree, and keep the shell read-only. Host approval applies to the editor write.
