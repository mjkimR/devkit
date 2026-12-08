---
id: PADR-skill-context-prerequisite-switch
title: Per-skill switch for the context prerequisite
summary: For skills that need no bundle context, we add a per-skill manifest switch that omits the context-loading prerequisite, to keep such skills lean, accepting that the bundle author must judge the skill free of the bundle's context.
proposal: PROP-orchestration-guidance
# supersedes: [ADR-<slug>]   # write Supersedes in part `ADR-<slug>`: <the replaced clauses>. in Decision Outcome
status: draft
created_at: 2026-12-08
---

# [PADR-skill-context-prerequisite-switch] Per-skill switch for the context prerequisite

## 1. Context & Problem Statement

When a synchronized bundle has a constitution, selected instructions or declared context documents, `devkit sync`
prefixes every deployed skill of that bundle with a context-loading prerequisite (`CAP-DIST-context-and-playbooks`,
Skill Prerequisite; the **Skill context prerequisite** bullet of `CAP-DIST-agent-projections`), and the root
`AGENTS.md` block tells agents to load the context of those bundles before using any of their assets
(`CAP-DIST-workspace-ownership`, **Host guidance block**). There is no exception.

The `docs` bundle has both a constitution and instructions. Its new `orchestration` skill
(`PADR-orchestration-stance-as-docs-skill`) needs none of the document-system context, so the rule would load about
7 KB of it into the orchestrating agent on a pure code task, against the lean-context reason the skill exists for.

## 2. Decision Drivers

- A skill that needs none of its bundle's context loads without it.
- The default stays safe: every skill keeps the prerequisite unless its bundle declares otherwise.
- One place sets it, as with `invocation`: the bundle manifest, not the skill file.
- Generic: any bundle's skill may use it; nothing in distribution names a particular skill.

## 3. Considered Options

- Accept the prerequisite on every skill. No distribution change; the orchestrating agent pays the docs context
  once per agent context.
- Move the skill to a bundle without context sources. No bundle that every installation gets has none.
- A per-skill manifest switch that omits the prerequisite (selected).

## 4. Decision Outcome

Chosen option: a per-skill manifest switch, because it removes the cost only where the bundle author declares the
skill free of the bundle's context and keeps the safe default everywhere else.

- A `skill` asset may declare `context_prerequisite = false` in `bundle.toml` (boolean, default `true`); any other
  asset kind declaring it, or a non-boolean value, is `BUNDLE_INVALID`. → the **Skill context switch** draft for
  `CAP-DIST-manifest-spec` (planned) (MUST)
- Sync omits the prerequisite from the managed copy and every projection of such a skill, and changes no other
  byte; the bundle's context requirement for its other assets is unchanged. → the **Skill
  context opt-out** draft for `CAP-DIST-agent-projections` (planned) (MUST)
- When a selected skill of a bundle named in the root `AGENTS.md` block's context line sets the switch, that line
  ends with a sentence saying such a skill needs no load; otherwise the block is unchanged. → the **Host guidance
  block with skill opt-out** draft for `CAP-DIST-workspace-ownership` (planned) (MUST)
- The `docs` bundle's `orchestration` skill sets the switch; no other skill does now.

## 5. Consequences

- Positive: the `orchestration` skill loads without the docs context; other bundles can opt out a context-free skill
  without moving it.
- Negative: the bundle author judges whether a skill is free of its bundle's context; a wrong opt-out leaves the
  agent without rules the skill needed. Review of the bundle change catches it.
- Negative: a project whose selection includes such a skill gets one more sentence in its root `AGENTS.md` block.

## 6. Confirmation

`packages/devkit-dist/tests/integration/features/distribution/test_skill_invocation.py` checks the manifest
validation, and `test_guidance_block.py` in the same directory checks the absence of
the prerequisite in the managed and projected copies of a switched-off skill and its presence in a sibling skill of
the same bundle, and the guidance-block sentence with and without such a skill. The docs bundle tests check that the
`orchestration` skill's managed and projected copies carry no `DEVKIT:CONTEXT` block.
