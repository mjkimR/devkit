# Moonshot return and classification

Brief: the goal and success outcomes in neutral words (link autofix leaves remark files byte-identical, broken links
stay visible, one definition that cannot silently drift, every other automatic writer covered), hard invariants (no
lint -> remark-owner dependency, no broken published output contract, nothing destructive) and sizing (S, low
Development effort). No repository, contract or architecture content.

## Return (summary)

- Design 1 (recommended by moonshot): a lint-owned `WriteGuard` interface filled by the composition layer with the
  remark owner's predicate; every lint writer goes through one `applyEdits` funnel that skips guarded paths and
  reports them as unfixed with a hint; a cross-package byte-identity test and a source scan against direct writes.
- Design 2: the remark command writes an ownership marker file in the store; lint skips subtrees with a foreign
  marker.
- Design 3: move the definition to a shared lower-layer package both import.
- Variants: A owner frontmatter in each remark; B lint emits a fix plan and the remark command gains a `relink` mode;
  C fail-closed name match on the store directory; D CI byte-identity audit of `--fix` on a remark fixture; E a
  separate "findings in owned files" output category.

## Classification against the Planning design

| Divergence | Class | Route |
| --- | --- | --- |
| Design 1 predicate injection (entry-point provider) | better on axis 1 with evidence (option (a) keeps a second statement of the store path rule), blocked by no rule | raised: `Direction tradeoff: predicate home` (q1); the user chose (a), not adopted |
| Design 1 write funnel and source-scan test | no better: the markdown-link fix is the only devkit-agt writer reaching a remark store (evidence section 3); a funnel has no second consumer | counted |
| Design 2 ownership marker file | lacked context: the store layout is a capability contract (`CAP-DOCS-volatile-remarks#remark-location`: only `*.md` files in area directories) and a deleted marker silently re-enables writes | counted |
| Design 3 shared lower layer | no better than the entry-point option, and moves remark-store knowledge out of `devkit_docs.features.remarks` (`ARCH-05-2-components`) | counted |
| A owner frontmatter | lacked context: remark fields are a fixed contract; path identifies the store already | counted |
| B fix plan + `relink` command | no better: a command editing remarks contradicts the goal and the Out-of-Scope "no command resolves, scrubs or bulk-edits remarks" | counted |
| C fail-closed name match | no better: a third statement of the path rule | counted |
| D byte-identity test of check `--fix` on remark fixtures | better (proves the success outcome, matches `SPEC-handoff-skips-remark-files`) | adopted: Planning decision D4 |
| E separate output category | no better: a new output category changes the rules output contract for one rule; `fixable=False` already exists | counted |

divergences 9, raised 1, adopted 1
