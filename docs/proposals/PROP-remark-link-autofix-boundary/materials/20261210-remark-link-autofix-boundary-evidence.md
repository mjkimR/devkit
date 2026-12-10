# Evidence: remark-aware markdown link autofix

Head-pinned at `20369a48c` (base `2ede1e334`). Paths are workspace-relative.

## 1. The remark-store predicate (Q1)

- `in_remark_store` (`packages/devkit-docs/src/devkit_docs/features/documents/repositories/index.py:93-99`) is
  path-only: `docs/remarks/...` (more than two parts) or `docs/packages/<name>/remarks/...` (more than four parts),
  with literal `"docs"`, `"remarks"`, `"packages"`. Directory callers pass a trailing `/` (`index.py:173`,
  `packages/devkit-spec/src/devkit_spec/features/proposals/services/rewrite.py:154`); file callers pass the bare
  file path (`index.py:234`, `devkit_docs/features/governance/usecases/id_convention.py:564`). Test:
  `packages/devkit-docs/tests/integration/features/documents/test_index.py:157-158`.
- Package edges (`pyproject.toml`, `.devkit/architecture.toml`): devkit-agt depends on devkit-core, devkit-dist,
  devkit-advisory; devkit-docs depends on devkit-agt, devkit-dist, devkit-core, devkit-advisory, with the feature
  edge `devkit_docs.features.documents` -> `devkit_agt.features.rules`. devkit-agt -> devkit-docs is undeclared
  (`tools/devkit-dev/src/devkit_dev/bundle/rules/architecture/rule.py:361`) and would close a cycle.
- Ownership: `ARCH-05-2-components` section 2 gives the volatile remark store to `devkit_docs.features.remarks`
  and describes `devkit_core` as "generic filesystem, Git, parsing and plugin primitives"; `ARCH-05-1-containers`
  section 2.4 puts the document system and layout vocabulary in devkit-docs. A home in devkit-core or devkit-agt
  moves remark-store knowledge out of its documented owner.
- Dependency inversion precedent: `ARCH-05-2-components` "Entry-point groups preserve dependency inversion" lists
  `devkit.hygiene`, `devkit.docs.status_overlay` and others; `devkit_core/core/extensions.py:77` loads entry points.
  devkit-docs already registers `docs-remarks` under `devkit.hygiene` (`packages/devkit-docs/pyproject.toml:40`).

Viable homes: (D) a devkit-agt copy of the path rule with a parity test in devkit-docs, which can import devkit-agt;
(E) a new entry-point group devkit-agt reads and devkit-docs fills with `in_remark_store`. devkit-core (A) and a
devkit-agt-owned shared definition (C) conflict with the ownership statements above; a devkit-agt import of
devkit-docs (F) is forbidden.

## 2. The RULE-markdown-link fix (Q2)

- Discovery: `packages/devkit/src/devkit_agt/features/rules/services/builtins/markdown_link/rule.py:95-120` reads
  every `.md` file `find_files` returns (`rules/repositories/workspace/cache.py:382-420`); no remark exclusion.
- Report: broken links are ERROR findings, `fixable = candidate is not None` (`rule.py:193-198`); `file:` links are
  `fixable=False` (`rule.py:173-182`), the existing "report, no repair" state. Unfixed ERROR findings fail the run
  (`services/evaluator.py:52-53`) - already true today for a broken remark link without a candidate.
- Fix: `rule.py:203-229` rewrites every file with a candidate repair through `ctx.cache.write_text`; it does not
  consult a per-finding fixable flag, so check and fix must change together.
- Only `[rules] exclude` (hides files from all rules), per-rule severity and pinned paths exist as skips; none is a
  per-path "report, never fix".
- Output contract: `docs/development/reference/rules.md:115-128` (violation line; status `open`, `fixable`, `fixed`),
  `:170-171` (JSON keys). A remark finding with `fixable=False` and its own remediation needs no new field.
- `devkit docs remarks` has `add`, `list` and `renew` only (`CAP-DOCS-volatile-remarks` section 4.1); a link in a
  remark body changes by an authored edit of the file (`CAP-DOCS-volatile-remarks#authored-resolution`).

## 3. Other devkit-agt writers (Q3)

- `relocate_links` (`rules/repositories/workspace/relocation.py:159-231`) writes only the files its caller passes;
  its sole caller is devkit-spec's handoff (`rewrite.py:185`), whose `markdown_files` prunes remark stores since
  `SPEC-handoff-skips-remark-files`.
- `cache.write_text` (`cache.py:187-215`): its only rule caller is the markdown-link fix (`rule.py:227`).
- Generated artifacts write only declared `owns`/`updates` paths (`features/generated/repositories/registry.py:91-92`);
  no configuration in `packages/` declares a remark path.
- Hooks, local config, compact logs, maintenance history, workflow records, worktree metadata, read sessions, facts
  memo and snapshots write outside the docs tree (targets read at call sites, resolvers not traced).

- Other packages' rule fixers (all through `ctx.cache.write_text`, challenger round 1): devkit-docs
  `governance/usecases/id_convention.py:868`, `document_reference.py:562,573` (indexed documents and quick
  references; remark stores are skipped by `in_remark_store`), `spec_format.py:461` (kind directories,
  `:336-351`), `traceability_link.py:177` (indexed documents); devkit-spec `spec_progress.py:75`,
  `spec_lifecycle.py:101` (spec bundles) and `proposals/services/history.py:120` (handoff walk, remark stores
  pruned). None selects a file under a remark store.
- Path spelling: `cache.write_text` resolves symlinks (`cache.py:187-215`) and explicit targets keep their given
  spelling (`cache.py:403-420,436-438`); the predicate must see the on-disk path.

Conclusion: the markdown-link fix is the only devkit-agt writer that reaches a remark store.

## 4. Prior art

`SPEC-handoff-skips-remark-files` pruned remark stores from the handoff file walk, reported nothing for skipped files,
and pinned it with `test_leaves_remark_files_byte_identical`
(`packages/devkit-spec/tests/integration/features/proposals/test_proposal_handoff.py:847-868`, contract marker
`CAP-DOCS-volatile-remarks#authored-resolution`).
