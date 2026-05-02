# CLAUDE.md

## Purpose

Scripts to convert exports from other services (Day One, Notion, WordPress, Apple Journal, etc.) into Markdown files importable by [Zen](https://github.com/sheshbabu/zen). Each service has its own subdirectory with a standalone script.

## Zen import format

Output `.md` files must use this YAML frontmatter:

```
---
title: Note Title
tags: tag1, tag2
created: 2024-01-15T10:30:00Z
updated: 2024-06-20T14:45:00Z
---

Note content here...
```

- `created` / `updated` — RFC3339 timestamps
- `tags` — comma-separated; Zen creates missing tags automatically
- `title` — falls back to filename (minus extension) if omitted
