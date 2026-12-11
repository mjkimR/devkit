# End-to-end tests

Run `just smoke` from the repository root. The suite builds workspace wheels, installs
them in isolated consumer environments, and exercises public CLI and viewer
flows. It also checks foundation and advisory-only installations.
The distribution-only consumer also exercises `--global` against an isolated `HOME`.
The tool installation installs the release `tool` closure (`devkit-dist` with `devkit-agt`, `devkit-essential` and
`devkit-dispatch`) into an isolated uv tool directory, runs `devkit codex --help` from a directory without devkit
and checks that the tool environment lists the `orchestrate-codex` bundle.

`smoke_integration.py` is the installed-consumer integration scenario invoked by
`smoke.sh`. These scenarios are explicit commands, not pytest
collection targets. Package component tests live in each package's
`tests/unit` and `tests/integration`; bundled rule tests travel with their rule.
