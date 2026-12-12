---
id: MAT-code-sweep-checklist-evidence
title: Code sweep evidence and counterexamples
summary: "Historical sweep dispositions, review cases and a byte trial for the eight area references."
created_at: 2026-12-12
---

# [MAT-code-sweep-checklist-evidence] Code sweep evidence and counterexamples

## Evidence at `567d14f8c395868c6a85494da845d0b52c942098`

Coordinates refer to each completed spec's `materials/findings.md` unless otherwise specified.
These are historical observations. A corrected disposition takes precedence over its initial candidate.

| Source and lines | What to keep | What to reject or qualify |
| --- | --- | --- |
| `SPEC-code-cleanup` 8–16, V3, V4, V6, V7 and V9 | Unused eager rendering, duplicate decoders, shared predicates and repeated read pools show real costs. V9 shows that even hidden copy can have a test consumer. | `cleanup.md` lines 18–20 and 82–106 already cover duplicate behavior, reachability and consolidation. V3 concerns an open operation and supplies no list benchmark. This sweep excluded MCP. |
| `SPEC-test-sweep` 16, 65–66, 87 and `SPEC-essential-package` review-01 lines 27–30, 69–73 | F6.1, F4a.1, F4a.2 and F4b.8 point to inactive patches and vacuous assertions. Review identified an inverted guard and a condition that accepted unrelated text. | A test name or a suspicion about emptiness is insufficient. Establish why the wrong behavior still passes. |
| `SPEC-test-sweep` 2, 17, 25, 35, 46, 61–63, 68–69, 74, 77, 93, 96–105, 113, 120, 132–136 | F2.1, F6.2, F5.5 and F1.4 call for measuring repeated or unnecessary setup. F8.5 and F8.7 illustrate inherited Git state. F5.15, F4a.4–5, F1.7, F9.9 and F4b.14 link placement to selection or ownership. | F1.4's denominator was corrected. F4a.5 retained file-writing tests and F5.5 retained the real CLI boundary. An automatic fixture may enforce essential isolation. |
| `SPEC-docs-drift-sweep` 5, 18, 42–43, 67–78, 90–91, 98–100 and `FB-docs-drift-sweep-follow-up-drift` lines 23–29 | D4 and W4 (including U3) concern help and docstrings. S2 and S5 compare guidance with actual output. The follow-up records a recovery command missing a required option. G8/G9 trace documented vocabulary into client filtering or display. | Checking runtime hints extends the same reasoning. The follow-up was a document. Q-A was reclassified as a dependency choice, so a missing import alone never establishes drift. |
| `SPEC-docs-compress-sweep` 51, 62–63, 114, 162, 169, 190 | DP1 identifies lost labels, DP2 pointer-only sections and DG13 transition prose. | DP2 had a paragraph to keep. DG13 retained facts by rewording. DA9 illustrates duplication and gives no independent basis for removing links. |
| `SPEC-docs-compress-sweep` 11–13, 32, 142, 145–152, 204–205 | K3–K5 needed test changes and BS4 had additional references and tests. DB16 would narrow a trigger. | S7 narrowed to only two copies. A search hit requires inspection. The scout's reference to automatic edits describes historical labels. The current skill proposes findings and applies nothing. |

## Comparison and review cases

Planning comparison within the existing one-reference-per-area design. A single addition under performance
would leave the MCP fragmentation prompt and CLI output prompt unchanged when either area runs alone.
Adding the decisions at the point of review gives each selected area sufficient context. A ninth reference or
shared execution procedure would change the agreed scope. Retain existing cleanup coverage.

