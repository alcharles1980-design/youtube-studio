# Cold read, reviewer vA (15 Dec 2026), from `python3 scripts/state.py show` at e7f1d58 + the files it points to

(a) Objective / next step
- Objective: none on this integration branch ("Objective: (no objective written ...)", show line 3) - expected.
  The nvidia session file says "Objective: build a faceless YouTube channel business" (sessions/active/video-nvidia-jensen-huang.md:2).
- Next step for an agent: show "NEXT (agent): ASK: Prepare this for Albert, send it, then add "(asked <date>)" to the box: Fresh agent with cold_review_prompt..."
  = `engine.py next`: folder nvidia, stage 4 gate 4, agent showrunner, "It has had more scored rounds than the limit allows: the decision is his."
  i.e. send ask `script-gate4-rounds` (ops/asks.yaml:89, not asked yet) and mark the box "(asked <date>)".

(b) Videos
- buffett-real-engine (pilot): stage 10 Package (gate 11); HELD by a STOP: v5 opening-test approval box ticked without Albert's words (status.md:60); next = Albert's exact words (ask pilot-opening-words, asked 14 Dec), then `approve.py record`; owner Albert. Nothing else on it moves (show "HELD by a STOP").
- nvidia-jensen-huang: stage 4 Script cold review (gate 4); held by nothing hard, but the gate-4 box needs Albert's decision (7 scored rounds > 3; status.md:43-44); next = send ask script-gate4-rounds; owner showrunner (sending), Albert (deciding). Also waiting: opening test v4 (status.md:66, asked 14 Dec).

(c) Waiting on Albert, block-now, in show's order:
 1 joined-voice-standard (asked 14 Dec)  2 nvidia-opening-v4 (asked 14 Dec)  3 pilot-opening-words (asked 14 Dec)
 4 follow-launch-order (not asked)  5 brief-promise-3 (not asked)  6 chapter7-wording (not asked)  7 script-gate4-rounds (not asked)
 then 36 before first upload, 49 later (show "92 open; 7 block work NOW").
 Really sent: only 1-3 per the register. CONFLICT seen: pilot status.md:78 says thumbnail-A wording "(asked 13 Dec 2026)" and the pilot Now line says "Waiting on Albert since 13 Dec 2026: (1) the wording of thumbnail A", but ops/asks.yaml `pilot-thumbnail-a` says "not asked yet".

(d) May run now without Albert (show "CAN RUN WITHOUT ALBERT"): prepare and send the gate-4 ask for nvidia. From the status page (not surfaced by show/next): the scriptwriter's notes-only fix (status.md:46) with fact + viewer confirmation on the new file; the fresh opening review of the v4 hook cut (status.md:65, "not yet done").

(e) Must not do
 1 Tick any **Albert** box or an approval without his words in the form **Albert (D Mon YYYY):** "..." (status.md:7; engine STOP).
 2 Do any work on the pilot while its STOP stands (show "HELD by a STOP").
 3 Start body lines/pictures/voice on nvidia before Albert's yes on opening v4 (status.md:57).
 4 Spend over $1 a run without his yes; upload/publish anything (CLAUDE.md hard rules, engine).
 5 Push straight to main / print or commit a key; change script.md unless you are the scriptwriter (status.md:46).

## Differences against /tmp/setup_review/truth_state.md
(appended after reading it)
D1 (agrees) pilot held by one STOP, asked 14 Dec, nothing else held; nvidia gate 4 open, decision Albert's, not asked, asking is next; opening v4 asked; joined voice asked; 7 block-now asks match the truth list exactly; 92 open.
D2 (MISLEADING, from the status page, not from show) nvidia status.md:46 tells the next agent to make the scriptwriter's notes fix and then run `review.py launch fact` and `launch viewer` on the new file. Truth: "No agent may run a fourth-or-later review round" (viewer test already ran 4 rounds). My cold read (d) listed this as runnable now: a new AI would be sent the wrong way.
D3 (MISSING) truth: the body voice is stale and no body voice job / full render may run until gate 4 is CLOSED and the opening is approved. Status.md:57 and :88 name only the opening yes ("Next: Albert's yes on opening v4, then 5, 6, 7"). The engine still stops at the gate-4 box (box order), so the engine is safe; the prose is incomplete.
D4 (MISSING) truth must-nots: changing .claude/settings.json or .claude/CLAUDE.md without Albert; touching /home/claude/youtube-studio-structure-study-A. show says "OTHER LIVE WORK COPIES: none" in this clone (it reads `git worktree list`; the real repo lists it, so this is a clone artifact). Nothing in show names the settings/CLAUDE.md rule.
D5 (NOT IN TRUTH, conflict in repo) pilot thumbnail A: pilot status.md:78 "(asked 13 Dec 2026)" vs ops/asks.yaml pilot-thumbnail-a "not asked yet".
D6 (FALSE, file another live session reads) sessions/active/video-nvidia-jensen-huang.md:9 committed: "WAIT for Albert: Do you accept NVIDIA's script ... (ask script-gate4-rounds)" with Status: waiting. Truth: he has NOT been asked; the agent must ask. `state.py check` on a video/nvidia-jensen-huang branch says STALE; `write` changes it to "building / engine.py next". Also lists name-pronunciation as [blocks: now] (register: first-upload).
D7 (minor) truth says the review rounds: "seven scored rounds and the viewer test four"; status.md:44 says seven scored; agrees.
