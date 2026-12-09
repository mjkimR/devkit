---
reconcile_id: REC-docs-sweep-follow-ups
status: resolved
targets:
  - file: docs/architecture/ARCH-05-1-containers.md
    resolution: modified
  - file: docs/architecture/ARCH-08-2-resource-taxonomy.md
    resolution: modified
  - file: docs/capabilities/viewer/CAP-VIEW-repository-viewer.md
    resolution: modified
  - file: docs/domain/delivery/DOMAIN-feedback-lifecycle.md
    resolution: modified
  - file: docs/usecases/delivery/UC-drive-development-to-integration.md
    resolution: modified
  - file: docs/usecases/delivery/UC-route-development-intent.md
    resolution: modified
  - file: docs/usecases/distribution/UC-snapshot-bundle-sources.md
    resolution: modified
related_domains: [DOMAIN-feedback-lifecycle]
formal_docs:
  design: "none: no design document covers the viewer script, the advisory texts or the retargeted citations"
  operations: "none: no operations document describes viewer dependencies or feedback status handling"
---

# Reconcile: `SPEC-docs-sweep-follow-ups`

## Living Spec reflection

- `ARCH-05-1-containers`: the devkit-docs container **Contracts** line adds `CAP-DOCS-docs-bundle` (Host Tier A grant).
- `ARCH-08-2-resource-taxonomy`: the Author-Declared Auto-Selection decision drops its copy of which built-in bundles
  declare `auto_select` and cites `CAP-DIST-content-packages` section 4, whose table owns that list (Host Tier A grant;
  finding DG6 of the sweep).
- `CAP-VIEW-repository-viewer` section 6.1 prose: collecting the frontend source in a task worktree uses the primary
  checkout's dependencies through a link. The rule `CAP-VIEW-repository-viewer#unavailable-frontend-source` keeps its
  text: it still holds when the dependencies are missing after the lookup (spec assumption 4), and
  `test_contract_index_in_a_worktree_without_dependencies_anywhere_is_unavailable` adds evidence for it.
- `DOMAIN-feedback-lifecycle`: eight feedback capture policy citations name `CAP-DLV-project-policy`, which owns the
  policy since the sweep; `related_capabilities` adds it and keeps `CAP-HARN-agent-guidance` for the §4.5 playbook
  citation, which still holds. The domain statements are unchanged.
- `UC-route-development-intent`: extension 1a and its scenario cite `CAP-DLV-backlog-and-milestones` for the Backlog
  actions and the milestone, priority and size order.
- `UC-drive-development-to-integration`: the local-orchestrated batch check (extension 1b) and the final landed
  verification paragraph cite `CAP-DLV-delivery-workflows` §4.8.
- `UC-snapshot-bundle-sources`: provider replacement/reinstall and override preservation cite
  `CAP-DIST-in-repo-bundles` §7, which owns both since the sweep; the use case frontmatter `capabilities` is unchanged.
- Quick references outside the Living Spec: `docs/development/reference/viewer.md` describes the lookup and the
  `install` link removal; `packages/devkit-docs/README.md` cites `CAP-DOCS-docs-bundle` instead of instruction and
  template counts.

No user-visible behavior beyond the viewer script changed: the advisory texts of `accept.py`, `backlog.py` and
`document_reference.py` change only the asset they name, and no capability states those texts verbatim
(`CAP-DLV-proposal-authoring` describes the codes, not the fix wording).

## Design, domain and operations impact

- Domain: `DOMAIN-feedback-lifecycle` citations retargeted (above); no statement changed.
- Design and operations: none, see the frontmatter reasons.

## Planned direction

The targets hold no `[planned]` rule or `status: planned` frontmatter this change delivers; none was touched.

## Entrypoints

`devkit spec entrypoints derive` proposed every boundary path for `CAP-VIEW-repository-viewer` and the three use
cases; all are rejected. `scripts/viewer.sh` is already an entrypoint of the `CAP-VIEW-repository-viewer` section 6.1
rules, and the other paths are tests, ignore rules, a README or advisory texts of other capabilities, which the change
edits without making them implement these documents. No entrypoint changed.

## Deferred work

None in scope. Outside it: the comment above `[git] setup` in `.devkit/config.toml` still says a worktree without
frontend dependencies reports the viewer source unavailable; it remains true when the primary checkout lacks them too
and was not in the write scope.

## Source feedback

- `FB-split-follow-up-citations`: resolved; every named citation retargeted, verified by `devkit rules check --ci`
  and the AC-01/AC-02 reads.
- `FB-rejection-runtime-texts-name-gate-rules`: resolved; `git grep "sdd-proposal Gate rules" packages/devkit-spec/src`
  prints nothing and `test_backlog_guard.py` asserts the new reference.
- `FB-rule-slug-remediation-incomplete`: resolved; the remediation names the `capability-writing` Rule IDs steps,
  verified by a `RULE-document-reference` probe on an invalid slug.
- `FB-evidence-strict-needs-viewer-deps-in-worktree`: resolved; `devkit docs evidence --strict` in this worktree
  without a manual symlink exits `0` with `uncollected=0` and a clean `git status`, and `test_viewer_script.py`
  covers the link, the unavailable case and `install`.
