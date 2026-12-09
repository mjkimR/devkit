# Backfill entrypoints across completed specs

Apply the review rules of `SKILL.md` step 2 to the aggregated candidates.

1. Run `devkit spec entrypoints derive --all`. Each path carries its spec count, `src/a.py(2)`; `--format json` lists
   the spec IDs, `--status` changes the bundle filter.
2. Default to `--min-count 2` (pairs two or more specs agree on).
3. Apply per document:
   `devkit spec entrypoints derive --all --min-count <n> --apply --target <id> --code <path> ...`, with `--exclude`
   for hub paths.
4. Run `devkit rules check`; report the filled documents and those left empty with the reason (`missing-path`, no
   candidates, rejected in review). Record the change in the current bundle's `reconcile.md` or a `session` task's
   report.

Core eligibility also permits canonical DESIGN targets (step 2's DESIGN rules); report the skip evidence of
ineligible DOMAIN/OPS and artifact paths rather than manufacturing anchors.
