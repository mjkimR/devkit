---
id: FB-draft-rule-citation-flagged-in-target-docs
title: Planning guidance cites draft rules by rule ID, but RULE-document-reference rejects that ID in target-docs.md
scope: repo
kind: friction
category: instruction-conflict
target: packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec/references/planning.md
origin: agent
severity: workaround
recurring: false
status: resolved
created_at: 2026-12-07
---

# [FB-draft-rule-citation-flagged-in-target-docs] Planning guidance cites draft rules by rule ID, but RULE-document-reference rejects that ID in target-docs.md

## 1. Friction / Question (friction, question)

- **Context**: A Planning turn wrote rule drafts in `target-docs.md`. One drafted rule referred to another rule drafted in the same file, by rule ID.
- **Expectation**: The planning reference says: "Cite another rule by its rule ID (`<CAP ID>#<slug>`, a draft's slug from its bold name), never by its number." By that guidance, a code-span citation of a draft's slug is the intended form.
- **Actual**: `devkit rules check` reported an error at the citation: `RULE-document-reference` "CAP-DOCS-document-model declares no rule archive-placement". The draft rule does not exist in the capability until Development writes it.
- **Workaround (or Interpretation Chosen)**: The citation now names the draft by its bold name ("the **Archive placement** rule drafted above for `CAP-DOCS-document-model`"). PADR traces that write the slug as plain text outside a code-span ID are not reported.
- **Suggestion**: Pick one of two fixes. (a) The planning reference says how to cite a draft inside the blueprint: by bold name, or as plain text that is not an ID. (b) `RULE-document-reference` accepts a `<CAP ID>#<slug>` in a proposal's `target-docs.md` when the same file drafts that bold name under the capability's heading.

## Diagnostic Details

- **Reproduction**: In a proposal's `target-docs.md`, draft `1. **Archive placement**: ...` under `## CAP-DOCS-document-model`. Cite `` `CAP-DOCS-document-model#archive-placement` `` in another draft. Run `uv run devkit rules check <dir>/target-docs.md`.
- **Expected / Actual**: Expected no error for a draft cited as the guidance directs. Actual: one error-severity violation.
- **Versions**: Planning branch HEAD 28154dbe8 (base d05e3d38a).
- **Conditions**: The cited slug exists only as a draft in the same blueprint.
- **Workarounds Attempted**: Rewording to the bold name cleared the violation.
- **Related Assets**: `RULE-document-reference`, the `spec` skill `references/planning.md` step 3, `capability-writing` (Rule IDs).

## Evidence

```text
planning.md step 3: "Cite another rule by its rule ID (`<CAP ID>#<slug>`, a draft's slug from its bold name), never by its number"
[VIOLATION: RULE-document-reference severity=error file=docs/proposals/PROP-unified-docs-root-archive/target-docs.md line=64 message="CAP-DOCS-document-model declares no rule archive-placement"]
```
- **Disposition**: session dev-feedback-archive-followups (`spec` skill `references/planning.md` step 3), option (a): a rule drafted in the same `target-docs.md` is cited by its bold name and owner document, since its slug is no ID until Development writes it; verified by `devkit sync` projection, `devkit rules check --phase hygiene` on the reference and `just test-affected` (2053 passed).
