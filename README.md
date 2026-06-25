# cursor-command

Personal toolkit for AI coding agents — skills, subagents, rules, commands, hooks, and MCP configs. One source tree, install anywhere.

Built on the [Agent Skills](https://agentskills.io/specification) open standard. Compatible with Cursor, Claude Code, OpenCode, GitHub Copilot, Codex, and any tool that reads `.agents/skills/`.

## Repository layout

```
cursor-command/
├── skills/              # Agent skills (one folder per skill, SKILL.md required)
│   └── <skill-name>/
│       ├── SKILL.md
│       ├── scripts/     # optional
│       ├── references/  # optional
│       └── assets/      # optional
├── agents/              # Subagents / custom agents (*.md with YAML frontmatter)
├── commands/            # Slash commands (flat *.md files)
├── rules/               # Always-on instructions (Cursor rules, etc.)
├── hooks/               # Lifecycle hooks
├── mcp/                 # MCP server configs
├── install/             # Cross-platform installer (TypeScript)
└── manifest.json        # Bundle metadata
```

### Conventions

| Component | Format | Notes |
|-----------|--------|-------|
| Skills | `skills/<name>/SKILL.md` | `name` must match folder; see [agentskills.io](https://agentskills.io/specification) |
| Agents | `agents/<name>.md` | YAML frontmatter: `name`, `description`, optional `model`, `readonly`, `is_background` |
| Commands | `commands/<name>.md` | Invoked via `/name` in Claude Code / OpenCode |
| Rules | `rules/*.md` or `*.mdc` | Project or global rules |
| Hooks | `hooks/*` | Platform-specific hook configs |
| MCP | `mcp/*.json` | Server definitions |

Copy `skills/_template/` and `agents/_template.md` when adding new items. Templates are excluded from install by default.

## Install CLI

Requires Node.js 20+.

```bash
npm install
```

### Commands

| Command | Description |
|---------|-------------|
| `npm run deploy` | Symlink all components to all platforms (global) |
| `npm run install:agents -- [options]` | Full control over install |
| `npm run deploy:dry-run` | Preview without writing |
| `npm run platforms` | List platform target paths |
| `npm run typecheck` | Type-check installer |

### Options (`npm run install:agents -- ...`)

| Flag | Description |
|------|-------------|
| `--platform <ids>` | `cursor`, `claude`, `opencode`, `copilot`, `codex`, `agents`, or `all` (comma-separated) |
| `--global` | Install to home directory (default) |
| `--project [dir]` | Install into a project (default: cwd) |
| `--copy` | Copy files instead of symlinking |
| `--dry-run` | Print actions only |
| `--include-templates` | Include `_template` skill/agent |

### Examples

```bash
# Install everywhere (symlinks to ~/.cursor, ~/.claude, ~/.copilot, etc.)
npm run deploy

# Cursor + Claude only
npm run install:agents -- --platform cursor,claude

# Project-scoped install for a repo
npm run install:agents -- --platform cursor --project ~/code/my-app

# Preview
npm run install:agents -- --platform all --dry-run
```

### Platform paths

| Platform | Global skills | Global agents |
|----------|---------------|---------------|
| Cursor | `~/.cursor/skills/` | `~/.cursor/agents/` |
| Claude Code | `~/.claude/skills/` | `~/.claude/agents/` |
| OpenCode | `~/.config/opencode/skills/` | `~/.config/opencode/agents/` |
| Copilot | `~/.copilot/skills/` | `~/.copilot/agents/*.agent.md` |
| Codex | `~/.codex/skills/` | `~/.codex/agents/` |
| Cross-platform | `~/.agents/skills/` | `~/.agents/agents/` |

Project-scoped paths use the same structure under `.cursor/`, `.claude/`, `.github/`, etc. Run `npm run platforms` for the full map.

## Alternative install methods

### npx skills (community CLI)

If you publish this repo, others can install skills with:

```bash
npx skills add <your-user>/cursor-command
```

### Manual / git clone

Clone and symlink a component:

```bash
ln -s "$(pwd)/skills/my-skill" ~/.cursor/skills/my-skill
```

### Cursor plugin marketplace

For distribution, add a `.cursor-plugin/plugin.json` and publish to the Cursor marketplace (see [superpowers](https://github.com/obra/superpowers) for reference).

## Workflow

1. Add a skill: copy `skills/_template/` → `skills/my-workflow/`, edit `SKILL.md`.
2. Add a subagent: copy `agents/_template.md` → `agents/reviewer.md`.
3. Run `npm run deploy` (or target specific platforms).
4. Start a new agent session — skills are discovered from `description` frontmatter.

## License

MIT (add your license file as needed)
