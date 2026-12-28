---
id: ADR-<slug>
title: Decision Title
summary: "For <context>, we <decision>, to <achieved quality>, accepting <downside>."   # required, English Y-statement (decision-writing); quote it, it may contain ": "
status: proposed          # proposed | accepted | deprecated | superseded (decision-writing, Supersession)
created_at: YYYY-MM-DD
# supersedes: [ADR-<slug>]   # optional: ADRs this one replaces, wholly or in part (decision-writing, Supersession)
---

# [ADR-<slug>] Decision Title (e.g., Select PostgreSQL as Main RDBMS)

<!-- File path is docs/direction/decisions/<YYYY-MM>/<YYYYMMDD>-<slug>.md and id is ADR-<slug>. -->

## 1. Context & Problem Statement
<!-- Clearly describe the technical/architectural problem, constraints (cost, timeline, performance, regulatory), and current challenges. -->

## 2. Decision Drivers
- Driver 1: <!-- e.g., Need for data consistency and ACID guarantees -->
- Driver 2: <!-- e.g., Team technical familiarity and productivity -->
- Driver 3: <!-- e.g., Operational infrastructure cost reduction -->

## 3. Considered Options
<!-- One list item per option with its main trade-off against the drivers (decision-writing); mark the selected option. -->
- **<Option 1>** (selected): <main trade-off against the drivers>.
- **<Option 2>**: <main trade-off against the drivers>.

## 4. Decision Outcome

<!-- With `supersedes`, write one statement per earlier ADR not superseded (decision-writing, Supersession). -->
We decided to adopt **[Option 1]**.

<!-- One declarative list item per clause (decision-writing). A clause that a capability, invariant or architecture document restates ends with its trace: the rule ID `<document ID>#<rule-slug>` for a rule, never its number, or `ARCH-<id>` and its section, with context and other citations before the arrow. Leave strength at the target. A rationale clause carries no trace. -->
- <declarative clause>. → `CAP-<AREA>-<slug>#<rule-slug>`
- <rationale clause naming the drivers the chosen option satisfies>.

## 5. Consequences
- **Positive**:
- **Negative / Risks**:
- **Follow-ups**:

## 6. Confirmation
<!-- How compliance is checked: a rule ID, a test path, a review step or the restating IDs of Decision Outcome; "Review only" when no check exists. -->
