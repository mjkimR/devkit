# PROP-dist-global-scope scout: host global scope and precedence

Scope: spike Q2 (per-host global projection paths) and the precedence claims in Background item 4 of
`PROP-dist-global-scope` (`docs/proposals/PROP-dist-global-scope/proposal.md`). Retrieved 2026-12-11. None of the
official pages carries a publication date or version number; the retrieval date is the only dating available.

## 1. Host x global location and precedence

| Host | Global skills dir | Global agents dir | Precedence (skills) | Precedence (agents) | Source |
| :- | :- | :- | :- | :- | :- |
| Claude Code | `~/.claude/skills/<name>/SKILL.md` (Personal) | `~/.claude/agents/` (User subagents) | Enterprise > Personal > Project for the same name. Personal shadows project. | Managed > `--agents` CLI flag > project `.claude/agents/` > user `~/.claude/agents/` > plugin `agents/`. Project beats user. | Skills: https://code.claude.com/docs/en/skills, "Choose where skills load" (storage table) and "### Resolve skills that share a name". Agents: https://code.claude.com/docs/en/sub-agents, "Choose the subagent scope" (priority table and "Priority rule"). |
| Codex CLI | `$HOME/.agents/skills` (USER scope). `~/.codex/skills` is not listed. `$CODEX_HOME` is not mentioned. | `~/.codex/agents/*.toml` (personal); `.codex/agents/` (project) | No merge. Same-name skills both appear in skill selectors. Docs state no execution precedence (repo vs user). Repo scope is `$CWD/.agents/skills`, `$CWD/../.agents/skills`, `$REPO_ROOT/.agents/skills`; ADMIN `/etc/codex/skills`; SYSTEM bundled. | Docs state only that a custom agent overrides a built-in agent of the same name. No rule for personal vs project collisions. | Skills: https://learn.chatgpt.com/docs/build-skills, "Where Codex loads local skills" and "How ChatGPT and Codex use skills" (the developers.openai.com/codex/skills URL 308-redirects here). Agents: https://learn.chatgpt.com/docs/agent-configuration/subagents, "Custom agents" and "Global settings" (the developers.openai.com/codex/subagents URL redirects here). |
| Antigravity (Google) | `~/.gemini/config/skills/<folder>/` (App, CLI, IDE: "Global (all workspaces)"). IDE row also lists legacy `~/.gemini/antigravity/skills/` as supported. CLI also loads `~/.gemini/antigravity-cli/skills/` and `~/.gemini/skills/`, which the App does not read. | `~/.gemini/config/agents/<name>.md` or `<name>/agent.md` ("Machine-wide / All Projects") | Workspace `<root>/.agents/skills/<folder>/` plus parent folders up to repo root; legacy `.agent/skills` still read. Docs do not state which wins on a name clash. | Workspace `.agents/agents/` vs global `~/.gemini/config/agents/`: docs state no precedence or collision rule. Plugins at `plugins/<plugin>/agents/`. | Skills: https://antigravity.google/docs/skills, "Antigravity App skill locations", "Antigravity CLI skill locations", "Antigravity IDE skill locations", "Precedence and duplicate names" (heading present, body silent). Agents: https://antigravity.google/docs/subagents.md, "Discovery Locations" and "Precedence or Name Collisions" (silent). |

Evidence strength: all Claude Code and Codex agent-location rows, the Claude Code precedence rows, and the Antigravity
global skill and agent paths come from official pages. The Antigravity agent path comes from the official subagents
page, fetched via `antigravity.google/docs/subagents.md`, which was not cross-checked against a second official page.
Search-result snippets from third-party guides and a forum bug report were treated as secondary and not relied on. One
forum report says a global Antigravity CLI agent at `~/.gemini/antigravity-cli/agents/` does not appear in `/agents`;
it is unverified and conflicts with the official path.

## 2. Background item 4 and Q2 claims

Status key: confirmed / contradicted / unverified.

