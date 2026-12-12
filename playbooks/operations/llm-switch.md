# Playbook: moving work to a different LLM or tool and back

## Out (Claude → GPT / Gemini / another tool)
1. `/handover`, so every layer is current and committed.
2. `/handoff-bundle <project>`, which produces HANDOFF_BUNDLE.md (secret-scanned).
3. Paste the bundle and `continuity/BOOTSTRAP_PROMPT.md` into the other LLM. If it has repo access, point it at `AGENTS.md` instead.

## Back (other LLM → repo)
1. The other LLM ends by outputting an updated "Session file" section (the bootstrap prompt requires this).
2. Paste it into `sessions/active/<branch>.md`, or ask Claude: "/resume, here's the update: …"
3. **reviewer** checks the other LLM's work from a fresh context before anything is built on it. The work counts as unverified until verifier passes.
4. Paste the other LLM's retro JSON: `python scripts/retro.py --json '…'`, then `python scripts/learn.py`. Its lessons enter the loop like any other.
5. The archivist records `updated_by: <that model>` in state.json, so the history shows which model did what.
