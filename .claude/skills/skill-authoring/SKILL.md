---
name: skill-authoring
description: Create, update or retire a skill from a repeated procedure. Use when Albert says "make this a skill", "save this as a skill" or "turn this into a skill", or when BACKLOG.md has a candidate seen 2+ times.
version: 1.0.0
last_verified: 2026-12-09
---
1. Search `INDEX.md` and the account-level skills list. If one already covers it, extend that one.
2. Copy `templates/SKILL.template.md` to `.claude/skills/<name>/SKILL.md`. Fill every field. Write the description with the real trigger phrases.
3. Move the long details into `reference/*.md` and code into `scripts/`, so SKILL.md stays under about 150 lines.
4. Write `tests/cases.md` (2–3 prompts plus the expected outcome). Run one case end to end.
5. Add the row to INDEX.md and bump the version. Run `bash tests/test_hooks.sh`, which validates the frontmatter.
6. Offer the claude.ai version: `bash scripts/package_skill.sh <name>`.

## Gotchas
- Descriptions written as features don't trigger. Use Albert's actual phrases, including voice-to-text variants.
