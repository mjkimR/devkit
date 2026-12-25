# Host Integration Reference

Canonical semantics: `CAP-HOST-lifecycle-observation`.

| Command | Result |
| --- | --- |
| `devkit status [-w DIR]` | `host_hooks`: one entry per receipt-recorded registration (`asset`, `event`, `state`, `last_received`), checked without loading handlers; problems under `errors` (exit 1) |
| `devkit host hook --host codex --asset BUNDLE:ID [-w DIR]` | Native event JSON on stdin, native JSON response on stdout; advisory failures return `{}` and exit 0 |
| `devkit bundle plan SOURCE --agent codex` | Managed files and `host_hooks` registrations, without writing |
| `devkit sync --dry-run` | Preview shared-file and managed-file writes |
| `devkit sync --check` | Exit 1 when synchronization is needed |
| `devkit remove BUNDLE` | Remove that bundle's exact owned registrations and managed files |

The public `devkit_dist.features.host` surface exports `HookDefinition`, `HookEvent`, `HookResponse`, `CodexAdapter`, `HostStatus`,
`read_hook`, `adapter_for`, `plan_config`, `DispatchHostHook`, `InspectHost`, and the host advisory classes. Domain services
register `event -> HookResponse` callables under the `devkit.host.handlers` entry-point group. `DispatchHostHook` raises advisories; only the
native CLI boundary turns them into warning responses. See the overview for the trust and execution limits.

| Code | Next action |
| --- | --- |
| `HOST_HOOK_INVALID` | Correct the source definition and sync |
| `HOST_CONFIG_INVALID` | Correct the shared JSON configuration and sync |
| `HOST_HOOK_CONFLICT` | Review local changes, restore the receipt-recorded groups, preserve foreign entries, then sync |
| `HOST_HOOK_MISSING` | Sync to restore an absent whole host file |
| `HOST_HOOK_DISPATCH_FAILED` | Read the hook's stderr warning or the `errors` of `devkit status`, and correct the source/handler/environment problem it reports |

Malformed bundle sources are surfaced as `BUNDLE_INVALID` by bundle validation; unsafe deployment paths follow
distribution's existing path advisory contract. A valid installation is not proof that Codex has enabled or trusted
it. Host-authorized integration preparation and execution are described in `CAP-INT-mcp-services`.


## Presentation language

Set `[presentation] language = "ko"` in shared config or ignored `.devkit/config.local.toml` for approval text.
Approval requests read the preference each time. Supported values are `auto` (English for approvals), `en` and `ko`.
`devkit config show` reports the requested and resolved language, source and fallback.
Another string falls back to `en` with a `PRESENTATION_LANGUAGE_UNSUPPORTED` warning from `devkit sync`,
`devkit status` and `devkit config show`. Run `devkit sync` to refresh templates whose variables declare
`default_from = "presentation.language"`. Explicit variables take precedence (`CAP-DIST-sync-and-transactions`).
Host-owned controls and the conversation language remain outside this setting.
