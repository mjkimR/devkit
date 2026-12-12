---
sources:
  CAP-HOST-lifecycle-observation: d16d4303d3eaf3eea88bf23e1032a5ae0ad63b28
  CAP-INT-mcp-services: 4495a216b4144fc961d4ea878ca0d7c3808dd314
title: Host
---

# Host

<!-- handbook:provenance -->
> Snapshot of devkit `v0.2.0` at source commit `a1fea1ae8816`, generated 2026-12-12. The Living Spec under `docs/` prevails on any conflict; this page is not updated between refreshes.
<!-- /handbook:provenance -->

[Handbook](../README.md)

A host hook lets a selected bundle respond to local Codex CLI events on POSIX. The handler can provide context or record an observation. The host still controls trust and permissions. A hook event cannot authorize [integration](integration.md).

## Register a hook

In a bundle, declare an asset of kind `hook` and point it at a TOML definition. For example, use the built-in observer to check that Codex delivers a session event.

```toml
host = "codex"
event = "SessionStart"
handler = "observe"
```

Select the asset's preset and include Codex in the project agents. Review `uv run devkit sync --dry-run`, then run `uv run devkit sync`. Sync manages only the matcher groups it records in the receipt. It preserves other entries in `.codex/hooks.json`. On `HOST_HOOK_CONFLICT`, compare the affected group with the receipt and restore the recorded group after reviewing local edits.

## Check registration and delivery separately

Launch Codex with the project's `.venv/bin` on `PATH` so the generated command can find `devkit` throughout the session. Check `host_hooks` in `uv run devkit status`.

- `state: ok` confirms the registration matches the definition. Check host trust and actual event delivery in a live session.
- For `observe`, `last_received` shows the latest observation. The record keeps only the host, asset, event and UTC time. Other handlers report `null` even after a successful call.
- If a handler fails to load or returns an invalid response, look for `HOST_HOOK_DISPATCH_FAILED` on hook stderr. The advisory hook can still exit successfully with an empty JSON object.

## Sources

- [CAP-HOST-lifecycle-observation](https://github.com/mjkimR/devkit/blob/v0.2.0/docs/capabilities/host/CAP-HOST-lifecycle-observation.md)
- [CAP-INT-mcp-services](https://github.com/mjkimR/devkit/blob/v0.2.0/docs/capabilities/integration/CAP-INT-mcp-services.md)
