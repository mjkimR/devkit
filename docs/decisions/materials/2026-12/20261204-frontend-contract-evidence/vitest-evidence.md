# Vitest metadata channels and the current evidence baseline

Evidence gathered in Planning of `SPEC-frontend-contract-evidence`. Vitest facts come from a read-only `scout` over
the installed `vitest` 5.0.5 package of `packages/devkit-viewer/frontend/node_modules` (base checkout) and the
official vitest.dev guide pages; no test was compiled or run (historical Git `1a052c6c5b56fc97cfa13f244afcf68d2486922b:docs/proposals/PROP-frontend-contract-evidence/envelopes/scout-01.yaml`).

## Baseline at the Planning head

- `uv run devkit docs evidence CAP-VIEW-repository-viewer --limit 0` at `0cc3fab9a`:
  `rules=28 covered=1 uncovered=27 implemented=1 unverified=27 collected=7838`.
- The viewer frontend has 22 `*.test.ts` files under `packages/devkit-viewer/frontend/src` (`vite.config.ts`
  `test.include`), about 153 `it`/`test` calls plus `it.each`/`describe.each` tables. No test uses `skip`, `skipIf`,
  `runIf`, `todo`, `fails` or `only`, and none names a rule ID today; the rules' `Check:` lines name the test files.
- Frontend commands run through `scripts/viewer.sh`, which fails with a message when `node_modules` is absent.

## Vitest 5.0.5 channels

| Channel | Static (`vitest list`, AST) | Runtime collect / reporter | Usable as rule source |
| --- | --- | --- | --- |
| `tags` test/describe option | Read from literal strings or literal arrays only; inherited from parent suites (`chunks/index.1TqnEahn.js:1371-1381`, `:1474-1476`) | `TestCase.tags`, parent tags merged (`chunks/run.BPv-BBRv.js:2630-2633`) | Yes, through a reporter |
| `meta` option | Always `{}` (`index.1TqnEahn.js:1495`, `:1521`) | `TestCase.meta()`; `TaskMeta` must be augmented for custom keys | Runtime only |
| `vitest list --json` | Emits only `name`, `file`, `projectName`, `location`; drops skipped tests (`chunks/cli-api.De07GUeT.js:13847-13861`) | n/a | No |
| `context.annotate` | `annotations: []` | During execution only; throws outside a run (`run.BPv-BBRv.js:3383-3384`) | No |
| `--listTags=json` | Configured tag vocabulary, no per-test assignment (`cli-api.De07GUeT.js:12469-12486`) | n/a | Vocabulary only |

- **Strict tags**: `strictTags` defaults to `true` (`chunks/index.1TqnEahn.js:4149`); a tag not declared in
  `test.tags` fails its file (`run.BPv-BBRv.js:2214-2221`). Tags exist since Vitest 4.1.
- **Tag names**: whitespace, `!`, `*`, `&`, `|`, `(`, `)` and the bare words `and`/`or`/`not` are refused
  (`index.1TqnEahn.js:8809-8815`); `#` and `-` are not. Unprobed: Development confirms one rule-ID tag first.
- **Modes at runtime**: `TestCase.options.mode` is `run`, `skip`, `only` or `todo`, and `options.fails` marks an
  expected failure (`cli-api.De07GUeT.js:10785-10794`). `skipIf`/`runIf` are evaluated at collection into a plain
  `skip` (`run.BPv-BBRv.js:2910-2916`), so they cannot be told apart from `test.skip`.
- **Runtime collect without bodies**: `vitest list --no-static-parse` imports each test module (top-level code runs)
  without running test bodies (`chunks/cac.CLrZKo1g.js:1337-1341`, `run.BPv-BBRv.js` ~3434-3470). Whether reporter
  hooks such as `onTestModuleCollected` fire on that path was read from code, not run; Development verifies the
  invocation that gives the reporter the collected tree.

## Consequences for the design

- A rule ID must reach devkit through a writer the project owns (a reporter), not through list JSON.
- Literal tags are the only form the static parser and strict-tag validation both see; strict tags catch an
  undeclared (mistyped) tag in every `vitest run`, while resolution of the declared IDs needs devkit.
- `skip`/`todo` map to the excluded reason `skip`, `fails` to `xfail`; `skipIf`/`runIf` have no `conditional`
  equivalent at runtime.
