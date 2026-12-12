---
id: PROP-orchestration-reply-style-target
title: Target Living Spec Structure for PROP-orchestration-reply-style
status: draft
proposal: SPEC-orchestration-reply-style
created_at: 2026-12-12
targets:
  - file: docs/capabilities/distribution/CAP-DIST-essential-bundle.md
  - file: docs/capabilities/distribution/CAP-DIST-content-packages.md
  - file: docs/capabilities/distribution/CAP-DIST-sync-and-transactions.md
  - file: docs/decisions/2026-10/20261022-response-style.md
  - file: docs/decisions/2026-10/20261022-configuration-language-and-rendering.md
  - file: docs/development/reference/host.md
  - file: docs/development/reference/distribution.md
---

# [Blueprint] PROP-orchestration-reply-style

## 1. System Capabilities Plan

### `CAP-DIST-essential-bundle`

Append to Business Rules and Policies. Preserve `CAP-DIST-essential-bundle#orchestration-stance-wording`,
`CAP-DIST-essential-bundle#orchestration-stance-scope` and `CAP-DIST-essential-bundle#one-stance-source`.
These drafts govern the text deployed in both copies of the stance.

1. **Direct replies**: The orchestration stance MUST limit its reply preference to agents working directly with
   the user and give explicit user instructions, required formats and artifact-only requests precedence over
   ordinary prose.
   Test: `bundles/devkit-essential/tests/integration/bundles/essential/test_essential_bundle.py`.
2. **Reply content**: The orchestration stance MUST advise leading with the result or uncertainty, retaining
   necessary facts, conditions and risks, matching requested depth and cutting repetition without reducing work
   or verification, and reporting finished and remaining work, checks, limits and pending
   decisions in work reports.
   Test: `bundles/devkit-essential/tests/integration/bundles/essential/test_essential_bundle.py`.
3. **Ordinary layout**: The orchestration stance MUST discourage long blocks of prose, allow short answers in
   plain sentences and favor short bullets for several distinct points without requiring a particular marker,
   bold text or a list in every reply.
   Test: `bundles/devkit-essential/tests/integration/bundles/essential/test_essential_bundle.py`.
4. **Language scope**: The orchestration stance MUST preserve task and repository language requirements for
   deliverables without directing the conversation language or prompting the user to choose one.
   Test: `bundles/devkit-essential/tests/integration/bundles/essential/test_essential_bundle.py`.

### `CAP-DIST-content-packages`

Remove the opt-in response style section in full, including its rules about pointer size, presentation, source
selection, verification and variables. Remove the summary's bundle promise. Preserve the essential package
description and the general teardown contract. The manifest fragment limit stays in `CAP-DIST-manifest-spec`.

### `CAP-DIST-sync-and-transactions`

In Bundle template inputs and Personal rendering and evidence, use `[bundles.style.variables]` with
`language = "ko"` only as an explicitly synthetic fixture. In Presentation language remove the old conversation
consumer and explain approval text (`auto` resolves to English) separately from inherited template values.
For the fixture declaring `default_from = "presentation.language"`, an explicit shared variable `language = "auto"`
still wins over local `[presentation] language = "ko"`. Keep existing precedence, supported values, fallback,
receipt and ledger semantics unchanged. These are prose and example repairs.

## 2. Use cases and screens

No new command, workflow step or screen. The existing explicit deselection operation covers this retirement.
The stance is agent text. No view renders it as a product control.

## 3. Architecture and decisions

Promote `ADR-orchestration-replies` on handoff. Include its actual dated ADR path in Development reconciliation
and replace draft traces with the delivered rule IDs. Mark `ADR-response-style` wholly superseded after handoff.
Keep `ADR-configuration-language-and-rendering` accepted with the exact partial pointer to the promoted decision, including the override and conversation alignment claims in Consequences.
Verify both supersession links and the retained language rules.

No architecture edits. The check in [Planning evidence](../../../docs/materials/2026-12/20261212-orchestration-reply-style/20261212-orchestration-reply-style-evidence.md)
found no change to wheel ownership, distribution, invocation, dependency pins, release procedure or global scope.

## 4. Development conventions and reference pages

In both host and distribution language sections, describe the approval preference and optional manifest
inheritance. Remove claims of configured reply defaults. Point to `CAP-DIST-sync-and-transactions` for precedence.
The installation guide uses `[presentation]` and the explicit retirement procedure. Remove the recommendation
row. Use `uv run devkit add cli-tool` as a live command in the catalog README. Keep attribution and installation
ownership with their existing documents. Make no workflow, hook or validator change.

## 5. Before and after

| Surface | Before | After |
| --- | --- | --- |
| Selected project | Root instruction and rendered style skill | Explicit deselection drops both managed outputs |
| Shared stance | Delegation only | Direct reply preference also carried by the invoked skill |
| Ordinary replies | Prescribed arrow and bold sentence | Conclusion first, short bullets preferred for several points |
| Conversation language | Optional rendered default | Host and project instructions retain control of the default |
| Worker report | Existing return contract | Same contract |

## 6. Formal responsibility impact and maintenance

| Responsibility | Source and statement owner | Action and verification |
| --- | --- | --- |
| Domain | `CAP-DIST-content-packages` owns installed versus selected bundles. Removing a registration leaves those meanings intact. | No domain change. Check catalog discovery and maintained inventory. |
| Design | The essential manifest uses a document and a static skill. `CAP-DIST-essential-bundle` owns text parity. The `devkit-dist` template resolver and receipt encoding do not change. | No datasheet change. Check carried bytes and generic local rendering tests. |
| Operations | `CAP-DIST-workspace-ownership` owns managed outputs and overrides. Existing `SELECTION_INVALID` still routes to explicit removal. | Update the installation guide with that command. Check removal, warnings and converged sync. No new diagnostic or action owner. |
