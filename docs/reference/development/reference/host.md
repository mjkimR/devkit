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


## Compaction reminder

In a project with Codex selected, run `uv run devkit add context-reminder` to register
`context-reminder:refresh`. It matches `SessionStart` with source `compact`.
Even `development:all` leaves it off. Commit the project selection and receipt with the
other tracked sync changes. Sync in each checkout. Review the generated registration in
`.codex/hooks.json` and check project and hook trust, enablement and execution permissions
in Codex separately. Keep the installed `devkit` on the host's launch PATH. For a local install,
launch Codex with `.venv/bin` first on PATH.

The adapter targets local Codex CLI on POSIX. On macOS with Codex CLI 0.180.0 the root received
a fresh cue before the next model request after manual, automatic pre-turn and automatic
mid-turn compaction. Native children received none. Other versions and platforms may differ.
Any recipient can receive the same text, even repeatedly or without an assignment.
Old text can remain in resumed history.

With or without a signal, reload required guidance after context loss. Only with a distinct thread
and permission to read optional notes, try `uv run devkit context refresh` without input in the bound
checkout, even if you forgot the assignment. If the thread is shared or its identity is uncertain,
skip both bare and confirmed reads. Recover the brief independently and report the risk to the Host.
For a confirmed collision, follow “Report a shared thread” in the installed working context guide.
Verify the current brief independently before acting.
If the read is unavailable or unverified, recover the brief from the handoff or have it
reissued. A child needs Host confirmation. Hold uncertain work.
See `CAP-DIST-working-context` and `CAP-HARN-agent-guidance`.

Run `uv run devkit remove context-reminder` to remove the owned group. Keep manual recovery
available after removal and on unsupported hosts.

## Presentation language

Set `[presentation] language = "ko"` in shared config or ignored `.devkit/config.local.toml` for approval text.
Approval requests read the preference each time. Supported values are `auto` (English for approvals), `en` and `ko`.
`devkit config show` reports the requested and resolved language, source and fallback.
Another string falls back to `en` with a `PRESENTATION_LANGUAGE_UNSUPPORTED` warning from `devkit sync`,
`devkit status` and `devkit config show`. Run `devkit sync` to refresh templates whose variables declare
`default_from = "presentation.language"`. Explicit variables take precedence (`CAP-DIST-sync-and-transactions`).
Host-owned controls and the conversation language remain outside this setting.
