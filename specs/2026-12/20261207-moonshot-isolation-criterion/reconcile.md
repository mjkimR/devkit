---
reconcile_id: REC-moonshot-isolation-criterion
status: resolved
targets:
  - file: docs/capabilities/distribution/CAP-DIST-agent-projections.md
    resolution: modified
  - file: docs/decisions/2026-12/20261207-brief-only-moonshot-subagent.md
    resolution: modified
  - file: docs/materials/2026-12/20261207-moonshot-designer/20261207-moonshot-live-isolation-probe.md
    resolution: modified
formal_docs:
  design: "none: the change edits one capability paragraph, one ADR's citations, a material and two guides; no DESIGN document describes subagent projection or host isolation"
  domain: "none: no entity, relation, record kind or envelope field is added or changed; the feedback status change uses the existing lifecycle"
  operations: "none: OPS-distribution-sync covers projecting subagents and their host statuses, and no status, setting, refusal or recovery path changes"
---

# Reconcile: `SPEC-moonshot-isolation-criterion`

## Targets

| Target | Change | Source |
| --- | --- | --- |
| `CAP-DIST-agent-projections` | The paragraph under the moonshot host table now defines `native` on Claude Code as withholding repository instruction files, memory, repository documents, skills and MCP instructions, and file and shell tools; names the appended environment block as accepted residue; states the live probe confirmation; and names the `emulated` trigger. The "no live run" sentence is gone. Host table, rule 7 and entrypoints unchanged. | `MAT-moonshot-live-isolation-probe` (Host probe on main `4fa318f91`, official documentation) |
| `ADR-brief-only-moonshot-subagent` | Reference repair only: the seven draft citations in Decision Outcome and Confirmation now read `CAP-DIST-agent-projections#moonshot-subagent` and `CAP-DLV-proposal-planning#{moonshot-brief,moonshot-in-planning,moonshot-on-request,divergence-routing,moonshot-record}`; the Confirmation paragraph is rewrapped. Decision unchanged. | landed rules of `SPEC-moonshot-designer` |
| `MAT-moonshot-live-isolation-probe` | New material beside `MAT-moonshot-isolation-evidence`: tools, absent and present sources reported by the probe, and the documentation on the git snapshot, `omitClaudeMd` and auto memory. | Host probe and documentation check recorded in the payload |

## Derived documents

- `packages/devkit-docs/README.md` and `guides/install/bundle-recommendations.md` now name `moonshot` beside the four
  generic subagents, catching up to `CAP-DOCS-document-model` "Document asset distribution", which already lists it.
  Neither file is generated, and no capability changes for them.

## Unaffected documents

- The moonshot contract `packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/subagents/moonshot.md` is
  unchanged: its YAML comment states what the host settings do, not the isolation criterion, so no sync runs.
- `CAP-DLV-proposal-planning#moonshot-record` keys the `isolation: brief only` tag on a non-`native` host status; the
  `claude-code` row stays `native`, so the rule holds as written.
- The ADR's Consequences bullet that managed policy, the user's auto memory and the git snapshot "may still reach"
  the Claude Code subagent states the uncertainty at decision time and attributes nothing to `omitClaudeMd`; it is
  left unchanged as outside a reference repair. `MAT-moonshot-live-isolation-probe` records that auto memory never
  reaches a non-fork subagent; a later ADR wording repair may say so.

## Planned direction

`CAP-DIST-agent-projections` holds no `[planned]` rule in the Moonshot Subagent section and the document is
`status: active`; the ADR and the material carry no planned marker. No marker was removed.

## Source feedback

- `FB-moonshot-live-isolation-check-not-run`: `resolved`. The probe it asked for ran (by the Host on the landed
  projection) and the user decided the row; the capability now states the criterion and the confirmation. Verified
  by the material, `devkit rules check --ci --base 940b182d5` and this reconcile.
- `FB-promoted-adr-keeps-draft-citations-after-landing`: stays `open`. This spec repaired the one instance by hand
  and added a note under **Attempted**; its target, the `spec-sync` skill, is unchanged.

## Deferred work

None.
