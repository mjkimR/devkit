---
id: MAT-shared-test-clock
created_at: 2026-12-12
---

# [MAT-shared-test-clock] Shared clock source checks

Planning examined commit `92568f1fbbc570757ca95d783f0464a5fab75043`.

- `libs/devkit-core/src/devkit_core/core/deadline.py:32-52` reads the clock twice in the code,
  once in construction and once in the remaining-time method. A protected reading method keeps
  the calculation and error factory in the tested class.
- `packages/devkit-spec/src/devkit_spec/features/scope/models/deadline.py:18-26` supplies the
  scope error factory. The collector uses one module binding for total, computation and per-source
  budgets (`packages/devkit-spec/src/devkit_spec/features/scope/services/collection.py:63-86`).
  Replace that binding only inside the original collector constructor. The two deadlines it creates
  keep their test subclass. Once the binding is restored, `source_deadline()` uses the real class.
  The distinction matters because `packages/devkit-spec/src/devkit_spec/features/scope/repositories/collection_git.py:45-61`
  checks the source deadline between selector waits. A child holding a pipe open could otherwise
  prevent the read from returning to the test. The later process wait cannot bound the earlier loop.
- The workspace exposes the tool to pytest and Pyright (`pyproject.toml:55-66`, `pyproject.toml:108-119`).
  The local paths at `libs/devkit-core/pyproject.toml:19-22` and `packages/devkit-spec/pyproject.toml:97-108`
  already include core support. They omit the tool's source. Use `../../tools/devkit-dev/src` for local tests.
- `tools/devkit-dev/src/devkit_dev/bundle/rules/architecture/rule.py:139-149` checks content roots.
  The schema at lines 294–324 accepts `root_modules`. Keep the tool in the workspace development group
  and leave it out of product dependencies.
- `scripts/affected_tests.py:34-51` selects the full suite for core changes. For a change limited
  to the tool module, lines 731–759, 889–898, 940–958 and 1053–1081 map source and direct test imports
  to `devkit_dev`. Lines 1176–1184 select intersecting test groups. After implementation, call
  `scripts.affected_tests.select` with the workspace root and only
  `tools/devkit-dev/src/devkit_dev/testing.py` in the changed list. Check that the resulting paths
  cover the core unit and scope collection tests. A combined diff including core forces full selection
  and cannot establish the helper-only behavior.
