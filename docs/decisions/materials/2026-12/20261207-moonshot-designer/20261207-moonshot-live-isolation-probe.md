---
id: MAT-moonshot-live-isolation-probe
created_at: 2026-12-07
---

# [MAT-moonshot-live-isolation-probe] What the projected Claude Code moonshot subagent receives

Evidence for `SPEC-moonshot-isolation-criterion`: one live probe of the landed `moonshot` subagent and the official
documentation on which of its context sources a setting can remove. It completes `MAT-moonshot-isolation-evidence`,
which rested on documentation alone.

## Live probe

The Host spawned `moonshot` in a Claude Code session whose projection came from main `4fa318f91`
(`.claude/agents/moonshot.md`: `tools: [WebSearch, WebFetch]`, `omitClaudeMd: true`) and asked the child to report
its own context.

| Source | Reported |
| --- | --- |
| Tools | only `WebSearch`, `WebFetch` and the hand-back tool |
| `CLAUDE.md`, `AGENTS.md` | absent |
| Memory or `MEMORY.md` | absent |
| Skill listing, agent-type list, MCP server instructions | absent |
| devkit document IDs (`CAP-`, `ADR-`) and devkit commands | absent |
| System prompt | the role contract path line (`.devkit/managed/docs/subagents/moonshot.md`, "Host projection: native") followed by the inline Moonshot body |
| Appended environment block | a git status snapshot (branch `main`, git user, clean status, the 5 most recent commit subjects, which mentioned `moonshot-designer`), the working directory path, the platform and OS, the scratchpad path, today's date and the model id |

## Official documentation

Read by the Host for the same decision on 2026-12-07.

- **Git status snapshot.** Removable only session-wide, by the `includeGitInstructions: false` setting or
  `CLAUDE_CODE_DISABLE_GIT_INSTRUCTIONS=1`; either also removes the main session's commit and pull request
  instructions (https://code.claude.com/docs/en/settings-reference.md). The sub-agents page states "You can't change
  which subagents receive git status" (https://code.claude.com/docs/en/sub-agents.md, "What loads at startup").
- **Working directory and environment block.** No documented opt-out.
- **`omitClaudeMd`** (Claude Code v2.1.271 or later). Drops the user, project and local `CLAUDE.md` files; managed
  policy files still load (https://code.claude.com/docs/en/memory.md).
- **Auto memory.** A subagent that is not a fork never receives the main conversation's auto memory
  (https://code.claude.com/docs/en/memory.md); its absence in the probe does not come from `omitClaudeMd`.

## Consequence

No per-subagent setting removes the environment block, and the only removal of the git snapshot is session-wide and
costs the main session's commit instructions; the user rejected setting it project-wide. The user decided to keep the
`claude-code` row of the moonshot host table `native` and to define `native` as withholding repository instruction
files, memory, repository documents, skills and MCP instructions, and file and shell tools, with the environment block
accepted as residue (`CAP-DIST-agent-projections`, Moonshot Subagent). The probe found none of the withheld sources.
