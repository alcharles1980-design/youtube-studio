# Reviewer 07: the written rules (contradictions, dead references, rules nothing checks)

Repo /home/claude/youtube-studio, branch process/setup-review. Read at 16f6db0; HEAD moved to de03d40 during the review (it changes only .agent-team.yaml and requirements-tests.txt, so no finding below is affected). Read-only. Scratch scripts: /tmp/setup_review/07/ (deadrefs.py, flags.py, matrix.py, cov.py, cov.md).

## Verdict: fix first
The rule pages are detailed and mostly accurate, and the dead-reference count is low. But the move of the opening test on 14 Dec only reached some of the pages. PRODUCTION_PROCESS now puts the viewer test after the opening test, while `pre_albert.py --opening` requires a passed viewer test before the opening can go out. FIRST_CUT, TEAM, `.claude/CLAUDE.md` and the brand skill still give the old order (voice, then opening). Gate 4 says "at most three rounds, then Albert decides". Video 2 went to seven scorecards, and an agent then closed the box with `[~]` and a reason it wrote itself, which `contract_check` GATE-4 accepts. The 2.5 s ceiling for a number picture (P27) is ours but is shown as Albert's. Four pages also cut his quote short with no ellipsis. Of 126 rules and flaw IDs, 52 depend only on a reviewer or agent remembering them, and 11 more catch only the exact wording that was wrong before. Golden cases exist for one flaw (F29). Several of the evening's gate_log rows give wrong review counts and verdicts. Fix the ten items at the end before the next video starts.

## 1. Findings
Labels: REAL / cosmetic / safe-but-noted. Sev = H/M/L. Effort S/M/L. "Albert?" = Albert decides.

