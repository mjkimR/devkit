# Return from Planning for decomposition

Read as the Host when a Planning run returns a draft with `needs_decompose: true` ([Planning](planning.md) step 1). Run the steps in order; decompose by the [repository Backlog](backlog.md) rules.

1. Establish authority to merge the return under the Git policy, reusing existing authorization for these exact effects. The return is not `plan-accept`; never manufacture one for it.
2. Merge it from the base with `devkit integration prepare plan-<slug> --route local`, then `devkit integration integrate plan-<slug> --route local` (adding `--expected-digest <digest>` from the preparation under `dev-integration = "ask"`), or through a PR when policy requires one. The unit integration path of `spec-integrate` cannot integrate a draft. Before merging, confirm the return changes no capability or invariant document.
3. Verify the returned draft with `devkit spec proposal check <slug>` and compare the source before writing.
4. Create the children with `--decomposed-from`. Leave unrelated branches alone.
