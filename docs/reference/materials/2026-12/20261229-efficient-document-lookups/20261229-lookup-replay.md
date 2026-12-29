---
id: MAT-lookup-replay
title: Grouped lookups and evidence filters
summary: "Two local replays compare process grouping, index reuse and choice tables. Two fresh readers check which evidence still needs an original source."
created_at: 2026-12-29
---

# [MAT-lookup-replay] Grouped lookups and evidence filters

On `ea91d75456bb52376cbd4d89e686cc3532c2acc6`, grouping either command removed most
of the elapsed time to collect complete output. Sharing the read within that process reduced it further.
The proposed text tables left **448 unresolved references** under a filter that retains complete evidence rows.

## Workload and timing

Use the five seeds from `MAT-choice-output-measurement` in order, each incoming then outgoing
at depth one. Use the first twelve queries of its knowledge-documents group in order with
`--limit 0`. Exclude the later default-limit repeat. All 22 standalone lookups succeeded with empty stderr.
The original two session logs were unavailable here. Their estimates remain historical.
The arithmetic checks out at 44 + 63 starts, with 19 removable by grouping choices and another 17 by
grouping paths. The 12-query sample saved 11 and the 10-query sample saved 9.

Run each group serially in the order below, then in reverse. Time from constructing process arguments
through capture and decoding with a monotonic clock. Start fresh processes each round. The second pass
reuses the warm checkout. No OS cache flush or isolated machine was available. Other agents worked
concurrently. Treat these as process-cold measurements repeated against a warm filesystem.

| Workload | Process starts | First pass (s) | Reverse pass (s) |
| --- | ---: | ---: | ---: |
| Paths, separate | 10 | 16.298 | 16.242 |
| Paths, one process | 1 | 3.822 | 3.740 |
| Paths, one process and one index | 1 | 2.969 | 2.812 |
| Choices, separate | 12 | 20.373 | 21.142 |
| Choices, one process | 1 | 4.965 | 4.741 |
| Choices, one process and one source snapshot | 1 | 3.123 | 3.112 |

1. From a Python parent run `uv run --no-sync devkit docs` with each argument vector using
   `subprocess.run`. Save the exit code, stdout and stderr per vector.
2. For each grouped observation start one `uv run --no-sync python -c` child. Send the ordered
   vectors as compact JSON on stdin. Use Click's `CliRunner.invoke` on
   `devkit_docs.features.documents.cli.graph.paths_cmd` or
   `devkit_docs.features.documents.cli.choices.choices_cmd` per vector. Return one JSON triple
   per line and compare every triple with the first standalone pass. All matched, including graph handles.
3. For one read only, wrap the imported `read_index` in `usecases.graph` or `snapshot` in
   `usecases.choices` with `functools.cache` inside that disposable child. Leave the selection,
   paging and rendering code unchanged. A shipping implementation can pass one local read explicitly.
4. Time the display transformation separately as below. Input serialization, imports, process startup
   and result separation are in the group times. The child bypasses top-level CLI dispatch.
   Converting the vectors to the proposed object arrays and encoding and decoding them separately
   took 0.015 ms for paths (796 bytes) and 0.017 ms for choices (603 bytes) per iteration over 1,000 runs.
   Neither human authoring time nor the shipping validator was measured.

One shell tool call drove the entire timed replay. Either strategy fits one tool call per independent
group in actual work. No timing includes a model turn, reading time or a dependent detail call.
No timed query needed a retry. Summing serial savings would overstate a gain for concurrent Scouts.

## Four presentations of the same choice answers

Use the quoted-field transformation in `MAT-choice-output-measurement`, once per response page or
once for all twelve. For grouped text prefix each answer with `[REQUEST: position=1]` and LF,
incrementing the position. Count stdout in UTF-8 with line endings. Compare expanded bytes with input
before filtering. Both passes matched. Filter to whole lines starting with `[CHOICE:` or `[MATCH:`.
The filter tests loss of evidence, not a recommended way of preserving request boundaries.

| Configuration | Starts | Full bytes | Table bytes included | Filtered bytes | Dangling references |
| --- | ---: | ---: | ---: | ---: | ---: |
| Baseline | 12 | 266,971 | 0 | 250,128 | 0 |
| Grouping only | 1 | 267,238 | 0 | 250,128 | 0 |
| Tables only | 12 | 150,501 | 24,178 | 109,480 | 448 |
| Grouping and page tables | 1 | 150,768 | 24,178 | 109,480 | 448 |
| Grouping and one shared table | 1 | 137,390 | 10,704 | 109,576 | 448 |

These are paired transformations of the captured results. Add 0.002 s for full display or
0.011–0.013 s for encoding, checking and filtering to the collection times above.
The extra 13,378 bytes saved by a common table require retaining definitions outside each selection.
Separating pages keeps them independent but does not fix row filtering. With paths the same position
headers changed 4,531 bytes to 4,752. The hop/path filter retained 2,754 bytes in either case.
Position headers must survive any filter used to attribute grouped results.

