---
id: KN-retrieval-query-design
type: case
title: How English query choice affected document retrieval
summary: Rankings differed between paired and English-only inputs. The trials did not isolate the effect of query authorship.
when:
- Evaluating passage ranking gains or regressions after changing the document corpus.
- Comparing hybrid search, multi-query ranking or glossary expansion for bilingual developer questions.
terms:
- Hit@3
- English rewrite
- document search
- blind queries
- passage boost
- Knowledge retrieval regression
---

# [KN-retrieval-query-design] How English query choice affected document retrieval

The inferred-ownership ranker reached 48/50 with fixed question and rewrite pairs.
A writer who saw only the questions supplied different English queries for the same targets.
The best English-only configuration used passage matching and two queries without expansion.
It reached 41/50 overall despite 20/20 on the reused test subset.

Both the writer and the primary input changed between runs.
Keep query authorship and ordering fixed when comparing rankers.
Check how many inputs expansion actually changed before interpreting a glossary comparison.
Only six two-query inputs changed in this sample.
The trial leaves the value of consulting a glossary during translation open.

Evidence: `MAT-agent-search-trials` | Paired questions | 0b08a90da | 2026-12-30 | One expected path per question
Evidence: `MAT-agent-search-trials` | Independent English queries | 0b08a90da | 2026-12-30 | One writer and a reused split

## Comparing a prototype with deployed ranking

Keep the corpus and query pair fixed when measuring an implementation change.
The prototype pooled terms. The integrated hybrid search boosts eligible passages per expansion
and keeps independent votes. On the frozen corpus with expansion, the prototype reached 40/50
and the integrated method reached 37/50. Use the latter as the reference for that implementation.

Evidence: `MAT-passage-ranking` | Frozen replay | cbc830f8d | 2026-12-30 | 421 documents, reused English query pairs

On the integration workspace, ten targets entered the top three and two left.
Hit@3 rose from 29/50 to 37/50. Keep the lost targets in future checks even when the aggregate improves.
Measure Knowledge separately as it grows. All eight intended pages kept their ranks in the small lookup check.
The general document gain alone says little about distinguishing similar Knowledge pages.

Evidence: `MAT-passage-ranking` | Product comparison | cbc830f8d | 2026-12-30 | Compared with ce33449ce, default scope and expansion
Evidence: `MAT-passage-ranking` | Knowledge and CLI checks | cbc830f8d | 2026-12-30 | Eight known targets, one query per page
