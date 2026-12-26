# Steering and Intent evidence

Working tree at `2e842cfed67796758b3d087df9f4150d6adbaa8c`. Compared both Scout snapshots
with `git diff --name-only`. Both were empty. HEAD, real index digest and working tree stayed equal.
The shell reported a uv lock warning on read-only calls. Each successful call below returned its own result.

## Existing inputs

- `uv run devkit get-context docs` listed two project background summaries and no other directories.
  The two Markdown files were 23,504 and 1,475 bytes. Neither is project direction.
  The checkout had no `docs/direction/steering/`, four Intent records and no package source to move.
  The incremental read on this checkout alone is zero. That gives no evidence about a populated collection.
- `uv run devkit docs choices --owner CAP-DLV-adaptive-development` returns the Host rule and
  `global/intent/adaptive-delegation` passages. `--subject delegation` includes distinct modes.
  The documents area and lookup owner were empty, so I checked the four Intent summaries and
  `--all-namespaces -n 0`. There were 19 delegation rows and one writing row. The latter protects
  one writer per file. No conclusion about other installations follows.
- `uv run devkit docs list --file packages/devkit-docs/src/devkit_docs/features/documents/repositories/choices.py`
  returned `CAP-DOCS-document-model` and `DESIGN-choice-identity`.
  `--file 'packages/shop/**'` reported `DOCS_ENTRYPOINTS_PATH_INVALID`.
  The repository reader captures text in one index load. Its `source` accepts shared and area Steering
  in each root and skips retired, superseded and rejected sources. Merely flattening the reader loses records.
- `uv run devkit docs graph schema` exposed Document, Unresolved, Interaction, ContentItem and Step,
  with up to three hops. `ADR-document-graph-projection` §4 keeps ordinary lookup independent.
  `ADR-direct-scout-discovery` §4 protects direct, progressive evidence lookup.

## Decisions still in force

I followed incoming `docs refs <ID> --supersedes --direction in -n 0` and read the replacements.

- `ADR-steering-documents` §4 retains summary-driven background reading and header limits.
  `ADR-retire-native-approval-and-moved-ownership-clauses` moves listing to docs.
  `ADR-paired-development-installation` changes lifecycle source names only for that clause.
- `ADR-namespace-steering-directories` §4 replaces the single-root restriction for background.
  `ADR-namespace-steering-registers` §4 allows package registers and namespaces their effects.
  `ADR-purpose-grouped-docs` §4 relocates these background paths and mirrors.
  `ADR-grouped-docs-only` §4 replaces the old-layout transition. Only grouped roots are live.
  The older name “steering” for background does not turn the registers into values.
- `ADR-intent-records` §4 preserves sourced statements, examples and discretion.
  `ADR-human-decision-authority` §4 preserves package limits and protected choices.
  `ADR-decision-context` §4 leaves Adaptive discovery optional. Only its early Scout briefing
  requirement changed. `ADR-adaptive-host-discretion` §4 protects sequencing. The proposed exception
  needs an explicit decision even if loading is cheap. No later replacement was listed for the latter,
  authority, Intent records, direct discovery or graph projection.

## Reproducible comparison

Ran the following in memory with `uv run python -`. These are controlled fixture counts, independent of
model performance, tokenization, disk latency and live user sessions. They exercise the proposed cases,
without implementing the command. The pattern fixture uses terminal `**` only. The Python in this workspace
lacks `PurePosixPath.full_match`. The example therefore compares the prefix a segment at a time.

