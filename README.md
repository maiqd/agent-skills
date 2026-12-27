# agent-skills

Personal toolkit for AI coding agents — skills, subagents, rules, commands, hooks, and MCP configs. Install via marketplace (like [superpowers](https://github.com/obra/superpowers)) or symlink locally.

Built on the [Agent Skills](https://agentskills.io/specification) open standard.

## What is in it

| Skill | Use it for |
|---|---|
| [project-hub](skills/project-hub/SKILL.md) | Running a project from one Notion page: roadmap, PRD, decisions, tasks |
| [learning-readme](skills/learning-readme/SKILL.md) | Keeping a README that you can learn the project from. [A hook asks for it](#how-the-readme-check-works) when coding is done and after a pull request opens |
| [using-agent-skills](skills/using-agent-skills/SKILL.md) | Telling an agent how to find the other skills |

## How the README check works

An agent writes the code, and you learn it from the README. So each time code changes, somebody has to ask "does the README still explain this, and why?". A skill alone can be forgotten. A hook cannot, because the agent's own program runs it at a fixed moment.

```mermaid
flowchart TD
    code["The agent wants to end its turn"] --> changed{"Did code change since the last check?"}
    changed -->|no| done["The turn ends"]
    changed -->|yes| ask["The hook names the changed files and asks for the README check"]
    pr["The agent opens a pull request"] --> review["The hook asks for a review of the README against the full diff"]
    ask --> skill["The agent follows the learning-readme skill"]
    review --> skill
    skill --> gap{"Would you still ask what or why?"}
    gap -->|no| say["It says so in one line"]
    gap -->|yes| fix["It fixes the README"]
    say --> done
    fix --> done
```

If the project has no `CLAUDE.md` or `AGENTS.md`, the agent also adds a short `CLAUDE.md`, because the next agent starts from that file.

The hook only asks. It cannot tell whether a README explains something well, so the agent judges that, and you still judge the result in the pull request.

**What counts as a change.** Code that is not committed, or that was committed in this session, in a state that the hook has not asked about yet:

| Situation | The hook |
|---|---|
| Work from before the session, or commits by other people | Stays quiet |
| Only documents, pictures or lock files changed | Stays quiet |
| The agent commits code that was already checked | Stays quiet, because it compares the content of files |
| The turn that the hook asked for ends | Stays quiet, or it would never stop |
| The agent is planning, or its helper agents are still working | Waits until they are done |
| The agent stops to ask you something, with half the work done | Asks, and the agent may answer that it is not finished |

**Why it is built like this**

| Decision | Main reason | Cost |
|---|---|---|
| A hook, not only an instruction | An instruction is easy to forget at the end of long work | Each turn that changes code gets a little longer |
| Ask at the end of the turn, not after each edit | The README should describe the finished work | A turn that ends halfway is asked about too early |
| Notes about each session, in a small file outside the repository | It can ask once for each change, and leaves nothing to commit | A new session on another computer starts without them |
| When the hook fails, it lets the work go on | A reminder must never block real work | A broken hook is easy to miss. `claude --debug` shows its error |
| Python, only its standard library | It is there on a Mac with Git and in Claude's cloud, and needs no install | Without `python3` nothing is checked |

The code is [`hooks/learning-readme.py`](hooks/learning-readme.py). `hooks.json` says when Claude Code runs it, and `hooks-cursor.json` does the same for Cursor.

**Where it runs**

| Where | How to turn it on |
|---|---|
| Claude Code on your computer | Install the plugin, see [Claude Code](#claude-code) |
| Claude Code in the cloud, and threads of a project | Add the plugin to your account at [claude.ai/customize/plugins](https://claude.ai/customize/plugins). They do not see what is installed on your computer |
| Cursor | Install the plugin. The hook follows Cursor's documentation but was not tried there |
| Other agents, and `npm run deploy` | They get the skill without the hook. [using-agent-skills](skills/using-agent-skills/SKILL.md) tells them to use it |

Start a new session after installing. To turn it off in one repository, run `git config learning-readme.hook false` there.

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
/plugin install agent-skills@maiqd
```

The part after `@` is the name of the marketplace. It is `maiqd` because Claude Code keeps the name `agent-skills` for Anthropic's own marketplace and [refuses it from anyone else](https://code.claude.com/docs/en/plugins/marketplace-reference#reserved-names).

**Official Anthropic marketplace** (requires curation by Anthropic):

```bash
/plugin install agent-skills@claude-plugins-official
```

Submit via Anthropic's plugin process after you have substantial skills content.

### GitHub Copilot CLI

Uses the same marketplace manifest as Claude Code:

```bash
copilot plugin marketplace add maiqd/agent-skills
copilot plugin install agent-skills@maiqd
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
| Hooks | `hooks/`, at the start of a session | `hooks/`, for the [README check](#how-the-readme-check-works) |

**Difference:** superpowers uses its hook to make every skill trigger from the first message. This repo has one hook, for one skill.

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
├── hooks/                        # The README check, for Claude Code and Cursor
├── tests/                        # Tests of the hook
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

## Tests

```bash
npm test             # needs python3 and Git, takes about 20 seconds
npm run typecheck
```

`npm test` checks the hook. Each test makes a new Git repository in a temporary folder and runs the real script with the JSON that an agent would send. Git is real, because the hook depends on how it reports commits, branches and unusual file names. Only the agent is left out, so the tests cannot show that Claude Code calls the hook. Check that with `claude --plugin-dir .` in a test project.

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
