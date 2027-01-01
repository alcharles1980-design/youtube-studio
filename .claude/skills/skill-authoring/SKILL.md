---
name: skill-authoring
description: Create, update or retire a skill from a repeated procedure. Use when Albert says "make this a skill", "save this as a skill" or "turn this into a skill", or when BACKLOG.md has a candidate seen 2+ times.
version: 1.1.0
last_verified: 2027-01-01
---
1. Search `INDEX.md` and the account-level skills list. If one already covers it, extend that one.
2. Copy `templates/SKILL.template.md` to `.claude/skills/<name>/SKILL.md`. Fill every field. Write the description with the real trigger phrases.
3. Move the long details into `reference/*.md` and code into `scripts/`, so SKILL.md stays under about 150 lines.
4. Write `tests/cases.md` (2–3 prompts plus the expected outcome). Run one case end to end.
5. Add the row to INDEX.md and bump the version. Run `bash tests/test_hooks.sh`, which validates the frontmatter.
6. Offer the claude.ai version: `bash scripts/package_skill.sh <name>`.

7. Run `python3 tests/test_skill_headers.py`. A skill from outside: `docs/SKILLS_REFERENCE.md`, "Taking in an outside skill", first.

## Writing it so an agent follows it (1 Jan 2027; ideas from mattpocock/skills, in our words)
- **Every step ends on a test of "done"** that someone else could check: "every label names its unit", not "check the labels".
- **Say what to do.** A ban puts the banned thing in the agent's mind; keep bans for hard limits, and put the wanted action beside each.
- **The description is always loaded; the page is not.** One trigger for each real case, the strongest word first.
- **What every run needs stays in SKILL.md; what some runs need goes on a page it points to,** and the pointer says when to open it.
- **One home for each rule.** Elsewhere, point to it.
- **Cut a line that changes nothing:** if the agent would do it anyway, or the command's own help says it, it goes.

## Gotchas
- Descriptions written as features don't trigger. Use Albert's actual phrases, including voice-to-text variants.
