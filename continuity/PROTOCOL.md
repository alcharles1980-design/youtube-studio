# Continuity protocol: never lose work between agents, chats or models

## The principle
Chat history is not memory. **The repo is the memory.** Anything that is not written to these files is lost when the chat ends.

## Six layers of state (from fastest-changing to slowest)
| Layer | File | Updated | Answers |
|---|---|---|---|
| 1 Session | `sessions/active/<branch>.md` | every task step | What am I doing right now, and what's next? |
| 2 Machine state | `sessions/active/<branch>.state.json` | at the end of each step | The same, structured, for tools and other LLMs (`continuity/state.schema.json`) |
| 3 Project | `projects/<p>/STATE.md` | at the end of each session | What is true about this project now? |
| 4 Knowledge | `memory/MEMORY.md`, `memory/DECISIONS.md` | when something is learned or decided | What must never be re-learned or re-decided? |
| 5 Capability | `.claude/skills/`, `playbooks/`, `integrations/`, `data/` | when a procedure repeats | How do we do X? |
| 6 Learning | `learning/retros/`, skills' `LEARNINGS.md`, `learning/QUEUE.md` | after every task | What did we learn, and what must change? |

## Repos with their own system
`.agent-team.yaml` maps layers 3 and 4 (and the session start/end checks) onto files the repo already has, e.g. `state_file: HANDOVER.md`. The mapped file IS that layer, so never keep a second copy. Layer 1 (per-chat session files) always stays, because parallel chats need it.

## Handoff types
| Situation | Do this |
|---|---|
| Subagent → main agent | The subagent returns its output in the format its agent file specifies. The main agent updates layer 1. |
| Same model, new chat | `/handover` in the old chat → `/resume` in the new one |
| Different LLM (GPT, Gemini…) with repo access | Point it at `AGENTS.md` |
| Different LLM with no repo access | `bash scripts/handoff.sh <project>`, then paste `HANDOFF_BUNDLE.md` plus `continuity/BOOTSTRAP_PROMPT.md` |
| Human or Albert returning after days | `/status`, then read the session file's "Next step" |
| Context window compacting | The PreCompact hook snapshots layer 1 automatically. Re-read it after compaction. |

## A handoff is complete only when
- [ ] The session file has Status, Done, an exact Next step (a command, not a vague idea) and Blockers
- [ ] state.json is valid against the schema
- [ ] Results carry grades A–E and evidence paths
- [ ] New decisions are in DECISIONS.md with the date and the reason
- [ ] New gotchas are in MEMORY.md
- [ ] Task retro written (`scripts/retro.py`), `scripts/learn.py` run, and no Urgent items left in `learning/QUEUE.md`
- [ ] Everything is committed to the working branch, and the commit hash is in the handoff

## Resuming (receiving side)
1. Read `AGENTS.md`, then the files in its reading order.
2. Restate the objective and the next step back to the human in two lines before doing anything.
3. Check that the world still matches the state: the branch exists, the last commit matches, and the data feeds are fresh (`python scripts/check_feeds.py`).
4. If anything conflicts, the most recent dated file wins. Flag the conflict; don't guess.
