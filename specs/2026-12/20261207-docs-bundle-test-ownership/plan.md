---
id: PLAN-docs-bundle-test-ownership
spec: SPEC-docs-bundle-test-ownership
---

# Technical Plan: `SPEC-docs-bundle-test-ownership` Move docs bundle guidance tests to devkit-docs

## 1. Constitution & Invariant Review

None. `ARCH-05-2-components` section 1.3 places tests by source ownership below the tier and shared helpers in each
package's `tests/support/`; the `testing` instruction of the `devkit-dev` bundle puts a source-file read in the
`integration` tier. The moved tests follow both. No ADR, capability or architecture statement changes, and no
`src/` file changes.

## 2. Architecture Overview & Impact

The inventory below lists every `packages/devkit-spec/tests/` test that reads a file of the docs bundle source
(`packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/`), directly or through `spec_support.bundle_text`. It was
taken by running the whole `devkit-spec` suite at the diff_scope base with a Python audit hook that recorded each
`open` of a docs bundle file per test node, then reading each recorded test.

Classes: **(a)** asserts only docs bundle text, moved; **(b)** asserts the spec bundle's relationship to docs bundle
files, kept with the reason given; **(c)** mixed, split.

| Test (`devkit-spec`) | Class | Destination or reason |
| --- | --- | --- |
| `integration/bundles/spec/test_writing_guidance.py::test_the_core_preset_ships_the_common_and_per_kind_instructions` | a | `devkit-docs` `integration/bundles/docs/test_writing_guidance.py` |
| `...test_writing_guidance.py::test_every_instruction_header_names_its_trigger_within_the_budget` | a | same file |
| `...test_writing_guidance.py::test_the_decision_template_and_guide_carry_the_y_statement_and_confirmation` | a | same file |
| `...test_writing_guidance.py::test_the_decision_guide_and_template_keep_a_partly_replaced_adr_accepted` | a | same file |
| `...test_writing_guidance.py::test_the_decision_guide_and_template_mark_normative_outcome_clauses` | c | docs part (decision-writing, decision template) keeps the name in the docs file; spec part (planning, completion references) stays as `test_planning_and_completion_route_decisions_by_the_admission_criteria` |
| `...test_writing_guidance.py::test_the_capability_guide_gives_every_ears_template_and_the_template_points_to_it` | a | docs `test_writing_guidance.py` |
| `...test_writing_guidance.py::test_the_usecase_and_architecture_guides_and_the_usecase_template` | a | docs `test_writing_guidance.py` |
| `integration/bundles/spec/test_formal_doc_checkpoints_guidance.py::test_one_routing_table_of_fifteen_fact_types_matches_the_capability` | a | docs `integration/bundles/docs/test_formal_doc_checkpoints_guidance.py` |
| `...test_formal_doc_checkpoints_guidance.py::test_capability_design_and_reference_guidance` | a | same file |
| `...test_formal_doc_checkpoints_guidance.py::test_capability_guidance_makes_contract_links_optional` | a | same file |
| `integration/bundles/spec/test_terminology_guidance.py::test_the_glossary_section_carries_six_rules_and_the_code_boundary` | a | docs `integration/bundles/docs/test_terminology_guidance.py` |
| `...test_terminology_guidance.py::test_the_glossary_section_names_the_project_list_the_synonyms_and_the_fallback` | a | same file |
| `...test_terminology_guidance.py::test_the_seeded_glossary_has_five_columns_and_no_rename_mandate` | a | same file |
| `integration/bundles/spec/test_ux_guidance.py::test_the_template_carries_the_element_links_and_sections` | a | docs `integration/bundles/docs/test_ux_guidance.py` |
| `...test_ux_guidance.py::test_the_seed_holds_the_ux_directory_but_no_register` | a | same file |
| `...test_ux_guidance.py::test_ux_writing_is_a_core_instruction_with_the_agreed_rules` | a | same file |
| `...test_ux_guidance.py::test_ux_writing_maps_surfaces_beyond_pages_and_forms_onto_the_contract` | a | same file |
| `integration/bundles/spec/test_steering_guidance.py::test_the_manifest_declares_the_steering_directory` | a | docs `integration/bundles/docs/test_steering_guidance.py` (extended) |
| `...test_steering_guidance.py::test_the_constitution_names_the_list_and_its_trigger` | a | same file, both `environment` cases |
| `...test_steering_guidance.py::test_the_seed_holds_the_steering_glossary_and_no_root_copy` | a | same file |
| `...test_steering_guidance.py::test_the_glossary_guidance_names_the_steering_path` | c | the four docs sources (`instructions/living-spec-writing.md`, `instructions/architecture-writing.md`, `rules/document_reference/guide.md`, `rules/id_convention/guide.md`) move under the same name; the four spec sources stay |
| `...test_steering_guidance.py::test_living_spec_writing_defines_steering_documents` | a | docs `test_steering_guidance.py` |
| `integration/bundles/spec/test_milestone_completion_guidance.py::test_plain_assertions_and_entrypoints` | c | milestone template part moves as `test_the_milestone_template_carries_plain_completion_assertions` in docs `integration/bundles/docs/test_milestone_template.py`, both `environment` cases; the next-work and procedure part stays under the name |
| `e2e/package/test_package.py::test_roadmap_template_and_guidance_are_packaged` | c | the milestone template assertion moves as `test_the_milestone_template_is_planned_without_dependencies` to docs `test_milestone_template.py` (a source read is `integration`); the spec guidance and the cross-bundle absence check stay |
| `integration/bundles/spec/test_role_contracts.py::test_support_roles_shell_access` | a | docs `integration/bundles/docs/test_generic_subagents.py` (extended); it asserts only the docs `scout` and `reviewer` host blocks, and the comment keeps the spec role motivation |
| `...test_role_contracts.py::test_scout_projection_selects_lightweight_family_and_omits_effort` | a | docs `test_generic_subagents.py`; it renders only the docs `scout` subagent |
| `...test_role_contracts.py::test_a_spec_role_file_names_its_generic_subagent_and_loads_spec_context` | b | a spec role file names a docs generic subagent that must exist and stay read-only |
| `...test_role_contracts.py::test_the_ux_reviewer_is_an_isolated_read_only_role_bound_to_its_skill` | b | the spec `ux-reviewer` role runs on the docs `reviewer`, whose host blocks must stay read-only |
| `...test_role_contracts.py::test_every_other_role_stays_read_only` | b | each spec role file's docs generic subagent keeps `x-git-actions: [read]` |
| `...test_role_contracts.py::test_the_reconciler_verifies_and_never_drafts` | b | the spec `reconcile-reviewer` role's docs subagent has no `Write` |
| `e2e/package/test_package.py::test_roadmap_template_and_guidance_are_packaged` (remainder) | b | asserts the roadmap catalog ships in the spec bundle and not in the docs bundle |
| `e2e/package/test_package.py::test_the_docs_skeleton_is_opt_in_and_passes_the_rules` | b | the default installation, spec rules included, accepts every docs seed architecture document |
| `e2e/package/test_package.py::test_devkit_sync_deploys_the_default_preset_and_its_rules_run` | b | spec rules name docs instructions as `related`; reads installed output, no docs source |
| `integration/bundles/spec/test_feedback_consolidation_guidance.py::test_the_filled_template_is_a_feedback_record_whose_aliases_resolve` | b | runs docs bundle rules on the spec playbook's record template |
| `integration/features/proposals/test_proposal_aliases.py` (module `RULE`) | b | runs the docs `document_reference` rule on spec proposal aliases |
| `integration/bundles/spec/test_workflows.py` (`synced` fixture tests) | b | spec role files resolve to the installed docs generic subagents |
| `integration/bundles/spec/test_cloud_guidance.py::test_complete_maintained_cloud_inventory` | b | cloud inventory of every maintained bundle installed together; reads docs files only through installation |
| `e2e/features/delivery/test_integration.py`, `e2e/features/delivery/test_plan_accept_cli.py`, `integration/features/delivery/test_handoff_commit.py` | b | install the docs bundle as a fixture of a spec workflow; assert no docs text |

