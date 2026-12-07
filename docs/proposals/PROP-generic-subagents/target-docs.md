---
id: PROP-generic-subagents-target
title: Living Spec targets for generic development subagents
proposal: PROP-generic-subagents
status: draft
created_at: 2026-12-07
targets:
  - file: docs/capabilities/distribution/CAP-DIST-agent-projections.md
  - file: docs/capabilities/distribution/CAP-DIST-content-packages.md
  - file: docs/capabilities/documents/CAP-DOCS-document-model.md
  - file: docs/capabilities/delivery/CAP-DLV-delivery-roles.md
  - file: docs/capabilities/delivery/CAP-DLV-workflow-orchestration.md
  - file: docs/capabilities/delivery/CAP-DLV-cli-and-output.md
  - file: docs/capabilities/harness/CAP-HARN-agent-guidance.md
  - file: docs/architecture/ARCH-04-1-ecosystem-boundaries.md
  - file: docs/architecture/ARCH-05-4-distribution-components.md
  - file: docs/decisions/2026-11/20261110-role-worker-subagent.md
  - file: docs/development/reference/distribution.md
---

# Living Spec targets for `PROP-generic-subagents`

The drafts apply the user's answers in `proposal.md` §2: the critique subagent is `reviewer` (Q1), all four spec
reviewers fold into it with the `code-reviewer` host settings (Q5), a `roles_dir` file is an overlay only when it
declares `subagent:` (Q6), and `document-writing` cites the `doc-writer` role file (Q7). Evidence:
`materials/20261207-subagent-move-evidence.md`. Placement decision: `PADR-generic-subagents-in-docs-bundle`.

## CAP-DIST-agent-projections

The section "Shared General Subagent" becomes "Generic Development Subagents": the auto-selected `docs` bundle's
`core` preset ships `role-worker`, `scout`, `reviewer` and `implementer` (`PADR-generic-subagents-in-docs-bundle`),
neutral subagents that name no skill, bundle or role. The host table gains one row per subagent with the Claude Code,
Codex and Antigravity statuses and settings of `proposal.md` §3. The entrypoint
`packages/devkit-dist/src/devkit_dist/bundles/devkit/bundle/subagents/role-worker.md` becomes the four docs bundle
sources. The closing sentence becomes: "A project without the `docs` bundle receives no generic subagent; a skill that
assigns one then stops that delegation and reports the cause."

1. **Generic subagents**: Replaces **Shared role worker**. WHEN a project syncs the `docs` bundle's `core` preset,
   devkit MUST project `role-worker`, `scout`, `reviewer` and `implementer` for each selected agent with the status
   and native settings of the host table. `scout` keeps `level: compact`; the others author no `level`, model or
   effort field and follow §3.
   `packages/devkit-docs/tests/integration/bundles/docs/`.
2. **Role-file assignment**: Replaces **Role-file procedure**. Each generic subagent contract MUST direct the child to
   read the role file its prompt names before acting and follow it as the assignment contract, to stop and return
   the cause without acting when that file is missing or unreadable, and to treat the prompt as the assignment when
   it names none. The `role-worker` contract MUST also direct it to delegate only independent work, preferring
   `role-worker` or a fitting dedicated subagent over `general-purpose`.
   `packages/devkit-docs/tests/integration/bundles/docs/`.
3. **Overlay precedence**: A generic subagent contract MUST state that its host tool block and fixed limits bind
   before any text, that a role file and the payload may narrow its read and write boundaries and set its return
   fields but never widen them, and that the child returns `needs_input` when the payload contradicts the role file.
   `packages/devkit-docs/tests/integration/bundles/docs/`.
4. **Fixed variant limits**: A generic subagent contract MUST state its fixed limit: `reviewer` modifies, stages and
   commits nothing except throwaway probes inside the probe path class its role file permits, at the instance the
   payload names; `scout` writes only inside the artifact path class its role file permits, at the instance the
   payload names; and `implementer` edits only its assigned paths and never delegates.
   `packages/devkit-docs/tests/integration/bundles/docs/`.
