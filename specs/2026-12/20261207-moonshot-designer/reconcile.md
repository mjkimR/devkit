---
reconcile_id: REC-moonshot-designer
status: resolved
targets:
  - file: docs/capabilities/distribution/CAP-DIST-agent-projections.md
    resolution: modified
  - file: docs/capabilities/documents/CAP-DOCS-document-model.md
    resolution: modified
  - file: docs/capabilities/delivery/CAP-DLV-proposal-planning.md
    resolution: modified
formal_docs:
  design: "none: DESIGN-proposal-handoff moves materials/ unchanged and the moonshot record is an ordinary material; no design document describes subagent contents or Planning consultations"
  domain: "none: DOMAIN-delivery-relationships gains no entity or relation; the run record is a line in a material, not a record kind, and no envelope kind or field was added"
  operations: "none: OPS-distribution-sync already covers projecting a subagent and an unsupported host status; the moonshot adds no refusal or recovery path"
---

# Reconcile: `SPEC-moonshot-designer`

## Targets

| Target | Change | Source |
| --- | --- | --- |
| `CAP-DIST-agent-projections` | New subsection "Moonshot Subagent" after "Generic Development Subagents": purpose, the host table from the blueprint, a paragraph that the `claude-code` row rests on documented `omitClaudeMd` behavior and no live run has confirmed it, and rule 7 `CAP-DIST-agent-projections#moonshot-subagent` (current). Entrypoints gain `subagents/moonshot.md`. | `packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/subagents/moonshot.md`, `bundle.toml`, `test_moonshot_subagent.py` |
| `CAP-DOCS-document-model` | "Document asset distribution" inventory: "the `moonshot` subagent" after the generic development subagents, citing `CAP-DIST-agent-projections` (non-rule change). | `bundle.toml` `core` preset |
| `CAP-DLV-proposal-planning` | New current rules 23-27: `#moonshot-in-planning`, `#moonshot-on-request`, `#moonshot-brief`, `#divergence-routing`, `#moonshot-record`, each "Review only." with a narrow `Entrypoints:` line naming the spec bundle files that carry it. | `skills/spec/references/planning.md`, `subagents/planning-worker.md.jinja`, `skills/spec-delegate/SKILL.md` |

## Blueprint deviations

- The five Planning drafts land as rules 23 to 27 after rule 22, not directly after
  `CAP-DLV-proposal-planning#planning-drafts-rule-changes-in-the-blueprint`: accepted ADRs and `CAP-DLV-spec-bundles`
  cite rules 18 to 22 by number, and `docs/decisions/` is outside the write scope. Rule IDs are slug-based, so no
  citation changes.
- Rule 23 adds the parenthetical "(the Host in `direct` mode or the `planning-worker`)" and cites
  `CAP-DIST-agent-projections#moonshot-subagent`; the blueprint stated the runner definition in its section lead.
- All drafts land as current rules without `[planned]`: the spec delivers each whole.
- The `claude-code` row paragraph states the current state ("no live run of the projected child has confirmed ...")
  instead of the blueprint's Development instruction; the condition for `emulated` is kept.

## Planned direction

The three targets held no `[planned]` rule or `status: planned` frontmatter tied to this change before landing; no
marker was removed.

## Live isolation check (AC-06)

Not run. One spawn attempt of the projected `moonshot` from the Development session returned "Agent type 'moonshot'
not found": the session loaded its subagent registry at start from the base checkout, which had no `moonshot`, and a
newly projected agent in the worktree cannot be loaded mid-session. No source list was obtained and nothing is
claimed. The `claude-code` row stays `native` as the accepted host table states, and `CAP-DIST-agent-projections`
says no live run has confirmed it. Deferred to `FB-moonshot-live-isolation-check-not-run`, which names the probe and
the row change it may imply.

## Unaffected documents

- `CAP-DLV-delivery-roles`: its §4.1 sentence covers the generic subagents only and stays true (Planning decision).
- `ARCH-04-1-ecosystem-boundaries`, `ARCH-05-4-distribution-components`: they name the `docs` bundle's subagents as a
  class; no package boundary is added.
- `packages/devkit-docs/README.md` and `guides/install/bundle-recommendations.md` list the four generic subagents;
  the accepted proposal dropped the README line as a summary list an omission does not break, and the guide is the
  same kind of list.
- No use case changes: `UC-plan-and-hand-off-a-proposal` steps are unchanged; the moonshot is an optional Review-only
  consultation inside the existing Planning review step.
- Glossary: `moonshot` is a subagent name, not a domain term; no glossary entry.

## Entrypoints

`devkit spec entrypoints derive` (21 pairs, 19 new) applied nothing further: `CAP-DIST-agent-projections` already
declares `subagents/moonshot.md`, its doorway; `CAP-DLV-proposal-planning` gets the three spec bundle files as
rule-level `Entrypoints:` lines on rules 23-27 instead of document entrypoints, because they build only those rules;
`CAP-DOCS-document-model` changed only an inventory sentence. Tests and `bundle.toml` are not doorway files.

## Deferred work

- `FB-moonshot-live-isolation-check-not-run`: the live Claude Code isolation probe and any resulting `claude-code` row
  change.
