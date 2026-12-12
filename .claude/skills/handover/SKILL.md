---
name: handover
description: Make the work resumable by another agent, a new chat or a different LLM (session file, state.json, project STATE, memory, skill backlog, commit). Use at the end of a session, when Albert switches chats, or when he says handover, hand off or wrap up.
version: 2.0.0
last_verified: 2026-12-09
---
Run the **archivist** agent (all 8 steps, including the retro). If the next worker is a different LLM or has no repo access, also run `bash scripts/handoff.sh <project>` and send HANDOFF_BUNDLE.md together with continuity/BOOTSTRAP_PROMPT.md.
Finish with: the Objective | Task line, the exact next step, and the commit hash.

## Gotchas
- A vague Next step ("continue work") breaks the handoff. It must be a runnable command.
