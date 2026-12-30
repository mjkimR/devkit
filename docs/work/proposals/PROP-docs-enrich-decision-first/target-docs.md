---
id: PROP-docs-enrich-decision-first-target
title: Target Living Spec Structure for PROP-docs-enrich-decision-first
status: draft
proposal: PROP-docs-enrich-decision-first
created_at: 2026-12-30
targets:
  - file: docs/behavior/capabilities/distribution/CAP-DIST-essential-bundle.md
---

# [Blueprint] PROP-docs-enrich-decision-first: Target Living Spec Structure for Make kit-docs-enrich present decision-first triage

This document defines the target blueprint of the Living Spec changes proposal `PROP-docs-enrich-decision-first` makes if accepted. It represents a hypothesis plan subject to adjustment during Planning and implementation.

---

## 1. System Capabilities Plan (docs/behavior/capabilities/ & docs/direction/invariants/)

Target file: `docs/behavior/capabilities/distribution/CAP-DIST-essential-bundle.md` (under `### Selective documentation review` and `## 4. Interfaces and Data Contracts`).

### Rule change drafts

- **Scoped documentation review entry**: Replaces **Documentation review entry**. Only on explicit invocation, `kit-docs-enrich` MUST start immediately within the requested axis, area, path or question when one is supplied (confining discovery to the sources of that axis, such as Intent, Knowledge or recent drift), and on a bare or broad invocation MUST ask once in one line with a brief recommendation before deep scanning, disclosing the scope left unchecked.
  Test: `bundles/devkit-essential/tests/integration/bundles/essential/test_explicit_skills.py`.
- **Decision-first triage**: Replaces **Useful changes**. By default `kit-docs-enrich` MUST present at most five ranked actionable items or groups, separating verified straightforward updates (offered as a concise confirmable batch) from open human decisions (stated as crisp questions with a recommendation where warranted). It MUST keep supporting evidence, lookup traces and drafted wording ready on demand without expanding every item into a multi-field form, mention material code defects, conflicts or unchecked leads briefly only when relevant, and stop without proposing edits when nothing justifies maintenance.
  Test: `bundles/devkit-essential/tests/integration/bundles/essential/test_explicit_skills.py`.

### Unchanged rules preserved

- `#reader-evidence`, `#human-choices`, `#reusable-findings`, `#proposal-challenge`, `#edit-authority`, `#evidence-refresh`, and `#reader-verification` remain unchanged in force.

### Interface section update (`CAP-DIST-essential-bundle` §4)

Update the `kit-docs-enrich` paragraph in `## 4. Interfaces and Data Contracts` to note that an axis (`intent`, `knowledge`, `drift`), area, path, or question starts immediately within that scope while bare or broad invocations confirm scope in one line before scanning, and that Step 4 separates a recommended batch of straightforward updates from open human decisions while holding full audit details on demand.

---

## 2. Use Cases Plan (docs/behavior/usecases/)

No new or modified use case document is required. `kit-docs-enrich` remains a conversational user-invoked skill under `CAP-DIST-essential-bundle` without a separate screen or `UC-*` document.

---

## 3. Architecture & Decision Impact (docs/system/architecture/ & docs/direction/decisions/)

- **Architecture**: Unaffected. No container, package boundary, CLI command, or bundle preset changes (`ARCH-05-1-containers`, `ARCH-05-2-components`).
- **Intents**: Directly advances existing `global/intent/human-interaction` (ask less of people while keeping direction inspectable on demand) and `global/intent/documentation-drift` (avoid re-asking settled factual corrections while asking on intent conflict). No new Intent record is expected unless Planning formalizes a new cross-skill authorization trade-off under Q2.
- **ADRs / PADRs**: None required up front; if Planning resolves Q3 by allowing an explicit prompt phrase to authorize straightforward-batch writes on the same turn, record that boundary in a PADR before handoff.

---

## 4. Development Conventions & Governance (docs/reference/development/ & .devkit/)

- Revise `bundles/devkit-essential/src/devkit_essential/bundles/essential/bundle/skills/kit-docs-enrich/SKILL.md`:
  - §1 (`Trace the reader's question`): add conditional scope narrowing (start immediately inside the named axis/path/question without scanning unrelated axes; ask once in one line with a recommendation on bare or broad prompts).
  - §4 (`Present the options` → concise decision-first triage with Ready batch vs. Decisions needed, on-demand details, and compact exception footer).
  - Leave §2–§3, §5, and `references/devkit.md` intact.
- Update `bundles/devkit-essential/README.md` (`## Find missing guidance`, lines 186–198) to reflect axis-scoped invocation, the one-line scope prompt on broad runs, and the batch-plus-decisions confirmation flow.
- Extend `bundles/devkit-essential/tests/integration/bundles/essential/test_explicit_skills.py` to assert both the conditional scope rules and the decision-first triage obligations in `kit-docs-enrich/SKILL.md` (axis-scoped start vs. one-line scope confirmation, separating straightforward batch from open decisions, concise default presentation with evidence on demand, read-only default without edit authority, and standalone compatibility without `.devkit/`).
- Run `uv run devkit sync` and `uv run devkit sync --check` during Development so bundle receipts and projections stay aligned.

---

## 5. System Before & After Comparison (Before & After)

| Existing behavior | Proposed behavior |
| --- | --- |
| `CAP-DIST-essential-bundle#documentation-review-entry` and `SKILL.md` §1.1 start immediately on one path or broad focus without document-kind boundaries or a quick scope check. | The replacement **Scoped documentation review entry** rule starts immediately within the named axis/path/question and asks once in one line with a recommendation on bare or broad prompts. |
| `kit-docs-enrich` §4 prints up to 5 mixed groups, each with 7 mandatory fields, plus separate holds/unchecked sections and an unguided number-selection prompt. | `kit-docs-enrich` §4 leads with a 1-line summary, groups verified straightforward updates into a concise confirmable batch, isolates only genuine human decisions with recommendations, and keeps full audit evidence on demand. |
| `CAP-DIST-essential-bundle#useful-changes` mandates printing reader question, risk, source, destination, and wording inline for every option. | The replacement **Decision-first triage** rule in `CAP-DIST-essential-bundle` requires separating straightforward updates from open human decisions in a concise default reply while keeping supporting evidence ready on demand. |

---

## 6. Formal Responsibility Impact and Maintenance

| Responsibility | IDs / destination or unaffected reason | Source identity and statement owner | Action / evidence |
| --- | --- | --- | --- |
| Domain | No change to Intent, Knowledge, or Living Spec concepts | `CAP-DOCS-documentation-ownership` | Unaffected; `kit-docs-enrich` continues delegating document semantics to project docs instructions. |
| Design | No new state store, manifest schema, or runtime mechanism | `CAP-DIST-essential-bundle` | Unaffected; change is confined to `kit-docs-enrich/SKILL.md`, its capability rule, README, and bundle integration tests. |
| Operations | No change to sync, installation, or recovery procedures | `bundles/devkit-essential/README.md` | Update `## Find missing guidance` and verify via `uv run devkit sync --check` and `test_explicit_skills.py`. |
