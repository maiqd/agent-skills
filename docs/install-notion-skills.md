# Installing the Notion skills

- `project-hub`: roadmaps, phases, PRDs, ADRs and RFCs
- `week-planner`: planning weeks and days across several jobs. It uses the Project Hub page, so set up `project-hub` first.
- `task-export`: runs in a work account and saves your open tasks as a small file for `week-planner`. It doesn't need Notion.

**Hermes**, straight from GitHub:

```bash
hermes skills tap add maiqd/agent-skills
hermes skills install maiqd/agent-skills/project-hub
hermes skills install maiqd/agent-skills/week-planner
hermes skills install maiqd/agent-skills/task-export
```

Or clone the repo and point Hermes at it in `~/.hermes/config.yaml`, so that `git pull` updates the skill:

```yaml
skills:
  external_dirs:
    - ~/code/agent-skills/skills   # wherever you cloned it
```

**Claude Code:** copy or symlink the skill folders you want into `~/.claude/skills/`.

**GitHub Copilot:** copy or symlink them into `~/.copilot/skills/` or `~/.agents/skills/`.

Then connect Notion as described in [setup.md](../skills/project-hub/references/setup.md).

## Using task-export at work

1. Check that your employer allows a file of ticket IDs, neutral titles and dates outside its systems.
2. Give the work account's agent the skill. If it can't install skills from a personal repo, paste the contents of `skills/task-export/SKILL.md` into a chat instead.
3. Ask: "Export my open tasks."
4. Read the titles, then move the file to the folder named in Planner Settings.