| # | Finding | Evidence (file:line) | Label | Sev | Smallest fix | Eff | Albert? |
|---|---|---|---|---|---|---|---|
| 1 | The viewer test sits in the wrong place in PRODUCTION_PROCESS: step 7c is in Phase 3, after the opening test (Phase 2b). Every other source puts it in gate 4, and the opening cannot pass without it | PRODUCTION_PROCESS.md:71 (7c under "Phase 3. Pictures") vs QUALITY_STANDARD.md:70-71 "4 (with the viewer test) -> then the hook only"; status.md:42 (section 4); scripts/pre_albert.py:21-22 (`--opening` needs a current "Viewer test: PASS") | REAL | H | Add a dated line under Phase 2b: "Added <date>: step 7c runs inside gate 4, before Phase 2b (pre_albert --opening requires it)" | S | no |
| 2 | The 14 Dec move of the opening test is missing from six places. They still put the opening after the body voice, or point at status section 8, which is now an empty stub | FIRST_CUT.md:49-56 (Voice, then "Opening test, render"); TEAM.md:21 ("8 Opening test"); .claude/CLAUDE.md:39 ("...picture cold review, R13 voice..., opening test for Albert"); .claude/skills/capital-unwrapped-brand/SKILL.md:20-22 (old order; "11 non-negotiables" vs QS's 12); PILOT_LESSONS.md:126 ("see the video's status, section 8"); evals/gate_log.csv:13-14 ("8. Opening test") | REAL | H | Add a dated line to each one ("Order from 14 Dec 2026: opening = status 4b, straight after gate 4"); then generate the copies (fix list, item 2). Adds the exact places to audit row 15 | M | no |
| 3 | Gate 4's "at most 3 rounds, then Albert decides" is not enforced. Video 2 had 3 failed rounds and then 4 more scorecards, and an agent closed the box with `[~]` and its own reason. GATE-4 accepts `[~]` with any reason | audits/2026-12-14_scorecard-round3.md:4-5 ("open findings after this round go to Albert"); status.md (video 2):42 `[~] ... Reason: draft 5d scored 87`; contract_check.py:20 ("[~] with a reason"), :506; ENGINE.md:118 ("no tool counts them") | REAL | H | GATE-4: when audits/ hold more than 3 scorecards, the rounds box needs Albert's word in the one written form, not `[~]` | M | yes (whether the video-2 departure stands) |
| 4 | The cold-review prompt contradicts itself and the agent file. It tells the reviewer to run ai_tells and fact_diff, but the reviewer has no shell. It says "four stamp lines" in one place and FIVE in another. The fact-review and viewer-test prompts have the same four/five clash | cold_review_prompt.md:35-37 vs :66 and .claude/agents/cold-reviewer.md:4 (`tools: Read, Grep, Glob`); cold_review_prompt.md:67 "four stamp lines" vs :11 "FIVE"; fact_review_prompt.md:9 and :42 "four" vs :14 "FIVE"; value_review_prompt.md:7-8 vs :11 | REAL | M | Add a dated line at the top of each prompt: "Where this page says four stamp lines, read five; where it says run a tool, read the output attached to your brief." Audit row 12 left the old instruction in place | S | no |
| 5 | The hold limit has six different values, and the pictures prompt also contradicts itself on whether the reviewer can ask for more stills | visual_review_prompt.md:21 (">8 s") vs :41 ("4+ s"), :43 ("Ask for stills") vs :52 ("You cannot ask"); SCRIPT_FLAWS.md:137 P20 "~4 s"; RULES.md:10 "8 seconds"; FIRST_CUT.md:36 "~4 s"; final_check.py:22,29 (4.0 frozen, 5.0 hold); CHECKLIST.md:78 "frozen ... over 6 s" | REAL | M | One table in AGENT_STANDARDS §4 (body 8 s rule, 4 s warning before a chapter, opening 4 s), linked from the prompt | S | no |
| 6 | Nothing checks that the pictures review and the compliance review read the current version. Neither prompt asks for a stamp, and pre_albert checks only the fact review, scorecard and viewer test | AGENT_STANDARDS.md:26,35 ("Review the CURRENT version only"); visual_review_prompt.md (no stamp); compliance_review_prompt.md (no stamp); pre_albert.py:100 (scorecard, value_review only) | REAL | M | Stamp lines (with the spec sha, i007) in both prompts; `pre_albert --render` checks the newest pictures review | M | no |
| 7 | P27's 2.5 s is not what the tool measures. pace_check warns only on runs of changes less than 0.8 s apart lasting 3 s or more, as a WARN; a 2.0 s number card passes. PILOT_LESSONS calls it Manual | SCRIPT_FLAWS.md:144; pace_check.py:13-16, :44-46 (`--min-hold 0.8`, WARN); PILOT_LESSONS.md:139 ("Manual (stills)") | REAL | M | contract_check render stage: any spec step whose text contains a digit and is on screen under 2.5 s (from sentences.json) gives a FAIL. Different from i003 (motion inside a scene) | M | no |
| 8 | BENCHMARK says the pilot's opening gap was "not measured"; pace_check says 6.2 s. That would fail the 4 s rule the benchmark sets. v6's 17.5 a minute was counted on the plan, but the target is now counted on the render | BENCHMARK.md:33-34 vs pace_check.py:11 ("Benchmark (pilot v6, first 30 s): 30 a minute, longest gap 6.2 s") | REAL | L | Add a dated row with v6 measured by pace_check (whole video and 45 s opening) | S | no |
| 9 | Video length has five ranges, and CONTENT_GUIDE says the others now agree. The 11-17 range is credited to Albert with no quote behind it | CONTENT_GUIDE.md:19,127 (11-17; "now point here"); CHECKLIST.md:90 ("12-16 ... or the blueprint's range"); STRUCTURE.md:11 (12-16); blueprints/2-famous-investors.md:13 (12-18), 3-markets...:13 (9-16); DECISIONS.md:14 (12-16, Albert); STRUCTURE.md:101 "11-17 (Albert, 13 Dec 2026)" | REAL | M | Ask Albert for one range in his words; add a dated line to CHECKLIST; say whether a blueprint range can go outside the channel's range | S | yes |
| 10 | Flaw IDs clash with review-fault numbers. Code and golden files use F1-F4, N1, N4, N6-N8 and N16 for something else, so grepping by flaw ID, or a lessons index, gives the wrong picture of what is covered. This review's own grep was fooled | scripts/engine.py:37 ("confirmation review F2"), :111 ("(F4)"); pipeline/qa/versions.py:124 ("(F3)"), :228-264 (N1, N6, N7, N8); evals/golden/contract_check.yaml about lines "(N4)", "(N16)", "(F1)", "(F2)" | REAL | M | Add a dated line to SCRIPT_FLAWS: "IDs F/M/N/V/P are reserved; review faults are written RF-n". Use RF- in new text | S | no |
| 11 | Evening gate_log rows misstate the audits (detail in table 5) | evals/gate_log.csv:5,6,8,13; status.md:23 | REAL | M | Add correction rows (do not edit the old ones); `evals.py log` should count the audit files | S | no |
| 12 | Work done on the evening of 14 Dec (US Eastern) is labelled 15 Dec. Some rules switch on that date, measured on the machine's local clock | Machine clock reads Mon 14 Dec 22:56 EST; commit 0d0f3ec 2026-12-14 21:47 -0500. "15 Dec 2026" in CHECKLIST.md:6; TEAM.md:72,78; status.md:7; handoff/_note.md:3,10; template README:36; INBOX:3; LOOP.md:48; cold/fact/value prompts :11/:14/:11; pipeline/qa/README.md:25,33; engine.py:32,37; pre_albert.py:41,87 (`made >= date(2026,12,15)`); tests/check_repo.py:279 (six-line lint from 15 Dec); MEMORY.md:106-107,147-149; four reviewer agent files :17 | REAL | L/M | Add a dated line to AGENTS.md and QS: "Dates are Albert's day (US Eastern)." Add a correction note; do not rewrite history | S | yes (the convention) |
| 13 | Our readings are shown as Albert's words, and his quotes are cut short with no ellipsis | CHECKLIST.md:66 "holds ~2.5 s+ (P27, Albert 14 Dec 2026)" (RULES.md:25 marks 2.5 s as "our reading"); CHECKLIST.md:67 "a fast montage ... (P26, Albert ...)"; CHECKLIST.md:95-96 "(Albert, 14 Dec 2026): passages read in one go" (V13 is still a trial awaiting his yes); AGENT_STANDARDS.md:38, BENCHMARK.md:62, RULES.md:24 close the quote after "the rest is good", but his note goes on "...the opening image should also feature the nvida logo too" (video 2 status.md:99-100); pace_check.py:13 lower-cases "At"; DECISIONS.md:59 puts "only improve and add to" in quote marks (the brief's wording is "add too") | REAL | M | Add "(our reading)" markers and "..." where a quote is cut, as dated additions; never reword the quotes | S | no |
| 14 | The rules that must leave an ai_tells list empty differ in six places | FIRST_CUT.md:27-28 (adds MONTH WITHOUT A YEAR); QS:81, CHECKLIST:46, status.md:34, SCRIPT_FLAWS:161 (five lists, no SAME FACT TWICE); pre_albert.py:23 and cold_review_prompt.md:34 (SAME FACT TWICE must be empty) | REAL | M | One list in AGENT_STANDARDS §4; dated pointer lines elsewhere | S | no |
| 15 | The voice flaws (section D) have no fresh-agent review prompt: cold review covers A-C and pictures cover E. For V5, V8, V9 and V13 no tool gives a verdict, and nothing checks R13's "speed-up at most 4%" | cold_review_prompt.md:20; visual_review_prompt.md:15; grep finds no atempo/tempo check in pipeline/voice or pipeline/qa | REAL | M | listen_check reports the atempo used, and the pitch jump and gap at every join (V13 measure); pre_albert fails over 1.04 | M | no |
| 16 | "4b" means two things: PRODUCTION_PROCESS step 4b is structure choices, status section 4b is the opening. This is the same kind of clash audit row 16 fixed for "7b" | PRODUCTION_PROCESS.md:50 vs status.md:45, CHECKLIST.md:64 | REAL | L | Add a dated line renaming the PP step "4s (structure)" | S | no |
| 17 | The engine sends the wrong specialist. All 4b boxes (hook lines, hook voice) go to the render-engineer, the viewer test goes to cold-reviewer/fact-checker, and TEAM's roster has no viewer-test row | scripts/engine.py:66-69 (match on the section-title word "opening"); TEAM.md:12-26 | REAL | L | Match the agent per box, or split 4b into lines/voice/page/render | M | no |
| 18 | Video 2 has two open approval boxes for Albert on the opening (4b asked about v4, old section 8 asked about v1) | content/2026-12-14-nvidia-jensen-huang/status.md:58 and :88 | REAL | L | Mark the section-8 box `[~]` "moved to 4b"; the engine's drift WARN should catch a duplicate Albert box | S | no |
| 19 | The template is inconsistent about which sections wait for Albert's yes on the opening | status.md:46 ("sections 5-7") vs :85 ("Sections 6-7") | cosmetic | L | Add a dated line saying "5-7" | S | no |
| 20 | "Albert approves five times", but the template has 8 bold Albert boxes, plus the round-3 decision and V13's "on his yes" | PRODUCTION_PROCESS.md:9-14; ENGINE.md:98; TEAM.md:53; status.md:17,53,97,108,113,114,119,121 | safe-but-noted | L | Add a dated line: "five gating approvals; also these yeses: ..." | S | no |
| 21 | The $1-a-run rule against the voice step: the step costs about $1.40 but runs as four $0.35 jobs, so it never reaches the approval point | PRODUCTION_PROCESS.md:80; template README.md:84; pipeline/voice/README.md:11; ENGINE.md:120 ("each paid run"); AGENTS.md:44 | safe-but-noted | M | Albert to say whether the voice step counts as one run | S | yes |
| 22 | A golden-file header contradicts its own case and the README on the viewer test | evals/golden/spoken_sha.yaml:3 ("Cold review and viewer test follow the Spoken sha") vs :52, pipeline/qa/README.md:28, value_review_prompt.md:11 | REAL | L | Correct line 3 (tool data, not a rule page) | S | no |
| 23 | "Each stage ends with a note in handoff/" is not checked. Video 2 has no notes after the scriptwriter: none for 4 picture rounds, the voice or 4 opening tests | template status.md:8; TEAM.md:71; video 2 handoff/ 01-12 only; check_repo.py:284 lints line counts only | REAL | L | engine check: WARN when a section is ticked with no handoff note dated after it | M | no |
| 24 | QS's gate order puts 11b after 11, whose done-when ends "Albert approves" | QUALITY_STANDARD.md:72 ("11, 11b, 12"), :93 vs :94 | cosmetic | L | Add a dated line: "11 (to the approval packet), 11b, then Albert's approval" | S | no |
| 25 | Rules that only code comments state, e.g. "name rounds and drafts on one scale" so the newest review is picked right | pipeline/qa/versions.py:93-94 (also i004) | safe-but-noted | L | One line in pipeline/qa/README | S | no |
| 26 | SCRIPT_FLAWS tables are malformed, so a parser or agent can misread the Check column | SCRIPT_FLAWS.md:36 (F26 has 4 cells), :66-68 (M20-M22 have 5 cells in a 4-column table), :72 header 3 columns vs :80-93 rows with 4-5; F12 after F26, P7 after P16 | cosmetic | L | Add the missing headers (columns are added, nothing reworded) | S | no |
| 27 | Dead or old references | see table 2 | safe-but-noted | L | Add dated "now at ..." notes | S | no |
| 28 | Pages too long for careful reading, and jargon | see table 6 | safe-but-noted | M | See fix 10 | M | yes (archive) |