## Recovery and readers

On `17f22028f` exercise the same disposable shared-read child in text and strict JSON.
Insert `CAP-DOCS-unknown` between a valid seed and incoming paths to
`CAP-DOCS-document-lookup` with limit one. Exits were 0, 2, 0. The middle lookup reported
`DOCS_ID_UNRESOLVED`. The last supplied a standalone next offset of 1 and a history command.
Use that missing ID as a choice owner, then area documents with limit one, subject document-use
with no limit and area docs. The owner yielded `DOCS_CHOICES_INCOMPLETE` with an empty page,
exit 0 or 1 under strict. The other three returned 0 with a continuation, a full page and an
empty page respectively. JSON retained notices and a separate error object on failure.
These checks exercise independent invocations in one process. Development must test the combined envelope.

On `a77a6b9ee` repeat the valid request on both sides of the missing ID in strict JSON.
Use incoming paths to `CAP-DOCS-document-lookup` with limit one and area documents with
limit two. The paired valid answers matched byte for byte. The exit sequences were
0, 2, 0 for paths and 0, 1, 0 for choices. Standalone continuations returned offsets
1 and 2 respectively. One graph detail call expanded the first handle to eight occurrences.
Encode the first two choice pages independently. They expanded back to 4,086 and 4,085 bytes
from 3,474 and 3,473 bytes including 698 bytes for each page's definitions.
The retry therefore needs no previous page, but filtering away its definitions still loses evidence.

For a second filter check on the same revision, take the first eight lines per selection.
Full output kept 84 choice and match rows in 66,947 bytes. Page tables kept 15 in 23,555 bytes.
The last eight lines kept 26 rows in both cases. The compact tails lost 36 references
(14,743 bytes versus 24,692 full). These are controlled filters, not recovered session commands.

Separately round-trip zero, one and two copies of a synthetic row with both fields containing
a quoted reference, a literal `@1`, an escaped backslash or the table terminator inside quotes.
Only long repeated strings produced tables. The experiment covers the sampled strings.
It does not establish that arbitrary free text can be parsed as sentinel fields.

Two fresh Scouts ran concurrently on `ea91d7545`. Each first answered from
`uv run devkit docs choices --subject document-use -n 0`, then verified originals.
The question asked what protects necessary information against a size target, which source
establishes that and what freedom remains over format and Scout discovery in SDD and Adaptive.

| Reader | First answer evidence | Lookup calls to first answer | Lost-output retries |
| --- | --- | ---: | ---: |
| Full | 4,664 bytes plus 73 launcher bytes | 1 | 0 |
| Page table | 2,742 bytes | 2 | 1 |

Both identified the priority and `ADR-documentation-purpose` §4. Neither claimed the complete
exceptions from the rows alone. The table reader piped the first result to a byte counter and
reran it to see the text. This is preparation friction, not proof of a comprehension error.
After mandatory verification both retained useful information over a size target, allowed format
choice within contracts and distinguished direct SDD evidence with caller checks from Adaptive
discretion. Compare the [original priority](../../../../direction/intents/documents/documents-in-development.md#priority),
`ADR-direct-scout-discovery` §4 and the Adaptive delegation limits.
Both had role instructions and setup context. This was one paired question with different
preparation, no blind rating and no evidence of a session-wide token reduction.
See historical Git `a904997095c23c453df8d4b2b9050d238a8f606a:docs/work/proposals/PROP-efficient-document-lookups/envelopes/scout-01.yaml` and historical Git `a904997095c23c453df8d4b2b9050d238a8f606a:docs/work/proposals/PROP-efficient-document-lookups/envelopes/scout-02.yaml` for coverage limits.

## Decision check for Development

On the implementation head run the same standalone and grouped workloads with the installed CLI.
Use the ordinary flags as the baseline on that same head. Prepare two pairs per condition
and reverse the order of the two strategies for the second pair. Every timed invocation starts a
fresh process. In the first condition do no explicit warm-up. In the second, run the identical
strategy and inputs once immediately before each timed observation and discard the warm-up.
Leave OS caches intact and record any existing memo. This distinguishes preparation, without
claiming cold storage. Time generation, startup, validation, rendering and separation together.
Record bytes, retries, preparation and tool calls. Map grouped warnings back to each affected
position before comparing with standalone results.

Outside timing, add a separate choice for area documents with limit one and an incoming
traversal of `CAP-DOCS-document-lookup` with limit one. Verify both totals exceed one
on the measurement head. If either does not, use a test workspace with at least two visible
area choices and two incoming hops. Continue only that request from offset one and compare with
the standalone page. Open one returned hop handle in a separate detail call. Require faster grouped collection in each condition
by the median paired difference, with no lost evidence or extra repair calls. If one command fails,
revisit that command alone before shipping. Preserve the evidence check even when elapsed times improve.
