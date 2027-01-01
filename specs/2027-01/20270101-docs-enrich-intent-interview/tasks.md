---
id: TASKS-docs-enrich-intent-interview
spec: SPEC-docs-enrich-intent-interview
plan: PLAN-docs-enrich-intent-interview
---

# Task Breakdown: `SPEC-docs-enrich-intent-interview` Ask about recurring choices during document enrichment

## Phase 1: Implementation
- [x] **Task 1.1**: Publish the optional Intent interview with contract tests and user guidance
  - _Boundary: docs/behavior/capabilities/distribution/CAP-DIST-essential-bundle.md, bundles/devkit-essential/src/devkit_essential/bundles/essential/bundle/skills/kit-docs-enrich/, bundles/devkit-essential/tests/integration/bundles/essential/, bundles/devkit-essential/README.md, guides/install/bundle-recommendations.md_
  - _Requirements: AC-01, AC-02, AC-03, AC-04, AC-05_
  - **Verification**: `uv run pytest bundles/devkit-essential/tests/integration/bundles/essential/test_explicit_skills.py` and walk AC-01 through AC-05.

## Scenario walkthrough at build

Inspection of the published instructions with simulated replies, without running a live agent or editing sample files.
At handoff, §§2 and 4 could end the clear rejection case without a question. The revised path requires the first turn below.

- AC-01. Given only the supplied import guide and rejection test, report those limits and ask whether valid
  rows should survive a failed import. No tools, installation or writes. With no focus, ask the single
  recommended focus question in §1 and wait.
- AC-02. A decision requiring atomic imports closes the question. A replacement leaving manual uploads open
  prompts only for those uploads. If the replacement is inaccessible, request the relevant passage from its
  cited record and hold manual-upload conclusions. Ignore label styling and stop at lookup for Knowledge alone.
- AC-03. Five distinct fixes and three unrelated priorities yield four fixes, one decision and three omissions
  when all fixes rank higher. A fix for that same problem shares its group. Use the §4 example for independent
  rows with frequent retries. Without those facts, give both costs and identify missing retry and dependency data.
  A requirement for atomicity drops partial-success questions. Ask any remaining scope question separately.
  Count that follow-up as turn two, stop by three by default and wait for interest before another round.
- AC-04. Skip the retry item and keep unrelated import questions. Skip imports and continue other topics.
  Skip the interview and continue fixes alone. Leave each skip open. “Keep valid rows for manual uploads”
  supports only that scope, with cost unknown. Silence, “just today” and “you pick” add no future priority.
- AC-05. The manual-upload answer grants no writes. Challenge any resulting draft under §3. “Apply all”
  selects only displayed fixes. For a separately authorized guide link, reopen both ends. Hold a moved target
  until verified. For a stable one, check the diff and links and repeat the filtered lookup with a synonym
  to the recovery passage. This traces expected file effects without claiming an actual repair.
