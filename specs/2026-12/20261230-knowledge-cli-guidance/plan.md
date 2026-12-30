---
id: PLAN-knowledge-cli-guidance
spec: SPEC-knowledge-cli-guidance
---

# Technical Plan for `SPEC-knowledge-cli-guidance`

## 1. Constitution & Invariant Review

No conflicts or ADR changes.

- AC-01. Read global/intent/english-search §Priority and §Left open, `CAP-DOCS-docs-bundle#knowledge-lookup-guidance` and `CAP-HARN-agent-guidance#knowledge-cue`.
- AC-02. Read global/intent/docs-knowledge §Priority, `ADR-direct-scout-discovery` §4, `CAP-DLV-delivery-roles#early-scout-evidence` and `CAP-DOCS-docs-bundle#knowledge-cue`.
- AC-03. Read `CAP-DOCS-document-lookup#knowledge-reads`, `CAP-DOCS-document-model#memo-writes` and `CAP-DOCS-docs-bundle#source-applicability`.

## 2. Architecture Overview & Impact

For US-1, put a runnable search cue where readers start. Both development approaches load one shared
constitution. Keep the decision route and the early return ahead of the assigned Scout lookup.
The generic Scout uses docs only when available and authorized, subject to any separate role and its early return.
The generic contract belongs to `CAP-DIST-agent-projections` under the scope of `CAP-DIST-essential-bundle`.
The global Scout must work without a workspace command. Its cue names the arguments for the project's
command while the SDD decision role points to the development context after early return.
Keep one procedure in docs to avoid divergent search, fallback and citation policies.
For US-2, pass the Knowledge address and Material IDs to the existing non-writing resolve path.
Use the mounted CLI fixture in test_knowledge_lookup.py#_json and the installed atlas in test_distribution.py#atlas.
No new helper or dependency is needed.

Review the affected guidance and capability spans together because the context inventory covers both.
Check `INV-development-context-verification` against the existing entry and local-only cases.
The subagent and search boundaries in `ARCH-05-2-components` and `ARCH-04-1-ecosystem-boundaries`
stay in place. This changes instructions and examples only. No mechanism, stored format, identity,
lifecycle, operational symptom or recovery action changes in design, domain or operations.

## 6. Verification & Test Plan

- AC-01, AC-02. Compare the installed docs and development contexts and generic Scout with the starting revision.
  Count complete first commands (baseline 0/3) and matching argument templates (baseline 0/3).
  The two contexts supply the command and the global Scout shares its arguments. Check installed examples and the Adaptive
  consumer wheel, source spans and the development context model. The Host separately checks live agent use.
- AC-03. Run the Knowledge lookup and distribution tests. Check exact page, entry and Material paths,
  errors and snapshots across cold, warm, stale and malformed memos. Exercise standalone resolution separately.
- Run `just lint-check`, `just check`, `just test-affected --base main --tier all -- -n 4`,
  `uv run devkit sync --check` and `uv run devkit rules check --ci --base main`.
  Reuse tested assets only while their sources and consumers stay unchanged.
