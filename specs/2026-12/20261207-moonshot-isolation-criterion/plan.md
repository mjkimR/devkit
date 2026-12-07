---
id: PLAN-moonshot-isolation-criterion
spec: SPEC-moonshot-isolation-criterion
---

# Technical Plan: `SPEC-moonshot-isolation-criterion` Moonshot native isolation criterion and follow-ups

## 1. Constitution & Invariant Review

- `ADR-brief-only-moonshot-subagent` decides that "a host that cannot withhold repository context gets a status other
  than `native`" and leaves the Claude Code row to a Development live check. This spec states what that withholding
  covers for Claude Code, by the user's decision, and records the check; the decision is unchanged, so no new ADR.
  The ADR edit is a reference repair the constitution allows on an existing ADR.
- `CAP-DIST-agent-projections#moonshot-subagent` binds the projection to the host table; the table keeps its statuses
  and native settings, so the rule text and its evidence test
  (`packages/devkit-docs/tests/integration/bundles/docs/test_moonshot_subagent.py`) stay unchanged.
- `CAP-DOCS-document-model` already lists `moonshot` among the `docs:core` assets; the README and install guide catch
  up to it, so no capability changes for them.
- No `MUST` in `docs/architecture/` changes. No package source, bundle asset or `.devkit/` file changes, so no sync.

## 2. Architecture Overview & Impact

| Component | Change |
| --- | --- |
| `docs/capabilities/distribution/CAP-DIST-agent-projections.md` | The paragraph under the moonshot host table states the `native` criterion, the accepted residue, the live probe confirmation and the `emulated` trigger, citing the new material. |
| `docs/materials/2026-12/20261207-moonshot-designer/20261207-moonshot-live-isolation-probe.md` | New `MAT-moonshot-live-isolation-probe`: the probe's reported context and the official documentation on what can be removed. |
| `specs/2026-12/20261207-moonshot-designer/feedback/moonshot-live-isolation-check-not-run.md` | `status: resolved` with a Disposition naming this spec. |
| `specs/2026-12/20261207-moonshot-designer/feedback/promoted-adr-keeps-draft-citations-after-landing.md` | One added note that this instance was repaired by hand; stays `open`. |
| `docs/decisions/2026-12/20261207-brief-only-moonshot-subagent.md` | Draft citations in Decision Outcome and Confirmation become landed rule IDs. |
| `packages/devkit-docs/README.md`, `guides/install/bundle-recommendations.md` | One phrase each naming `moonshot` beside the four generic subagents. |

Design, domain and operations impact: none. The change edits one capability paragraph, one ADR's citations and two
derived guides; it introduces no persisted format, identity, ordering or code, and no `DESIGN-`, `DOMAIN-` or `OPS-`
document describes subagent projection.

Choices inside the agreed scope:

- The material sits beside `MAT-moonshot-isolation-evidence`, because the payload names that directory and the new
  material completes that evidence.
- The moonshot contract is not edited: its YAML comment states what the host settings do, not the criterion.
- The ADR's Consequences bullet on managed policy, auto memory and the git snapshot "may still reach" the subagent is
  kept: it records the uncertainty at decision time, makes no `omitClaudeMd` attribution and is not a citation.
- The ADR rule citations become `` `CAP-DIST-agent-projections#moonshot-subagent` `` and the five
  `` `CAP-DLV-proposal-planning#<slug>` `` IDs (`moonshot-in-planning`, `moonshot-on-request`, `moonshot-brief`,
  `divergence-routing`, `moonshot-record`), each resolved by `devkit docs show`.

## 6. Verification & Test Plan

- AC-01: `rg -c "No live run" docs/capabilities/distribution/CAP-DIST-agent-projections.md` exits `1`; read the
  paragraph against the five withheld classes, residue, confirmation and trigger.
- AC-02: `uv run devkit rules check docs/materials/2026-12/20261207-moonshot-designer` exits `0`;
  `uv run devkit docs refs MAT-moonshot-live-isolation-probe --direction in` lists `CAP-DIST-agent-projections`.
- AC-03: frontmatter and Disposition read in the feedback file; `uv run devkit rules check` on it exits `0`.
- AC-04: `rg -n "\*\* drafts?\b"` on the ADR exits `1`; `uv run devkit docs show` on each cited rule ID;
  `git diff 940b182d5` on the ADR touches only citation lines.
- AC-05: `rg -n moonshot packages/devkit-docs/README.md guides/install/bundle-recommendations.md` shows one hit in the
  subagent sentence or table entry of each.
- AC-06: `uv run devkit rules check --ci --base 940b182d5` and `uv run devkit sync --check` exit `0`.
- No package file changes, so `just lint-check`, `just check` and `just test-affected` are not required; the existing
  moonshot projection test is unaffected because the contract does not change.