## 2. Dead references (scripts /tmp/setup_review/07/deadrefs.py, flags.py)
Every backticked or bare path (about 40 pages) was checked against `git ls-files`, and every `tool.py sub/--flag` against the tool's source.

| Page:line | Reference | Status |
|---|---|---|
| channel/RULES.md:47 | research/video-notes/watchrun.py | gone; the same line names pipeline/research/watch_notes.py (fine, but strike-through not possible: leave and note) |
| memory/DECISIONS.md:33 | "gate 2a" (story outline) | no such gate now (1b) |
| channel/PILOT_LESSONS.md:126 | "the video's status, section 8" (voice trial) | section 8 is now a stub; trial is in 4b / section 7 |
| channel/TEAM.md:21 | status sections "8 Opening test, 9 Render" | opening is 4b |
| channel/FIRST_CUT.md:13 | `previews/v6-phone-720p.mp4` | not in the repo; it is on Hugging Face (BENCHMARK.md:8 has the full path) |
| .claude/CLAUDE.md:51,64 | docs/RESEARCH_PROTOCOL.md, docs/HANDOVER.md | template text, "where present"; not in this repo |
| AGENTS.md:24 | .claude/skills/yt-x/SKILL.md | placeholder (fine) |
| PRODUCTION_PROCESS.md:71 | `audits/<date>_viewer_test.md` | the tool accepts both `viewer_test` and `value_review` (versions.py:129); every real file is `value_review`: name drift, not dead |
| content/_template/status.md:20 | "the rival videos studied in step 4" | rivals are studied in step 2 (PP), gate 1 |
No dead flag or subcommand was found. Every flagged hit was a positional argument (session.sh start, title.py titles.txt, cf_image.py klein4 and so on all exist).

