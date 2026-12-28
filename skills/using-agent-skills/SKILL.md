---
name: using-agent-skills
description: Use when starting any conversation - establishes how to find and use skills from this toolkit
---

# Using Agent Skills

## The Rule

**Invoke relevant skills BEFORE any response or action.** If a skill might apply (even 1%), read and follow it.

## How to Access Skills

| Platform | How skills load |
|----------|-----------------|
| Cursor | Auto-discovered from plugin; read `SKILL.md` with Read tool |
| Claude Code | `Skill` tool or `/agent-skills:skill-name` |
| Copilot CLI | `skill` tool; skills from installed plugin |
| OpenCode | Native `skill` tool |

## Always

Use `learning-readme` when coding is finished, and again after you open a pull request. In Claude Code and Cursor a hook reminds you. Elsewhere nothing does, so remember it yourself.

Use `app-case-study` in a project that has `docs/build-log.md`, when a design decision was made, reversed or measured, something broke, or a version was deployed. The same hook reminds you after code changes and after a pull request opens. It cannot see a deploy or an outage.

## Priority

1. User's explicit instructions (highest)
2. Skills from this toolkit
3. Default agent behavior (lowest)
