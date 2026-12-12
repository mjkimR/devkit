---
sources:
  CAP-HARN-isolated-execution: 1a2ca609816d9f6a5de82d78f3337bcace2baf75
  UC-execute-an-isolated-command: 6abc4bf9114e49ad6b93787f91578e431fd2da3e
title: Execute an isolated command
---

# Execute an isolated command

<!-- handbook:provenance -->
> Snapshot of devkit `v0.2.0` at source commit `a1fea1ae8816`, generated 2026-12-12. The Living Spec under `docs/` prevails on any conflict; this page is not updated between refreshes.
<!-- /handbook:provenance -->

[Handbook](../README.md)

Use `devkit exec` on macOS or Linux to check a local commit while you continue working. Commit the changes you want to test first. The command gets a separate checkout, but setup and the command can still access shared services. Arrange disposable data and isolated ports before launch.

## Start and inspect

```sh
uv run devkit exec start --ref HEAD -- just lint-check
uv run devkit exec list
uv run devkit exec status <run-id> --format json
uv run devkit exec wait <run-id> --clean
```

Replace `just lint-check` with your project's command. Use the ID returned by `start` in the last two commands. A successful launch means the run is pending. Setup and, for projects with a receipt, locked sync have to succeed before the command runs. Read the file named by `log` in the status or wait result for full output.

## Interpret the result

- A timeout or interruption stops the wait. Run `uv run devkit exec wait <run-id>` again to collect the outcome. To stop the execution, use `uv run devkit exec cancel <run-id>`. Cancellation retains the checkout.
- Apply a pass only to the recorded commit and tested scope. An `unknown` result gives no passing evidence.
- Omit `--clean` if you need artifacts inside the checkout. After collecting them, request `uv run devkit exec clean <run-id>`. Cleanup requires a terminal result, confirmed process shutdown and a clean, owned checkout. A refusal preserves the checkout and the original result. Logs and evidence remain in the common Git directory even after successful cleanup.

## Sources

- [UC-execute-an-isolated-command](https://github.com/mjkimR/devkit/blob/v0.2.0/docs/usecases/harness/UC-execute-an-isolated-command.md)
- [CAP-HARN-isolated-execution](https://github.com/mjkimR/devkit/blob/v0.2.0/docs/capabilities/harness/CAP-HARN-isolated-execution.md)
