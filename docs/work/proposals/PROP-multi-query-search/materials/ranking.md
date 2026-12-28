# Ranking comparison

At `26cdd023f4c0c420719ef855d5d3d96923e15c4d`, the Planning worker ran the existing
`SearchIndex.search` and `reciprocal_rank_fusion` in memory. No proposed CLI code ran.
The ranker consumed the following synthetic metadata in A–K order with empty bodies.

```text
sprite trim offset frame alignment
feet shift between frames animation glitch
feet movement tutorial
shift keyboard bindings
between jobs task scheduler
picture frames gallery
sprite animation editor
trim whitespace parser
offset printing guide
frame buffer depth
alignment text editor
```

Only A explains the trim offset. B names the symptom without the cause.
Use hybrid with the installed default model, similarity floor 0.35. In the first case the queries
are “feet shift between frames”, “sprite trim offset” and “frame alignment”.
In the second use “sprite sheet cropping” and “sprite trim offset”.
For a noisy case use “feet shift between frames animation glitch”, “trim offset”, “sprite alignment”
and “animation baseline”.

| Case | Original alone | Joined | Independent, outer k = 1 | First useful rank and relevant count in top five |
| --- | --- | --- | --- | --- |
| Symptom | B C F D J | A B F G J | A B J F C | absent/0, 1/1, 1/1 |
| Synonym | A G | A G H I | A G H I | 1/1 in all three |
| Noisy rewrite | B C F J D | B A G C K | A B G C H | absent/0, 2/1, 1/1 |


For the symptom the full individual lists are B C F D J E, A G H I and A J K F B.
Outer k = 60 gives the same top five here. Joined text can also work, but cannot distinguish
the two rewrites' contributions. For the noisy case the lists are B C F J D G E, A H I, A G K and B G. Outer k = 60
puts G ahead of both A and B because three weaker matches dominate. With k = 1, A and B tie
on two first places and key order favors A. The result depends on the key used to break the tie.
These measurements use only ranker keys. Document pins need a different fixture.

## Exact ID fixture

The worker supplied these two active capability records to `DocumentIndex.load` through
`files` and a reader, using paths in the demo area, empty bodies, no summaries and
no glossary files. Each line below pairs the synthetic ID with its title.

```text
CAP-DEMO-jitter  feet shift between frames
CAP-DEMO-trim    sprite trim offset
```

For lexical `search_documents`, the symptom alone returned only the jitter document.
Joining the symptom with the trim ID scored jitter 3.0323 ahead of trim 1.3930.
Searching for the trim ID alone pinned it first with a null score. For the target trim
document the first useful rank and relevant count at five were absent/0 and 2/1 in
the original and joined cases. The independent invocation should return 1/1 by pin.
Verify the new command at delivery with this fixture.

```sh
uv run devkit docs search "feet shift between frames" --query CAP-DEMO-trim --mode lexical --limit 1 --explain
```

## Counterexamples

| Method | [A, B] and [C, B], limit one | D eighth twice vs E first once | Cost or limitation |
| --- | --- | --- | --- |
| Best rank or truncate each at one | A by key or B lost | E | Discards corroboration or drops the winner |
| Sum reciprocal ranks with offset 60 | B | D at 2/68 beats 1/61 | Weak overlap can dominate an isolated strong match |
| Sum reciprocal ranks with offset 1 | B at 2/3 beats 1/2 | E at 1/2 beats 2/9 | Full rankings needed. Five eighths still beat one first |

The offset 1 is a simple positive integer satisfying both preferences, chosen for these examples.
It has no claim to global optimality. Repeating [C, B] verbatim must leave the result unchanged.
For three distinct queries that all rank a misleading document first, even the lower offset
gives it 1.5 against a lone first's 0.5. Retain provenance so the agent can inspect this case.

## Invocation cost

Repeat the eleven texts cyclically to 550 candidates with unique decimal string IDs 0 through 549.
Run with `OPENBLAS_NUM_THREADS=1`. Use the first one, three or six formulations from the symptom case
followed by “crop anchor”, “pixel jitter”, “animation baseline”. Share a loaded embedder in both arms.
Build one index per batch or one per query, keep all complete hit ID lists, and for two or more
queries apply the existing fusion function with k = 1. After one warmup take the median of five
`perf_counter` runs and a separate `tracemalloc` peak in KiB.

| Formulations | Shared ms | Separate ms | Shared peak KiB | Separate peak KiB |
| ---: | ---: | ---: | ---: | ---: |
| 1 | 18.96 | 20.46 | 979 | 979 |
| 3 | 22.52 | 66.22 | 979 | 997 |
| 6 | 25.06 | 116.39 | 979 | 999 |

Separate means separate library calls rebuilding the index in one warm process. The evidence
supports sharing construction and encoding. The small peak differences are inconclusive.
This excludes CLI startup, loading files, native allocations outside tracing, output and explanation
objects. Retaining every contribution can require space proportional to queries times candidates.
Delivery should compare both arms on the same machine with the same inputs and rerun with explanation.
