# Unreviewed working notes for decomposition

Historical design candidate only. The owner selected the split, leaving the design to each child.

````markdown
---
id: PADR-steering-before-design
title: Read flat project Steering before choosing a direction
summary: "For designers framing options, we read flat project Steering in full before direction choices, to consider every project goal, accepting an extra read and a narrow constraint on Adaptive sequencing."
proposal: PROP-steering-and-intent-hierarchy
supersedes: [ADR-purpose-grouped-docs, ADR-adaptive-host-discretion, ADR-decision-context]
status: draft
created_at: 2026-12-26
---

# [PADR-steering-before-design] Read flat project Steering before choosing a direction

## 1. Context & Problem Statement

The person framing options needs the project goals before deciding which material matters.
Summary-based background selection can omit a goal at that moment. Requiring every worker to
read the glossary and every local value would charge routine work for unrelated context.

## 2. Decision Drivers

- Every project goal informs design.
- Background and local commitments retain their existing owners.
- Adaptive work keeps its freedom outside the stated design trigger.

## 3. Considered Options

- Leave reading to relevance judgment. This saves a read but can miss a goal before framing.
- Read all background and local files. This adds unrelated cost and obscures local scope.
- Read flat project Steering at design triggers (selected). It adds an initial read to design work
  and leaves settled work alone.

## 4. Decision Outcome

Read project direction in full before framing options because selection itself depends on knowing the goals.

Supersedes in part `ADR-purpose-grouped-docs`: the placement of newly authored project-wide Steering among shared and area sources in the grouped direction layout.

Supersedes in part `ADR-adaptive-host-discretion`: the freedom to order the first reading of project Steering after framing an outcome or making a direction choice when project Steering exists.

Supersedes in part `ADR-decision-context`: the recommendation-only treatment of reading project Steering in Adaptive at a delegated outcome or a direction choice.

- Project-wide topics have one flat project home. → `CAP-DOCS-document-model` the **Project topics and scoped values** draft (MUST).
- At Planning entry and before direct or reopened design choices, the SDD direction setter reads the project topics. → `CAP-HARN-agent-guidance` the **SDD direction reading** draft (MUST).
- The Adaptive direction setter reads at a delegated outcome or when a specific action first needs design judgment. → `CAP-DLV-adaptive-development` the **Adaptive design input** draft (MUST).
- The Host keeps its remaining freedom over orchestration. → `CAP-DLV-adaptive-development` the **Discretion outside direction reading** draft (MAY).

The recommendation requires an explicit human decision on Adaptive timing. A possible missed goal
alone cannot establish a new fixed limit under the existing decision. Existing background rules
from `ADR-steering-documents` and `ADR-namespace-steering-directories` continue under their grouped
paths. The general Adaptive discovery procedure remains optional.

## 5. Consequences

One direction setter pays for every project topic. Maintainers can keep details in background.
Scoped sources remain readable and require a deliberate transfer to change ownership.
The project can revise the trigger independently of Intent coverage.

## 6. Confirmation

Trace the outcome and fix examples in the development bundle guidance tests.
Check root, package and area fixture owners with `devkit docs choices`.
Compare background listing with `devkit get-context docs` and `--for`.

````
