---
id: MAT-agent-search-trials
title: "Document retrieval with paired and independently written queries"
summary: "Two experiments on 50 fixed questions compare ranking, English query choice and glossary expansion on a 421-document snapshot."
created_at: 2026-12-30
---

# [MAT-agent-search-trials] Document retrieval with paired and independently written queries

## Corpus and scoring

At `0b08a90da`, 25 Korean and 25 English questions each had one expected path among 421 default-scope documents.
The 47 capability and three architecture targets favor direct questions.
The development set held 30 questions. The test set held 20.
Require at least 48 hits overall and 19 test hits in the first three results.
Join `measurements/questions.csv` and `measurements/ranking.csv` by ID.
A rank of zero denotes absence from the top ten. Average reciprocal ranks with zero for those misses.
The 950 rows preserve rank, ranking latency and standardized three-hit output tokens using o200k_base.
Timings exclude CLI startup, document loading and query generation. Treat differences under 20% as noise.

## Paired questions

Each ranker received the question and its fixed English rewrite with glossary expansion.
The baseline was hybrid multi-query search. A used field BM25 and B used dense fields and intent anchors.
M matched question terms against headings and passages. C combined passage and BM25 scores.
D added proximity and feedback. N inferred ownership from lexical evidence and references.
A needs lexical weights. B requires an embedding model. C and D add scoring passes.
M and N require maintaining extraction and language heuristics.

| Model | Queries | Glossary | Top three / 50 | Test / 20 | MRR@10 | Test MRR@10 | Median ms | Mean tokens |
|---|---:|---|---:|---:|---:|---:|---:|---:|
| base | 2 | True | 36 | 17 | 0.6455 | 0.8000 | 161.8 | 197.4 |
| a | 2 | True | 45 | 18 | 0.7673 | 0.7933 | 56.6 | 196.1 |
| b | 2 | True | 46 | 17 | 0.7780 | 0.7658 | 229.2 | 193.6 |
| m | 2 | True | 47 | 18 | 0.9012 | 0.8931 | 124.5 | 191.3 |
| c | 2 | True | 48 | 18 | 0.8703 | 0.8925 | 89.7 | 193.4 |
| d | 2 | True | 48 | 18 | 0.8939 | 0.8681 | 141.5 | 192.6 |
| n | 2 | True | 48 | 19 | 0.8817 | 0.8571 | 139.4 | 193.4 |

Only N passed both gates. M had the highest overall reciprocal rank.
The coordinator saw first-round results before round two. A second process reproduced N's ordered top tens.
The original checks retained exact-ID pins and document scope. The experiment did not measure production traffic.

## Independent English queries

One fresh writer received only the questions and produced two English queries per question.
Score Q1 alone or Q1 then Q2 without the original question or rewrite.
The glossary toggle applied after phrasing. The writer was blind to targets by instruction.
The test split had already been used. The original four conditions for each of base, M and N also passed
the case 5 integration check, exact ID, kind and empty scope checks.

| Model | Queries | Glossary | Top three / 50 | Test / 20 | MRR@10 | Test MRR@10 | Median ms | Mean tokens |
|---|---:|---|---:|---:|---:|---:|---:|---:|
| base | 1 | False | 25 | 12 | 0.4633 | 0.6142 | 326.0 | 189.5 |
| base | 1 | True | 24 | 12 | 0.4554 | 0.6047 | 314.4 | 189.9 |
| base | 2 | False | 32 | 15 | 0.5145 | 0.6233 | 303.3 | 194.4 |
| base | 2 | True | 30 | 14 | 0.5057 | 0.6056 | 310.6 | 194.7 |
| m | 1 | False | 37 | 18 | 0.6636 | 0.7683 | 183.3 | 182.6 |
| m | 1 | True | 36 | 17 | 0.6419 | 0.7392 | 185.0 | 182.2 |
| m | 2 | False | 41 | 20 | 0.7480 | 0.8833 | 184.4 | 183.9 |
| m | 2 | True | 40 | 19 | 0.7463 | 0.8792 | 185.0 | 183.8 |
| n | 1 | False | 37 | 18 | 0.5608 | 0.6979 | 210.3 | 185.2 |
| n | 1 | True | 37 | 18 | 0.5617 | 0.7000 | 211.1 | 185.0 |
| n | 2 | False | 35 | 15 | 0.5844 | 0.6038 | 224.4 | 186.4 |
| n | 2 | True | 34 | 14 | 0.5519 | 0.5475 | 221.1 | 186.3 |

No setting passed both gates. M with two queries and expansion off scored 21/30 development and 20/20 test.
With expansion off, Q2 rescued seven hybrid cases without losses. M gained seven and lost three.
N gained eight and lost ten. Expansion changed only four single-query and six two-query inputs.
Single-query hybrid rescued question 32 but lost 27 and 31.
The writer and primary input both changed between experiments. Glossary use while translating remains untested.
