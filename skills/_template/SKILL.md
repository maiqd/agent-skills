---
name: _template
description: Template skill — copy this folder, rename it, and fill in your workflow. Do not install as-is.
metadata:
  status: template
---

# Skill Template

Copy `skills/_template/` to `skills/<your-skill-name>/` and update frontmatter.

## Structure

```
skills/<name>/
├── SKILL.md          # required
├── scripts/          # optional executables
├── references/       # optional deep docs
└── assets/           # optional templates, data
```

## Guidelines

- `name` must match the folder name (lowercase, hyphens only).
- `description` is the discovery signal — include when the agent should use this skill.
- Keep `SKILL.md` under ~500 lines; move detail to `references/`.
