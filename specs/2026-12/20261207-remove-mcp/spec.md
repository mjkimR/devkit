---
id: SPEC-remove-mcp
title: Remove the MCP surface
summary: Delete the unused devkit-mcp package, MCP registration and every MCP reference; shared artifacts stay on the devkit shared CLI.
status: planned
created: 2026-12-07
related_capabilities: []
related_usecases: []
workflow: sdd-spec-feature
---
<!-- devkit:skeleton -->

# [SPEC-remove-mcp] Remove the MCP surface

## 1. Problem Statement & Motivation

The repository ships an MCP surface (the `devkit-mcp` package, MCP runtime registration through `devkit sync` and
the `mcp.register` configuration key, and bundle text naming MCP tools such as `shared_put`, `shared_get` and
`shared_list`) that the owner no longer uses. It adds a package, a configuration surface, documentation and tests
to maintain, and gives agents two routes for the same operation.

Agreed intent (user): remove the MCP surface completely in one change, with no deprecation period. Every operation
an MCP tool offered stays available through the existing `devkit` CLI (`devkit shared put|get|list` for shared
artifacts). Scope is the whole repository: packages, `devkit-dist` registration and projection, bundle assets,
configuration, Living Spec (capabilities, architecture; a new ADR superseding the MCP decisions), guides, scripts,
CI/release tooling, tests and lock files.

## 2. User Stories

- **US-1**: As a developer/agent, I want to implement Remove the MCP surface so that system capabilities are extended.

## 3. Non-Goals

1. **No replacement transport**: no new server, plugin or protocol replaces MCP.
2. **No deprecation shim**: no transitional warning period for `mcp.register`; how an old config value is treated is
   settled in this spec's contract.
3. **No unrelated cleanup**: general code cleanup is a separate unit (`code-cleanup`).
4. **History stays**: completed specs, `docs/materials/` and superseded ADR bodies keep their historical MCP text.

## 4. Acceptance Criteria & Behavioral Contracts

### [AC-01] <scenario>
- **Given** <precondition>
- **When** <action>
- **Then** <expected result>
