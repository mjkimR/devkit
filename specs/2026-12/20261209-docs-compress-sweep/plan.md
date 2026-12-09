---
id: PLAN-docs-compress-sweep
spec: SPEC-docs-compress-sweep
---

# Technical Plan: `SPEC-docs-compress-sweep` Documentation compression and split from the code-sweep docs audit

## 1. Constitution & Invariant Review

None. The change rewrites text only; no architectural `MUST` or accepted decision changes. ADR edits are editorial
trace retargeting to a moved section's new canonical ID or section, which `CAP-DOCS-document-model` allows for
canonical-ID rewrites and the `decision-writing` instruction allows as a reference repair. Bundle assets keep
self-containment (`agent-asset-writing`): moved text stays inside its bundle and cites no repository document ID.

## 2. Architecture Overview & Impact

- Target Area: bundle sources (`adaptive_dev`, `authoring`, catalog `app_uiux_improve`, `deep_research`,
  `maintenance`, `spec`, `docs`), the root `AGENTS.md` outside the managed markers, the Living Spec capabilities
  of every area the findings name, the P1a source docstrings, the `SPEC_PROPOSAL_REJECTED_PENDING` advisory text of
  `packages/devkit-spec/src/devkit_spec/features/governance/usecases/hygiene.py`, the adaptive evidence-scorer
  helper docstring and the tests that pin a moved or reworded phrase.
- No code path, flag, code or schema changes. Projected copies under `.devkit/managed/` change only through
  `devkit sync` at the orchestrator.

Choices inside the agreed scope, each with its reason:

1. **Waves by disjoint files.** Wave 1 applies every in-file compression and accuracy fix, one bundle, skill group
   or capability area per leaf. Wave 2 moves bundle sections (BS1, BS3, BS4, BS5 with K4 and K5 inside the move,
   BS6). Wave 3 splits the capabilities (SP1 with the DG12 count inside it, SP3, SP4 with RC13 inside it, SP5) and
   owns every inbound rewrite they need, the test contract markers included. The order satisfies the findings'
   sequence: RC2 and RC12 (wave 1) precede SP1, SP3 and SP4 (wave 3); DG4 and DG21 run as ordinary compressions
   because SP2 is not split; DG12 runs with DG13.
2. **Pinned tests.** In wave 1 a leaf reports, never edits, a test that pins a phrase it moved or reworded, unless
   the test file is in its own boundary; the orchestrator applies the test edit after the leaves stop, keeps or
   strengthens the assertion and records the file as a scope extension of the owning task.
3. **Pointers.** A moved bundle section leaves a one-line pointer naming the new reference and its read condition,
   not a stub section; every inbound link, heading citation and anchor is rewritten to the new file in the same
   wave. A moved capability section leaves a one-line pointer to the new canonical ID. No stub file is created.
4. **New capabilities.** SP1 creates `docs/capabilities/documents/CAP-DOCS-docs-bundle.md` (documents area) and SP4
   `docs/capabilities/delivery/CAP-DLV-backlog-and-milestones.md` (delivery area, a new document because
   `CAP-DLV-proposal-planning` already exceeds 400 lines). Each takes the capability template frontmatter,
   entrypoints for the sources it describes and the `usecases` list of the use cases whose links the moved rules
   carried; each linked use case lists the new capability back (`RULE-traceability-link`). Moved rules keep their
   bold names, so their slugs survive; only the capability ID part of a citation changes.
5. **SP3** folds the feedback capture policy into `CAP-DLV-project-policy` (avoids a third copy). **SP5** first moves
   the `CAP-HARN-agent-guidance` unique verification facts into `CAP-DLV-delivery-workflows` §4.8, then leaves
   pointers. The `authoring` paragraphs of `CAP-HARN-agent-guidance` §4.3 stay there.
6. **DB3 option B**: `capability-writing` and the capability template gain the missing slug steps (U+2019 and other
   non-ASCII characters dropped, `-` trimmed at both ends).
7. **BS6**: the rejection procedure moves to the `spec` skill's `references/proposal-rejection.md`; the `sdd-proposal`
   Gate rules keep a one-line pointer, so advisory texts outside the write scope that name "sdd-proposal Gate rules"
   (`proposals/usecases/accept.py`) still resolve. The `SPEC_PROPOSAL_REJECTED_PENDING` advisory names the new
   reference.

Design, domain and operations: no statement changes. The change edits no `docs/designs/`, `docs/domain/` or
`docs/operations/` file. `DOMAIN-feedback-lifecycle` cites the `CAP-HARN-agent-guidance` feedback capture policy as an
owner; SP3 moves that policy to `CAP-DLV-project-policy` and leaves a pointer, so the citation still resolves and its
retargeting is deferred (outside the write scope).

## 3. Error Handling & Edge Cases

- A finding whose target text moved since the audit (line numbers drift) is applied to the matching text; a finding
  whose text no longer exists is skipped and reported.
- A copy found outside a leaf's boundary is reported, not edited; the orchestrator applies it in a later wave or
  reports it.
- A rule check failure from a moved anchor holds the wave; a move and its inbound rewrites land in one wave.

## 4. Verification & Test Plan

- Per wave (between-wave tier): each task's exit checks, `just lint-check`, `just check`, `uv run --frozen devkit
  rules check`, `uv run --frozen devkit sync --check` after sync, and `just test-affected --base <wave start>`.
- Final wave: `just lint-check`, `just check`, `uv run --frozen devkit sync --check`, `uv run --frozen devkit
  generated check`, `uv run --frozen devkit rules check`, `uv run --frozen devkit rules check --ci --base 6901563f6`,
  `uv run --frozen devkit docs evidence --strict`, `just test-affected --base 6901563f6` (full-mode fallback kept),
  `just test-dist`, `just rules-test`, `git diff --check 6901563f6`.
- Compress and split Verify on every touched document: per-document diff review that no fact, command or link was
  lost; links into removed or merged sections resolve (`git grep` of each old path, heading slug and `ID#anchor`);
  the refuted findings' lines unchanged (AC-06); `git grep -n "01 §"` over the P1a targets (AC-01).
- Line counts per area and the net change of the always-loaded files (root `AGENTS.md`, the bundle constitutions,
  `SKILL.md` bodies) come from `git diff --numstat 6901563f6`.
