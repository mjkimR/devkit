# Architecture Decision Records (ADR)

Record important choices and their reasons. The selected development approach defines how decisions are revised and retained.

Keep no ADR catalog table in this README; tools discover ADRs from their frontmatter.

## Directory Layout & Naming Conventions

```text
docs/decisions/
└── {YYYY-MM}/
    └── {YYYYMMDD}-{slug}.md
```

- `{YYYY-MM}`: Year-month partition when the decision was accepted. `{YYYYMMDD}`: Decision date. `{slug}`: Kebab-case semantic identifier.
- The reference identifier is `ADR-{slug}`. The date prefix is metadata for ordering, not part of the identifier; reference documents in prose as `ADR-{slug}` without Markdown file paths. Number-based or date-based references are rejected by `RULE-id-convention`.

## Frontmatter & Sections

Copy and adapt `.devkit/managed/docs/templates/decision.md`, which defines the frontmatter fields, statuses and
sections; `.devkit/managed/docs/instructions/decision-writing.md` sets how to fill them.

For each earlier ADR that is not superseded, write one statement in Decision Outcome, as its own paragraph or list item:

```markdown
Supersedes in part `ADR-<old>`: <the replaced clauses>.
```

The earlier ADR's pointer repeats the statement text, code spans included; only whitespace may differ.
Keep the statement free of trace, source citation, nested list and relative link. For a whole replacement, use
the same statement naming every decision, then set the earlier ADR superseded after handoff; the statement may stay.
