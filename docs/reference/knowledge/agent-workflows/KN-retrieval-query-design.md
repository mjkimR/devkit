---
id: KN-retrieval-query-design
type: case
title: How English query choice affected document retrieval
summary: Rankings differed between paired and English-only inputs. The trials did not isolate the effect of query authorship.
when:
- Comparing hybrid search, multi-query ranking or glossary expansion for bilingual developer questions.
terms:
- Hit@3
- English rewrite
- document search
- blind queries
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
