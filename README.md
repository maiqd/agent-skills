# agent-skills

Personal toolkit for AI coding agents — skills, subagents, rules, commands, hooks, and MCP configs. Install via marketplace (like [superpowers](https://github.com/obra/superpowers)) or symlink locally.

Built on the [Agent Skills](https://agentskills.io/specification) open standard.

## Skills

| Skill | What it does |
|---|---|
| [`learning-readme`](skills/learning-readme/SKILL.md) | Writes and reviews a README so that its owner can learn the project from it. In Claude Code a hook applies it by itself. |
| [`project-hub`](skills/project-hub/SKILL.md) | Runs projects from one Notion page: roadmap, documents, tasks. |
| [`using-agent-skills`](skills/using-agent-skills/SKILL.md) | Tells an agent how to find and use these skills. |

## How the README review works

Agents write most of the code, so the README is where the owner learns what was built and why. An agent can forget a skill, so in Claude Code a hook asks for the review. A hook is a small program that Claude Code runs at fixed moments.

```mermaid
flowchart TD
    start([Session starts]) --> time[Remember the time]
    stop([Claude finishes a turn]) --> asked{Is this the review the hook asked for?}
    asked -->|yes| end1[Move the time forward, let it finish]
    asked -->|no| edited{Code edited here since that time?}
    edited -->|no| quiet[Let it finish]
    edited -->|yes| ask[Move the time forward, ask for a README review]
    pr([Claude opens a pull request]) --> whole[Ask for a review of the whole pull request]
    ask --> skill[learning-readme: find what the README does not explain, and fix it]
    whole --> skill
```

- **What counts as edited code:** a file that is uncommitted or was committed here, and was written since the remembered time. Pulling or switching branches doesn't count, because that is someone else's work. Documents, images and lock files don't count either.
- **Why it asks only once:** the review itself ends with another "finished a turn". Without the first check, Claude would be asked again and never stop.
- **Why the hook only asks:** a program can see that code changed, but not whether the README explains it. Claude judges that, and may answer that nothing needs to change.
- **What it can't see:** deleted files, and work in a different repo from the folder Claude is in.
- **If the hook fails**, Claude carries on without a review. A README check should never stop real work.

The hook is [`hooks/readme-review.mjs`](hooks/readme-review.mjs), and [`hooks/hooks.json`](hooks/hooks.json) says when it runs. It needs Node on the `PATH`. `npm test` starts the real hook against throwaway git repos, so git and the files are real and only the messages from Claude Code are made up.

The hook works in **Claude Code, installed as a plugin**. The other agents get the skill only, and decide from its description when to use it. `npm run deploy` doesn't turn the hook on.

## Quickstart

Install for your harness:

- [Cursor](#cursor)
- [Claude Code](#claude-code)
- [GitHub Copilot CLI](#github-copilot-cli)
- [OpenCode](#opencode)
- [Local deploy (all platforms)](#local-deploy)

## Installation

### Cursor

**Official marketplace** (after listing approval):

```text
/add-plugin agent-skills
```

Or search "agent-skills" in Customize → Plugins.

**From this repo** (Team marketplace or direct Git URL):

1. Ensure `.cursor-plugin/plugin.json` is present (it is).
2. Submit at [cursor.com/marketplace/publish](https://cursor.com/marketplace/publish), or
3. Team admin: import `https://github.com/maiqd/agent-skills` in Team Marketplace settings.

### Claude Code

**Self-hosted marketplace** (works today, no review):

```bash
/plugin marketplace add maiqd/agent-skills
/plugin install agent-skills@agent-skills
```

**Official Anthropic marketplace** (requires curation by Anthropic):

```bash
/plugin install agent-skills@claude-plugins-official
```

Submit via Anthropic's plugin process after you have substantial skills content.

### GitHub Copilot CLI

Uses the same marketplace manifest as Claude Code:

```bash
copilot plugin marketplace add maiqd/agent-skills
copilot plugin install agent-skills@agent-skills
```

### OpenCode

Add to `opencode.json`:

```json
{
  "plugin": ["agent-skills@git+https://github.com/maiqd/agent-skills.git"]
}
```

Restart OpenCode. Skills are available via the native `skill` tool.

### Local deploy

For development or platforms without plugin support:

```bash
npm install
npm run deploy                              # symlink to all platform paths
npm run install:agents -- --platform cursor # pick platforms
```

## How superpowers does it (and how we match)

[superpowers](https://github.com/obra/superpowers) uses a **single plugin repo** plus optional **marketplace repo**:

| Piece | superpowers | this repo |
|-------|-------------|-----------|
| Skills at repo root | `skills/` | `skills/` |
| Subagents | `agents/` | `agents/` |
| Cursor manifest | `.cursor-plugin/plugin.json` | `.cursor-plugin/plugin.json` |
| Claude manifest | `.claude-plugin/plugin.json` | `.claude-plugin/plugin.json` |
| Claude/Copilot marketplace | separate `superpowers-marketplace` repo | `.claude-plugin/marketplace.json` in-repo |
| Bootstrap skill | `using-superpowers` | `using-agent-skills` |
| Hooks | `hooks/` | `hooks/hooks.json` (Claude Code) |

**Difference:** superpowers uses a session-start hook so skills auto-trigger from message one. Here the only hook is the README review above. Cursor would need its own `hooks/hooks-cursor.json`.

## Repository layout

```
agent-skills/
├── .cursor-plugin/plugin.json    # Cursor marketplace / plugin
├── .claude-plugin/
│   ├── plugin.json               # Claude plugin metadata
│   └── marketplace.json          # Claude + Copilot marketplace catalog
├── skills/<name>/SKILL.md        # Agent Skills spec
├── agents/<name>.md              # Subagents
├── commands/                     # Slash commands
├── rules/                        # Always-on instructions
├── hooks/                        # README review hook and its tests
├── mcp/                          # MCP configs
├── install/                      # Local symlink installer
├── AGENTS.md                     # Bootstrap pointer
└── manifest.json                 # Bundle metadata
```

Copy `skills/_template/` and `agents/_template.md` when adding new items.

## Install CLI

| Command | Description |
|---------|-------------|
| `npm run deploy` | Symlink all components to all platforms (global) |
| `npm run install:agents -- [options]` | Full control over install |
| `npm run deploy:dry-run` | Preview without writing |
| `npm run platforms` | List platform target paths |

```bash
npm run install:agents -- --platform cursor,claude --dry-run
```

## Workflow

1. Add a skill: `cp -r skills/_template skills/my-workflow` → edit `SKILL.md`.
2. Add a subagent: `cp agents/_template.md agents/reviewer.md`.
3. Install via marketplace command for your harness, or `npm run deploy`.
4. Start a new agent session.

## Publishing checklist

To get **one-command install like superpowers** on each platform:

| Platform | What you need | Review? |
|----------|---------------|---------|
| Cursor public | Submit repo at cursor.com/marketplace/publish | Yes |
| Claude official | Anthropic curation | Yes |
| Claude/Copilot self-hosted | Push repo with `.claude-plugin/marketplace.json` | No |
| OpenCode | `plugin` entry in opencode.json pointing at git URL | No |
| Local | `npm run deploy` | No |

## License

MIT — see [LICENSE](LICENSE)
