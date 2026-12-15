---
description: Pick up work left by another chat, agent or LLM, following the continuity protocol
argument-hint: [branch or project]
---
Follow `continuity/PROTOCOL.md` → "Resuming":
1. **Run `python3 scripts/state.py show` first.** It is generated from the engine and git (at most 60 lines): where we are, each video's stage and next command, what waits on Albert (the questions that block work now first, and whether he was really asked), what he said in the last 7 days, other live work copies, schedules, warnings. If it says the state is STALE, run `python3 scripts/state.py write` before anything else.
2. Then read AGENTS.md (the rules), `channel/AGENT_STANDARDS.md`, and the status page of the video you work on (`content/<folder>/status.md`). The session file for $ARGUMENTS (or the current branch) is generated: its hand-kept part is under the notes heading at the bottom (the generated part above it wins; the notes may be out of date).
3. Check the world still matches: the branch exists, `git fetch` shows nothing newer on origin/main, `python3 scripts/engine.py check` has no STOP, and `python3 scripts/check_feeds.py` for the feeds this work uses.
4. **Pasted work from another AI?** Do not apply it. Follow `continuity/INTAKE.md`.
5. Reply in at most 5 lines: the Objective | Task line, where things stand, the exact next step, and any conflicts found. Then continue unless something needs Albert.
