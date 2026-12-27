# Architecture Decision Records (ADR)

Start with current contracts and relevant Intent. Keep a recurring human answer directly in Intent.
Use this ledger for lasting technical rationale missing elsewhere and for required decision changes.
See `ADR-intent-decision-source`.

An accepted ADR decision is never changed in place: reversing, invalidating or changing a decision takes a new ADR that names the earlier one in `supersedes`; the earlier ADR becomes `superseded` with `superseded_by` only when all of its decisions are replaced, and otherwise stays `accepted` with a "Superseded in part by" line. The documents themselves may be edited without changing any decision's meaning: wording, format, stale names and references, metadata, and consolidation of related ADRs into one that lists their IDs in `aliases` (the `adr-consolidation` playbook) (`ADR-decision-ledger`).

## Directory Layout & Naming Conventions

```text
docs/decisions/records/
└── {YYYY-MM}/
    └── {YYYYMMDD}-{slug}.md
```

- `{YYYY-MM}`: Year-month partition when the decision was accepted. `{YYYYMMDD}`: Decision date. `{slug}`: Kebab-case semantic identifier.
- The reference identifier is `ADR-{slug}`. Reference documents in prose as `ADR-{slug}` without Markdown file paths.
- Preliminary decisions during proposal stages reside at `docs/work/proposals/PROP-{slug}/decisions/PADR-{slug}.md` and enter this ledger at handoff.

## Frontmatter Schema

```markdown
---
id: ADR-<slug>
title: <Decision Title>
summary: "For <context>, we <decision>, to <achieved quality>, accepting <downside>." # required, English Y-statement
status: accepted # proposed | accepted | superseded | rejected | deprecated; superseded only when wholly replaced
created_at: <YYYY-MM-DD>
supersedes: [] # optional: the ADRs this one replaces, wholly or in part
superseded_by: null # optional: only on a superseded ADR; one replaced in part stays accepted with a "Superseded in part by" line
---

# [ADR-<slug>] <Decision Title>

## 1. Context & Problem Statement
## 2. Decision Drivers
## 3. Considered Options
## 4. Decision Outcome & Rationale
## 5. Consequences
## 6. Confirmation
```

`.devkit/managed/docs/instructions/decision-writing.md` sets how to fill the sections and how to record a
supersession in part.
