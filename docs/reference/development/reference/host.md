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

After compaction the Host reloads guidance. Where permitted on a distinct thread, run
`uv run devkit context refresh` in the bound checkout, even if the assignment is forgotten.
From a temporary worktree, add `--workspace-root` with the verified retained checkout path.
Verify the live request and original evidence before acting. If identity is uncertain or the note
is unavailable, use the ordinary handoff. A delegate requests a current brief from the Host.
See `CAP-DIST-working-context` and `CAP-HARN-agent-guidance`.

### Remove the reminder in each checkout

Run `git ls-files -- .codex/hooks.json` from the repository root to check whether Git tracks
the shared file. If it prints the path, coordinate removal with the repository owner.
Commit the exact registration removal with the selection and receipt. If a pulled change
missed a tracked registration, coordinate a reviewed fix in Git.
For an ignored or untracked file, verify removal separately in every checkout.
Keep manual recovery available after removal and on unsupported hosts.
Before manual edits, stop concurrent writers and verify a regular, unlinked file and valid JSON
with unique keys. Stop on uncertain ownership, local edits to the group or duplicate matches.

1. Before replacing the old receipt, inspect `host_hooks` in `.devkit/installation.json` and the local
   `hooks.SessionStart` array. Preserve a private copy of the file and the recorded registration.
   While the receipt still owns the group, run `uv run devkit remove context-reminder` in the checkout
   publishing the change. Commit the selection and receipt together. In other checkouts still on
   the old selection, the same command also edits tracked files. Coordinate those changes before pulling.
2. If a removal has already arrived, inspect the ignored or untracked file directly. A stale group can survive
   successful `uv run devkit sync` and `uv run devkit sync --check`. Status only checks receipt entries.
   Recover the previous receipt from the verified earlier revision if needed. With permission to edit
   the local file, back it up and remove only the single group matching the previous registration exactly.
   Check the whole group, including matcher, command, timeout and absence of additional hooks.
   For the standard registration, the group looks like this.

   ```json
   {"matcher":"^compact$","hooks":[{"type":"command","command":"devkit host hook --host codex --asset context-reminder:refresh","timeout":10}]}
   ```

3. If the group is absent, leave the file alone. For an uncertain, edited or duplicate match,
   stop and resolve ownership with the checkout owner. Preserve all foreign groups, events,
   metadata and host settings. Never delete the shared file or edit the receipt by hand.
4. Check the local JSON again for absence of the registration and preservation of unrelated entries.
   Run `uv run devkit sync --check` and verify the registration is absent from `uv run devkit status` too.

## Presentation language

Set `[presentation] language = "ko"` in shared config or ignored `.devkit/config.local.toml` for approval text.
Approval requests read the preference each time. Supported values are `auto` (English for approvals), `en` and `ko`.
`devkit config show` reports the requested and resolved language, source and fallback.
Another string falls back to `en` with a `PRESENTATION_LANGUAGE_UNSUPPORTED` warning from `devkit sync`,
`devkit status` and `devkit config show`. Run `devkit sync` to refresh templates whose variables declare
`default_from = "presentation.language"`. Explicit variables take precedence (`CAP-DIST-sync-and-transactions`).
Host-owned controls and the conversation language remain outside this setting.
