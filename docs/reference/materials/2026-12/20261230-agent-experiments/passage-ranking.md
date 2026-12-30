---
id: MAT-passage-ranking
title: "Document and Knowledge retrieval after adding passage boosts"
summary: "Fifty English query pairs compare hybrid search before and after integration on two corpora. Eight Knowledge lookups check rank retention."
created_at: 2026-12-30
---

# [MAT-passage-ranking] Document and Knowledge retrieval after adding passage boosts

## Product comparison

The M prototype in `MAT-agent-search-trials` pooled query terms. The implementation in
`SPEC-passage-ranking` keeps each distinct expansion's vote and its explanation.
It boosts the first 60 eligible hybrid results per expansion using title, summary, ID,
heading, passage and reference evidence. All eligible results remain available for voting.
The boost applies before combining ranks and applying the output limit.
See `CAP-DOCS-document-search` for the current contract.

Join `measurements/passage-ranks.csv` to `measurements/questions.csv` by numeric ID.
Use the same q1 and q2 in order. Score the expected path once per question.
Zero denotes absence from the first ten. Count ranks 1–3 for Hit@3.
For MRR@10 average reciprocal ranks over all 50, assigning zero to misses.

| Corpus | Glossary | Hybrid top three | With boosts | Hybrid MRR@10 | With boosts |
|---|---|---:|---:|---:|---:|
| Workspace | On | 29/50 | 37/50 | 0.4900 | 0.5933 |
| Frozen | On | 30/50 | 37/50 | 0.5057 | 0.5921 |
| Frozen | Off | 32/50 | 36/50 | 0.5145 | 0.6148 |

For the workspace comparison, call `search_documents` with q1, q2 as the sole extra query,
default scope, auto resolving to hybrid, and limit ten. The baseline used `ce33449ce`.
The integrated run used `cbc830f8d`. Both included the six then-untracked role context files
retained alongside this report. Neither included this report or its Knowledge update.
Running the new code on the pre-merge workspace gave the same 50 ranks as the integrated run.

Ten workspace targets entered the top three. Two left. Question 11 about temporary memo expiry
moved from second to fourth. Question 49 about general-purpose subagent placement moved from third to seventh.
The 74% result falls short of the 95% goal. The queries informed tuning, so this is a regression baseline
for these targets. It cannot estimate performance on unseen questions.

## Frozen replay

Use the 421 documents at `0b08a90da` from `MAT-agent-search-trials` and the original prepared English
pairs per glossary setting. Rank the same fields through hybrid SearchIndex with minimum similarity 0.35,
with and without the document boost. Questions 11, 30 and 49 left the top three in both settings.
The earlier prototype reached 40/50 with expansion and 41/50 without it on this snapshot.

The 38/50 figure for glossary on in the reconciliation record of `SPEC-passage-ranking` predates
the fix for blank lines before the first heading. The final replay rows give 37/50.
Use the final rows for future comparisons. The ranking times in milliseconds cover index construction
and ranking only. The runs were separate and machine load varied.

## Knowledge and CLI checks

Use `measurements/passage-knowledge.csv` with Knowledge as the only kind, one query per row and limit three.
Match the canonical address. Both workspace versions placed six intended pages first and two second.
The first seven queries came from `MAT-role-context`. Adding the eighth page changed the competition
since that earlier seven-page check. The eight-page sample shows rank retention only.
It leaves discovery among many related pages and spontaneous agent use untested.

The post_documentation_rank column repeats the lookup after the accompanying edit to
`KN-retrieval-query-design`, using the same integrated code. All eight targets stayed in the top three.
`KN-moonshot-baseline` moved from first to second. Keep this corpus change separate from the code comparison.

The CLI comparison alternated the baseline and fixed candidate executables against the same pre-merge
workspace. Discard the first run of each and take the median of six fresh processes with two queries,
JSON explanations and limit three. Capability search with question 49 took 707 ms before and 737 ms after.
Knowledge search with “shorter agent instructions” and “role specific development instructions restore exceptions”
took 646 ms before and 642 ms after. These two examples include startup and document loading.
Only medians were retained. Neither example establishes a general latency change.

## Verification

At `cbc830f8d`, affected tests reported 7,766 passes and one skip.
The two search E2E pinning cases passed separately. The other deferred E2E files were outside that run.
Lint, type checks, wheel builds, generated artifact checks and repository rules passed.
