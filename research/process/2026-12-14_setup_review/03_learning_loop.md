# Reviewer 03: does the team really learn, and would it keep learning with nobody pushing?
Repo youtube-studio, branch process/setup-review, reviewed at commit 16f6db0 (clone /tmp/setup_review/clone_03). Note: the live
repo moved to de03d40 (CI deps) during the review; nothing here depends on that commit.

## Verdict: FIX FIRST
The team learns while someone is pushing it, and only then. Every one of Albert's 14 Dec notes was written down the same day
(gate_log, PILOT_LESSONS, SCRIPT_FLAWS, AGENT_STANDARDS section 3), and two became real checks (F29 in ai_tells, P26 in pace_check).
But the machinery that is supposed to turn lessons into checks without anyone pushing is mostly not running:
- the hooks wrote nothing all evening;
- the nightly job only posts the queue to an issue nobody reads;
- learn.py cannot see a repeated correction unless the wording matches exactly;
- the coach and skill-smith loops never meet;
- nothing counts the 7-day pointer clock.

Three video-2 notes repeat pilot lessons that were held by words only: pilot 23 came back as P26, 24 as V13 and 31 as i006.
The P27 check cannot catch the case Albert actually complained about.
The only "getting better" number is a gate log with one video in it, and it is already missing the evening's rounds.

