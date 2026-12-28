# Architecture Decision Records (ADR)

Use ADRs for lasting technical rationale missing from current contracts and Intent.
A recurring human answer can stand in Intent alone. The selected development approach defines how decisions are revised and retained.

Keep no ADR catalog table in this README; tools discover ADRs from their frontmatter.

## Directory Layout & Naming Conventions

```text
docs/direction/decisions/
└── {YYYY-MM}/
    └── {YYYYMMDD}-{slug}.md
```

- `{YYYY-MM}`: Year-month partition when the decision was accepted. `{YYYYMMDD}`: Decision date. `{slug}`: Kebab-case semantic identifier.
- The reference identifier is `ADR-{slug}`. The date prefix is metadata for ordering, not part of the identifier; reference documents in prose as `ADR-{slug}` without Markdown file paths. Number-based or date-based references are rejected by `RULE-id-convention`.

## Frontmatter & Sections

Copy and adapt `.devkit/managed/docs/templates/decision.md`, which defines the frontmatter fields, statuses and
sections; `.devkit/managed/docs/instructions/decision-writing.md` sets how to fill them and how to record
supersession.