```python
from fnmatch import fnmatchcase
from graphlib import TopologicalSorter, CycleError
sources = ["Keep checkout usable with a keyboard.\n", "Make the full price visible before payment.\n"]
print("direction bytes", [len(x.encode()) for x in sources])
for case, events in [("outcome", ["design","design"]), ("fix", []), ("fix expands", ["design"]), ("context loss", ["design","loss","design"]), ("edit", ["design","edit","design"])]:
    seen=set()
    sizes=[]
    for event in events:
        if event=="loss": seen.clear()
        if event=="edit": seen.discard(1)
        if event=="design":
            sizes.extend(len(x.encode()) for i,x in enumerate(sources) if i not in seen)
            seen.update(range(len(sources)))
    print(case,len(sizes),sum(sizes))
patterns = {"base": ("all", ["**"]), "shop": ("all", ["packages/shop/**"]), "cart": ("adaptive", ["packages/shop/src/cart/**","packages/shop/tests/cart/**"]), "cross": ("all", ["packages/*/src/cart/**"]), "other": ("explicit", ["**"])}
src = "packages/shop/src/cart/total.py"
for files in [[src], [src, src.replace("/src/","/tests/")], [src.replace("/cart/","/stock/")], [src.replace("shop","books")]]:
    hits = {k:[(p,f) for p in pats for f in files if len(f.split("/"))>=len(p.split("/")) and all(fnmatchcase(a,b) for a,b in zip(f.split("/"),p.split("/")[:-1]))] for k,(mode,pats) in patterns.items() if mode in ["all","adaptive"]}
    print(files, {k:len(v) for k,v in hits.items() if v})
g = {"cart":["access","price"],"access":["common"],"price":["common"],"common":["d"],"d":["e"],"e":["f"],"f":[]}
for change in [{},{"d":["missing"]},{"f":["cart"]}]:
    adj=g|change
    missing={v for vs in adj.values() for v in vs}-set(adj)
    if missing: print("missing",missing); continue
    try: print("ordered nodes",list(TopologicalSorter(adj).static_order()),"arcs",sum(map(len,adj.values())))
    except CycleError: print("cycle")
```

| Event sequence | Extra full reads over on-demand background only | UTF-8 bytes |
| --- | ---: | ---: |
| Delegated outcome then another design choice | 2 | 82 |
| Routine spelling fix | 0 | 0 |
| Fix reveals public behavior choice | 2 | 82 |
| Design after context loss, including initial reads | 4 | 164 |
| Refresh second file, including initial reads | 3 | 126 |

The edit simulates an equal-size replacement. The baseline has zero extra direction reads in both tasks.
Loading both files on every task would also charge the routine fix 82 bytes. No cap follows from this sample.

| Adaptive application | Distinct declared sources | Retained path reasons |
| --- | --- | --- |
| Shop cart | base, shop, cart, cross | 1, 1, 1, 1 |
| Shop cart and its test | base, shop, cart, cross | 2, 2, 2, 1 |
| Shop stock | base, shop | 1, 1 |
| Books cart | base, cross | 1, 1 |

Here `cross` is a separate project declaration. Remove that row for the three-source request.
The shop patterns stay in shop. The explicit-only record never enters these adaptive applications.
These counts assume one selected passage per record and a satisfied Situation. They test routing,
independently of authority. Direct `Applies` can also reach cart without paths and must merge its reason.

The topological check returned seven unique nodes and seven arcs. The two branches reach `common`
twice and `f` is five edges away. Replacing a link reported missing, and a back edge reported a cycle.
The check validates the shape. The reader must also isolate bad edges and return usable choices.

## Authoring and moving an Intent

The following is a paper comparison using that seven-record fixture.

| Action | Explicit links only | Patterns and purpose through choices | Also project content into Cypher |
| --- | --- | --- | --- |
| Cover cart source and tests | Adopt in each relevant feature or inspect unadopted summaries | Two patterns on one record, two parent lines | Same Markdown plus reader and schema tests |
| Move cart to another area, same root and stem | One move and update any physical links | Same move, no key rewrites, refresh path and offsets | Also rebuild projected nodes and edges, retest namespace views |
| Audit cart through both branches | Follow prose manually | Seven keys, seven edges in one closure before paging | One bounded join can compare both direct parents, at least two queries for a five-edge path |

A possible projection mirrors the interaction content model with `Intent`, `Passage`, `SELECTS` and
`ADVANCES`. The proposed query below illustrates one short audit. It is outside the installed schema.

```text
MATCH (p:Passage)<-[:SELECTS]-(i:Intent {key: $key})-[:ADVANCES]->(a:Intent)
RETURN p.owner AS passage, a.key AS purpose
```

It would multiply passage rows by parent count and would need source positions and status for every edge.
It removes no declaration or move work. An engine-independent choice result already answers the requested
audit with both reasons and full ancestry. Keep one resolver and leave the graph schema intact.
