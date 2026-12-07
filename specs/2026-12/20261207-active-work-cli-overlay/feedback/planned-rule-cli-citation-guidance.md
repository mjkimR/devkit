---
id: FB-planned-rule-cli-citation-guidance
title: Planned-rule guidance does not say how to cite a CLI option that does not exist yet
scope: repo
kind: suggestion
category: missing-capability
target: packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/instructions/capability-writing.md
origin: agent
severity: noise
recurring: false
status: dismissed
created_at: 2026-12-07
---

# [FB-planned-rule-cli-citation-guidance] Planned-rule guidance does not say how to cite a CLI option that does not exist yet

## 2. Suggestion / Change Request (suggestion, change-request)

- **Current Procedure**: `capability-writing` (Planned, Partial and Review Rules) tells a Planning writer to cite
  only documents that exist in a planned rule, but says nothing about CLI citations. A planned rule that writes its
  future option as inline code starting with `devkit` fails `RULE-cli-contract` (error), whose guide alone says to
  describe a planned command in prose.
- **Proposed Procedure**: add one bullet to the planned-rule list in `capability-writing`: a command or option the
  planned rule introduces is written in prose or without the leading `devkit` (for example "`list` given the option
  `--active-work`"), never as a `devkit ...` code span, until it exists.
- **Expected Benefit**: one fewer failing rules check and rewrite per Planning turn that plans a CLI change.
- **Cost & Risk**: one line in a bundle instruction; no behavior change.
- **Attempted**: in this session the planned rule `CAP-DOCS-document-lookup#active-work-providers` first cited the
  new option as a full `devkit docs list` invocation and was rewritten after the check.

## Evidence

```text
[VIOLATION: RULE-cli-contract severity=error file=docs/capabilities/documents/CAP-DOCS-document-lookup.md
 message="Unknown option --active-work of 'devkit docs list' in `devkit docs list --active-work`"]
cli_contract guide: "A planned, rejected or removed command is not an invocation: describe it in prose ...
 rather than as inline code starting with `devkit`."
```

- **Disposition**: feedback-hygiene session (dev-feedback-hygiene-fixes): obsolete; rule drafts now live in `target-docs.md` under `docs/proposals/**`, which `RULE-cli-contract` excludes here, and its guide already says to describe planned commands in prose. New evidence would be a Doc-first `[planned]` rule failing `RULE-cli-contract` on a future option.