5. **Bundle role files**: WHERE a bundle specializes a generic subagent, it MUST ship each role file as a managed
   document at `.devkit/managed/<bundle>/roles/<role>.md` whose frontmatter names `role`, `subagent` (a generic
   subagent) and an optional `skill`; a skill-local role stays in its skill's `roles/` directory.
   `packages/devkit-spec/tests/integration/bundles/spec/test_role_contracts.py`.
6. **Reviewer host settings**: The `reviewer` contract MUST set no Codex `sandbox_mode`, so it runs in the parent
   session's sandbox, and MUST state that its write boundary rests on the caller's before/after snapshot comparison
   on every host.
   `packages/devkit-docs/tests/integration/bundles/docs/`.

## CAP-DIST-content-packages

Non-rule edit, §4 table, `devkit` row: "The consumption contracts and instructions of distribution, and the
`role-worker` general subagent that other bundles share (`CAP-DIST-agent-projections`)" becomes "The consumption
contracts and instructions of distribution; it ships no development asset".

## CAP-DOCS-document-model

Non-rule edit, "Document asset distribution": after "the reference page template and the docs-pointer", add "the
generic development subagents `role-worker`, `scout`, `reviewer` and `implementer` (`CAP-DIST-agent-projections`)
and the `doc-writer` role file". The sentence "The bundle introduces no SDD entry, approval ..." stays: no generic
subagent body loads spec context.

1. **Doc-writer role**: The `docs` bundle MUST ship a `doc-writer` role file for `implementer` that directs the child
   to load `devkit get-context docs`, read the writing instruction and template of the document kind it writes, and
   work from a brief naming purpose, reader, settled decisions and non-goals; critique of the written document stays
   the caller's choice.
   `packages/devkit-docs/tests/integration/bundles/docs/`.
2. **Doc-writer route**: The `document-writing` instruction MUST tell an agent that delegates a document draft to spawn
   `implementer` with the `doc-writer` role file.
   `packages/devkit-docs/tests/integration/bundles/docs/`.

## CAP-DLV-delivery-roles

§4.1 opening becomes: "One Markdown role file per spec support role (`CAP-DIST-agent-projections`), spawned on the
generic subagent its frontmatter names; `planning-worker`, `development-worker`, `git-operator`, `triage` and
`decomposer` stay spec subagent contracts." The role table gains a "Subagent" column: `challenger`, `code-reviewer`,
`reconcile-reviewer` and `ux-reviewer` → `reviewer`; `scout` → `scout`; `implementer` → `implementer`; the workers,
`git-operator`, `triage` and `decomposer` → their own contract. The `Skill` column reads from the role file. The implementer
host table moves to `CAP-DIST-agent-projections`, which this document cites. The scout `level: compact` sentence
names the generic `scout`, and a sentence states that roles on one generic subagent share its model level. "The
contract body is the role's prompt" becomes "The role file or contract body is the role's assignment contract",
keeping the same content split.

1. **Spec role files**: The `spec` bundle MUST ship role files for `challenger`, `code-reviewer`, `scout`,
   `implementer`, `reconcile-reviewer` and `ux-reviewer`, each directing the child to run `devkit get-context spec`
   once and return the fields of its envelope kind; the envelope kinds stay `challenger`, `review`, `scout`,
   `reconcile-check` and `ux-review`, the `code-reviewer` role file keeps its probe path, and the implementer keeps
   its factual return.
   `packages/devkit-spec/tests/integration/bundles/spec/test_role_contracts.py`.
2. **Spawn by role file**: WHEN delegating a role that `[DELEGATE]` resolves to a role file, the caller MUST read host
   status and `x-git-actions` from the contract of the subagent the line names, spawn that subagent and pass the
   absolute role file path with the per-call payload.
   `packages/devkit-spec/tests/integration/bundles/spec/test_role_contracts.py`.

## CAP-DLV-workflow-orchestration

Non-rule edit, the **Subagent roles** bullet of §3: the vocabulary adds "receipt `document` files under
`.devkit/managed/<bundle>/roles/` (or their override) whose frontmatter declares `role` and `subagent`". Added
sentences: "A role file wins over a `subagent` asset of the same name. A role name shipped as a role file by two
selected bundles, or a role file whose `subagent` names no subagent in the vocabulary, fails validation. A
`roles_dir` file is a full contract spawned under its own name unless it declares `subagent:`, which makes it an
overlay. For a role file, `[DELEGATE]` cites the role file as `contract` and adds `subagent=<name>` with the generic
subagent." Test: `packages/devkit/tests/` (role resolution while the docs bundle ships a `scout` subagent and spec
ships a `scout` role file).