## Findings table
| # | Finding | Evidence | Label | Sev | Smallest fix | Effort | Albert decides |
|---|---|---|---|---|---|---|---|
| 1 | P27 check misses Albert's own case. `fast_runs` flags only changes <=0.8 s apart over >=3 s, and only as a WARN (exit 0 unless --fast-fail). Opening v3 had pictures about every 1.3 s carrying numbers. The rule (AGENT_STANDARDS s3) says a picture with a number holds ~2.5 s+. | `pipeline/qa/pace_check.py:45-47,66-67`. Run: `fast_runs([1,3,5,7,8.33,9.67,11,13.5,16])` -> `[]`; changes every 0.7 s -> flagged. Commit 7882162: v3 "41 changes in 25 s ... pace_check PASS", then Albert said too fast. | REAL | high | Default --min-hold 2.5 s applied only to scenes whose spec carries a number or comparison (or 1.5 s for all). FAIL in pre_albert. Add a golden set `pace_check.yaml` with the v3 timings as a failing case. | S | no (the rule is already his: "~2.5 s") |
| 2 | Pilot lessons held by "words only" came back on video 2: lesson 23 "Monotone, slow opening" -> P26/62; lesson 24 "sounded pasted" -> V13/61 (V13 itself says "first raised 12-13 Dec"); lesson 31 "captions left on screen after the script changed" -> i006. The README rule "words only after two videos -> check or dropped" has no owner and no counter. | `evals.py lessons`: 23, 31 words only; 61, 64, 65 words only. `channel/SCRIPT_FLAWS.md:111` (V13 "first raised 12-13 Dec"). 32 of 69 lessons are words only. | REAL | high | `evals.py lessons` prints a "RECURRED" column: a new PILOT_LESSONS row whose flaw ID or `repeat-of:` field points at an older row. check_repo fails while a recurred lesson stays words only. | M | no |
| 3 | Repeated corrections are invisible to learn.py. It matches normalised exact text, and REPORT says "14 corrections (0 repeated)" although slow/flat openings were corrected 13 Dec and 14 Dec, and "not joined" 13 Dec and 14 Dec. | `scripts/learn.py` `once_per_task` / `norm`. Test in clone: "the opening is too slow" then "Opening too slow" on another day -> 0 urgent; identical text -> urgent (exit 3). | REAL | high | Count corrections by flaw ID: retro `--correction "P26: ..."`, with retro.py requiring an ID or NEW. Then learn.py counts IDs, not strings. | S | no |
| 4 | Claude Code hooks did not run on 14 Dec. The ledger has one `session_start` (07:41Z) and nothing else, across 99 commits and five corrections that match the UserPromptSubmit regex. `metrics.py` reports "corrections 0, retro coverage 0% of wrap-ups, sessions ended 0". Lesson 69's guard ("user-prompt-submit.sh logs corrections") is therefore not in force. Likely cause: the session's project dir was /home/claude, so `youtube-studio/.claude/settings.json` hooks were not loaded (an inference from the ledger). | `sessions/ledger/video-nvidia-jensen-huang.csv` (2 lines). `python3 scripts/metrics.py` output. `channel/PILOT_LESSONS.md:144`. | REAL | high | `session.sh start` writes a hooks-alive marker. `pre_albert.py` and `session.sh end` fail when the ledger has no `stop`/`retro` event for today but git has commits. Start cloud sessions with the repo as the project dir. | S | yes (how sessions are started) |
| 5 | The nightly learning job does nothing that acts. There is no ANTHROPIC_API_KEY (`HAS_KEY: false` in run 49457638480), so skill-smith never runs. It only comments the queue on issue #44, which has 2 bot comments, no human or agent reply, and has been open since 12 Dec. | `.github/workflows/learn.yml:12-13,43-51`. `gh api .../issues/44/comments`. | REAL | medium | Either add the key (cost: Albert) or drop the claim from LOOP.md s3. Make the session-start hook print the open-queue count and the age of its oldest item. | S | yes (key/spend) |
| 6 | Two loops that never meet. skill-smith reads `learning/QUEUE.md`; the coach reads `evals/INBOX.md`. learn.py never writes INBOX (no "INBOX" in scripts). The 14 Dec Albert corrections (F29, P22, V13, P26, P27) are in MEMORY/retros, not in INBOX. Guardrail ideas sit in both by design, and nobody owns them. | `grep -rn INBOX scripts/` -> none. `.claude/agents/skill-smith.md:7`. `coach.md:21`. INBOX has 8 rows, only i002 a correction. | REAL | medium | learn.py appends one INBOX row per new retro correction and guardrail idea (id, date, source=retro id). GUARDRAIL_IDEAS becomes the coach's only; skill-smith keeps skill lessons only. | S | no |
| 7 | The 7-day pointer rule has no clock. Nothing computes pointer age, the coach run is "manual, no cron", the INBOX "seen" column is empty on all 8 rows, and an unlocked pointer "is dropped" (TEAM.md:48), so a lesson can vanish silently. | `ops/SCHEDULES.md:12`. `channel/TEAM.md:45-48`. `grep -rn "7 days" scripts tests` -> none. | REAL | medium | `evals.py inbox`: list rows by age. check_repo FAILs on a `pointer` older than 7 days or an `open` row older than 14. A dropped pointer must say "declined: <reason>", never silently. | S | no |
| 8 | N20 is marked "pointer" in INBOX i001, but there is no pointer anywhere: not in AGENT_STANDARDS s3, fact-checker.md or fact_review_prompt.md. It exists only in SCRIPT_FLAWS. | `grep -rln N20 channel/AGENT_STANDARDS.md .claude/agents pipeline/qa` -> empty. `evals/INBOX.md:12`. | REAL | medium | Add the line to fact_review_prompt step 2 and fact-checker.md. check_repo verifies that every INBOX `pointer` flaw ID appears in AGENT_STANDARDS s3. | S | no |
| 9 | i002 is not closed. The cold-review prompt still says "if they are missing, say so in your first line", and the reviewer proceeds (draft 5b scorecard starts "Missing inputs ... from reading by ear only" and was counted). The prompt also contradicts itself: five stamp lines (line 11) vs four (line 67). i002 has no PILOT_LESSONS row, so the lessons index cannot track it. | `pipeline/qa/cold_review_prompt.md:11,66-67`. `audits/2026-12-14_scorecard_draft5b.md:8`. | REAL | medium | contract_check/pre_albert FAIL a scorecard containing "Missing inputs" or lacking an `ai_tells:` stamp line. Fix "four" -> "five". Add a lesson row. | S | no |
| 10 | i006 (cut words still on screen) has no check. contract_check NUMBERS accepts an on-screen number if it is in script **or ledger**, so a cut claim's figure still in the ledger passes, and on-screen words are not compared at all. This repeats pilot lesson 31. | `pipeline/qa/contract_check.py:377-396` (`have = numbers(raw) | numbers(ledger)`). | REAL | medium | New check: on-screen text phrases (spec.py) vs phrases removed from script.md since the last stamped draft (i006 as written). Golden case from the 5c card. | M | no |
| 11 | The F29 check is narrow. It misses "In the year to 25 January 2026, or fiscal 2026" (a nested full date breaks the adjacent-pair logic, `_dates` only removes nested plain years) and "fiscal 2026, which ended in January 2026", and anything across two sentences. | Clone runs of `pipeline/qa/ai_tells.py` on /tmp/setup_review/c03/b3.md and bad.md: only 1 of 4 variants flagged. `ai_tells.py:183-184`. | REAL | medium | Drop 'full' matches nested inside 'yearto'. Add an "ended in <Month> <year>" form. Golden cases a10-a12. | S | no |
| 12 | The gate log misses the evening. The script row says "drafts 1-5b", but 5c and 5d were reviewed (audits/*draft5c*, *draft5d*). There is no opening v4 row (status.md:3), and the four tool/process review rounds (0d0f3ec faults 1-15, 8a20f3c N1-N16, b54e38f, 61ad32d F1-F4) are absent: `builder`/`reviewer` are not in levels.yaml, so `evals.py log` refuses them. | `evals/gate_log.csv` rows 4-5, 12. `evals.py log ... builder` -> "not a specialist". | REAL | medium | Log 5c/5d and opening v4 now. Add builder (tools) to levels.yaml, or a `tools` section, so tool rounds are measured. pre_albert refuses when the newest audit's draft id is newer than the gate log's last note. | S | no |
| 13 | The scorecard misattributes escapes: the sweep's 38 REAL script problems are charged to cold-reviewer (escaped 38), while scriptwriter shows escaped 1. Both readings are possible, but the README defines escapes as problems in an agent's work. | `gate_log.csv` row 6. `evals.py scorecard` output. | REAL | low | Two columns: `escaped_from` (author) and `missed_by` (reviewer). | S | no |
| 14 | The lessons index overstates "tool named". Lesson 18 ("kept a number but changed what it referred to") is listed as held by fact_diff, which prints that it cannot see this. Clone test: float->cash and Sales->Profit, 0 changes, exit 0. | `evals.py lessons` row 18. fact_diff run on /tmp/setup_review/c03/old.md,new.md. | REAL | low | A "tool named" state only counts when the lesson number appears in the tool's source or tests. Otherwise list it as words only. | S | no |
| 15 | The MEMORY budget eats lessons. One new retro pushed MEMORY from 149 to 151 lines (clone), and check_repo fails at 150. Today's verbatim Albert notes were deleted from MEMORY to turn CI green (7755dcc, 16f6db0). The retros keep them, but MEMORY is what agents read. | `tests/check_repo.py:54`. `git show 7755dcc`. | safe-but-noted | low | learn.py writes corrections to RESOLVED/INBOX, not MEMORY. Keep MEMORY to project facts (as evals/README says). | S | no |
| 16 | Retro hygiene: "corrections" carries non-corrections (NexLev quota, channel-name uniqueness), which inflates the counts. A bad `--outcome` prints a raw jsonschema traceback (exit 1) and `--help` lists no choices. UTC dates mean 14 Dec ET work is filed as "2026-12-15", while INBOX rules say "from 15 Dec". | MEMORY lines 111-112. `retro.py --outcome great` output. | cosmetic | low | `choices=` on --outcome. Catch ValidationError with one line. Record a local date field. | S | no |
| 17 | Template residue: BACKLOG lists trading procedures (adv-list-report, alpaca-paginated-pull, AQA full sweep), and agents data-auditor/quant-validator sit in a content repo. Procedures never repeat by exact name, so only "read ci results" has ever been promoted. | `.claude/skills/BACKLOG.md` rows 1-4. | cosmetic | low | Prune. Match procedures by skill name, not free text. | S | no |
| 18 | The skill loop is starved. Only 2 LEARNINGS files exist (check, yt-video-research), with 0 open lessons; 15 skill feedback entries ever (13 ok, 2 deviated); the "skills used" counts are tiny. Production lessons go to agents and prompts, which the skill-smith loop never sees. | LEARNINGS counts. REPORT.md. | safe-but-noted | low | Accept this: name the coach loop as the main one in LOOP.md and shrink section 1-3 claims. | S | yes |
| 19 | Stale queue items are never closed. "golden cases run in tests/check_repo.py on every push" is done (check_repo.py:154-156) and "(done)" apostrophe guard is done, yet both are still `- [ ]`. RESOLVED.md is empty, so learn.py has nothing to stop counting. evals/README still says only three agents have golden cases (now six). | `learning/GUARDRAIL_IDEAS.md`. `learning/RESOLVED.md`. `evals/README.md` Levels para. | cosmetic | low | Tick them. Update the README line. | S | no |
| 20 | No golden case for 9 of 15 specialists: scout, story-editor, art-director, voice-producer, render-engineer, qc-inspector, packager, analyst, coach. These are the very stages where Albert's 14 Dec notes landed (P22, P26, P27, V13). | `evals/golden/*.yaml` agent lines. | REAL | medium | First cases: pace_check (render-engineer), a P22 bar-in-frame check (art-director), a join pitch-jump threshold (voice-producer). | M | no |

## Lesson trace
| Lesson | Captured? | Rule? | Check? | Test (golden)? | Agent told? | Proof it would be caught next time | Verdict |
|---|---|---|---|---|---|---|---|
| F29 same date twice | gate_log escaped row; PL 59; SCRIPT_FLAWS; retro corr | yes (F29, R7) | ai_tells SAME FACT TWICE, pre_albert | yes a01-a09 | scriptwriter, cold-reviewer, packager, AGENT_STANDARDS | Original wording caught; 3 of 4 paraphrases missed (finding 11) | closed, narrow |
| P26 opening too slow | gate_log; PL 62-63; retro corr | R1 addition, 25+/min | pace_check floor in pre_albert | none | render-eng, art-dir, qc, AGENT_STANDARDS | Floor works; it drove v3 to ~98/min and Albert's P27. Repeat of pilot lesson 23 | closed by tool, no test |
| P27 too fast | gate_log; PL 64; retro corr | AGENT_STANDARDS "~2.5 s+" | pace_check WARN only, 0.8 s hold | none | same | Albert's v3 timings -> not flagged (finding 1) | open |
| V13 not joined up | gate_log; PL 61; SCRIPT_FLAWS V13; retro corr | V13 trial, "standard once Albert says yes" | none (one-off audit) | none | voice-producer, scriptwriter, cold-reviewer | Nothing would fail. Third time raised | words only, open |
| N20 "first" claims | SCRIPT_FLAWS N20; INBOX i001 | flaw row only | none | none | none (no pointer anywhere) | A "first" claim passes every tool | open (pointer claimed, absent) |
| i002 cold review without tool outputs | INBOX; retro corr; MEMORY | prompt: "say so", then proceed | none | none | prompt only; no PL row | 5b scorecard with "Missing inputs" was accepted | open |
| i006 cut words stay on screen | INBOX; fact review 5c | P6/R12 (pilot 31) | NUMBERS only, ledger counts | none | art-director via R12 | A cut phrase's words and ledger numbers pass | open; repeat of pilot 31 |
| Pilot 18 rewrite changed what a number refers to | PL 18; N12 | fact_diff + reviewer reads | fact_diff (blind to it, says so) | none | fact-checker | Clone test: referent change exit 0 | pointer only (index says tool) |
| Pilot 23 monotone, slow opening | PL 23 | R13 voice settings | none | none | voice-producer | Recurred as P26 on video 2 | failed to hold |
| Pilot 31 captions left after script change | PL 31; MEMORY | P6, R12 | none | none | art-director | Recurred as i006 on video 2 | failed to hold |

## Map of the loop (X = broken, M = manual only, OK = works)
1. Albert note -> UserPromptSubmit ledger: **X** (no hook events on 14 Dec).
2. Albert note -> retro `--correction`: **M**, done well. The showrunner wrote them in his words, but 5-8 hours late, in one retro.
3. Retro -> learn.py -> MEMORY / QUEUE: **OK** mechanically.
   - Repeat detection: **X** (exact text).
   - MEMORY budget then forces deleting the note: **M**.
4. QUEUE -> skill-smith: **X**. No key, so the nightly job only comments issue #44; nobody reads it. The oldest batched item is 2026-12-10.
5. Handoff line 6 / retro correction -> evals/INBOX: **M** (showrunner by hand; learn.py does not write it).
6. INBOX -> coach weekly: **M**, with no trigger. The "seen" column is empty, and no coach run is recorded.
7. Pointer -> lock within 7 days: **X** (no clock; N20 pointer does not exist).
8. Lock -> golden case -> check_repo: **OK** for 4 sets (180 cases pass), but CI is red (known).
9. Gate outcome -> gate_log -> scorecard: **M** and incomplete (5c, 5d, opening v4, tool rounds missing).
10. Scorecard -> levels: **M**, every agent at L0.

## Minimum mechanism to close each link
| Link | Trigger | Owner | Check | How we know it ran |
|---|---|---|---|---|
| 1 | session.sh start, plus the repo as the project dir | showrunner | pre_albert fails if today's ledger has no `stop`/`retro` while git has commits | ledger lines per day in metrics.py |
| 3 | retro.py requires a flaw ID per correction | learn.py | count by ID; urgent at 2 | REPORT "repeated" > 0 when true |
| 4 | session-start hook prints queue age; or add the key | skill-smith / Albert | queue item older than 7 days -> session-start warning | REPORT "oldest open item: N days" |
| 5 | learn.py writes INBOX rows | learn.py | check_repo: every retro correction id appears in INBOX | INBOX row count = corrections |
| 6/7 | `evals.py inbox` run by session-start; weekly cron in learn.yml prints it | coach | check_repo FAILs pointer > 7 days, open > 14 days | the failing check itself |
| 9 | pre_albert before anything goes to Albert | showrunner | the newest audit draft id is logged in gate_log | `evals.py scorecard --by-video` |

## Measurement: is anyone counting "better"?
No. `scoreboard.py` is YouTube results (no published videos, empty). `metrics.py` reads the hook ledger, which is empty (corrections 0, coverage 0%). `evals.py scorecard` has one video, n=1 per agent.

Smallest scoreboard from data that exists: `evals.py scorecard --by-video`, one row per video folder, with these columns:

| Column | Source | Video 2 so far |
|---|---|---|
| Albert notes (gate_log rows with found_by=Albert) | gate_log | 6 (target 4 or fewer) |
| Of those, repeats of an existing flaw ID/lesson | gate_log + PILOT_LESSONS | at least 3 |
| Versions sent to Albert (opening tests, cuts) | gate_log / status.md | opening v1-v4 |
| Median rounds per gate | gate_log | 4 |
| First-pass gate share | gate_log | 2/9 |
| Cost | costs.csv by branch | $1.53 |
| Elapsed hours | first to last git commit on the branch | ~19 h |
| Lessons still words only | evals.py lessons | 32 of 69 |
| Golden cases | evals.py run | 180 |

Print it at the end of every video and append it to `evals/scoreboard.csv`. The trend across videos is the proof.

## What is good
- Albert's words are captured verbatim, the same day, with flaw IDs, in four places.
- PILOT_LESSONS -> LESSONS_INDEX is an honest, generated accounting (test / tool named / words only).
- The F29 work shows the intended path end to end: flaw -> detector -> 9 golden cases -> pre_albert -> CI.
- check_repo runs the golden sets and fails a stale lessons index.
- retro.py validates against the schema. learn.py is idempotent and its dry run works.
- `evals.py log` rejects unknown agents and folders.
- The coach's "words are the last resort" principle is right.

## What I did not check
- Did not run tests/check_repo.py (as instructed).
- Did not render any video or run final_check / listen_check / seam_stills: no opening mp4 is local, and these need media.
- Did not read every agent file in full.
- Did not verify GitHub secrets: the proxy blocks that, so HAS_KEY=false is inferred from the run log.
- Did not read the process audit beyond avoiding overlap.
- Did not test session.sh end.
