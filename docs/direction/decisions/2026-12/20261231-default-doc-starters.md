---
id: ADR-default-doc-starters
title: Seed project documentation through docs core
summary: For project owners adopting documentation, we seed missing starters through core to make the same starting points available on every install, accepting a manual review when existing documents lack recognizable identities.
status: accepted
created_at: 2026-12-31
supersedes: [ADR-document-system, ADR-shared-area-guides]
---

# [ADR-default-doc-starters] Seed project documentation through docs core

## 1. Context & Problem Statement

A separate preset leaves many projects without starting points. Seeding by path alone can duplicate renamed chapters.

## 2. Decision Drivers

Keep installation simple and preserve project ownership, including renamed chapters.

## 3. Considered Options

- A separate preset limits initial writes but makes adoption depend on discovering it.
- Core with identity checks (selected) supplies the same starting points while respecting known chapters.

## 4. Decision Outcome

- Core installs the shared guides and seeds absent project starters. → `CAP-DOCS-docs-bundle#shared-area-guides`
- Checking project chapter identities during planning keeps previews and writes consistent without a tracking ledger.

Supersedes in part `ADR-document-system`: the choice to require a separate preset for project-owned starters.

Supersedes in part `ADR-shared-area-guides`: the two-preset selection and opt-in condition for project-owned starters.

## 5. Consequences

Existing installations must remove the old preset selection and review equivalents without identifiable chapters before applying sync.

## 6. Confirmation

Distribution integration tests exercise preservation and the installed consumer test verifies core selection.