## CAP-DLV-cli-and-output

Non-rule edit, the `[DELEGATE: ...]` row: `[DELEGATE: role=R isolation=I contract=<path> subagent=<name>]`;
`subagent` only when the contract is a role file, and the vocabulary note adds "or bundle role file".

## CAP-HARN-agent-guidance

- Rule **Context first**: "Every role contract under `subagents/` runs `devkit get-context spec` itself" becomes
  "Every spec role file and spec subagent contract runs `devkit get-context spec` itself".
- The §4 `subagent` inventory row lists the spec subagents that stay (`planning-worker`, `development-worker`,
  `git-operator`, `triage`, `decomposer`); the `document` row adds the `roles` asset (the spec role
  files).
- The skill-local delegation paragraph keeps `role-worker` by default and cites `PADR-generic-subagents-in-docs-bundle`
  (after handoff, its ADR) beside `ADR-role-worker-subagent` for the stop-on-missing rule.

## ARCH-04-1-ecosystem-boundaries

- Rule 1 gains: "The distribution layer (devkit-dist bundles) ships no development asset; the `docs` bundle of
  devkit-docs owns the generic development subagents."
- The devkit-docs row's "Owns" adds "generic development subagents and the `doc-writer` role"; its "Does not own"
  becomes "SDD delivery process: proposals, spec lifecycle, workflows" (dropping "bundles", which devkit-docs ships).
- The devkit-spec row's "subagent roles" becomes "spec role files and spec-only subagents".
- The support-roles row names `scout` and `reviewer` as the generic subagents carrying the spec roles, including all
  four reviewers; `triage` and `decomposer` stay spec subagents.

## ARCH-05-4-distribution-components

Non-rule edit, built-in bundle list: the `devkit` bundle is named as distribution guidance only, and a sentence adds
that devkit-docs registers the `docs` bundle with the generic development subagents.

## Decisions

- New ADR from `PADR-generic-subagents-in-docs-bundle`, superseding in part `ADR-role-worker-subagent` (its placement
  clauses). `ADR-role-worker-subagent` gains only the "Superseded in part" line the supersession rule requires.
- `ADR-package-ownership-and-release-version` and `ADR-skill-local-research-roles`: their existing supersession
  pointers to `ADR-role-worker-subagent` stay; no edit unless `RULE-decision-supersession` reports one.

## Reference

`docs/development/reference/distribution.md` §devkit bundle (lines 282-295): drop the `role-worker` row and the
sentence naming it; the docs bundle reference, where one exists, lists the generic subagents.

## Unaffected owners

- `ARCH-08-2-resource-taxonomy`: defines the `agent-subagent` kind and the role-contract mechanism only; no bundle
  inventory.
- `CAP-DLV-deep-research`, `CAP-DLV-uiux-improvement`, `CAP-DLV-design-exploration`, `CAP-DLV-idea-discovery`: they
  name `role-worker` and cite `CAP-DIST-agent-projections`, which keeps owning it; only the catalog cause text
  ("a deselected devkit bundle" to "a deselected docs bundle") changes in bundle sources, and the devkit-catalog
  README (not a Living Spec document) states the need for the `docs` bundle.
- `CAP-DLV-workflow-envelopes`, `ADR-review-loop`: envelope kinds do not change.
- Design, domain and operations: none of the four active designs (`DESIGN-distribution-file-directory-replacement`,
  `DESIGN-proposal-handoff`, `DESIGN-spec-wave-execution`, `DESIGN-workflow-stage-evaluation`) states subagent
  placement or role-to-contract resolution; `DESIGN-workflow-stage-evaluation` shows `[STAGE: ... role=...]` output
  only, whose shape does not change. `OPS-distribution-sync` keeps its sync procedure; the identity and override
  migration is a release-note item.

## Affected tests

Listed with their needed change in `materials/20261207-subagent-move-evidence.md` §3; Development adds a sync test
moving a subagent between bundles in one sync (old managed copy removed, receipt updated) and a role resolution test
in `packages/devkit/tests/`.
