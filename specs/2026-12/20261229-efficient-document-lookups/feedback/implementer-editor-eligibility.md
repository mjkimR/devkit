---
id: FB-implementer-editor-eligibility
title: Check sibling worktree editor access before choosing parallel implementation
scope: repo
kind: suggestion
category: missing-capability
target: spec-delegate references/payload.md implementer briefing
origin: agent
severity: workaround
recurring: false
status: dismissed
created_at: 2026-12-29
---

# [FB-implementer-editor-eligibility] Check sibling worktree editor access before choosing parallel implementation

## 2. Suggestion

- **Current Procedure**. The implementer brief requires a file editor for sibling worktree
  writes. The host exposes command-specific escalations but the file editor schema has no
  permission request field. The worker used a sequential checklist and parallel read-only reviews.
- **Proposed Procedure**. Add an example to the host guidance for choosing a sequential checklist
  before dispatch when the sibling is outside writable roots and the editor exposes no approval route.
- **Expected Benefit**. A worker can choose a supported path immediately and retain independent review.
- **Cost & Risk**. An editor can offer implicit prompts. Keep the example conditional on actual host
  capabilities and avoid treating a missing parameter as proof of denial.
- **Attempted**. Used the approved sequential route. No editor write was attempted or rejected.

## Diagnostic Details

- **Reproduction**. Compare the implementer row with the editor and command tool signatures
  before authoring a wave graph for a sibling checkout.
- **Expected / Actual**. A worker needs a way to request permission for each outside write.
  The editor exposed only a patch input, while the shell exposed a per-operation permission field.
- **Versions**. Devkit checkout `1d9d1696f31cf92274b6e74f058fe910872c366a`.
- **Conditions**. Codex workspace-write with a sibling checkout outside the listed writable roots.
- **Workarounds Attempted**. Approved worker commands succeeded. Reviewers received read-only assignments.
- **Related Assets**. The implementer row of the spec-delegate payload and the host approvals
  section of the spec worker records. The dismissed entry for native worker command approvals
  in `FB-consolidated-worktree-dismissed` covers persistent access. This suggestion only concerns
  choosing a route with the tools already present.

## Evidence

The visible file editor accepted a patch string. The command tool exposed
`sandbox_permissions` and `justification`. The implementer brief requires a file editor
and excludes shell edits. The host confirmed sequential execution for this combination.

- **Disposition**: Dismissed. The existing Host approvals and sequential checklist guidance covered this run.
  The editor signature alone cannot establish whether a prompt would appear. Revisit with a documented
  editor refusal or an actual blocked assignment attributable to the briefing instructions.
