---
id: MS-oss-agent-dispatch
title: Reduce agent dispatch maintenance with open-source tools
summary: "Use upstream tools for delegated development and independent multi-model reviews wherever evidence shows they preserve devkit's delivery and workspace guarantees. Identify what devkit still needs to maintain and why."
status: planned
created_at: 2026-12-12
depends_on: []
---

# [MS-oss-agent-dispatch] Reduce agent dispatch maintenance with open-source tools

## Goal

Reduce the work of keeping agent execution compatible with provider changes. Prefer upstream defaults,
configuration and official skills. Add brief devkit guidance only where the workflow needs it.
The Host keeps responsibility for role instructions, workspace boundaries, review evidence, approvals and
verification. This advances delivery workflow orchestration and task worktrees in `ARCH-01-introduction-and-goals`
§1 and preserves strict layering and platform compatibility in §3.

## Exit condition

- Reproducible evidence shows which development tasks a lead can delegate to the selected model and resume safely.
  The evidence identifies any gap against `CAP-DLV-codex-dispatch` that requires keeping the existing path.
- For independent UI critiques, the evidence shows whether each requested model reviewed the same screen in
  parallel. The Host can distinguish individual findings, disagreement and missing results.
- For each use case, maintainers can identify which execution responsibilities moved upstream and the concrete
  reason for each responsibility retained in devkit. Where no candidate preserves the required guarantees,
  the evidence explains why the existing workflow remains in place.

## Non-goals

- **Scope Excluded**: Building a devkit router, model registry or agent scheduler, or requiring an external daemon.
- **Scope Excluded**: Rebuilding the delivery workflows, silently changing native delegation or requiring retirement
  of `devkit-dispatch`.

## Completion review

Decomposition: pending
Direct proposal work: pending
