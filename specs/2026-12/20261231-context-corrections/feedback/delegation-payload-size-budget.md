---
id: FB-delegation-payload-size-budget
title: Separate conditional role instructions from the shared delegation payload
scope: repo
kind: suggestion
category: other
target: packages/devkit-development/src/devkit_spec/bundles/development/bundle/skills/spec-delegate/references/payload.md
origin: agent
severity: noise
recurring: false
status: open
created_at: 2026-12-31
---

# [FB-delegation-payload-size-budget] Separate conditional role instructions from the shared delegation payload

## 2. Suggestion / Change Request

- **Current Procedure**. Role-specific requirements share a reference with common handoff fields. A small change to
  the common reminder exceeded the size guidance and required repeated condensation.
- **Proposed Procedure**. Move conditional worker examples to a linked reference with an explicit read trigger.
  Keep shared constraints and the role dispatch table together.
- **Expected Benefit**. Leave room for changes and spare reviewers the examples used only by workers.
- **Cost & Risk**. Update link and installed guidance tests and verify each worker can still reach all required fields.
- **Attempted**. Condensing the reminder succeeded. Separating the examples remains untested.

## Evidence

```text
The original payload was 12,248 bytes. After adding the shared route, the hygiene check reported
12,506 bytes against 12,288. Condensing it brought the reference to 12,286 bytes.
```
