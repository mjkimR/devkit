---
id: PROP-orchestration-guidance-target
title: Living Spec targets for the orchestrator guidance
proposal: PROP-orchestration-guidance
status: draft
created_at: 2026-12-08
targets:
  - file: docs/capabilities/documents/CAP-DOCS-document-model.md
  - file: docs/capabilities/harness/CAP-HARN-agent-guidance.md
  - file: docs/capabilities/delivery/CAP-DLV-adaptive-development.md
---

# Living Spec targets for `PROP-orchestration-guidance`

These drafts apply the user's settled decisions (`proposal.md` §1 and Planning decisions) and the first Planning
turn's design: `PADR-orchestration-stance-in-docs-guidance`, `MAT-orchestration-layer-map` and
`MAT-orchestration-guidance-moonshot`. A draft marked "pending `qN`" follows the recommended option of an open
question in the `worker` envelope. The turn that folds the answer rewrites it.

## CAP-DOCS-document-model

Non-rule change in "Document asset distribution": the list of what `docs:core` owns gains "the orchestrator stance
guidance fragments" after "the docs-pointer". The rules follow the existing **Doc-writer route** rule.

1. **Orchestrator stance**: [planned] WHERE a project syncs the `docs` bundle's `core` preset with the root guidance
   block enabled, devkit MUST render the orchestrator stance as the `orchestrator-stance` and `orchestrator-scopes`
   guidance fragments in the root `AGENTS.md` block, with or without the `spec` or `adaptive-dev` bundle (pending
   `q1`).
   `packages/devkit-docs/tests/integration/bundles/docs/`.
2. **Orchestrator stance wording**: [planned] The orchestrator stance fragments MUST name no skill and use no spec
   term (Unit, wave, envelope). Together they MUST contain these anchor phrases: "keep the plan and decisions",
   "delegate exploration, edits, tests, research and review to subagents", "launching independent tasks together",
   "conclusions, not file dumps", "as finely as disjoint write scopes allow", "never share a file to modify", "wait for
   its result" and "As a subagent, follow your own assignment". Each fragment stays within the 300-byte guidance
   fragment limit (`CAP-DIST-manifest-spec`).
   `packages/devkit-docs/tests/integration/bundles/docs/`.
3. **Orchestrator stance scope**: [planned] The orchestrator stance MUST apply to the agent that received the user's
   task. A subagent that reads it in the root `AGENTS.md` block MUST follow its own assignment and contract instead,
   so that the stance never causes a leaf to fan out again.
   `packages/devkit-docs/tests/integration/bundles/docs/`.

Reference wording for Development (measured at 233 and 285 bytes; Development may tune other words but keeps the
anchor phrases of the **Orchestrator stance wording** draft):

```markdown
- Orchestrate: keep the plan and decisions; delegate exploration, edits, tests, research and review to subagents, launching independent tasks together and serializing only on a real dependency. Take back conclusions, not file dumps.
- Split delegated work as finely as disjoint write scopes allow: concurrent subagents never share a file to modify, otherwise run them in sequence. Once a task is delegated, wait for its result instead of redoing it. As a subagent, follow your own assignment instead of orchestrating.
```

If `q2` selects a limit line, the first fragment ends with "Work directly only for a lookup with a known target."
(286 bytes), and that phrase joins the anchor phrases.

The entrypoints gain `packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/guidance/`.

## CAP-HARN-agent-guidance

New rule after `CAP-HARN-agent-guidance` rule 2 (**One pointer in `AGENTS.md`**), which is unchanged because it
counts the spec bundle's own lines only.

1. **Orchestrator stance as base**: [planned] The `spec-orchestrate` and `spec-delegate` skills and the
   `planning-worker` and `development-worker` contracts MUST cite the `docs` orchestrator stance by the phrase
   "orchestrator stance" (the **Orchestrator stance** draft for `CAP-DOCS-document-model`) as their base for
   delegation, parallel launch, conclusion returns, disjoint write scopes and waiting for delegated results, and MUST
   NOT restate those generic points. Every spec-layer addition stays, for example literal write scopes, overlap and
   union checks, snapshot pairs, writer attribution, the wave journal, envelopes, the Tier A/B/C boundaries,
   sync-output admission, the emergency commit, the git-operator split, the delegation depth limit, leaf
   no-delegation lines and independence checks on actual ranges.
   `packages/devkit-spec/tests/integration/bundles/spec/`.

Non-rule change in "4.3 Shared Instructions and Guidance Pointers": one sentence after the `spec-pointer` paragraph
says the root block also carries the `docs` orchestrator stance, which spec skills cite rather than restate. This
proposal leaves the between-wave verification paragraph of `spec-orchestrate` and `CAP-DLV-delivery-workflows`
rules 22 and 24 to `PROP-wave-verification-tiers`.

`MAT-orchestration-layer-map` §3, items 1-4, lists the restatements found at HEAD `48489abd8`. Development re-runs the scan for generic restatements on its own base, so that lines a landed `PROP-wave-verification-tiers` added are covered too.

## CAP-DLV-adaptive-development

1. **Coordinator-led delegation**: [planned] Replaces **Coordinator-led delegation**. WHERE useful work is separable,
   the coordinator SHOULD delegate research, implementation and verification under the `docs` orchestrator stance
   (the **Orchestrator stance** draft for `CAP-DOCS-document-model`), while retaining decomposition, coordination,
   integration and final validation; no action requires all roles or a fixed team count.
   `packages/devkit-adaptive/tests/integration/bundles/test_adaptive_dev.py`.

Non-rule change: the adaptive-dev constitution line "Keep the main agent focused on decomposition, delegation,
integration and final validation; actively delegate useful separable work" and `adaptive-dev` SKILL step 5 cite the
base stance and keep their adaptive-specific parts (assignment recording, role boundaries).

## Unaffected

- `CAP-DIST-agent-projections`: no projection, subagent or host status changes. Fragments already go to the root
  `AGENTS.md` that every host reads.
- `CAP-DIST-manifest-spec`: the `guidance` asset kind and its 300-byte limit are used as they are.
- `CAP-DLV-delivery-workflows` and `CAP-DLV-spec-bundles`: the wave rules are unchanged by this proposal.
- Design, domain and operations: `DESIGN-spec-wave-execution` and `OPS-spec-wave-recovery` describe wave verification
  and recovery, which this proposal leaves to `PROP-wave-verification-tiers`. Neither mentions delegation or
  parallel launch, as a search of both bodies confirms. `DOMAIN-bundle-selection-and-installation` names no guidance
  fragment, and two more fragments in `docs:core` change no selection or installation concept. No other design,
  domain or operations document covers agent guidance assets.