| # | Proposal claim (proposal.md line) | Status | Evidence |
| :- | :- | :- | :- |
| B4-a | Claude Code subagents: `.claude/agents/` > `~/.claude/agents/` (proposal.md:49) | confirmed | sub-agents "Choose the subagent scope": project priority 3, user priority 4. |
| B4-b | Codex subagents: `.codex/agents/` > `~/.codex/agents/`, project prioritized (proposal.md:49) | unverified | Locations confirmed (learn.chatgpt.com "Custom agents"); the docs give no personal-vs-project collision rule, only the built-in-agent override. |
| B4-c | Antigravity skills: `.agents/skills/` > `~/.gemini/config/skills/` (proposal.md:50) | unverified | Both paths confirmed; the skills page "Precedence and duplicate names" section has no rule. |
| B4-d | Codex skills execute `Repo > User` (proposal.md:50) | unverified | Docs say no merge and both can appear; no execution precedence is stated for repo vs user. |
| B4-e | Codex can display duplicate entries in the `$` picker when both scopes deploy the same skill (proposal.md:50) | confirmed (with wording caveat) | "If two skills share the same `name`, Codex doesn't merge them; both can appear in skill selectors." Docs say "type `$`" or `/skills`; the word "picker" is not used. |
| B4-f | Claude Code skills resolve Personal > Project, shadowing project skills (proposal.md:50) | confirmed | skills page "Resolve skills that share a name": enterprise over personal, personal over project. The proposal omits the enterprise tier, which does not change the Personal > Project claim. |
| Q2-a | Codex: `~/.codex/skills` vs `~/.agents/skills` (proposal.md:57) | `~/.agents/skills` confirmed; `~/.codex/skills` contradicted as a documented path | Docs list `$HOME/.agents/skills` as USER; `~/.codex/skills` is not listed. Whether Codex still reads `~/.codex/skills` is unverified. |
| Q2-b | Codex: `~/.codex/agents` for custom agents (proposal.md:57) | confirmed | learn.chatgpt.com "Custom agents": `~/.codex/agents/` for personal agents. |
| Q2-c | `$CODEX_HOME` as a root for skills or agents (implicit in Q1 and Q2) | unverified (undocumented) | `CODEX_HOME` does not appear on the skills or subagents pages. |
| Q2-d | Claude Code: `~/.claude/skills`, `~/.claude/agents` (proposal.md:57) | confirmed | skills "Choose where skills load" table; sub-agents "Choose the subagent scope". |
| Q2-e | Antigravity: `~/.gemini/config/skills` (proposal.md:57) | confirmed | antigravity.google/docs/skills, App/CLI/IDE tables. Legacy `~/.gemini/antigravity/skills/` is supported per the IDE row. |
| Q2-f | Antigravity global subagents under `~/.gemini/config/agents/` (proposal.md:57) | confirmed | antigravity.google/docs/subagents.md "Discovery Locations". |
| Q2-g | Antigravity global subagents under `~/.agents/agents/` (proposal.md:57) | contradicted as a global path | Docs list `.agents/agents/` only as the workspace location, not as a global one. |
| Q2-h | Live verification of Antigravity subagent discovery | unverified | Not performed. Scout did no runtime check; this needs a host run. |

## 3. install.sh claim (Background item 2, proposal.md:44)

File read: `/Users/mj/workspace/workbench/repos/setup-scripts/modules/agents/skills/install.sh` (outside the worktree;
read with the Read tool; the file exists, so no fallback was needed).

| Claim | Status | Evidence |
| :- | :- | :- |
| Symlinks skills into `~/.gemini/config/skills`, `~/.claude/skills`, `~/.codex/skills` (proposal.md:44) | confirmed | install.sh:201-203 (targets), 212-214, 218-220, 224-226 (per-target `link_skill`). |
| Lines ~200-229 are the linking section | confirmed | install.sh:200-228 is the loop; 229 is blank. |
| Without a receipt or transaction journal | confirmed | No receipt, manifest, lock, or journal code in the file. `link_skill` (install.sh:63-76) only moves a real directory to `${dest}.bak` and runs `ln -sfn`. |
| Leaves orphaned broken symlinks when skills are retired or renamed | confirmed by absence; orphaning not observed | The file has no prune or removal path for links it created. The consequence itself was not run. |
| (Not in proposal) real-dir collisions are backed up | additional fact | install.sh:65-72: pre-existing real dir moved to `.bak`; skipped if `.bak` exists. |
| (Not in proposal) `~/.codex/skills` target | contradicted as a documented Codex path | install.sh:203 uses `~/.codex/skills`; Codex docs list `$HOME/.agents/skills`. |

## 4. Not checked (out of scope)

- Background items 1 and 3 (workspace-only preconditions, `Role contract:` header at `subagents.py:188`): not
  checked in this scout run.
- Q1, Q3, Q4: not asked.

## 5. Assumptions

- Official pages are the Anthropic docs at code.claude.com, OpenAI's developers.openai.com docs (served from
  learn.chatgpt.com after a 308 redirect), and Google's antigravity.google docs. Dates or versions are not stated on
  any of them.
- Writing this material in English follows the proposal and the agent-facing purpose. AGENTS.md says Korean is for
  docs under `docs/` intended for the user's review; if the user wants this file in Korean, it needs a re-run.
