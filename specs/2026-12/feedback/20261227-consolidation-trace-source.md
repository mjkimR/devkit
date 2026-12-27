---
id: FB-consolidation-trace-source
title: Consolidation source IDs can become extra outcome trace targets
scope: repo
kind: friction
category: instruction-conflict
target: packages/devkit-development/src/devkit_spec/bundles/development/bundle/playbooks/adr-consolidation/SKILL.md
origin: agent
severity: workaround
recurring: false
status: resolved
created_at: 2026-12-27
---

# [FB-consolidation-trace-source] Consolidation source IDs can become extra outcome trace targets

## 1. Friction / Question (friction, question)

- **Context**: Step 2 of the consolidation playbook asks for a parenthesized source at the end of each clause.
- **Expectation**: A rule after the arrow remains the only restatement target of a single-rule clause.
- **Actual**: Putting the member ID last adds an ADR target and can append an open parenthesis to a section.
- **Workaround**: Put the source at the end of the prose before the arrow. Leave the trace at the end of the item.
- **Suggestion**: Give a traced and an untraced example in the playbook and check their parsed targets.
  This preserves attribution without changing the parser or existing contracts.

## Diagnostic Details

- **Reproduction**: Call `outcome_traces` on a Decision Outcome list item in the form shown below.
- **Expected / Actual**: One capability target expected. Two targets returned.
- **Versions**: Repository revision `b209652a8`.
- **Conditions**: A consolidated clause includes a trace and a member ID.
- **Workarounds Attempted**: Moving the member ID before the arrow preserved the capability target alone.
- **Related Assets**: `CAP-DOCS-document-model#outcome-traces` and the decision-writing instruction.

## Evidence

```text
- The limit is optional. → `CAP-GOV-evaluation-lifecycle` §5 (ADR-consolidated-record-budgets)
Targets: CAP-GOV-evaluation-lifecycle with section "§5 (" and ADR-consolidated-record-budgets with section ")".
```

- **Disposition**: In `packages/devkit-development/src/devkit_spec/bundles/development/bundle/playbooks/adr-consolidation/SKILL.md`, placed the source before the arrow. Running `outcome_traces` on the two examples returned only the intended rule for the traced clause and no targets for the other. A section trace retained `§5` exactly.
