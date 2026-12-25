# [RULE-traceability-link] Bidirectional Use Case and Capability Links

## 1. Overview

Use cases and capabilities have an M:N relationship recorded on both sides by exact document ID. A use case
(`docs/behavior/usecases/<area>/UC-<slug>.md`) lists its capabilities in `capabilities`; a capability
(`docs/behavior/capabilities/<area>/CAP-<AREA>-<slug>.md`) lists its use cases in `usecases`. Paths and partial IDs never match.
Both sides are kept so an agent reading either document sees the whole relation without a reverse search.

- **Phase and severity**: `linter`, `error`.
- **What is checked**: use cases and capabilities under `docs/behavior/usecases/` and `docs/behavior/capabilities/` and under the same
  directories of each package registered in `[[tool.docs.namespaces]]` (`docs/packages/<name>/behavior/usecases/`,
  `.../capabilities/`); links may cross packages, since IDs are repository-wide. Materials are not checked.
- **Targeting**: the document missing the reverse link is reported when the run targets it. When it does not (a commit
  that changes only the use case, say), the one-sided link is reported on the document that declares it instead, so a
  change that adds only one side is caught.
- **Status**: a link whose use case or capability has `status: retired` (trimmed, any case) needs no reverse link: it
  is not reported and the fix does not add one. Links between `planned` and `active` documents keep reciprocity.

## 2. Cause of Violation

A use case lists a capability that does not list the use case in `usecases`, or a capability lists a use case that
does not list the capability in `capabilities`:

- On the document missing the reverse link, at line 1 (fixable when the fix applies, section 3): `<ID> is missing the
  reverse <use case|capability> link to <source ID> (<source path>)`.
- On the declaring document, at the link, when the other one is not targeted: `<source ID> links <ID>, but <path>
  does not list <source ID> in <field>`.

Missing targets, duplicate IDs, wrong ID kinds and malformed fields are reported by `RULE-document-reference`.

## 3. Remediation

- **Autofix**: `devkit rules fix` appends the source ID to the target's list, creating the field (as a block list at
  the end of the header) when it is absent and keeping a flow `[...]` or block list in its style. It respects
  `--dry-run`, is idempotent, and never guesses: a link is fixed only when both IDs are declared by exactly one
  document and the field is absent or a list, and only in the documents the run targets. When the run targets only
  the source, name the target document: `devkit rules fix docs/behavior/capabilities/<area>/CAP-<AREA>-<slug>.md`.
- **By hand**: add the source ID to the target's list, or remove the one-sided link when the relation does not hold.
- **Related**: whether a use case and a capability belong together is a judgment the rule cannot make; read the
  `docs:living-spec-writing` instruction (Completed Specs and Traceability) before removing a link or adding one the
  fix cannot.

## 4. Configuration

No settings. Namespaces come from `[[tool.docs.namespaces]]` in `.devkit/config.toml`.

## 5. Exceptions

No inline suppression: a relation either holds on both sides or is removed from both. `[rules] exclude`
removes a file from every rule.

## 6. Example

```yaml
# docs/behavior/usecases/billing/UC-pay-invoice.md
capabilities:
  - CAP-BILLING-invoices
```

```yaml
# docs/behavior/capabilities/billing/CAP-BILLING-invoices.md
usecases:
  - UC-pay-invoice
```
