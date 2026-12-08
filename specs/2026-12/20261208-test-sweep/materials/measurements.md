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
