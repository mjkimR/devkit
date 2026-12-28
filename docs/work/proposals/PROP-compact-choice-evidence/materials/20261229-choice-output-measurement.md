---
id: MAT-choice-output-measurement
title: Repeated output in Planning sessions and decision lookups
summary: "Two Planning sessions show how much tool output repeated verbatim. A separate replay measures the byte cost of repeating evidence inside one docs choices response."
created_at: 2026-12-29
---

# [MAT-choice-output-measurement] Repeated output in Planning sessions and decision lookups

Exact line repeats accounted for **4.7% and 5.3%** of recorded execution output in two Planning sessions.
In a separate replay, sharing long evidence fields within a page reduced five nonempty responses by **34–60%**.
The workers already filtered responses with `head`, `cut` or `tail`. Applying the replay percentages
to whole sessions would overstate the evidence for savings.

## What the workers received

The sample covers two complete Codex Planning workers from 2026-12-28 under one parent. Neither session
compacted its history. Counts exclude the parent and other agents' sessions.

| Measure | `multi-query-search` | `knowledge-documents` |
| --- | ---: | ---: |
| Execution tool calls | 56 | 86 |
| Estimated `devkit` invocations including help | 56 | 68 |
| Estimated discovery invocations (`docs` and `get-context`) | 44 | 56 |
| `get-context` | 4 | 2 |
| `docs list` | 5 | 7 |
| `docs show` | 5 | 9 |
| `docs choices` including one `--help` per worker | 11 | 14 |
| `docs refs` | 5 | 12 |
| `docs graph` | 14 | 11 |
| `docs search` | 0 | 1 |
| All recorded execution output, bytes | 414,841 | 700,397 |
| Repeated lines first seen in the same response, bytes | 2,532 | 4,945 |
| Repeated lines already seen in earlier responses, bytes | 16,797 | 32,513 |
| Total repeated line bytes | 19,329 | 37,458 |
| Identical whole responses after the first, count and bytes | 3 (204 B) | 4 (285 B) |

One execution can run several commands or retrieve cached text. The CLI estimates count literal commands
in shell helper arguments and expand fixed loops. Of the 10 and 13 estimated `docs choices` queries,
8 and 12 came from loops. Counts exclude commands quoted in heredoc data and stored results displayed
again. Dynamic command construction can hide calls. Static counts cannot establish which conditional
commands ran or succeeded.

For each worker, pair `functions.exec` calls and outputs by `call_id` in `response_item` events only. Join text blocks with LF.
Remove only the prefix matching `^Script completed[^\n]*\nWall time[^\n]*\nOutput:\n`. Keep other wrappers,
cached text and any logged truncation. Count UTF-8 bytes across all commands, including file reads.

Split each response into lines with endings preserved. Count each nonblank line of at least 20 bytes
after its first exact occurrence in that worker. Give earlier responses precedence over repeats within the
current response. Whole-response comparisons overlap this measure and contribute no extra bytes to the total.
Lines with different prefixes can still repeat long fields. Repeated reads can also serve a verification need.

### How much of the visible output could this encoding change?

Applying the encoding below to complete, visible evidence rows in each recorded response gave a much
smaller effect than the unfiltered replay. A row had to start with `[CHOICE:` or `[MATCH:` and end with
`]` after stripping trailing whitespace. Only one response per worker had qualifying rows.

| Visible evidence | `multi-query-search` | `knowledge-documents` |
| --- | ---: | ---: |
| Complete rows | 3 | 1 |
| Complete row bytes | 2,954 | 985 |
| Partial rows excluded | 14 | 1 |
| Bytes saved after including the table | 1,267 | 0 |
| Share of all recorded execution output saved | 0.31% | 0% |

The reconstructed rows matched byte for byte. This estimate excludes folded rows and fragments in mixed
tool output. It cannot show how the workers would have filtered a different format.

## Replaying individual lookups

At revision `7fca56071`, run `uv run devkit docs choices` with each argument list below. Use the default text
format and capture stdout bytes including line endings before shell filters. Exclude stderr. These forms come
from the workers and their parent's draft work. Each row represents one query form regardless of frequency.

| Arguments | Original bytes | Bytes including the table | Reduction |
| --- | ---: | ---: | ---: |
| `--area documents` | 15,972 | 10,540 | 34.0% |
| `--area docs` | 49 | 49 | 0% |
| `--area search` | 49 | 49 | 0% |
| `--subject document-use -n 0` | 4,664 | 2,742 | 41.2% |
| `--subject spec-history -n 0` | 6,149 | 3,406 | 44.6% |
| `--subject document-use` | 4,665 | 2,743 | 41.2% |
| `--owner CAP-DOCS-document-lookup --mode adaptive` | 14,000 | 5,586 | 60.1% |

Both 49-byte responses had no matches.

### Replaying the workers' query sets

The second replay grouped the recoverable queries by worker at the same revision. These queries overlap
the table above. The totals below measure unfiltered stdout, with a separate table for each invocation.
All 21 invocations exited with code 0 and empty stderr. Each encoded response expanded to its original bytes.

| Worker | Queries replayed | Original bytes | Encoded bytes | Reduction | Original → encoded without `--all-namespaces` |
| --- | ---: | ---: | ---: | ---: | ---: |
| `multi-query-search` | 8 of 10 | 187,951 | 110,198 | 41.37% | 68,556 → 35,498 |
| `knowledge-documents` | 13 of 13 | 282,943 | 161,041 | 43.08% | 163,548 → 86,341 |

Run each value separately with `uv run devkit docs choices --limit 0`, except for the last query.

- For `multi-query-search`, replay `--area` for `search` and `documents`. Run `--owner` with `--mode sdd`
  for `CAP-SRCH-document-search`, `CAP-DOCS-document-search` and `CAP-DOCS-document-model`.
  Run `--all-namespaces` once. Run `--subject` for `document-use` and `spec-history`.
  Two other subject queries could not be verified and were omitted.
- For `knowledge-documents`, run `--subject` for `document-use`, `deterministic-checks` and `release-compatibility`.
  Run `--area` for `documents` and `governance`. Run `--all-namespaces` once. Run `--owner` for each of
  `CAP-DOCS-documentation-ownership`, `CAP-DOCS-document-model` and `CAP-GOV-spec-rules` in both
  `--mode sdd` and `--mode adaptive`. Finally, repeat `--area documents` with the default limit.

### Encoding and checking one response

1. Match `\b(basis|route)=("(?:\\.|[^"\\])*")` on the raw bytes. Count each distinct pair of field name and
   quoted value, including the quotes.
2. For pairs occurring at least twice with a quoted value of at least 80 bytes, assign references
   `@1`, `@2`, … in order of first occurrence. Replace just the quoted value on every matching row.
3. If any pair qualifies, prepend a table. Use `[FIELD VALUES]` and `[/FIELD VALUES]` on separate lines around
   one line per pair, such as `basis @1="original value"`. End every line with LF.
4. Parse the table and expand each reference by field and number within this response. Compare the reconstructed
   bytes with the original stdout. All seven comparisons passed.

The sample contained no conflicting table delimiters or literal unquoted references. A general encoding would
need to handle both. Filters can separate references from their definitions. The replay measured neither how
well agents follow those references nor whether they need extra lookups. It establishes no reduction in
CLI calls, model tokens or end-to-end session cost.
