---
id: FB-unaffected-architecture-line-needs-recovery-turn
title: A blueprint's unaffected-architecture claim can miss a line, and a denied docs/architecture/ path then costs a recovery turn
scope: repo
kind: friction
category: other
target: the spec skill's references/planning.md (target-docs Unaffected assessment) and spec-delegate references/payload.md (Development write scope)
origin: agent
severity: workaround
recurring: false
status: resolved
created_at: 2026-12-08
---

# [FB-unaffected-architecture-line-needs-recovery-turn] A blueprint's unaffected-architecture claim can miss a line, and a denied docs/architecture/ path then costs a recovery turn

This is a Planning-to-Development handoff gap, not a code defect.

## 1. Friction / Question (friction, question)

- **Context**: Development reconciled a per-skill context switch. The accepted blueprint listed
  `ARCH-08-2-resource-taxonomy` as unaffected, citing only its deferral line and its source-file line, and the
  Development payload denied `docs/architecture/` as protected.
- **Expectation**: An architecture document the blueprint calls unaffected needs no edit, so denying the protected
  tree costs nothing.
- **Actual**: The reconcile-reviewer found another unconditional MUST in the same document (the `package-constitution`
  consumption line) that the change made stale. The worker could not write it, stopped on a problem, and the Host
  granted the exact path in a recovery turn.
- **Workaround (or Interpretation Chosen)**: Recorded the needed edit as a worker problem; the recovery turn made the
  one-sentence edit under a Host-granted Tier A path.
- **Suggestion**: When a blueprint names an architecture document as unaffected, have Planning check every normative
  line of it that mentions the changed mechanism (a search for the mechanism's terms), not only the line it cites;
  or let the Development payload pre-grant exact reconcile-only lines of architecture documents the blueprint cites.

## Evidence

```text
target-docs.md Unaffected: "ARCH-08-2-resource-taxonomy: it names the injected skill prerequisite and defers its
scope to CAP-DIST-context-and-playbooks section 2 ... its 'Bundle source files MUST NOT receive the prerequisite'
line still holds."
reconcile-check-01 P2: ARCH-08-2-resource-taxonomy package-constitution Consumption line: "the agent MUST run
uv run devkit get-context <bundle>" before the first skill, with no exception.
worker-01: problem recorded; resolution-01 after the Host-granted edit.
```

- **Disposition**: dev-spec-guidance-hygiene (`packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec/references/planning.md`): Planning step 3 backs each claim that architecture is unaffected, in the assessment or in `target-docs.md`, with a search for the changed mechanism's terms across `docs/architecture/` and a check of every normative line it finds; the payload pre-grant alternative was not taken; verified by review of the diff.
