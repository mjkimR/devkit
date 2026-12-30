# Structured lookup in a devkit project

## When devkit docs is available

1. Use the project's command prefix in place of `uv run devkit` where it differs.
   Read `uv run devkit get-context docs` and the applicable instructions before document work.
   If a required component is missing, report the gap and continue only with permitted source checks.
2. From the actual entry, run `uv run devkit docs list --file <path>`.
   For a registered package, add `--namespace <name>` for the target package to `list`, `choices`,
   `knowledge`, `terms` and `search`, including repeat lookups. Omit it with `--all-namespaces`.
   Check the owning capability and invariants with `uv run devkit docs show <ID>#<slug>`.
   Compare current rules to entrypoints and tests. Keep planned behavior separate.
3. For a decision, compare `uv run devkit docs choices --owner <ID> --mode <key>` for each actual mode
   with `uv run devkit docs choices --area <area>` and `uv run devkit docs choices --subject <key>`.
   A broad lookup can miss the trade-off a maintainer faces in SDD. Retry with `--mode sdd` for that entry.
   Read relevant `direction/intents/` summaries, including area-free records.
   Open Situation, Basis and the original clauses. Follow cited decisions through
   `uv run devkit docs refs <ID> --supersedes --direction in`.
   Verify current adoption by this consumer in this mode and the project grant for a package refinement.
   A purpose, path or sibling match gives a lead only.
4. For missing links, inspect `uv run devkit docs list decision --format json` in scope.
   Before concluding absence, finish the relevant decision and capability metadata pages and
   `uv run devkit docs choices --all-namespaces` within read permission.
   Follow `--offset` and check hidden history where needed. Report any unchecked scope.
5. For a reusable finding, browse topics with `uv run devkit docs knowledge`.
   Compare senses with `uv run devkit docs terms <spelling>` and look for unlinked explanations with
   `uv run devkit docs search "<symptom>" --query "<neutral paraphrase>" --kind knowledge --limit 5`.
   Open the address with `uv run devkit docs show <address>` and verify its evidence.
   Before moving a claim, check all pages of `uv run devkit docs refs <address> --direction in`.
   Hold the move unless all current citations can be repaired together.
6. Compare the reader's filtered result with the original references and actual destinations.
   A link can resolve in a full reconstruction while its target is absent from a filtered export.
   Check the export's guarantee before calling this a documentation gap.
7. For authorized changes, follow the relevant writing instructions and local templates.
   Preserve document identities and cite the existing owner.
   Run `uv run devkit rules check` and repair in-scope findings.
   Replay the affected lookup and open its returned address. For decisions, vary the reader question
   while retaining structured lookup. For Knowledge, try a different situation or spelling.
