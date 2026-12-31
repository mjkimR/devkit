# Adopt SDD from an adaptive-development app

Use the `sdd-baseline` playbook when the user chooses to maintain the implemented product through SDD.
A small app can remain in adaptive development. Neither elapsed time nor package installation forces adoption.
Legacy Markdown debt containment is the separate `brownfield-adoption` playbook.

## Prepare without activation

Inspect `uv run devkit config show` and keep the shared `.devkit/config.toml` explicit:

```toml
[development]
approach = "adaptive-dev"
```

Reuse an existing table rather than add a duplicate. Preserve the project's other settings.
If either standalone distribution is present, [rehearse paired adoption](paired-development.md) first.
If development is absent, follow [canonical package sources](../INSTALL_GUIDE.md#step-3-package-sources)
and the [already-installed route](existing-repository.md#already-installed) to install `devkit-development`.
Preserve the dependency group, source, ref and extras, including `devkit-docs[graph]` for Cypher.
If both entries are already available, keep the current installation.
Carry the [project's dependency group](../INSTALL_GUIDE.md#keep-the-projects-dependency-group)
through the installation and every command below.

Before retrieving the playbook, verify the runtime binding and then prepare assets:

```bash
uv run python -c "import yaml; assert hasattr(yaml, 'CSafeLoader'), 'PyYAML LibYAML binding is unavailable'"
uv run devkit sync --dry-run
```

[Review proposed starters](existing-repository.md#check-saved-seeds) before applying the approved plan.

```bash
uv run devkit sync
uv run devkit status --bundles
```

Check for the assets of both `docs:core` and `development:core`. An existing `all` selection also suffices.
If either set of assets is missing, include restoration in the approved
plan and preview `uv run devkit add --dry-run docs:core development:core`. If the additions fit,
run `uv run devkit add docs:core development:core`. Recheck `uv run devkit status --bundles` before retrieving the playbook.

```bash
uv run devkit config show
uv run devkit playbook get development/sdd-baseline
```

Verify `configuration.development.approach` remains `adaptive-dev`. Retrieval alone authorizes no playbook execution;
run the procedure only on explicit invocation or confirmation. Existing live product context is optional semantic input.

## Establish retained evidence

Read `get-context docs` before authoring documents. Follow the playbook to identify the product scope the user
intends to preserve, important structure, current choices and representative flows. Reuse accurate current documents.
The ordinary report defaults to `docs/reference/materials/<YYYY-MM>/<YYYYMMDD>-sdd-baseline/report.md`; it is not a Unit or envelope.

For each retained item, connect implementation, current document and actual check/usage evidence at the recorded
source identity. Failed, skipped or unavailable required evidence remains a gap. A passing format check does not
prove that the selected product works. Correct authorized mismatches, obtain the user's scope decision, or stay
in adaptive development; required retained-scope gaps cannot be waived into readiness.

## Apply only the ready effects

Present the ready report/revision, retained scope, actual outcomes and exact activation effects. Reuse explicit
user authority already bound to those same effects; otherwise obtain it when the effects are concrete. Preparation
intent alone does not authorize activation against an unknown final scope.

Authorized activation edits only the necessary shared settings:

```toml
[development]
approach = "sdd"

```

Preserve unrelated policy and check settings.

```bash
uv run devkit sync
uv run devkit config show
uv run devkit spec policy
uv run devkit sync --check
```

Verify observed SDD approach, selected guidance and next-change routing agree. The baseline itself creates no
retrospective proposal, Unit, approval or ADR for discarded experiments. Current retained choices need truthful
known reasons; missing reasons remain unknown rather than reconstructed history.

If source changes before activation, revalidate affected observations. If installation/update/sync fails, record
actual partial state and the supported recovery; claim neither successful adoption nor automatic rollback. Resume
from the existing report after rechecking its evidence. Preserve unrelated edits and existing SDD history.

The current contract is `CAP-DLV-sdd-baseline-adoption`; the actor flow is `UC-adopt-sdd-from-adaptive-development`.
