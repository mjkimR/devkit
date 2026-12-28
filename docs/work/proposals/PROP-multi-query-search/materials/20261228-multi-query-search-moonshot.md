# Alternative for symptom search

isolation: brief only

The designer received a fresh brief and reported using no tools or files. Host isolation was emulated.

## Designer return

Treat rewrites as competing explanations. At request time, scan document passages in memory using lexical
and multilingual semantic search for the original symptom, each English rewrite and their glossary
expansions. Keep each match’s provenance. Group passages by document identity.

Rerank each document by how well its strongest passage explains the original symptom. Give a bounded
bonus for independent supporting evidence. Repeated paraphrases count once. Then greedily rank documents
by relevance and coverage of still-unexplained symptom details. Apply the limit once to this unique list.
Show the supporting passage so the agent can act immediately.

Maintainers curate glossary relationships and provision a local multilingual scorer. Each request pays
the scan cost. If scoring fails, fuse lexical and semantic ranks with the original query weighted highest.
No generated index files need recovery.

**Assumptions** The corpus fits a request-time scan, the scorer understands the symptom language,
and useful passages contain evidence connecting symptom to cause.

**Decisive counterexample** A troubleshooting guide names only an internal error code. A misleading
rewrite retrieves a different guide that describes the symptom verbatim. Without a glossary bridge,
the scorer may confidently bury the fix.

**Experiment** Replay ten known incidents with five correlated false rewrites each. Expect the correct
guide to survive in the top three whenever it did with the original alone. Any loss falsifies that
prediction. Vary the rewrite bonus first. Retain provenance-based vote deduplication independently.

## Planning assessment

The worker traced the critical assumption against the synthetic [symptom case](ranking.md) in memory.
Prediction for a symptom-dominant scorer was that B, which repeats the report, could eclipse A,
which names the fix. The observed original ranking put B first and missed A. Independent
rewrites recovered A first. This exposes a failure of the proposed evidence signal. No multilingual
scorer or ten-incident corpus was tested.

- Agreement on independent queries, glossary terms, provenance, in-memory processing and one final limit.
  Grouping by document is equivalent for the current path keys. Extending that grouping across independent
  keys lacks context about caller identity in `CAP-SRCH-document-search` §1.
- Passage scanning, provisioned multilingual scoring and excerpts are no better on available evidence.
  They require another model and extra output, while the causal passage can omit the symptom.
  The current field comparison in `CAP-DOCS-document-search` §2 also gives no basis to assume a gain.
- Bounded bonuses, paraphrase clustering, symptom weighting and greedy coverage are no better on these
  examples. Distinct technical names can look alike and still find different material.
  The exact-string policy leaves correlated errors visible and reproducible.
- The fallback lacks context about explicit-mode errors and invalid-model diagnostics under
  `CAP-SRCH-document-search` §2. Even with a working model, weighting the original highest can bury A.
  No observed outcome warrants changing those diagnostics.
