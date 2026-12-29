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
still needs to test the installed instructions, exact example, version correction and fresh reader.

## Options compared by the Planning worker

| Option | Evidence and cost | Outcome |
| --- | --- | --- |
| Minimal change, add a cue to development | `CAP-HARN-agent-guidance#reference-first` already reaches both approaches. One edit leaves docs-only authors without the refresh procedure. | Fails the reuse check in AC-03. |
| Shared usage and writing instructions with short pointers | `CAP-DOCS-docs-bundle` §3.2 already ships templates and trigger descriptions. Two more headers and installation checks keep lookup details out of routine reads. | Selected for AC-01 and AC-03. One source for each procedure serves both approaches. |
| Dedicated skill | Another entry needs installation and invocation rules. It still needs the same instructions for ordinary work without invocation. | An authorized topic request can already use the writing procedure. No additional output justifies another entry. |

The owner accepts the cost of checking applicable sources in `global/intent/adaptive-evidence`.
`global/intent/documents-in-development` favors one maintained source and derived lookup.
The selected change can be removed without migrating data. No new lasting trade-off is needed.
