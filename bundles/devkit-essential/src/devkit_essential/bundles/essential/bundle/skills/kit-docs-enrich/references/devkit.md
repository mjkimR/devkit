# Structured lookup in a devkit project

## When devkit docs is available

1. Substitute the project's command prefix for `uv run devkit` if different.
   Before document work, read `uv run devkit get-context docs` and applicable instructions.
   If a prerequisite is missing, report it and continue only with permitted source checks.
2. For a registered package, use `--namespace <name>` on `list`, `choices`, `knowledge`, `terms` and `search`,
   including repeat lookups. Omit it with `--all-namespaces`.
   Start at the reader's entry with `uv run devkit docs list --file <path>`.
   Check the owning capability and invariants with `uv run devkit docs show <ID>#<slug>`.
   Compare current rules with entrypoints and tests. Keep planned behavior separate.
3. For decisions, compare `uv run devkit docs choices --owner <ID> --mode <key>` for each actual mode
   with `uv run devkit docs choices --area <area>` and `uv run devkit docs choices --subject <key>`.
   If a broad lookup misses an SDD decision, retry with `--mode sdd`.
   Read relevant `direction/intents/` summaries, including area-free records.
   Open Situation, Basis and the original clauses.
   Trace replacements with `uv run devkit docs refs <ID> --supersedes --direction in`.
   Verify adoption by this consumer in this mode and the project grant for any package refinement.
   Treat purpose, path and sibling matches only as leads.
4. For missing links, inspect `uv run devkit docs list decision --format json` in scope.
   Before concluding absence, finish relevant decision and capability metadata pages and
   `uv run devkit docs choices --all-namespaces` within read permission.
   Page with `--offset`. For hidden history, add `--history` to `docs list`.
   Report unchecked scope.
5. For Knowledge, browse topics with `uv run devkit docs knowledge`.
   Compare senses with `uv run devkit docs terms <spelling>`.
   Find unlinked explanations with
   `uv run devkit docs search "<neutral English rewrite>" --query "<distinct English alternative>" --kind knowledge --limit 5 --explain`.
   Verify the evidence at `uv run devkit docs show <address>`.
   Before moving a claim, check every page of `uv run devkit docs refs <address> --direction in`.
   Hold the move unless all current citations can be repaired together.
6. Compare filtered results with original references and their destinations.
   Check the export guarantee before reporting a gap. Filtering can remove a link's target.
7. For authorized edits, follow local writing instructions and templates.
   Preserve document identities and cite the existing owner.
   Run `uv run devkit rules check` and repair in-scope findings.
   For the repeat lookup, vary the decision question within structured lookup or try another Knowledge situation or spelling.
   Open the returned address.
