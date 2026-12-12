---
description: Pick up work left by another chat, agent or LLM, following the continuity protocol
argument-hint: [branch or project]
---
Follow `continuity/PROTOCOL.md` → "Resuming":
1. Read AGENTS.md, the session file for $ARGUMENTS (or the current branch), the state.json, the project STATE.md, DECISIONS and MEMORY.
2. Verify that the branch and last commit match the session file, and run `python scripts/check_feeds.py` for the feeds this work uses.
3. Reply in at most 5 lines: the Objective | Task line, where things stand, the exact next step, and any conflicts found. Then continue unless something needs Albert.
