# Zen Import

Scripts to convert exports from other services into Markdown files importable by [Zen](https://github.com/sheshbabu/zen)

## Importers

- Day One — converts a Day One JSON export to Markdown
- Apple Journal — converts an Apple Journal HTML export to Markdown

## Output format

Each script produces `.md` files with YAML frontmatter:

```
---
title: Note Title
tags: tag1, tag2
created: 2024-01-15T10:30:00Z
updated: 2024-06-20T14:45:00Z
---

Note content here...
```