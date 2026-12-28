# [RULE-knowledge-reference-change] Keep knowledge citations resolvable

## 1. Overview

This linter reports an error when a selected declaration change breaks a current citation in an untouched file.
It checks indexed documents, background files and configured quick references.
It also checks material IDs used as evidence in knowledge documents.
Moving a document while keeping its citations resolvable passes.

## 2. Cause of Violation

`Removing <address> breaks the citation at <path>:<line>` identifies the source that still cites the old
document ID, alias or glossary key. The finding points to the original declaration, even for a deleted file.

## 3. Remediation

Restore the declaration or update the citation in the same change.
For promotion, follow the knowledge guidance in `docs:living-spec-writing`.
Run `devkit rules check --staged` after staging the repair.
There is no automatic fix.

## 4. Configuration

This rule has no settings. It uses `quick_references` from `[rules.settings.RULE-document-reference]`,
including path overrides.

## 5. Exceptions

History and free-form material prose stay exempt.
`[rules] exclude` removes a path from consideration.
The rule skips unavailable change evidence.
Run `devkit rules check` to check citations at their sources independently of the change.
