---
name: spec-rule
description: Authors, tests and registers a deterministic project governance rule with optional autofix. Use when asked to add a lint or governance rule, enforce a project convention or boundary as a check, or add an autofix.
---

# spec-rule: Governance Rule & Autofix Authoring Workflow

Turn a project convention, boundary or document check into a rule `devkit rules check` runs in the session, the
commit gate (`--staged`) and CI. Worked examples: `devkit rules explain RULE-spec-lifecycle` and the development bundle's
other rules.

## Constraints

- Ship the rule as a `kind = "rule"` asset of the repository's in-repository bundle, deployed by `devkit sync`. If
  the repository has no such bundle, create it by devkit's `in-repo-bundle` instruction. Edit that source, never
  `.devkit/managed/` or `.devkit/overrides/`.
- Tune a distributed rule in `[rules]` of `.devkit/config.toml` ([config](references/config.md)); replace its content
  with `devkit override create`.
- `check` and `fix` read and write only through `ctx.cache`, which the snapshot gates point at the staged or CI tree.
- Keep the rule deterministic, offline and stateless: no network, LLM calls, heuristics or persisted state files.
  Import only the standard library, devkit's helpers and the project's environment.
- Return violations; never print or raise for findings.

## Procedure

Read [templates](references/templates.md) before Step 2.

1. Design:
   - ID `RULE-<repo>-<kebab-case>`; reuse an upstream ID only to shadow that rule.
   - `Phase.LINTER` for the active gate; `Phase.HYGIENE` with `promote_to=Phase.LINTER` for a rule that meets existing
     debt (run by `devkit rules check --phase hygiene`).
   - Severity `error` fails the run; `warning` and `info` do not. Record exceptions in `.devkit/config.toml` with a
     reason comment, not suppression comments.
   - Settings a project may tune ([config](references/config.md)).
   - If the rule reads files beyond its targets (a whole-workspace scan, a configuration file), declare and test
     `inputs` as [templates](references/templates.md#inputs) says; otherwise leave `inputs` unset.
2. Create `rules/<name>/rule.py`, `guide.md` and `tests/test_rule.py`; register the asset in `bundle.toml` and the
   project's preset. Name an instruction that holds the rule's judgment with `related=("<bundle>:<asset-id>",)`.
3. Implement `check`, each `Violation` with an actionable `remediation`. Add `fix` only when repository state
   determines exactly one result; a second fix run must change nothing.
4. Test valid input, a violation, targeting, settings, the fix and its idempotency, with helpers in the test file
   (`devkit rules test` runs without the project's `conftest.py`).
5. Validate:

   ```bash
   devkit rules check --rules-dir <bundle>/rules     # trial before deployment
   devkit sync
   devkit rules test RULE-<id>
   devkit rules check                                # --phase hygiene for a hygiene rule
   devkit rules fix --dry-run                        # preview a fixable rule's repairs
   ```

## Completion

- `devkit rules test RULE-<id>` passes; `devkit rules check` reports only the findings the rule is meant to surface.
- For a fixable rule, `devkit rules fix --dry-run` run after `devkit rules fix` reports no fixable finding from it.
- The rule source and `.devkit/installation.json` are staged together: the commit gate loads a managed rule only
  when its hash matches the staged receipt.
