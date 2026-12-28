# What enters a design context

Checked at `17044023551a56534a222bc43f530ea10aeb9862`. The only change from the assigned
`bb4e3000db4fb84c3e2cf56557c5b9607ffcf1ae` was the review status. Read the pickup and first
Scout record of ~~PROP-steering-and-intent-hierarchy~~ at
`b03b4ae3e229fcb0b4e6ab47d5f2bde8f607d169`. Only its reading question belongs here.
The sibling has no local or remote-tracking Development branch here and imposes no order.

## Discovery and checks

Both early Scouts and the brief-only alternative used a common snapshot pair. Tree
`a52e364750ec33a7275238642fe63abcdeff9480`, real index digest
`03201bef5168e97f9a2599349bf916432eb912b3` and HEAD matched. The tree comparison was empty.
The timing Scout disclosed an initial broad keyword query over three named ADR IDs in
`docs/` and `.devkit/` within this worktree that influenced its follow-up reads. Discarded
that entire return as evidence. The independent route below starts with the assignment's
named clauses and the entry files. Neither Scout reported outside reads.

- Ran `uv run devkit docs list --file` on the Adaptive skill, SDD context and choices
  repository entrypoints. The first reaches `UC-advance-an-idea`, `CAP-DLV-adaptive-development`
  and `CAP-HARN-agent-guidance`. The second reaches the guidance owner. The last reaches
  `CAP-DOCS-document-model` and `DESIGN-choice-identity`.
- Compared `docs choices` by those capability owners and `CAP-DOCS-document-lookup`, by
  documents, harness and delivery areas and by subject. Delivery reported 19 delegation
  rows and one writing row. The other areas had none. Read all four local Intent records,
  including the explicit orchestration and SDD discovery exceptions. This checkout has
  no package docs tree, no project Steering directory and no active spec listing.
- Checked `docs show`, one-hop incoming and outgoing paths and decisive ADR trace details.
  The Adaptive Host rule links back to `ADR-adaptive-host-discretion` §4. The permission to
  choose the sequence and the certain-loss test both matter. Neither the request to split nor
  the cost sample establishes certain loss. The extension route and `CAP-DLV-adaptive-kernel`
  still let the Host choose its orchestration aids. The managed Adaptive context and
  delegation reference call the present limits exhaustive. Update both if timing binds.
- Followed incoming supersession pages with `docs refs <ID> --supersedes --direction in -n 0`.
  `ADR-steering-documents` §4 still describes background. Listing belongs to docs under
  `ADR-retire-native-approval-and-moved-ownership-clauses` and `ADR-paired-development-installation`.
  `ADR-namespace-steering-directories` permits package copies and provider mirrors.
  `ADR-namespace-steering-registers` localizes glossary, synonym and UX registers.
  `ADR-purpose-grouped-docs` locates all of those under background. `ADR-grouped-docs-only`
  replaces the transition. No earlier layout becomes a second source.
- `ADR-direct-scout-discovery` §4 replaces only the early Scout clause of `ADR-decision-context`.
  No later replacement appeared for that discovery decision, `ADR-adaptive-host-discretion`,
  `ADR-human-decision-authority` or `ADR-intent-records`. Direct early evidence can run before
  the caller finishes deciding what governs. The caller still checks original clauses.
- The provider mirrors the declared background directory. `uv run devkit get-context docs`
  returned two background summaries (23,504 and 1,475 bytes of Markdown on disk) and no package
  hints. Listing them would miss every new project goal. The scoped reader instead reads
  declarations from the document index snapshot. An area name in a path does not select
  a choice. The declaration, exact adoptions and qualifying links do. This resolves the
  area concern in the first Scout's return without changing lookup. The environment lock
  warning on read-only invocations did not prevent these results.

## Cost and compatibility probe

Run in memory with `uv run python -` in the worktree. Count only additional UTF-8 body
bytes delivered to the direction setter versus the same event stream with no new read
(0). A design event includes the start of a delegated outcome. The empty stream is the
routine fix. Other events represent loss, edit, removal or addition before reuse.

```python
from devkit_docs.features.documents.repositories.choices import source
goals = {"access":"Keep checkout usable with a keyboard.\n",
         "price":"Make the full price visible before payment.\n"}
for events in ("dd", "", "d", "dld", "ded", "drd", "dad"):
    now, seen, reads = dict(goals), {}, []
    for event in events:
        if event == "l": seen = {}
        if event == "e": now["price"] = now["price"].replace("full", "final")
        if event == "r": del now["price"]
        if event == "a": now["new"] = "Offer receipts.\n"
        if event == "d":
            reads += [len(v.encode()) for k,v in now.items() if seen.get(k) != v]
            seen = now.copy()
    print(events or "routine", len(reads), sum(reads))
for root in ["docs", "docs/packages/shop"]:
    for parent in ["", "cart/"]:
        for text in (goals["access"], "Subject: price\nOwning area: cart\nScope: all\nChoice: #price\n\n## Price\nVisible.\n",
                     "Choice: by card\n", "```\nChoice: by card\n```\n",
                     "---\nstatus: retired\n---\nold\n"):
            s = source(f"{root}/direction/steering/{parent}price.md", text, None)
            print((s.name, len(s.declarations)) if s else None)
```

| Event stream | Bodies | Extra bytes |
| --- | ---: | ---: |
| Outcome then design in same context | 2 | 82 |
| Routine fix | 0 | 0 |
| Fix opens a design choice | 2 | 82 |
| Context lost | 4 | 164 |
| Second topic edited | 3 | 127 |
| Second topic removed | 2 | 82 |
| Topic added | 3 | 98 |

On this checkout the added body cost is zero even for design. These are controlled
examples of context payload, excluding enumeration, freshness I/O and any brief text.
They measure neither model quality nor wall time. The sample cannot justify a cap.

The source reader returned declaration counts 0, 1, 1, 0 and no source for the five
inputs at each of the four homes. Both project paths produced `global/steering/price`
and both package paths `shop/steering/price` in separate trials. Never create both
same-root copies at once. A visible declaration keyword can be parsed even in prose.
Fence examples or rephrase labels. No new parser or inference from prose is required.
The probe calls the current reader, without exercising full CLI diagnostics or an installed
agent. Development should check those separately.
