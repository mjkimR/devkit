# [RULE-document-summary] English Document Summary

## 1. Overview

`summary` is one or two English sentences in a document's frontmatter saying what the document defines. It is the
main signal of `devkit docs search`: the embedding model reads a document's ID and summary, while the title and the
body, in any language, are ranked lexically only. A short English summary lets English queries find documents written
in another language.

- **Phase and severity**: `linter`, `error`.
- **What is checked**: the targeted documents, Markdown files under `docs/` and `specs/` whose frontmatter `id` (or
  `reconcile_id`) is a well-formed document ID. A summary is required on capabilities (`CAP-`), invariant documents (`INV-`), use cases (`UC-`),
  UX documents (`UX-`), decisions (`ADR-`), architecture documents (`ARCH-`), milestones (`MS-`), design (`DESIGN-`),
  domain (`DOMAIN-`) and operations (`OPS-`) documents, including `retired` ones, knowledge (`KN-`), `proposal.md` and formal `spec.md`.
  Knowledge requires a summary even with a skeleton marker or in a package named `materials`.
  The reserved knowledge topic `materials` gets a path finding only.
  Only a valid Adaptive workspace may omit its spec summary. Search then embeds the ID alone.
  Check every supplied summary, including an Adaptive one. `RULE-spec-format` also requires a design, domain or
  operations summary to be double-quoted.
- **What is not**: materials (`docs/reference/materials/`, any `/materials/` directory), which are free-form; `README.md`,
  templates (`*-template.md`, `*_template.md`) and symbolic links, which are not documents. A file still carrying the
  skeleton marker `<!-- devkit:skeleton -->` (a spec just created) needs no summary until it is written.
- Check completed specs, valid returned Adaptive attempts and `done` or `dropped` milestones only when explicitly
  targeted. Feedback in a spec bundle stays current.

## 2. Cause of Violation

Reported at the `summary` line, or line 1 when the key is missing:

- A required summary is missing: `<ID> has no summary`.
- The value is not a non-empty string: `summary must be a non-empty string`.
- It contains a letter outside the Latin script (Hangul, kana, Cyrillic, ...): `summary must be English; it contains
  <letters>` (the first five such letters). Digits, punctuation and symbols are fine.
- It is longer than `max_length` characters, surrounding whitespace not counted: `summary has <n> characters; keep it
  to one or two sentences (<max> at most)`. A summary is not a description section.

## 3. Remediation

Not fixable: a summary is written, never generated. Write `summary:` in the frontmatter, one or two English sentences
saying what the document defines. For knowledge, keep all metadata in English and put translations in the body.
Other kinds allow titles and bodies in any language.

- State the subject and its boundary for a reader who has never seen the document. Skip status, history and
  boilerplate ("This document describes ...").
- Rewrite the summary whenever the document's contract changes.
- Write it as a double-quoted YAML string (`summary: "..."`): an unquoted value containing `: ` or starting with a
  backtick breaks the frontmatter, and the document drops out of the index.

## 4. Configuration

| Setting | Type | Default | Meaning |
| --- | --- | --- | --- |
| `max_length` | positive integer | `300` | Characters allowed in a summary. |

```toml
[rules.settings.RULE-document-summary]
max_length = 300
```

## 5. Exceptions

No inline suppression. In a repository whose documents have no summaries yet, run the rule in the hygiene
phase while they are written, then remove the override:

```toml
[rules.phase_overrides]
RULE-document-summary = "hygiene"   # remove once `devkit rules check --phase hygiene` reports none
```

## 6. Example

```yaml
---
id: CAP-CORE-search
title: 문서 검색            # any language
summary: "Ranks documents for a query by meaning, pinning exact IDs and narrowing by kind and namespace."
status: active
---
```
