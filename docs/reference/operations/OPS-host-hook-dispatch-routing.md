---
id: OPS-host-hook-dispatch-routing
title: "Host hook dispatch diagnosis and routing"
status: active
summary: "Routes a configured host hook that shows no visible warning and no observation to its existing owner through the devkit status host_hooks validity, the last observation and the sync journal; host trust, permissions and launch environment stay outside devkit evidence."
related_capabilities:
  - CAP-HOST-lifecycle-observation
related_operations:
  - OPS-distribution-sync
---

# [OPS-host-hook-dispatch-routing] Host hook dispatch diagnosis and routing

A configured host hook can leave no warning in the host session and no observation in devkit. Dispatch failures
are warnings on the hook's stderr while the host operation continues, and whether the host displays that stream is
host-defined (`CAP-HOST-lifecycle-observation` §4). Silence alone therefore cannot tell an invalid registration, an
interrupted sync, a handler that failed during the call and a hook the host never ran apart.

## Routing

`uv run devkit status` (JSON only) lists one `host_hooks` entry per receipt-recorded registration, with `asset`,
`event`, `state` (`ok` or `invalid`) and `last_received` (`null`, or the latest observation carrying its UTC
`received_at`); the codes of an `invalid` entry, and a host configuration that cannot be read, appear under `errors`.
The same report carries `pending_journal`. It checks each registration against the host file, the receipt and the
hook definition without loading service handlers (`CAP-HOST-lifecycle-observation` §5), so a handler problem shows
only on the hook's stderr. Only the built-in `observe` handler writes an observation (`CAP-HOST-lifecycle-observation`
§5), so `last_received` stays `null` for a registration bound to another handler even after a successful dispatch.

| Symptom or state | Discriminating evidence | Next useful owner |
| --- | --- | --- |
| Hook not registered | `host_hooks` has no entry for the `bundle:id`: the receipt records no `host_hooks` row for it, for example because its bundle or the `codex` agent is not selected | `CAP-HOST-lifecycle-observation` §2 owns which hooks sync registers; `CAP-DIST-sync-and-transactions` Readiness Gate owns whether the checkout is synchronized. |
| Shared host configuration unreadable | `errors` carries `HOST_CONFIG_INVALID` and `host_hooks` has no entry for that host | The `HOST_CONFIG_INVALID` row of the [host code table](../development/reference/host.md); `CAP-HOST-lifecycle-observation` §3 owns the configuration rules. |
| Invalid registration | The entry has `state` `invalid`, and `errors` carries `HOST_HOOK_MISSING` (no host file) or `HOST_HOOK_CONFLICT` (owned group missing, edited or duplicated in `.codex/hooks.json`) | That code's row of the [host code table](../development/reference/host.md); `CAP-HOST-lifecycle-observation` §3 owns ownership and conflict rules. |
| Invalid definition | The entry has `state` `invalid`, and `errors` carries `HOST_HOOK_DISPATCH_FAILED`: definition and receipt differ, or the observation metadata is malformed | The `HOST_HOOK_DISPATCH_FAILED` row of the [host code table](../development/reference/host.md); `CAP-HOST-lifecycle-observation` §4 owns the handler contract. |
| Interrupted sync | The entry can stay `state` `ok`, while the same report has `pending_journal: true` with `TRANSACTION_PENDING`; dispatch refuses every hook with `HOST_HOOK_DISPATCH_FAILED` before reading the receipt while the sync journal exists | `OPS-distribution-sync` routes the pending journal; `CAP-HOST-lifecycle-observation` §4 owns the dispatch refusal. |
| Handler missing or failed during the call | The entry has `state` `ok` and no journal is pending; the only devkit evidence is the hook's stderr warning `HOST_HOOK_DISPATCH_FAILED` naming the handler (missing, duplicated or unloadable entry point, its exception type, or a result that is not a `HookResponse`), where the host exposes hook stderr | The service package that registers the handler, under `CAP-HOST-lifecycle-observation` §4; the [host code table](../development/reference/host.md) maps the code. |
| Missing compaction reminder | Check the receipt and registration for `context-reminder:refresh` first. With state `ok` and no pending journal, `last_received: null` is normal. A native child can miss the cue even when the root receives it. | The [host reference](../development/reference/host.md#compaction-reminder) covers host enablement and delivery limits. Delegates request a fresh brief. Without a cue the Host follows manual recovery under `CAP-HARN-agent-guidance` and `CAP-DIST-working-context`. |
| Host did not run the hook | The entry has `state` `ok`, no journal is pending, no warning is reachable and an `observe` registration's `last_received` does not advance; devkit reports nothing about host trust, execution permissions or the PATH of the host process | The agent host application, which owns hook trust, execution permissions, its launch PATH, timeouts and the display of hook stderr (`CAP-HOST-lifecycle-observation` §3, §5). |

Read the `invalid` entries first, because their codes are already under `errors`, and `pending_journal` before reading
an `ok` entry as healthy. For evidence that matches no row, take the code reported under `errors` or by the hook
warning to its row in the [host code table](../development/reference/host.md) and its actual advisory.

## Normal-state observation

After the owner's action, every `host_hooks` entry of `devkit status` has `state` `ok`, `errors` holds no `HOST_*`
code and `pending_journal` is `false`; `CAP-DIST-sync-and-transactions` Readiness Gate owns the
synchronized-checkout criterion. For an `observe` registration, `last_received.received_at` advances after the host
delivers the next matching event (`CAP-HOST-lifecycle-observation` §5). The status report does not establish
effective host enablement. Only an observation from a real host session shows that a hook ran.
For the reminder, look for fresh text in the immediate continuation of a real compact event
(`CAP-HOST-lifecycle-observation` §§1, 4–5).

## Authority boundary

The evidence cannot establish that the host trusted, enabled or invoked a hook, the PATH of the host process, or a
delivery count: concurrent observations overwrite the latest timestamp (`CAP-HOST-lifecycle-observation` §5). For a
handler other than `observe`, a missing observation proves nothing.

## Update triggers

- `CAP-HOST-lifecycle-observation` §2 to §5 change.
- The `devkit status` `host_hooks` fields `state` or `last_received`, or the handler check of its hook inspection, change.
- The dispatch checks in
  [runner.py](../../../packages/devkit-dist/src/devkit_dist/features/host/usecases/runner.py) change order.
- The reminder handler, its matcher or the hosts and roles receiving the cue change.
- A host other than `codex` gains an adapter.
