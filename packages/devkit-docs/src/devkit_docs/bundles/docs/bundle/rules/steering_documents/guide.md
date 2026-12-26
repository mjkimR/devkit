# [RULE-steering-documents] Background Files

## 1. Overview

`docs/reference/background/` holds project-wide background such as a glossary or style guide.
Use one Markdown file per topic. Keep contracts and evidence separate. For example, behavior goes in capabilities and evidence in materials.
`devkit get-context docs` lists each topic's `title` and `summary`. Read the body before a decision its summary covers.

This rule excludes project Steering in `docs/direction/steering/`. Before framing design options,
read every active Markdown file directly there in full, including `README.md` and topics without a header.

- **Phase and severity**: `linter`, `error`.
- **What is checked**: the files under the root `docs/reference/background/` and under `docs/packages/<name>/reference/background/` of each
  namespace registered in `[[tool.docs.namespaces]]`, one directory at a time: a directory is checked when at least
  one of its files is targeted, and `max_files` counts each directory on its own. A namespace background directory
  follows the root contract, including optional `glossary.md`, `glossary.yaml` and `ux-objects.md` registers.
  A legacy `docs/packages/<name>/glossary.md` is reported with a manual move/merge instruction.
- **What is not**: `README.md` is neither checked, counted nor listed. The root or namespace `glossary.yaml` (search synonyms) is
  allowed and not checked here. The background directory of an unregistered `docs/packages/<name>/` is not checked.
  The IDs a background file cites are checked by `RULE-document-reference`.

## 2. Cause of Violation

Each finding is reported at the file, on the line of the key concerned or line 1. A message names the directory it
concerns: `docs/reference/background/` below reads `docs/packages/<name>/reference/background/` in a namespace background directory.

- A file in a subdirectory: `background files live directly in docs/reference/background/, not in <dir>/`.
- A file that is neither Markdown nor `glossary.yaml`: `docs/reference/background/ holds only Markdown files and glossary.yaml`.
- A legacy `docs/packages/<name>/glossary.md`, at line 1: `the namespace glossary belongs in
  docs/packages/<name>/reference/background/glossary.md`. Move or merge the content into the canonical file with title and
  English summary frontmatter; no automatic move is performed.
- A file that is not UTF-8: `background file must be UTF-8`. `devkit get-context` would list it with null values.
- Frontmatter that does not parse: `background file frontmatter is invalid: <detail>`.
- Frontmatter that closes after the first 4096 bytes, all `devkit get-context` reads of a file: `frontmatter ends at
  byte <n>; get-context reads only the first 4096 bytes`.
- An `id` key: `background files carry no id`. A document with an ID belongs to its kind's directory.
- A missing or empty `title`: `background file has no title`.
- A missing or empty `summary`: `background file has no summary`.
- A summary with a letter outside the Latin script: `summary must be English; it contains <letters>`.
- A summary longer than `max_summary_length`: `summary has <n> characters (<max> at most)`.
- A body (the text after the frontmatter) larger than `max_body_bytes`: `body has <n> bytes; at most <max> are
  allowed`, at the first body line.
- More than `max_files` Markdown files in one directory: `docs/reference/background/ has <n> Markdown files; at most <max> are
  allowed`, on each file beyond the limit in sorted order. It is reported whenever any file of that directory is
  targeted, so the commit that adds a file is refused even when the new file sorts first.

## 3. Remediation

Not fixable: background is written, never generated. Remove `id:`; write `title:` and a one-sentence English
`summary:` that says when an agent reads the file; split or merge topics to stay within the caps, or raise a setting
when the project needs more.

## 4. Configuration

| Setting | Type | Default | Meaning |
| --- | --- | --- | --- |
| `max_files` | positive integer | `10` | Markdown files allowed, `README.md` not counted. |
| `max_body_bytes` | positive integer | `24576` | UTF-8 bytes allowed in each file's body, the glossary included. |
| `max_summary_length` | positive integer | `300` | Characters allowed in a summary. |

```toml
[rules.settings.RULE-steering-documents]
max_files = 10
max_body_bytes = 24576
max_summary_length = 300
```

## 5. Exceptions

No inline suppression.

## 6. Example

```markdown
---
title: Product
summary: Read before naming a feature or writing user-facing text; states who the product serves and its principles.
---

# Product
```
