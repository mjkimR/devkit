# Test-sweep measurements

## Baseline

- Source: head `144d24b6a` tree (test code unchanged at `ccfa66ac7`), measured before any test edit.
- Command: `just test all --durations=15` (pytest-xdist `-n auto --maxprocesses 8 --dist worksteal`).
- Result: 8324 passed, 17 skipped in 206.21 s (pytest); 207.5 s wall (`time -p`).

Slowest 15 (call phase):

```text
13.51s call     packages/devkit-dist/tests/integration/features/shared/test_shared.py::test_pagination_and_sweep_bound
13.44s call     packages/devkit/tests/e2e/package/test_affected_tests.py::test_a_mixed_change_keeps_the_other_selection
12.56s call     packages/devkit/tests/e2e/package/test_affected_tests.py::test_default_selection_excludes_even_changed_e2e_tests_until_requested
11.64s call     packages/devkit/tests/integration/package/test_selective_releases.py::test_payload_change_closure_reprepare_and_count
9.83s call     packages/devkit-docs/tests/e2e/bundles/docs/test_installed_consumer.py::test_document_only_built_wheels
9.32s call     packages/devkit/tests/integration/package/test_selective_releases.py::test_shipped_readme_literal_add_remove_and_modes_are_significant
8.66s call     packages/devkit/tests/e2e/package/test_affected_tests.py::test_read_discovery_only_adds_tests[packages/devkit-catalog/src/devkit_catalog/maintenance/bundle/playbooks/weekly-report.md]
8.63s call     packages/devkit-spec/tests/e2e/bundles/spec/test_formal_document_lifecycle_scenarios.py::test_composed_formal_maintenance[designs-DESIGN-design-docs/packages/api]
8.02s call     packages/devkit-spec/tests/e2e/bundles/spec/test_formal_document_lifecycle_scenarios.py::test_composed_formal_maintenance[designs-DESIGN-design-docs]
8.02s call     packages/devkit-adaptive/tests/e2e/bundles/adaptive_dev/test_installed_consumer.py::test_installed_adaptive_dev_without_spec
7.90s call     packages/devkit-adaptive/tests/e2e/bundles/adaptive_dev/test_formal_document_lifecycle_scenarios.py::test_composed_formal_maintenance[domain-DOMAIN-domain-docs]
7.82s call     packages/devkit-spec/tests/e2e/bundles/spec/test_formal_document_lifecycle_scenarios.py::test_composed_formal_maintenance[operations-OPS-operations-docs/packages/api]
7.59s call     packages/devkit-adaptive/tests/e2e/bundles/adaptive_dev/test_formal_document_lifecycle_scenarios.py::test_composed_formal_maintenance[designs-DESIGN-design-docs]
7.48s call     packages/devkit-adaptive/tests/e2e/bundles/adaptive_dev/test_formal_document_lifecycle_scenarios.py::test_composed_formal_maintenance[designs-DESIGN-design-docs/packages/api]
7.41s call     packages/devkit-spec/tests/e2e/bundles/spec/test_formal_document_lifecycle_scenarios.py::test_composed_formal_maintenance[operations-OPS-operations-docs]
```

## After

- Source: the final tree of the unit (T-01 to T-32 and the review-01 fixes), measured on a quiet checkout after every
  writer stopped.
- Command: `just test all --durations=15` (same options as the baseline).
- Result: 8307 passed, 17 skipped in 149.51 s (pytest); 150.1 s wall (`time -p`); user CPU 435 s (baseline 732 s).

Slowest 15 (call phase):

