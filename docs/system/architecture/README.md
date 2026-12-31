<!-- devkit-docs managed guide sha256=5d3599462bd9c5dda2c5b87c7e32968b321b69f93c3780010b08ca628d41a735 -->
> Managed by devkit-docs. Keep project notes in `LOCAL.md` beside this file. Read it when present. Do not edit this guide.

# Architecture Documentation

Organize the architecture by arc42 chapter and use C4 diagrams to show each level of detail.

Start with goals and context. Read `architecture-writing` before expanding the chapters.
For a detail with its own lifecycle, read the corresponding writing instruction and copy its template
from `.devkit/managed/docs/templates/`. For example, a file import can involve three different questions.

| Question | Owner under `docs/` | Template |
| --- | --- | --- |
| How does the parser resume from a checkpoint? | `system/designs/<area>/DESIGN-<slug>/design.md` | `design.md` |
| How do an import job and an attempt differ? | `system/domain/<area>/DOMAIN-<slug>.md` | `domain.md` |
| Which evidence identifies a stalled import, and how can an operator confirm recovery? | `reference/operations/OPS-<slug>.md` | `operations.md` |

When placement clarifies boundaries, embed a local SVG from `assets/` with a relative path and descriptive alt text.
For runtime interactions, use a Mermaid sequence diagram to show who calls whom and in what order.

## 1. File Naming & Numbering Conventions

- Fixed Chapter Documents: `ARCH-<NN>[-<n>]-<slug>.md`. `<NN>` is the arc42 chapter number and `<n>` is an optional sub-document number (1-9). Numbers indicate reading order rather than allocation sequence; use only the chapters listed below.
- Supplementary Documents: Deep-dive documents independent of chapters are named `ARCH-<slug>.md` without a number, linked from relevant chapters.
- Frontmatter `id` matches the file stem, verified by `RULE-id-convention`.

| NN | arc42 Chapter | Document in this Directory |
| :--- | :--- | :--- |
| 01 | Introduction and Goals | Background, Goals, Non-Goals, Stakeholders |
| 02 | Architecture Constraints | (As needed) |
| 03 | System Scope and Context | C4 L1 Context, External Interfaces |
| 04 | Solution Strategy | (As needed) |
| 05 | Building Block View | `05-1` Containers (C4 L2), `05-2` Components (C4 L3) |
| 06 | Runtime View | Core scenario sequence diagrams |
| 07 | Deployment View | Deployment & runtime environments |
| 08 | Cross-cutting Concepts | Cross-cutting concerns (logging, security, etc.) |
| 09 | Architecture Decisions | Managed by `../../direction/decisions/` (No ARCH file) |
| 10 | Quality Requirements | (As needed) |
| 11 | Risks and Technical Debts | (As needed) |
| 12 | Glossary | Managed by `../../reference/background/glossary.md` (No ARCH file) |

## 2. Frontmatter Schema

```yaml
---
id: ARCH-03-context        # Matches file stem
title: Document Title
summary: <One or two English sentences>   # required, English
status: planned  # planned | active | retired
---
```
