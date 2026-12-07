# Rule clause inventory (spike questions 1 and 3)

Scout return, condensed; locations at the Planning worktree HEAD.

| Clause | Location | Singular wording | Disposition |
| --- | --- | --- | --- |
| `CAP-DLV-delivery-workflows` rule 15 **`activity-effort` sets the review, never the floor** | `docs/capabilities/delivery/CAP-DLV-delivery-workflows.md:157-227` | "one mandatory initial `code-reviewer` pass" (:160), "Each round is a fresh reviewer" (:184), "one `challenger` pass at `medium`" (:216) | Unchanged; a new appended rule says a pass or round may be several lens leaves collectively. Caps, `round <N>;`, `recurs:`, out-of-scope and `Decision needed:` routing (:187-207) reused verbatim. |
| Rule 7 stop conditions, rule 16 read-only Git authority, rule 20 writer disjointness | same file :96-101, :242-243, :261-262 | none | Unchanged; rule 20 is writer-only. |
| `ADR-review-loop` | `docs/decisions/2026-11/20261102-review-loop.md:134-149` | "A fresh reviewer per round" | Decision (freshness, whole change or batch, markers only) holds for lens leaves; no successor. |
| `CAP-DLV-delivery-roles` §3 rules 3-6, §4.1 | `docs/capabilities/delivery/CAP-DLV-delivery-roles.md:40-50, 76, 96-101` | "Planning can dispatch parallel read-only scouts, then commission the challenger" | New rule 7 (lens batch snapshot); §4.1 sentence and probe-subdirectory wording edits. |
| `CAP-DLV-proposal-planning` rule 15 | `docs/capabilities/delivery/CAP-DLV-proposal-planning.md:211` | no challenger wording | Unaffected. |
| `ARCH-04-delivery-strategy` principles 2 and 4 | `docs/architecture/ARCH-04-delivery-strategy.md:183-185` | none | Unaffected. |
| Bundle: `review-loop.md:9` "A fresh reviewer instance"; `effort.md.jinja:20-21,32` "one ... pass"; `spec-review` `SKILL.md:15-18,77-78`; `payload.md:7-18,28`; `code-reviewer.md:33` round probe subdirectory; `challenger.md:30-37` six questions; `reconcile-reviewer.md:32-38`; `planning-worker.md.jinja:33-34` "the independent challenger"; `development-worker.md.jinja:10,38` | `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/` | as quoted | Development guidance edits (see `target-docs.md` Design). |
| `envelope.md:72-73` one per-kind sequence | same bundle | one file per round | Unchanged: the orchestrator writes one envelope per pass. |

`PROP-execution-size-xl-screening` (`target-docs.md` on this branch) replaces `CAP-DLV-proposal-planning` rules 13-14 and appends two rules to `CAP-DLV-delivery-workflows` §3; no rule name or clause overlaps this proposal.
