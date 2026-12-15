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

## Added 14 Dec 2026 (setup review; ours, additive)
- **State is generated, not hand-kept.** `python3 scripts/state.py write` makes layers 1 and 2 (the session file and state.json for this branch), the "Now" block at the top of `projects/<p>/STATE.md` and `content/BOARD.md` from the engine (each video's status.md, `ops/asks.yaml`, `ops/SCHEDULES.md`) and git. Hand-written text lives only under "## Notes (hand-kept)" in the session file and below the Now block. Never edit a generated file by hand.
- **Fresh means equal in content, never recent in time.** `python3 scripts/state.py check` passes only when the generated files equal what `write` would make now (commit hash, "generated at" time and machine-local lists are ignored). File times mean nothing in a fresh clone, so no check may use them. The Stop hook, `scripts/session.sh end` and the checks on GitHub use this one command.
- **Resuming starts with `python3 scripts/state.py show`** (at most 60 lines), then AGENTS.md. In the "Resuming" list above, step 1's reading is the background, not the start.
- **Albert's queue is `ops/asks.yaml`** (what he was asked, since when, why, what it unblocks). The engine's board and `show` print it oldest first.
- **Work coming back from another AI** follows `continuity/INTAKE.md`. The bundle for an AI with no repo access is built by `bash scripts/handoff.sh` and ends with a line "END OF BUNDLE (N words)": if the receiver cannot see it, the paste was cut.
- **Never idle while work that does not need Albert remains** (ours, 14 Dec 2026; review 08 finding 4: no commit on any branch from 08:50 to 20:04 ET while he was away about ten hours and work was open). Before a turn ends, read `python3 scripts/state.py show`, section "CAN RUN WITHOUT ALBERT". If anything is listed, the session schedules its own next wake-up with the harness's scheduling tool and says so in its last line ("next wake-up: <time ET>, to do <step>"); if nothing is listed it says "nothing can run without Albert" and names what it waits for. A wake-up may do only steps the engine names for an agent; it never ticks Albert's box, never uploads, and ends the same way.