## 3. Coverage matrix: every rule and flaw ID (126 rows)
Key: A = an automatic check with a verdict; P = partial (a statistic, a tool that improves the result without giving a verdict, or numbers only); K = known_wrong.tsv, which catches only an exact earlier wording. "cold (A)" means the cold prompt's general "check every entry in sections A, B and C"; "visual (E)" means the same for section E. Golden cases: only F29 (evals/golden/ai_tells.yaml a01-a09) has flaw-level golden cases. contract_check.yaml and safety_check.yaml test tool behaviour; their IDs clash with flaw IDs (finding 10).

**Counts:** A 36 · P 27 · K (exact wording only) 11 · **nothing automatic, so the rule rests on a reviewer's or agent's memory: 52 of 126 (41%)**. Of those 52, 45 are covered only by the prompts' general "every entry in section X", and 7 are named only in an agent file or as one line of a prompt (M20, M21, N17, P22-P25). The section-D voice flaws have no reviewer prompt at all.

| ID | What it says (six words) | Automatic check (tool: message) | Golden case | Reviewer prompt line | Agent file | Rests on memory alone? |
|---|---|---|---|---|---|---|
| R1 | picture changes every 2-4 s | A pace_check.py PACE FAIL/SLOW; final_check HELD PICTURE | test_pace_fast (no golden) | visual prompt l.21 | art-director, qc, render-eng | no |
| R2 | big number 0:10, question 0:30 | - | - | cold prompt criterion 1 (generic) | - | YES (yes: no timing check) |
| R3 | every number dated, sourced, on screen | P contract_check CLAIMS/NUMBERS (no on-screen source-line check) | contract_check.yaml | fact prompt | source-researcher | no |
| R4 | explain mechanism; fix two rival gaps | - | - | - | scout (gaps named) | YES (memory only) |
| R5 | contested claims: both sides, later rulings | P safety_check accusation words | safety_check.yaml | fact + compliance prompts | compliance-officer | no |
| R6 | people named, drawn, never photographed | P safety_check PHOTO words; thumb_b | safety_check.yaml | compliance prompt | art-director | no |
| R7 | house visual language | - | - | - | art-director | YES (memory only) |
| R8 | no sponsor before chapter 1 | - | - | - | - | YES (nothing (no sponsors yet)) |
| R9 | research is not copying | - | - | compliance + fact prompts | scout | YES (memory only) |
| R10 | narration sounds like a person | A ai_tells R10 FRAGMENTS, FILLER etc. | partial (F29 only) | cold prompt | scriptwriter | no |
| R11 | script cold review before voicing | A pre_albert SCORECARD; contract GATE-4 (accepts agent [~]) | contract_check.yaml (GATE-4) | cold prompt | cold-reviewer | no |
| R12 | pictures checked after every change | P contract PICTURES/NUMBERS | - | visual prompt | art-director | no |
| R13 | punchy but flows; speed-up <=4% | P listen_check; pick_takes (picker, not a check); no atempo check | - | - | voice-producer | no |
| F1 | headline fragment, no verb | A ai_tells R10 FRAGMENTS | - | cold prompt (A generic) | - | no |
| F2 | announcer cue or label | A ai_tells FILLER / LABELS | - | cold (A) | - | no |
| F3 | filler phrase | A ai_tells FILLER / LABELS | - | cold (A) | - | no |
| F4 | stacked statements, one thought | P ai_tells SAME OPENER (And.. And.. only) | - | cold (A) | - | no |
| F5 | unusual word repeated nearby | A ai_tells UNUSUAL WORD REPEATED | - | cold (A) | - | no |
| F6 | list read out after colon | - | - | cold (A generic) | - | YES (reviewer memory) |
| F7 | clipped parallel pair | P ai_tells SAME-LENGTH RUNS; K known_wrong | - | cold (A) | - | no |
| F8 | forced triplet / not X but Y | A ai_tells TRIPLETS, NOT-X-BUT-Y | - | cold (A) | - | no |
| F9 | section jump, no bridge | - | - | cold (A generic) | - | YES (reviewer memory) |
| F10 | sentence too long by ear | P ai_tells long(>=25) count only (no list) | - | cold (A) | - | no |
| F11 | voice switches person in example | - | - | cold (A generic) | - | YES (reviewer memory) |
| F12 | bullet-point narration | P ai_tells mean length line only | - | cold prompt l.24 | scriptwriter, cold-reviewer | no |
| F13 | overcorrection: 30+ word chains, filler | P ai_tells long count; FILLER | - | cold (A) | - | no |
| F14 | flat rhythm, opener monotony | A ai_tells RHYTHM | - | cold (A) | scriptwriter | no |
| F15 | self-answered question habit | A ai_tells SELF-ANSWERED | - | cold (A) | - | no |
| F16 | fake suspense | A ai_tells FAKE SUSPENSE | - | cold (A) | - | no |
| F17 | mic-drop endings habit | A ai_tells MIC-DROP | - | cold (A) | - | no |
| F18 | participial tails | A ai_tells PARTICIPIAL | - | cold (A) | - | no |
| F19 | false agency, inflated verbs | A ai_tells FALSE AGENCY | - | cold (A) | - | no |
| F20 | vague attribution or quantity | A ai_tells VAGUE | - | cold (A) | - | no |
| F21 | formula closers, outlook cliches | A ai_tells FORMULA | - | cold (A) | - | no |
| F22 | same 4-word phrase twice | A ai_tells REPEATED 4-WORD | - | cold (A) | - | no |
| F23 | stock AI vocabulary | A ai_tells AI-WORD DENSITY | - | cold (A) | - | no |
| F24 | leans on previous / narrates picture | - | - | cold (A generic) | - | YES (reviewer memory) |
| F25 | channel-context phrase not true | A ai_tells CHANNEL-CONTEXT; K | - | cold (A) | - | no |
| F26 | list middle item sounds new | - | - | cold prompt l.33 | - | YES (reviewer memory) |
| F27 | attribution tic | - | - | cold (A generic) | - | YES (reviewer memory) |
| F28 | climax number left on screen | - | - | cold (A generic) | - | YES (reviewer memory) |
| F29 | same fact twice in one line | A ai_tells SAME FACT TWICE; K; pre_albert | ai_tells.yaml a01-a09 | cold + fact prompts | scriptwriter, packager | no |
| M1 | says the opposite of point | K known_wrong (one wording) | - | cold (B generic) | - | words only |
| M2 | unclear it / he / his | - | - | cold (B) | - | YES (reviewer memory) |
| M3 | wrong object | - | - | cold (B) | - | YES (reviewer memory) |
| M4 | reasoning does not prove claim | - | - | cold (B) | - | YES (reviewer memory) |
| M5 | word implies false fact | - | - | cold (B) | - | YES (reviewer memory) |
| M6 | clause attaches wrong noun | - | - | cold (B) | - | YES (reviewer memory) |
| M6b | which-clause attaches wrong figure | - | - | cold (B) | - | YES (reviewer memory) |
| M7 | turns one way then back | - | - | cold (B) | - | YES (reviewer memory) |
| M8 | wrong metaphor | - | - | cold (B) | - | YES (reviewer memory) |
| M9 | same figure, two meanings nearby | - | - | cold (B) | - | YES (reviewer memory) |
| M10 | same point twice in row | - | - | cold (B) | - | YES (reviewer memory) |
| M11 | time order unclear | - | - | cold (B) | - | YES (reviewer memory) |
| M12 | pointer word with no referent | - | - | cold prompt l.29 | - | YES (reviewer memory) |
| M13 | seam reopens a settled point | - | - | cold prompt l.29 | - | YES (reviewer memory) |
| M14 | time runs backwards | A ai_tells TIME RUNS BACKWARDS | - | cold prompt l.29 | - | no |
| M15 | phrase heard as a slip | K known_wrong (^Over the year) | - | cold prompt l.33 | - | words only |
| M16 | one company, two names | - | - | cold prompt l.33 | - | YES (reviewer memory) |
| M17 | action given to wrong subject | K known_wrong | - | cold prompt l.33 | - | words only |
| M18 | names the thing, not business | K known_wrong | - | cold prompt l.33 | - | words only |
| M19 | chapter starts with no bridge | P final_check / seam_stills (picture side only) | - | cold prompt l.33 | - | no |
| M20 | setback named only by cost | - | - | - | story-editor | YES (agent memory) |
| M21 | title character never acts | - | - | - | story-editor | YES (agent memory) |
| M22 | comparison turned around across pairs | K known_wrong | - | - | - | words only |
| N1 | script contradicts itself | - | - | fact prompt | - | YES (reviewer memory) |
| N2 | source wording overstated | - | - | fact (C generic) | - | YES (reviewer memory) |
| N3 | stale or wrong relative dates | P ai_tells MONTH WITHOUT A YEAR | - | fact (C) | - | no |
| N4 | number not checked against source | A contract_check CLAIMS (value agrees) | contract_check.yaml (cases, not N4 ID) | fact (C) | - | no |
| N5 | unsourced quote | A contract_check QUOTES | contract_check.yaml | fact (C) | - | no |
| N6 | source note and script disagree | P contract_check CLAIMS | - | fact (C) | - | no |
| N7 | overclaim, often in hook | K known_wrong | - | fact (C) | - | words only |
| N8 | mechanism misattributed to source | - | - | fact (C) | - | YES (reviewer memory) |
| N9 | money flow said too directly | K known_wrong | - | fact (C) | - | words only |
| N10 | words that go stale | A ai_tells MONTH WITHOUT A YEAR; K | - | fact (C) | - | no |
| N11 | fact changed by a rewrite | A fact_diff.py | - | cold + fact prompts | - | no |
| N12 | number keeps value, changes referent | P fact_diff lists Sources edits | - | fact (C) | - | no |
| N13 | unsupported link between facts | K known_wrong (one wording) | - | cold + fact prompts | - | words only |
| N14 | one year's truth as rule | K known_wrong | - | cold prompt | - | words only |
| N15 | source note too thin | P contract_check SOURCES | - | fact prompt | - | no |
| N16 | rewrite brings back known flaw | A known_wrong mechanism (KNOWN-WRONG) | - | fact prompt | - | no |
| N17 | quote moved out of its sentence | - | - | fact (C) | fact-checker | YES (reviewer/agent memory) |
| N18 | because with no source | K known_wrong (one wording) | - | fact (C) | - | words only |
| N19 | paraphrase widens filing's words | K known_wrong (two wordings) | - | fact (C) | fact-checker | words only |
| N20 | "first" checked at one level | - | - | fact (C) (i001 pointer) | - | YES (reviewer memory) |
| V1 | years read as plain numbers | A say.py / prep_lines (fixed in code) | - | - | - | no |
| V2 | names and abbreviations misread | P PRON list; contract NAMES warn | - | - | voice-producer | no |
| V3 | numbers read like calculator | A prep_lines (fixed in code) | - | - | - | no |
| V4 | words dropped or changed | A listen_check | - | - | - | no |
| V5 | even pauses | P assemble.py rules (no check) | - | - | - | no |
| V6 | takes pasted together | P pick_takes (optimises, no verdict) | - | - | - | no |
| V7 | statement ends going up | A listen_check ENDS RISING?; pick_takes | - | - | - | no |
| V8 | one fixed tiny gap | P hook_gaps.json (no check) | - | - | - | no |
| V9 | sped up too much | - | - | - | voice-producer | YES (nothing checks atempo) |
| V10 | number dropped in a take | A listen_check NUMBER? | - | - | - | no |
| V11 | slurred word transcribes right | A listen_check UNCLEAR? | - | - | - | no |
| V12 | rushed last word, flat end | A listen_check RUSHED END?, ENDS FLAT? | - | - | - | no |
| V13 | sentence-by-sentence read | - (measured by hand in an audit) | - | cold prompt l.24 (script side) | voice-producer, scriptwriter | YES (no voice-side check) |
| P1 | fake lettering | - | - | visual (E) | - | YES (reviewer memory) |
| P2 | half-empty frame | - | - | visual (E) | - | YES (reviewer memory) |
| P3 | wrong-era objects or people | - | - | visual (E) | - | YES (reviewer memory) |
| P4 | style reference copied | - | - | visual (E) | - | YES (reviewer memory) |
| P5 | cards hidden under strip | P stills (eye); seam sheets | - | visual (E) | - | no |
| P6 | on-screen text out of step | P contract NUMBERS (numbers only) | - | visual (E) | - | no |
| P6b | card repeats corrected fact | P contract NUMBERS (numbers only) | - | visual (E) | - | no |
| P7 | overlay step lost on merge | A contract PICTURES (steps <= sentences) | contract_check.yaml | visual (E) | - | no |
| P8 | picture suggests wrong person | - | - | visual l.26 | - | YES (reviewer memory) |
| P9 | drawn border, zoom cuts person | - | - | visual l.28 | - | YES (reviewer memory) |
| P10 | chart label differs from narration | P contract NUMBERS | - | visual l.20 | - | no |
| P11 | one overlay over long sentence | P final_check HELD PICTURE 8s+ | - | visual l.21 | - | no |
| P12 | half-empty paper frame | - | - | visual (E) | - | YES (reviewer memory) |
| P13 | background used again and again | - | - | visual l.29 | - | YES (nothing counts bg uses) |
| P14 | chart undercuts its point | - | - | visual (E) | - | YES (reviewer memory) |
| P15 | text wrapping badly or touching | - | - | visual (E) | - | YES (reviewer memory) |
| P16 | weak or out-of-step source line | - | - | visual (E) | - | YES (reviewer memory) |
| P17 | counter shows meaningless start | - | - | visual (E) | - | YES (reviewer memory) |
| P18 | named card beside wrong figure | - | - | visual (E) | - | YES (reviewer memory) |
| P19 | stamp past edge or overlapping | P seam sheets (eye) | - | visual (E) | - | no |
| P20 | picture still >~4 s before break | A seam_stills / final_check HELD INTO CHAPTER (5 s+) | - | visual l.41 | - | no |
| P21 | muddy transition at break | P seam sheets (eye) | - | visual l.42 | - | no |
| P22 | chart not to scale / off frame | - | - | visual l.48 | art-director, qc | YES (reviewer/agent memory (audit row 10)) |
| P23 | card clipped at frame edge | - | - | visual l.48 | art-director, qc | YES (agent memory) |
| P24 | likeness drifts | - | - | visual l.46 | art-director | YES (reviewer memory) |
| P25 | placeholder / colour-changing number card | - | - | visual l.48 | art-director | YES (agent memory) |
| P26 | opening busy in plan, still on screen | A pace_check --opening; pre_albert | - | visual l.48 | render-eng, qc | no |
| P27 | number picture shown too briefly | P pace_check WARN FAST (0.8 s, not 2.5 s) | test_pace_fast | visual l.50 | render-eng, qc | no |

