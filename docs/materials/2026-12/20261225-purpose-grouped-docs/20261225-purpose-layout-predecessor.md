---
id: MAT-purpose-layout-predecessor
title: Recover the original layout proposal and its Planning evidence
summary: "Locate the accepted kind-first proposal, its decision, blueprint and review records at the source revision. Distinguish the retained trials from approval of any successor."
created_at: 2026-12-25
---

# [MAT-purpose-layout-predecessor] Recover the original layout proposal and its Planning evidence

At `fc24c986d29962ce18dca5d751a38791a9da4202`, ~~PROP-decision-document-layout~~
selected direct access by kind (B). The user replaced that direction with grouping by purpose
and keeping invariant documents under direction. The scoped lookup remains part of the request.
The prior gate and ~~PADR-direction-by-kind~~ apply only to the earlier plan.

The complete original bundle is Git tree `5a35290c2ac27b3e07e7731a0ca1a8a11792d167` at that commit.
Read the original request and decisions directly from its tree.

```sh
tree=5a35290c2ac27b3e07e7731a0ca1a8a11792d167
git ls-tree -r "$tree"
git show "$tree:proposal.md"
git show "$tree:target-docs.md"
git show "$tree:decisions/01-gate-plan-accept.yaml"
git show "$tree:decisions/PADR-direction-by-kind.md"
git ls-tree -r "$tree" -- envelopes/
```

The blueprint ~~PROP-decision-document-layout-target~~ includes the prior rule drafts, reader
inventory and upgrade cases. The envelopes retain the alternatives, answers, challenges,
rechecks and feedback review. Read any listed file with `git show "$tree:<path>"`.

The studies moved unchanged with their IDs. `MAT-decision-layout-trials` records the passage counts.
`MAT-decision-document-layout-moonshot` and `MAT-decision-document-layout-moonshot-02` preserve
the alternatives. `MAT-decision-tree-options` compares the trees. Its example D places invariants
under behavior. The successor changes that placement and needs its own review and acceptance.
