---
id: MAT-shared-code-catalog-moonshot
title: Independent designs for finding existing code
summary: The brief-only designer also replaces ranking with complete reading of small groups, and adds cards for private helpers and a second pass before commit.
created_at: 2026-12-24
---

# [MAT-shared-code-catalog-moonshot] Independent designs for finding existing code

The designer received the goal, the outcomes and the settled constraints, including that no ranked query may be the way to find code.
It saw no design, path or source of this repository.

| Design | Mechanism | Judgement | Route |
| --- | --- | --- | --- |
| A, blind cards and roll call | An agent writes a short behavior card for every symbol without its name. A reader agent reads all cards of a small group and answers same, near or none. | Agrees with the topic map: read a complete small group. Cards for private helpers go further than the names in the map. They cost about 1.5M tokens for 5000 symbols by its own estimate. | Take the complete reading and the second pass before commit. Reconsider cards if private helpers are still missed. |
| B, match by example | Run compatible pure functions on example inputs | Covers pure functions only and executes repository code | Not taken |
| C, footprint join | List symbols that touch the same tables, endpoints or calls | Useful for data access. The two verified cases have no such footprint. | Not taken |
| D, the source tree is the shelf | General code must live in a module named for its subject, so a writer sees its neighbors | Agrees with moving a private helper to a shared owner | Covered by the stricter table |
| E, follow the precedent | List every symbol that a similar feature uses | Depends on a good precedent | Not taken |

The designer names one failure as the most likely: a small helper that the plan never lists, because it emerges while coding. Its
second pass before commit addresses this. It also states that no design can promise zero duplicates.
