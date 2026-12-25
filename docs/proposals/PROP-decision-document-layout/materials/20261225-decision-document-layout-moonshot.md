---
id: MAT-decision-document-layout-moonshot
title: Independent alternative for finding protected choices
summary: "A brief-only designer proposed one address per choice, explicit adoption and a generated index. The comparison explains which parts carry over to source documents."
created_at: 2026-12-25
---

# [MAT-decision-document-layout-moonshot] Independent alternative for finding protected choices

isolation: brief only

The designer reported no tools, repository reads or changes. The host emulated isolation.

## Returned design

Organize documents by owner. Give each protected choice a permanent address with its existing ID, a
scope statement and the decision under one heading. Link background separately. Consumers name the ID
and local scope. An addition has its own identity and links to its parent. A feature can adopt decisions
from several subjects.

Generate a searchable index from headings and adoption records. Show ID, owner, applicable scope and
a passage link. Group by subject and nest local additions under the shared decision. Retrieve individual
passages. Keep old links and fragments working through compatibility pages or redirects. Rebuild on moves
and adoptions.

The designer assumed unique or qualifiable IDs, explicit scope and a publisher that can generate an index,
serve individual sections and preserve old addresses. The ongoing cost is maintaining adoption records.

Test a feature spanning two subjects, a shared choice, a local addition and an unrelated package. Move the
shared passage and add a second consumer. After a rebuild, fail on any lost link, missing choice from any
entry point, leaked local addition or need to load background or a whole document.

## Disposition

- **Better, adopted.** Derive a scoped view from owners and explicit links, group local additions under
  shared choices and return precise passage locations. Recheck moves and unrelated packages.
  `MAT-decision-layout-trials` measures the resulting reading cost.
- **Lacked context.** A published redirect service is absent from the local checkout lookup contract in
  `CAP-DOCS-document-lookup`. Repair live relative links and preserve IDs and aliases. Resolve passages
  against the current snapshot.
- **No improvement.** Giving every clause a new heading and permanent identifier would duplicate the
  addresses of already identifiable rules. `CAP-DOCS-document-model#rule-id` supplies one for each
  rule. A narrower clause can be located within its owner. Reuse existing subject links where they
  already express adoption. Per-consumer records for every inherited clause repeat that relationship.