Impacted components:

- `packages/devkit-docs/tests/support/docs_support/bundle_text.py` (new): `BUNDLE`, `raw(path, environment)`,
  `flat(value)` and `text(path, environment)` over the docs bundle source, with the same `.jinja` fallback and
  whitespace collapse as the spec helper; it imports only `devkit_dist` and `devkit_docs`.
- `packages/devkit-spec/tests/support/spec_support/bundle_text.py`: `raw` resolves a bundle-relative string in the
  spec bundle only; `DOCS` stays for the class (b) tests that read docs files directly.
- The test files the inventory names; no `src/`, `docs/` or `.devkit/` file.

## 3. Component & Interface Design

```python
# packages/devkit-docs/tests/support/docs_support/bundle_text.py
BUNDLE: Path  # packages/devkit-docs/src/devkit_docs/bundles/docs/bundle
def raw(path: str | Path, environment: str = "local") -> str: ...
def flat(value: str) -> str: ...
def text(path: str | Path, environment: str = "local") -> str: ...
```

Moved test bodies are copied verbatim; only their imports change (`docs_support.bundle_text` for
`spec_support.bundle_text`, the module constants for `DOCS`). A split keeps each assertion in exactly one part.

## 4. Verification & Test Plan

- `uv run pytest packages/devkit-docs/tests/integration/bundles/docs` (AC-01).
- `uv run pytest packages/devkit-spec/tests/integration/bundles packages/devkit-spec/tests/e2e/package` and
  `rg -n "DOCS /|bundle_text\.DOCS" packages/devkit-spec/tests` (AC-02).
- An `ast` count of `assert` statements and `assert_rule`/`states_rule` calls per moved function at `5836e3e02` and at
  the head: every base assertion appears unchanged in exactly one head function, except the one `assert` of the
  parametrized `test_the_glossary_guidance_names_the_steering_path`, which both split parts repeat (147 at base, 148
  at head); collected cases 37 at base, 41 at head (AC-03).
- AC-03 and AC-04 were amended at `build-verify` within the agreed intent: a parametrized split repeats its one
  `assert` statement, so the static total cannot stay equal; and the pre-existing reverse-direction path read at
  `packages/devkit-docs/tests/integration/bundles/docs/test_distribution.py:76` names `devkit_spec` without importing
  it, so the check matches imports only.
- `rg -n "import devkit_spec|from devkit_spec|spec_support" packages/devkit-docs/tests` exits 1 (AC-04).
- `uv run devkit docs list feedback --status resolved -n 0` lists `FB-docs-bundle-guidance-pinned-from-spec-tests` (AC-05).
- `just lint-check`, `just check`, `just test-affected --base 5836e3e02`,
  `uv run devkit rules check --ci --base 5836e3e02`.