| Input for Development review | Expected judgment | Counterexample to reject |
| --- | --- | --- |
| List returns full logs, a caller selects by ID and status and opens only one | Identify the wasted content and a summary plus keyed detail option. A changed default is a contract change. A private projection with identical effects can preserve behavior. | A bulk export needs every log. A forced get per item to select one still warrants a fragmentation check. A working concise mode may already solve the problem. |
| Patch after a by-name import, or empty results allowed by an always-true alternative | Show the lookup or failing input that escapes the assertion. | The caller reads the patched module attribute, or emptiness is the expected result. |
| Automatic build per case or a test placed outside the affected selection | Cite repeated cost or a skipped contract. | A real-process smoke test, an isolation fixture or distinct package integration coverage has a deliberate job. |
| A documented state silently disappears from a filter, or a recovery command omits a required argument | Cite the current promise and executable contradiction. | Intentional aliases, historical text or a code-only mismatch lack the required contradiction. |
| An otherwise redundant paragraph or moved heading has a test consumer | Name the affected check and preserve the constraint or expose the conflict for decision. | A compatibility promise, useful index or unique fact survives compression. A split that creates stubs stays together. |

## Byte trial

The source is the `code-sweep` skill under `bundles/devkit-essential`. Reproduce the baseline with
`wc -c SKILL.md references/*.md` in that skill directory at the revision above. The router is 11,207 bytes.
For each area, add the UTF-8 bytes of its illustrative sentence group below with one trailing LF.
The trial estimates available room only. Check actual delivered bytes against 12,288 per file.

| Area | Baseline bytes | Available bytes | Trial bytes after addition |
| --- | ---: | ---: | ---: |
| `performance` | 9042 | 3246 | 9450 |
| `mcp-surface` | 5965 | 6323 | 6311 |
| `cli-surface` | 4421 | 7867 | 4750 |
| `tests` | 8223 | 4065 | 8897 |
| `docs-drift` | 5130 | 7158 | 5418 |
| `docs-compress` | 2705 | 9583 | 3002 |
| `docs-split` | 2348 | 9940 | 2536 |
| `cleanup` | 9923 | 2365 | 9923 |

### performance

List retrieval: trace per-item bodies, raw blobs and nested trees from query to serializer to caller. If callers never see them, project fields internally and compare observable behavior. If callers select by summary and need only selected bodies, consider on-demand detail. Count any extra calls for the whole task to catch N+1. Changed output is a contract change. Defer redesigns and unmeasured speedups.

### mcp-surface

Distinguish a forced get for every item just to choose one (fragmentation) from optional detail for a chosen item. For heavy list responses, cite what callers read and compare an existing concise response_format with a summary plus keyed detail. Keep bulk access when the task needs all bodies. Identify clients before proposing a schema change.

### cli-surface

For lists emitting full bodies by default, compare bytes per run with the fields a caller uses to choose an item. Check for a summary mode with stable IDs and an on-demand show command or flag. Keep bulk exports. Account for scripts consuming the default as a contract change. Rate command necessity separately from output cost.

### tests

Check whether unused automatic setup or repeated builds and subprocesses dominate a parameter matrix. Cite invocation counts and timings. Check the actual tier selection and contract owner before reporting lost coverage or misplaced cost. Keep deliberate boundary tests. Trace inherited process settings, such as Git environment or repository discovery, to unintended state. Follow patch targets to the binding the caller reads, including imports by name. Show the counterexample a guard misses, such as all() over an empty result, an always-true fallback, or an inverted or overly broad match. Require evidence the expected behavior is lost before flagging a vacuous test.

### docs-drift

Treat help, public docstrings and recovery hints as claims. Check them against the parser and live behavior. Trace a documented status through producer and consumer to show an omitted or mislabeled value. Check the visible label against its intended destination even for resolving links.

### docs-compress

Check transition prose and pointer-only sections for a surviving fact, compatibility promise or navigation job. Before suggesting a cut, search tests and contract markers for the phrase, heading, count or path. Name any dependency and preserve the constraint or surface the conflict for decision.

### docs-split

Before proposing a move, search tests and contract markers for the path, heading, count or phrase. Name any dependency in the decision and preserve the constraint or surface the conflict.
