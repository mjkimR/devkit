# [RULE-docs-entrypoint] Missing documentation entry points

## 1. Overview

This linter warning identifies missing files from the installed docs bundle. The rule leaves project files untouched.

## 2. Cause of Violation

With `docs:core`, a document area contains Markdown content but lacks its seeded README.
With `docs:docs-skeleton`, any missing seed file triggers a warning, even in an empty area.
The bundle supplies no Steering README because the project owns its guidance.

## 3. Remediation

- For core alone, run `uv run devkit docs skeleton --fix` to create the missing entry points.
- With the skeleton selected, run `uv run devkit sync` to restore missing files.
- Review the created files and rerun `uv run devkit rules check`.

Both commands use installed assets and preserve existing documentation. The rule has no `devkit rules fix` action.

## 4. Configuration

The rule has no settings. The docs preset selection determines its scope.

## 5. Exceptions

For an intentionally absent entry point, add its path to `[rules] exclude` in `.devkit/config.toml` with a reason.
This excludes that path from all rules. It does not change what sync installs.
