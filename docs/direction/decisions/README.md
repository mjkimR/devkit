<!-- devkit-docs managed guide sha256=b3664513c1e9cc6bd9d79f5163096eaa7c567187157dfd80a88f58e8ee8b9686 -->
> Managed by devkit-docs. Keep project notes in `LOCAL.md` beside this file. Read it when present. Do not edit this guide.

# Architecture Decision Records (ADR)

Use ADRs for lasting technical rationale missing from current contracts and Intent.
A recurring human answer can stand in Intent alone. The selected development approach defines how decisions are revised and retained.

For a project goal, use a short ID-free file in `docs/direction/steering/`.
For a recurring trade-off, check `devkit docs choices --owner <ID>` and read `intent-writing`.
Use `.devkit/managed/docs/templates/intent.md` for `docs/direction/intents/<area>/<key>.md`.
When an ADR records an attributable human decision in force, cite its ID and clause in `Basis`.
If attribution is unclear, follow the accepted ADR, report the gap and leave the Intent record unwritten.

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