```text
9.45s call     packages/devkit-adaptive/tests/e2e/bundles/adaptive_dev/test_installed_consumer.py::test_installed_adaptive_dev_without_spec
7.86s call     packages/devkit-spec/tests/e2e/bundles/spec/test_formal_document_lifecycle_scenarios.py::test_composed_formal_maintenance[operations-OPS-operations-docs/packages/api]
7.63s call     packages/devkit-spec/tests/e2e/bundles/spec/test_formal_document_lifecycle_scenarios.py::test_composed_formal_maintenance[designs-DESIGN-design-docs]
7.55s call     packages/devkit-docs/tests/e2e/bundles/docs/test_installed_consumer.py::test_document_only_built_wheels
7.20s call     packages/devkit-dist/tests/e2e/cli/test_snapshots.py::test_built_wrapper_fresh_clone_refresh_reinstall_and_rule_execution
7.04s call     packages/devkit-spec/tests/e2e/bundles/spec/test_formal_document_lifecycle_scenarios.py::test_composed_formal_maintenance[designs-DESIGN-design-docs/packages/api]
6.58s call     packages/devkit-spec/tests/e2e/bundles/spec/test_formal_document_lifecycle_scenarios.py::test_composed_formal_maintenance[domain-DOMAIN-domain-docs/packages/api]
6.50s call     packages/devkit-spec/tests/e2e/bundles/spec/test_formal_document_lifecycle_scenarios.py::test_composed_formal_maintenance[operations-OPS-operations-docs]
6.48s call     packages/devkit-spec/tests/e2e/bundles/spec/test_formal_document_lifecycle_scenarios.py::test_composed_formal_maintenance[domain-DOMAIN-domain-docs]
6.38s call     packages/devkit/tests/integration/bundles/authoring/test_bundle.py::test_rules_test_runs_the_deployed_copy_without_writing_into_it
5.75s call     packages/devkit-adaptive/tests/e2e/bundles/adaptive_dev/test_formal_document_lifecycle_scenarios.py::test_composed_formal_maintenance[designs-DESIGN-design-docs]
5.62s call     packages/devkit-spec/tests/e2e/features/delivery/test_plan_accept_cli.py::test_accept_cli_refuses_reference_drift_on_the_prospective_result
5.23s call     packages/devkit-docs/tests/integration/bundles/docs/test_distribution.py::test_selection_round_trip_and_project_owned_seed_bytes
5.06s call     packages/devkit-spec/tests/e2e/features/delivery/test_plan_accept_cli.py::test_accept_cli_uses_plan_accept_auto_when_development_remains_ask[text]
4.90s call     packages/devkit-spec/tests/e2e/features/delivery/test_plan_accept_cli.py::test_cleanup_only_acceptance_retry_keeps_actual_no_ff_landing
```

An earlier final-tree run (before the review fixes, same counts, 160.6 s wall) showed
`test_rules_test_runs_the_deployed_copy_without_writing_into_it` at 42 s; alone it takes 1.4 s and here 6.4 s. Its
nested `pytest` cleans pytest's older temporary run directories, so its time depends on what earlier runs left.

## Per-test delta

Collected node IDs, baseline tree `144d24b6a` against the final tree: 8341 to 8324 (-17); skipped 17 in both, so
passed 8324 to 8307. Each removed ID is a decided removal, merge, move or rename:

| Change | Finding | IDs |
| :--- | :--- | ---: |
| Adaptive formal lifecycle keeps one parameter (`designs-DESIGN-design-docs`) | X3, F9.1 | -5 |
| SDD baseline tautological tests deleted | F5.1, F5.2 | -2 |
| Handoff commit tests folded into their survivors | F4b.2 | -2 |
| Refused-handoff error-mode test dropped after its checks moved to the survivor | F4b.4 | -1 |
| Agent signature change-detector in the spec package deleted | F4b.14 | -1 |
| Wave pilot helper test deleted | F4.5 | -1 |
| Viewer reader matrix reduced to one representative per level, server and worktree | F9.2 | -10 |
| Duplicate namespace roadmap test deleted, its contract marker moved | F9.3 | -1 |
| Fingerprint versions test added, four inputs | F7.2 | +4 |
| Handoff JSON supersession pointers split into its own test | F4b.13 | +1 |
| Cached wheel equals an uncached rebuild | X5, F2.2 | +1 |
| Total | | -17 |

Moves and renames with the same count: entrypoints integration to the spec and docs unit trees (53: F4a.4, F4a.5),
`test_spec_new` e2e to integration and unit (15: F5.15), approval and handoff error modes to the spec `tests/unit/base` tree (4 and 11:
F4b.15), binding guidance to unit and proposal report to `tests/unit/features/delivery` (1 and 1: F4b.15), plan-accept `test_accept_cli_refuses_invalid_mode`
folded into its table as a row, renumbering three rows (4 out, 4 in: F5.14), wave pilot snapshots (3 renamed: F4.6), read access cases (3 renamed: F4.4), wave recovery cases (3
renamed: F4b.9), boundary extension cases (3 renamed: F5.16), decision supersession cases (10 renamed: F8.2) and the
task coverage invalid-YAML case (1 renamed: F8.2). F4a.3 and F8.3 are unchanged.
