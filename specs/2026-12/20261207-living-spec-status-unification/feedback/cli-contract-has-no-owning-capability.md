---
id: FB-cli-contract-has-no-owning-capability
title: RULE-cli-contract has no owning capability for its behavior rules
scope: repo
kind: suggestion
category: missing-capability
target: packages/devkit/src/devkit_agt/features/rules/services/builtins/cli_contract/
origin: agent
severity: noise
recurring: false
status: dismissed
created_at: 2026-12-07
---

# [FB-cli-contract-has-no-owning-capability] RULE-cli-contract has no owning capability for its behavior rules

## 2. Suggestion / Change Request (suggestion, change-request)

- **Current Procedure**: A change to what `RULE-cli-contract` checks (here: skipping documents whose frontmatter
  `status` is `planned` or `retired`) has no capability rule to write as a planned rule; Planning can only describe it
  in `target-docs.md` for `docs/development/reference/rules.md` and the rule's `guide.md`.
- **Proposed Procedure**: Give the builtin rule a numbered-rule section in an owner capability (the governance or
  harness area that owns builtin rules), so its behavior gets rule IDs, planned rules and contract evidence like
  the `devkit-docs` rules in `CAP-GOV-spec-rules`.
- **Expected Benefit**: Behavior changes to the rule become reviewable planned rules and testable rule IDs instead
  of reference-table prose.
- **Cost & Risk**: One capability section; choosing the owner area may need a decision on where builtin harness
  rules are specified.
- **Attempted**: Hypothesis; observed while planning `SPEC-living-spec-status-unification`.

## Diagnostic Details

- **Reproduction**: `rg -l "cli_contract|unchecked_commands" docs/capabilities` finds no capability defining the
  rule's checks; `CAP-DLV-release-handbook` and `CAP-GOV-evaluation-lifecycle` only mention it.
- **Expected / Actual**: Expected an owner capability as for other rules; actual contract is a row in
  `docs/development/reference/rules.md` and the rule's `guide.md`.
- **Versions**: worktree HEAD of the Planning branch, base 6862c59bb.
- **Conditions**: not applicable.
- **Workarounds Attempted**: the change is described in the proposal's `target-docs.md`.
- **Related Assets**: `RULE-cli-contract`, `docs/development/reference/rules.md`, `CAP-GOV-spec-rules`.

## Evidence

```text
docs/development/reference/rules.md:223 | `RULE-cli-contract` | `rules.cli_contract` | linter, error | ... | guide.md |
rg "unchecked_commands|builtins/cli_contract" docs/capabilities -> no capability defines the rule's checks
```

- **Disposition**: feedback-hygiene session (dev-feedback-hygiene-fixes): improvement without a demonstrated defect; the rule guide serves as its contract and the `target-docs.md` workaround works. New evidence would be a defect or review gap caused by the missing rule IDs.