**The ten that would pay most to automate**
1. **R2 hook timing:** read the hook's word timings (voice/hook_words.json). The first number must come by 10 s and the main question (a "?" line or one marked `question: true`) by 30 s. This is the pilot's known miss (37 s).
2. **P27 number-card hold:** in contract_check's render stage, any spec step whose text contains a digit and is on screen under 2.5 s is a FAIL (finding 7).
3. **P13 background reuse:** count `bg` across spec.py and hook_page.py; FAIL over 2 (paper excepted). About 10 lines of code.
4. **V9 / R13 speed-up:** assemble.py writes the atempo it used; pre_albert FAILs above 1.04.
5. **V13 joins:** listen_check prints the pitch jump and gap at every sentence join, which is now measured by hand in audits/*voice_trial_joined.md.
6. **F27 attribution tic:** ai_tells counts "says / by our arithmetic / according to" per 1,000 words and flags more than N.
7. **F6 / F26 spoken lists:** ai_tells flags ": a, b, c" and three-item "X, Y, or Z" lists in spoken lines so they get read aloud. They are named in Albert's v5 notes.
8. **P22 / P23 frame edges:** build.py asserts every overlay box is at least 3 vh inside the frame and every bar height is at most the chart area (audit row 10 calls this "later"; it is the cheapest single check for two of Albert's 14 Dec notes).
9. **N20 "first / record / never before":** ai_tells lists every such phrase. contract_check requires its claims row to carry `levels_checked: quarter, year` (i001 covers only the prompt).
10. **M16 one firm, two names:** ai_tells flags a sentence that has both "they" and "the insurer / company / firm / bank" (heuristic: read aloud).

## 4. Where the gate list and stage order are kept TODAY (one row each; X = disagrees)
| Source | Order it gives | Viewer test | Opening test | Agrees? |
|---|---|---|---|---|
| QUALITY_STANDARD §2:70-74 | 1,1a,1b,2,3,4 -> hook 5,8,6,9, pre_albert, Albert -> 5,6,7,7b,8 -> 10,10b,10d -> 13 -> 11,11b,12 | in 4 | straight after 4 | yes, except 11/11b wording (finding 24) |
| PRODUCTION_PROCESS | 1,2,2b,2c,3,4 / 4b,5,6,7 / 2b: 8h,12h,9h,13 / 7c,8,9,10,11 / 12 / 14,15,15b,16 / 17,17b,18,... | **7c, after the opening (X)** | Phase 2b | X (viewer test; "4b" clash) |
| CHECKLIST | sections by topic, not order; opening "straight after gate 4" | not listed | after 4 | yes on opening; no viewer test box |
| template status.md | 0,1,2,3,4 (+viewer, +final fact review),4b opening,5,6,7,8 stub,9 render + Albert watch,10 (11b inside),11,12 | in 4 | 4b | yes; 5-7 vs 6-7 (finding 19) |
| FIRST_CUT | 1-1b, 2-4, 5-7b, 8 voice, **9 opening**, 10-10d, 11 | absent | **after voice (X)** | X |
| AGENT_STANDARDS §2 | rows not in stage order (Topic 5th; Opening after Voice); §4 says the template is "the one gate list" | Reviews row | after Voice row | X (claims a source of truth that QS also claims) |
| TEAM §1 | uses status section numbers 0-12 with **8 = opening (X)** | absent (X) | section 8 | X |
| ENGINE §3-4 | Topic; Outline/script; Lines, pictures, voice, render; Package — no opening row; approvals: topic, opening, cut, package, upload | absent | approvals only | partial |
| scripts/engine.py | file order of status.md; 4b parsed as 4.5 | via section 4 | 4b (routes to render-engineer, finding 17) | yes on order |
| .claude/CLAUDE.md:39 | "...pictures cold review, R13 voice, opening test, full render" | absent | **after voice (X)** | X |
| brand skill SKILL.md:20-22 | old list; "11 non-negotiables" | absent | **after voice (X)** | X |
| gate_log.csv | "8. Opening test" | n/a | old label (X) | X |

**Proposal:** make one machine-readable file the source, `channel/gates.yaml` (id, name, status section, owner agent, tool, done-when, Albert box yes/no, order). A script (`scripts/gates.py render`) writes the QS §2 table, the PP step table, the TEAM roster, the AGENT_STANDARDS §2 rows and the template's section headings between `<!-- generated -->` markers. check_repo fails when a copy differs. This keeps Albert's "only add, never overwrite": the old prose stays above the markers, dated.

## 5. Spot-check of the evening rows in evals/gate_log.csv (12 rows added in 0d0f3ec), against video 2's audits/
| Row (line) | Claim | Audit evidence | Result |
|---|---|---|---|
| 5 | scriptwriter "drafts 1-5b"; cold scores 80, 83, 83, then 86 on draft 5 | scorecard-round1 80, round2 83, round3 83, draft5 86 match; but drafts 5c and 5d exist (scorecard_draft5c 86, draft5d 87) | scores right; **draft range stale** |
| 6 | cold-reviewer rounds=4; "viewer test PASS on 4b" | 7 scorecards (round1-3, draft5, 5b, 5c, 5d); value_review_draft4 says "FIX FIRST -> fixed in draft 4b", and no 4b PASS file exists | **rounds wrong; PASS unsupported** |
| 7 | sweep 78/100, 38 REAL | sweep_documentary.md:1 "78/100, 38 REAL" | correct |
| 8 | fact-checker rounds 6; REAL 6,2,1,0,1,0; "final 5b Facts OK" | drafts 1-5b: 6, 2, 1, 0, 1, 0 correct; but fact_review_draft5b_r2 "Fact integrity: FAIL" (1 REAL) and draft5c FAIL (3 REAL, screen cards), draft5d PASS: 9 reviews | **verdict and round count wrong** |
| 9 | Albert: repeats the 2 dates (F29; PL 59) | status.md:89 | correct |
| 10 | pictures rounds 1-4: 16, 13, 5, 9 REAL | pictures_review_round1-4 headers: 16, 13, 5, 9 | correct |
| 11 | Albert: bar off screen (P22; PL 60) | status.md:90 | correct |
| 12 | Albert: not joined up (V13; PL 61) | status.md:91 | correct |
| 13 | opening tests v1-v3, v2 failed pace_check only after he saw it | audits/ holds only 2026-12-14_opening_test_v1.md; status.md:58 says v4 was sent | **v2-v4 have no audit file; count stale (4 sent)** |
| 14 | Albert v2: too slow (P26; PL 62, 63) | status.md:95-98 | correct; section label "8. Opening test" stale |
| 15 | Albert v3: too fast (P27; PL 64); logo request recorded | status.md:99-102 | correct |
| 16 | NEW process quote (PL 69) | AGENT_STANDARDS.md:5 | correct |
| (3, earlier) | ledger 248 rows, 82% primary | status.md:23: 210 rows 82%, then 264 (83%), 271 (83%) | **248 matches no recorded count** |
**4 of the 12 evening rows (5, 6, 8, 13) are wrong or stale, and the earlier row 3 also matches no recorded count.** These rows are the coach's training data, so wrong counts train the wrong lesson. Append correction rows; have `evals.py log` count rounds from audits/.

**Dates:** see finding 12. The work was done on 14 Dec US Eastern (the machine's own clock read 14 Dec 22:56 EST), but it is stamped "15 Dec 2026" in about 25 places, including two rules that switch on that date (pre_albert.py:87, check_repo.py:279) and MEMORY rows dated "2026-12-15" for Albert's notes of 14 Dec. The repo should state that dates are Albert's day (US Eastern) and that any UTC stamp is labelled UTC.

## 6. Albert's words (finding 13 has the detail)
| Note | Copies | All verbatim? | Our reading marked? |
|---|---|---|---|
| "The opening repeats the 2 dates, which is not very efficient or useful" (status.md:89) | SCRIPT_FLAWS:40, PILOT_LESSONS:121,134, AGENT_STANDARDS:41, golden ai_tells.yaml:3, ai_tells.py:160, handoff 10 | fragments, verbatim | yes (F29 wording is ours, labelled as the fix) |
| "At 7 to 11 seconds the animation is too fast it doesnt let the view process it the rest is good the opening image should also feature the nvida logo too" (status.md:99-100) | RULES:24, SCRIPT_FLAWS:144, BENCHMARK:62, AGENT_STANDARDS:38, PILOT_LESSONS:139, pace_check.py:13 | **cut after "the rest is good" with a closing quote and no "..."; pace_check lower-cases "At"** | RULES marks 2.5 s as our reading; **CHECKLIST:66 attributes 2.5 s to Albert** |
| "do not overwrite existing rules, only improve and add to" | DECISIONS.md:59 only | the only copy; its punctuation and spelling differ from the brief's ("...only improve and add too"), so it may have been tidied inside the quote marks | n/a |
| Rules shown as his with no quote | STRUCTURE.md:101 "11-17 (Albert, 13 Dec 2026)"; CHECKLIST:67, :95-96 | | not marked |

## 7. Length and plain words
- Before any stage, an agent must read 13 pages: AGENTS, AGENT_STANDARDS, QS, RULES, SCRIPT_FLAWS, CHECKLIST, FIRST_CUT, BENCHMARK, PILOT_LESSONS, PP, TEAM, ENGINE and status.md. That is **about 29,000 words**.
- Largest pages: SCRIPT_FLAWS 6,053 words (a 930-character line), DECISIONS 4,714 (882-character lines), PILOT_LESSONS 3,550, CONTENT_GUIDE 3,072, POLICY 2,955, QS 2,779 (915-character lines), status template 2,583. AGENT_STANDARDS §2's reviews row is one 918-character table cell.
- Split, archive or generate: generate the gate tables (section 4). Move PILOT_LESSONS v1-v6 prose to an archive file and keep the numbered table. Move DECISIONS rows older than 7 days and already built into rules to `memory/DECISIONS_ARCHIVE.md`, with a dated pointer. Split SCRIPT_FLAWS' "How to review" sections into the prompts that use them.
- Jargon in pages Albert reads: "sha" / "Claims blob" / "Revision" (22 uses, in the prompts and pipeline/qa/README); "CI" (TEAM.md:26, PILOT_LESSONS.md:87); "CV" (SCRIPT_FLAWS F14, cold_review_prompt.md:52); "atempo" (SCRIPT_FLAWS V9); "LUFS/dBTP" with no plain gloss on first use in BENCHMARK; "merge commit / squash" (ENGINE.md:91). Gloss each on first use ("a fingerprint of the file", "the automatic tests on GitHub").

## What is good
- Dead references are rare. Every command flag and subcommand named in the rule pages exists in its tool.
- Most of Albert's quotes are copied exactly and dated, with the time (ET) in the video's status.md.
- RULES and PILOT_LESSONS usually mark "our reading". PILOT_LESSONS rows 59-69 match his notes and the audits.
- pre_albert and contract_check enforce the newest review rules: stamps, the Spoken sha, the one written form for Albert's word.
- The changes were made as additions, so the history is visible.
- Pictures-review REAL counts and the scorecard scores in gate_log are right.

## What I did not check
- channel/STYLE.md, CHANNEL.md, voice.md, brand/ and character/ were read only by grep.
- EVIDENCE, GROWTH, LAUNCH, PACKAGING, POLICY and VALUE were checked for references and lengths, not line by line for contradictions.
- No tool or test was run beyond grep and my own scripts; tests/check_repo.py was not run, as instructed.
- I did not verify that every `## N.` heading in the live video status files matches the template. Rows 1-4 of gate_log were checked only where noted.
- I did not listen to or watch any media.
- Whether Albert actually said "11-17" (no quote found in the repo).

## Top ten fixes, in order
1. PRODUCTION_PROCESS: add a dated line moving 7c (viewer test) into gate 4, before Phase 2b (finding 1).
2. Add a dated "opening = status 4b, after gate 4" line to FIRST_CUT, TEAM §1, .claude/CLAUDE.md, the brand skill and PILOT_LESSONS:126. Relabel gate_log to "4b. Opening" in new rows (finding 2).
3. GATE-4: more than 3 scorecards needs Albert's word, not an agent's `[~]`. Ask Albert about video 2's rounds 4-7 (finding 3).
4. Prompts: add a dated line, "five stamp lines; read the attached tool outputs, you have no shell". Add stamps to the pictures and compliance prompts and check them in pre_albert (findings 4, 6).
5. Add "(our reading)" and "..." to CHECKLIST:66, 67, 95, AGENT_STANDARDS:38, BENCHMARK:62, RULES:24 and STRUCTURE:101 (finding 13).
6. Write one table of thresholds (hold limits, must-be-empty ai_tells lists, loudness) in AGENT_STANDARDS §4 and point to it from the others (findings 5, 14).
7. Build the P27 2.5 s card check, the P13 background count, the R2 hook timing and the atempo cap (matrix top ten, items 1-4).
8. Append correction rows to gate_log for rows 5, 6, 8, 13 and 3; make `evals.py log` count the audit files (finding 11).
9. Add a dated line stating the date convention (US Eastern) and that flaw IDs are reserved, with review faults written RF-n (findings 10, 12).
10. Generate the gate tables from one channel/gates.yaml, and archive the old DECISIONS and PILOT_LESSONS prose so the required reading falls well under 29,000 words (section 4 and table 6).
