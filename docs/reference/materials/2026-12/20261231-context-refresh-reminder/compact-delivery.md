# Compact delivery and opt-in evidence

The Host reported this bounded trial on macOS with Codex CLI 0.180.0 app-server and a
synthetic loopback model. No live account or model was used. Planning did not rerun it.
Each of the six cases compacted. Counts are fresh markers in the immediate continuation.

| Compaction trigger | Root | Native child |
| --- | --- | --- |
| Manual thread/compact/start | 1 | 0 |
| Automatic before turn | 1 | 0 |
| Automatic during turn | 1 | 0 |

Startup and resume added no new compact marker. Resumed history can retain old text.
The hook lacked `CODEX_THREAD_ID`. Its session field matched the root. Shell thread
values remained distinct. These observations demonstrate transport, without establishing
assignment, willingness to follow a cue or execution of the proposed handler.

[Codex Hooks, SessionStart](https://learn.chatgpt.com/docs/hooks#sessionstart) describes
compact delivery to the root before its next request. The
[0.180.0 dispatch](https://github.com/openai/codex/blob/rust-v0.180.0/codex-rs/core/src/hook_runtime.rs#L140-L161)
skips child compact events. This resolves the external question left by the Scout.
Other versions, operating systems and hosts lack direct trial evidence here.

## Planning comparison

At df0bf8db7, `CAP-DIST-manifest-spec` §3 includes every declared asset in
`all`. A new preset in an existing bundle costs fewer files but existing explicit
`all` selections would acquire the hook. A dedicated opt-in bundle takes another
manifest in the same wheel, preserves selections and allows independent removal.
A new configuration switch would duplicate selection. A manual-only change would
leave the agent that forgot the command without a timely cue. The user's default-off
and lightweight trigger requirements decide the choice.
