# Retrieval checks and Planning options

At `be66add5cbfdb41a1b4f219f4b8c684d0d4fbbcf`, `SPEC-knowledge-retrieval` resolves as completed.
The default namespace has zero Knowledge documents. The example in the proposal and the topic
lookup both returned empty results there. `uv run devkit docs resolve MAT-adaptive-agent-routing`
returned a material path. This checks ID resolution only.

In `packages/devkit-docs/tests/integration/features/documents/`, six selected cases passed across
`test_knowledge_lookup.py` and `test_knowledge_retrieval.py` with
`-k 'symptom_rewrite or resolve_preserves or entry_paging or scope_and_expansion'`.
The fixtures use a variant of the Korean symptom and a neutral English description. They check
the returned page, source situation, placement limits, topic-specific pivot expansion, exact
entry and alias resolution after a heading edit and paged references to a material.
The hybrid fixture uses controlled inputs. These checks establish the lookup path. Development
still needs to test the installed instructions, version correction and fresh reader.

The worker also replayed the proposal's exact wording twice in lexical mode at the symptom
fixture root. Both calls returned four distinct addresses in the same order. The first match was
the trim-offset page at situation line 8. The rewrite contributed the match. Opening the page
exposed the Placement passage and its frame restrictions. Across both fixture namespaces, the
two pivot entries resolved to different documents (animation line 10 and equipment line 9).
Filtering by animation kept only the character placement meaning. This checks the fixture data,
without independently verifying the example URL.

The Challenger identified two ways a same-checkout replay could give false confidence.
`UC-find-the-right-documents` scenario 2b compares both senses first.
`CAP-DLV-deep-research#research-completion` requires committing retained material before citation.
The resolved example material was tracked and unchanged from HEAD. Local resolution by itself
would not have established that.

## Options compared by the Planning worker

| Option | Evidence and cost | Outcome |
| --- | --- | --- |
| Minimal change, add a cue to development | `CAP-HARN-agent-guidance#reference-first` already reaches both approaches. One edit leaves docs-only authors without the refresh procedure. | Fails the reuse check in AC-03. |
| Shared usage and writing instructions with short pointers | `CAP-DOCS-docs-bundle` §3.2 already ships templates and trigger descriptions. Two more headers and installation checks keep lookup details out of routine reads. | Selected for AC-01 and AC-03. One source for each procedure serves both approaches. |
| Dedicated skill | Another entry needs installation and invocation rules. It still needs the same instructions for ordinary work without invocation. | An authorized topic request can already use the writing procedure. No additional output justifies another entry. |

The owner accepts the cost of checking applicable sources in `global/intent/adaptive-evidence`.
`global/intent/documents-in-development` favors one maintained source and derived lookup.
The selected change can be removed without migrating data. No new lasting trade-off is needed.
