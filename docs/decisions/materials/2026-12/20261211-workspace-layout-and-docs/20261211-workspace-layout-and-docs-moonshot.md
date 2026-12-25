# Moonshot return and divergence classification (Planning turn 1)

Host status: native. The moonshot ran from a brief only: goal, success outcomes, the hard invariants (distribution,
import, CLI and bundle names unchanged; `<root>/<unit>` depth; wheels on GitHub releases; one-time `subdirectory=`
change at 0.2.0; no secrets or destructive operations). It read no repository files.

## Returned designs (summary)

- **A (its recommendation)**: one root, `packages/<distribution-name>/` for every unit; role, layer, publish channel
  and status as a per-unit `[tool.devkit.unit]` table; a generated `UNITS.md` catalog included by every hub; rules
  enforce layer direction, zero-code bundles and the catalog's freshness. Its main argument: a role in the path puts a
  reclassifiable attribute into the `subdirectory=` URL, so each later reclassification is another breaking URL
  change.
- **B**: two roots by publication channel (`packages/` published, `internal/` tooling, model, examples).
- **C**: three roots by dependency kind (`packages/` runtime code, `content/` zero-code bundles and examples,
  `internal/`); the tree itself enforces "no code under content".
- **D**: layer numbers in directory names (`packages/0-<name>`); offered as an idea, rejected by the moonshot itself.
- **E**: a central `units.toml` manifest generating workspace members, catalog and rules.
- Further ideas: entry-point discovery for bundles and plugins; a `devkit units` command; an old-to-new URL table in
  the 0.2.0 release notes; banning root-name literals outside one constant; renaming the mismatched directory in the
  same release.
- Placements: the internal foundation library is a published runtime unit beside the libraries ("internal" is its API
  contract, not its channel); the adaptive approach is an engine beside the spec-driven engine; the starter stays a
  content bundle whose release status is metadata, not a directory.

## Divergence classification

| Divergence | Class | Route |
| --- | --- | --- |
| A: role out of the path, one flat root | Better on direction axis 2 (reversibility) with evidence: `subdirectory=` URLs are a contract with external consumers (workbench `config/cli-tools.yaml`, setup-scripts `install.sh`, guides); worse on the stated outcome "tell the role from the tree". No rule forces or blocks either. | Question `Direction tradeoff: role roots or one flat root` in the round |
| B and C: fewer roots | Viable alternatives on the same axis | Options of the same question (C maps to the reduced option) |
| Generated catalog and per-unit metadata tables | The proposal's own four hubs would restate the taxonomy four times (a second statement of one fact the design creates): better in its single-owner part. The generator and metadata tables have no evidence beyond that. | Planning decision: `ARCH-05-1-containers` owns the taxonomy; hubs link and list names only. No generator, no metadata table |
| Ban root literals outside one constant | Partly better: scouts found silent coverage gaps when a root is missing (scout-01 findings 2-4). | Planning decision: discovery derived from `[tool.uv.workspace] members` and non-empty assertions; no ban rule |
| Entry-point discovery for bundles and plugins | Lacked context: `devkit.bundles` and `devkit.commands` entry points already exist | Material only |
| Root distribution at the repository root | Lacked context: the `devkit` CLI owner is the `devkit-dist` workspace package | Material only |
| Old-to-new URL table in the 0.2.0 release notes | Better, no rule blocks it | Planning decision: the cutover table lives in the install guide's 0.2.0 migration section |
| D: numbered directory names | No better (the moonshot rejects it) | Material only |
| E: central manifest | No better: two edits per new unit against "minimal wiring" | Material only |
| Placements of foundation, adaptive and starter | Agree with the Planning recommendation | Material only |
