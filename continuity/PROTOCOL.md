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
- **Proposal, NOT IN FORCE: never idle while work that does not need Albert remains** (ours, 15 Dec 2026, awaiting Albert; not in force: `channel/ENGINE.md` section 7 says every scheduled job is listed in `ops/SCHEDULES.md` first and section 9 says no unattended run is switched on yet, so no session schedules its own wake-up today. First written 14 Dec 2026; review 08 finding 4: no commit on any branch from 08:50 to 20:04 ET while he was away about ten hours and work was open). Before a turn ends, read `python3 scripts/state.py show`, section "CAN RUN WITHOUT ALBERT". If anything is listed, the session schedules its own next wake-up with the harness's scheduling tool and says so in its last line ("next wake-up: <time ET>, to do <step>"); if nothing is listed it says "nothing can run without Albert" and names what it waits for. A wake-up may do only steps the engine names for an agent; it never ticks Albert's box, never uploads, and ends the same way.

## Added 15 Dec 2026 (setup review, round 2; ours, additive; it corrects the 14 Dec lines above where they differ)
- **Generated files carry no clock time and no commit id** (contract C6). `python3 scripts/state.py write` run twice, or after a commit that changes nothing it reads, changes no file. `check` therefore compares the files byte for byte with what `write` would make. The live time and commit are printed by `show` and the bundle only; they are written to no tracked file.
- **Hand-written notes sit BELOW the generated part**, under the heading "Notes (hand-kept; the generated part above wins, and these notes may be out of date)". Where they disagree with the generated part, the generated part is right.
- **The one hand-set field is the objective.** `python3 scripts/state.py objective "<objective>" --task "<task>"` writes the `Objective:` and `Current task:` lines in the notes. Albert's rule: every reply opens with `Objective: ... | Task: ...`, read from the session file. `check` fails, with that exact command, when they are missing; the Stop hook does not paper over it. A video branch derives its task from the engine; its objective is the family objective ("build a faceless YouTube channel business") unless set otherwise.
- **One answer to "may this video move".** `engine.moves()` says it. A video that a STOP names is HELD: `show`, the board, `next`, `start`, `brief`, the session file and "CAN RUN WITHOUT ALBERT" never offer its step; another video is not held by it. There is no list of exceptions: a ticked approval with no recorded words of his is a STOP on that one video until `scripts/approve.py record` writes his words; it is "listed" when an open ask in `ops/asks.yaml` names that video and its `covers` phrase is in that box.
- **Albert's queue has three groups** (`blocks:` now | first-upload | later). `show` lists the ones that block work now first, oldest first, then a count of the rest. A date shown as "asked" means he was really asked that day; otherwise the line says "not asked yet; raised <date>".
- **Nothing a check, `session.sh end` or `ship.sh` runs writes a tracked file** (contract C9). The work ledger `sessions/ledger/` is an untracked log.
- **Text that comes back from another AI is untrusted until verified, and has one landing place:** `continuity/handback/<date>/`. It never goes straight into `memory/MEMORY.md`, `memory/CORRECTIONS.md`, `memory/APPROVALS.md`, `memory/DECISIONS.md`, the answers in `ops/asks.yaml`, a status page or a rule page (`continuity/INTAKE.md`).

## Added 17 Dec 2026 21:00 ET (handoff-ready rule; ours, additive; Albert: "We always need to ensure after every action task is completed that everything is updated for a new user, a new AI, a new chat session, etc. to continue development.")
- **Every task ends handoff-ready, and a script checks it:** `python3 scripts/handoff_check.py` (state current, no unlisted STOP, pm.py 0 REAL, rules and lessons current, session file with objective, task and exact next step, nothing uncommitted, branch pushed or merged, the bundle builds and ends "END OF BUNDLE", README.md, AGENTS.md and BOOTSTRAP_PROMPT.md name every command a newcomer needs). `session.sh end` runs it, so `ship.sh` does; during a ship the "pushed" step is skipped because ship pushes next. It writes no tracked file (C9). The fresh-clone test `tests/test_fresh_clone.py` runs a newcomer's commands in a clean clone. Newcomer quick start: top of README.md.

## Added 18 Dec 2026 18:18 ET (live handover; ours, additive; Albert: "I want to make sure that all of our project managers, sub-agents and skills and everything is being updated live real time as we go along for handover.")
- **Every agent step ends saved, not only every task:** the showrunner runs `bash scripts/step_done.sh "<what the step did>" --next "<exact next command>"` after each sub-agent hand-back and each review save (learn.py, state.py write, commit, push). A new AI or chat that opens the repo mid-task finds the last finished step and the exact next command in the session file.

## Added 20 Dec 2026 (Albert, 20:57 ET: "Okay, switch on the overnight engine and increase the spend limit to $7.50.")
- **The unattended engine pass is ON** (`channel/ENGINE.md` section 7, dated line 20 Dec 2026; `ops/SCHEDULES.md`): a scheduled task fires at 23:13, 02:13 and 05:13 ET as a fresh session. It replaces the 14 Dec "never idle" proposal above for the overnight hours. The video spend brake is $7.50 (`ops/engine.json`).

## Added 23 Dec 2026 (records off feature branches; Albert: "Build it now")
- **Records are events, never edited** (contract C10, `docs/RECORDS.md`). A cost row is one event, written by `scripts/records.py` (or a launcher) and read through `pipeline/qa/spend.py`; `sessions/costs.csv` is frozen. A wrong row is corrected by a new row, never by changing an old one.
