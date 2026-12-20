# Pilot lessons: every mistake from v1 to v6, and what now stops it

The Buffett pilot took six versions (12-13 Dec 2026) to reach the benchmark (`channel/BENCHMARK.md`). This is the
complete list of what went wrong, who found it, and the guard that now stops it happening again. The **guard** column is
the important one. "Auto" means a script fails or flags it. "Gate" means a named step in `channel/QUALITY_STANDARD.md`
catches it. "Manual" means a person or a fresh agent has to look. The full wrong/right examples are in
`channel/SCRIPT_FLAWS.md` under the IDs given.

When a new mistake turns up, add a row here, a flaw in SCRIPT_FLAWS and (where possible) an automatic check, in the
same session.

## 1. Story and words
| # | What went wrong (version) | Found by | Guard now | Kind |
|---|---|---|---|---|
| 1 | Robotic opening: headline fragments and announcer cues ("176 billion other people's money") (v1-v2) | Albert | R10; F1, F2; `ai_tells.py` FRAGMENTS, FILLER | Auto + gate 3 |
| 2 | Stacked statements and bullet-point narration ("The coins arrive now. The storms arrive later.") (v2) | Albert | F4, F12; read the whole script aloud as one passage | Gate 3 + cold review |
| 3 | Overcorrection into 30-40 word chains and filler (v3) | cold review | F13, F10 | Gate 4 |
| 4 | AI rhythm: clipped pairs, forced triplets, mic-drop endings, stock vocabulary (v3-v4) | scorecard | F7, F8, F14-F23; `ai_tells.py` | Auto + gate 4 |
| 5 | A sentence that said the opposite of its point; the wrong "it" / "he" (v3) | cold review (12 REAL slips the writer's own pass missed) | M1-M11 | Gate 4 |
| 6 | Pointer words with nothing to point to; seams that reopen a settled point; time running backwards (v4) | scorecard | M12-M14; `ai_tells.py` TIME RUNS BACKWARDS | Auto + gate 4 |
| 7 | A phrase heard as a slip ("over the year") (v5) | Albert | M15; `known_wrong.tsv` | Auto (KNOWN-WRONG) |
| 8 | A spoken list whose middle item sounded like a new sentence ("disputes the bill, a lawyer gets involved, or...") (v5) | Albert | F26; read every list aloud | Gate 3 |
| 9 | "They" and "the insurer" for one company in one sentence (v5) | Albert | M16; `known_wrong.tsv` | Auto + gate 3 |
| 10 | An action given to the wrong subject ("some kinds of insurance hold money") (v5) | Albert | M17; `known_wrong.tsv` | Auto + gate 3 |
| 11 | A word naming the thing, not the business ("take on a railway") (v5) | Albert | M18; `known_wrong.tsv` | Auto + gate 3 |
| 12 | A chapter that started cold, with no bridge from the last (v5, Chapter 3) | Albert | M19; outline (gate 1b) lists each chapter's bridge line | Gate 1b + gate 3 |
| 13 | A channel-context phrase that wasn't true yet ("As always, this is for education only" in the first video) (v4) | scorecard | F25; `ai_tells.py` CHANNEL-CONTEXT | Auto |
| 14 | Most fixes were structural, so the script was rewritten after it was written (v1-v4) | Albert + reviews | Story outline before any sentence (gate 1b) | Gate 1b |

## 2. Facts and numbers
| # | What went wrong (version) | Found by | Guard now | Kind |
|---|---|---|---|---|
| 15 | Self-contradiction ("third year running" vs "tenth in a row") (v3) | cold review | N1 | Gate 4 |
| 16 | Overclaims in the hook; mechanisms pinned on the wrong source; money flows said too directly (v3-v4) | cold review | N2, N7-N9, N13, N14 | Gate 4 |
| 17 | Words that go stale on a date; a month with no year (v4) | scorecard | N3, N10; `ai_tells.py` MONTH WITHOUT A YEAR | Auto + gate 4 |
| 18 | A rewrite changed a fact, or kept a number but changed what it referred to (v4-v5) | fact_diff | N11, N12; `fact_diff.py` after every rewrite | Auto (gate 4) |
| 19 | Source notes too thin to re-check (v4) | scorecard | N15; a Sources line beside every number, date, name and quote | Gate 3 |
| 20 | My own rewrite brought back four flaws already on the list (draft 4) | scorecard | N16; every flaw's wrong wording goes into `pipeline/qa/known_wrong.tsv` | Auto |
| 21 | A reviewer "failed" a correct fact (the $10,000), working from an old note (v5) | checked against the source | Re-check the source before changing a fact; say which side was wrong | Manual |

## 3. Voice
| # | What went wrong (version) | Found by | Guard now | Kind |
|---|---|---|---|---|
| 22 | Kokoro read years as plain numbers and misread names; even pacing sounded machine-made (v1-v2) | Albert | V1-V5; say.py, prep_lines respellings; voice D (Chatterbox) | Auto |
| 23 | Monotone, slow opening (v3) | Albert | R13 settings (exaggeration 0.65, cfg 0.35) | Standard |
| 24 | The first punchy fix sounded pasted: best take per line, one fixed tiny gap, a 7% speed-up, a statement ending going up (v4 test) | Albert | V6-V9; `pick_takes.py` picks four takes as one performance; `voice/hook_gaps.json` by meaning; speed-up 4% at most | Auto + gate 8 |
| 25 | A take said "$76 billion" for $176 billion and the listen check missed it (v4 test) | Albert | V10; `listen_check.py` NUMBER? | Auto |
| 26 | A slurred word ("Risks", 8:01) that still transcribed right (v5) | Albert | V11; `listen_check.py` UNCLEAR? (word confidence); picker avoids low-confidence takes | Auto |
| 27 | A squeezed last word that didn't fall ("railway", 9:23) (v5) | Albert | V12; `listen_check.py` RUSHED END? / ENDS FLAT?; picker penalises it | Auto |
| 28 | False number flags ("a hundred" for 100, "$11 .50", ".79", "$10 ,000") buried the real ones (v5-v6) | QA report | `listen_check.py` reads all of these as numbers (13 Dec 2026) | Auto |

## 4. Pictures and render
| # | What went wrong (version) | Found by | Guard now | Kind |
|---|---|---|---|---|
| 29 | Fake lettering, drawn frame borders, modern objects in 1951/1976 scenes, wrong ages (v2-v4) | picture review | P1, P3, P9; look at every background, crop borders, paint out lettering | Gate 6-7 |
| 30 | The wrong man labelled as Buffett; pie labels that disagreed with the voice (v3) | cold picture review | P8, P10, P18; `visual_review_prompt.md` | Gate 7 |
| 31 | Captions left on screen after the script changed ("3rd year running" card) (v3) | picture review | P6, R12; after any script change re-check every on-screen word | Gate 7 |
| 32 | Cards hidden under the headline strip; stamps over each other or past the edge (v3, v5, v6 draft) | stills | P5, P15, P19; stills of every scene; seam sheets | Gate 7 / 7b |
| 33 | Half-empty paper frames; one background used again and again (v3) | picture review | P12, P13 (a background at most twice) | Gate 7 |
| 34 | A counter starting at a meaningless value ("$0 / what it cost Berkshire", then "PAID +$0.0B") (v4) | picture review | P17 | Gate 7 |
| 35 | One overlay held over a long sentence (v3-v4) | Albert / R1 | P11; build.py adds a second change inside sentences over 4.6 s; `frac` reveals | Auto + gate 7b |
| 36 | **Pictures held still 6-8 s right before a chapter cut** (v5, 10:15 and 13:07) | Albert (10:15); final_check (13:07, missed by Albert) | P20; `seam_stills.py` hold map before render (HIGH into a chapter); `final_check.py` after | Auto (gates 7b, 10b) |
| 37 | **A muddy chapter change: old scene, new card and chapter label fading together** (v5, 10:19) | Albert | P21; each chapter's first cards arrive after the cut (`frac` ~0.15); seam sheets at every break | Gate 7b |
| 38 | A headline strip covering the paper card in the v6 draft (P51) | seam stills before render | P5, P19; seam sheets | Gate 7b |
| 39 | The pilot's numbers and words written into the shared engine's scene kinds (timeline, float, ruler, years, formula, paper, endcard) (v4) | cold-start test | scene kinds read their data from the spec; `build.py` stops on a missing field (13 Dec 2026) | Automatic |

## 5. Tools and process
| # | What went wrong | Found by | Guard now |
|---|---|---|---|
| 40 | A three-seed voice job ran ~2.5 h and hit the timeout | job logs | `launch_job.py` refuses a job that cannot finish; one take per job, or one job for a few changed lines |
| 41 | A worker restart killed a long local job (the take picker) | job died | `PICK_OFFSET` slices: run two halves in parallel |
| 42 | The voice job crashed on ONLY; takes overwrote each other; listen_check had a fixed path (cold-start test) | fresh agent | fixed; cold-start test before video 2 |
| 43 | A full re-render took ~80 min for a three-line fix | time | `render_video.py --chunks`: only changed paragraphs are filmed (v6: 15 of 70) |
| 44 | The chunk cut started one frame late; 1 ms timing jitter made 49 of 70 paragraphs look changed | PSNR test, plan | seek half a frame early; times compared in whole frames |
| 45 | freezedetect missed held pictures (the camera drift keeps them moving) | v5 test | `final_check.py` measures change over 1 s on a 64x36 grey copy |
| 46 | Stale chapter times in metadata.json raised a false HIGH on v6 | v6 check | `final_check.py` takes chapter starts from the render (`WORK/chapters.json`) |
| 47 | A Gemini watch-and-listen review caught none of Albert's notes and invented three slips | tested on v5 | gate 10c is optional and on trial; every item checked at its time |
| 48 | Docs went stale and contradicted each other (old voice, rule counts) | new-session test | after any process change: cold-start test with a fresh agent from AGENTS.md alone |
| 49 | Albert found eight problems the checks had missed (v5) | Albert | each one became a flaw, a known-wrong wording or an automatic check the same day (rows 7-12, 26-27, 36-37) |
| 50 | A rewrite added a claim made in words ("for years, nobody had measured...") that no source supports; fact_diff saw nothing because it tracks numbers only (v6, found 13 Dec by a fresh fact review) | fresh fact-integrity review | status.md gate 4: after every rewrite, read every changed sentence for claims, not only numbers; a fresh fact-only review of the final draft | Manual |
| 51 | The package gave one thumbnail a dollar figure beside Buffett's name and paired it with a title saying "Fortune": it read as his own wealth, but the $176 billion is the float (v6 package, 13 Dec system review) | fresh compliance review | gate 11b: `safety_check.py` flags a name beside a dollar figure and a wealth word with a dollar figure in an A/B pair; the compliance review reads each pair as a viewer sees it |
| 52 | A tag (`warren buffett death`) for something the video mentions in one line (v6 package) | fresh compliance review | `safety_check.py` flags death and disaster words in tags; PACKAGING.md section 4 (no trending tags) |
| 53 | The description named the synthetic voice but not the AI-made pictures, and UPLOAD.md claimed it did (v6 package) | fresh compliance review | the standard description line now names both; `safety_check.py` checks it |
| 54 | The end card is on screen for 8.8 s and promises a video that is sixth in the launch order (v6) | system review | GROWTH.md section 4: the close holds the end card 15-20 s and names a video that will exist; `publish_prep.py` measures it; the template's close is built that way |
| 55 | A lesson said as an instruction to the viewer ("Know what your money costs you, and never put yourself...") (v6) | fresh compliance review | `safety_check.py` flags instructions to the viewer about their money; lessons are said as what the story shows (POLICY.md re-check, section 2) |
| 56 | The clip that is the channel's voice (`fenrir_ref.wav`) existed only in one workspace and a test dataset, and was git-ignored: a fresh clone could not voice a video (found 13 Dec) | system review | the clip is in git and backed up in the media dataset (`brand/voice/`); `launch_job.py` fetches it when missing |
| 57 | The repo's own check never ran in CI, the topics list said "Idea" for a finished video, and nothing said what the next step was across videos (found 13 Dec) | system review | `.agent-team.yaml` runs `tests/check_repo.py` in CI and before every push; `scripts/engine.py` reads every status.md; `content/BOARD.md` must be current to merge |
| 58 | Old versions piled up on Hugging Face (phone copies of v3, v4, v5 and two test renders beside the final v6) and no step cleared them (Albert, 13 Dec: "you missed this") | Albert | process step 18c and a box in every status.md: `scripts/media_prune.py plan`, Albert's yes, then `apply --yes` |

(Added 14 Dec 2026, setup review: the words "you missed this" are not in the saved record (status pages, DECISIONS, retros). Read them as our paraphrase of Albert's 13 Dec message, not his exact words.)

## 6. What the pilot taught about checking itself
- **A writer's own pass misses meaning slips.** A fresh agent found 12 REAL problems in a script its writer had passed.
  Cold reviews are a gate, not a nicety.
- **A fix can undo an older fix.** Every flaw's wrong wording goes into `known_wrong.tsv`, and `fact_diff.py` runs after
  every rewrite.
- **Reviewers can be wrong**, human or AI. Re-check the source.
- **Text checks can't hear.** A take can say the right words badly. Word confidence and end pitch catch what transcripts
  miss.
- **Measure the picture, don't infer it.** Counting overlay steps flagged 70 holds on v5. Filming the page and measuring
  the frames flagged exactly the two that mattered.
- **An AI watcher is not yet a reliable reviewer** (Gemini on v5). Albert's watch-through is the final gate.
- **Catch it before the render.** Both chapter holds and the hidden paper card could have been seen on the built page in
  minutes. Gates 7 and 7b now look there first (`channel/FIRST_CUT.md`).

## Video 2 (NVIDIA), script round 1 (14 Dec 2026)
- **A clean ledger is not a story.** Draft 1 had every number right (fact integrity PASS) and scored 80: the setbacks were
  footnotes and the founder was a name. Albert's brief asked for setbacks and achievements; the cold review caught it (M20).
- **Moving a ledger date onto a row with a value fails the check.** A spoken date that shares a row with an amount forces the
  amount to be spoken too. Give dates their own value-less row (c263, c264, c265), so a chapter keeps three spoken figures.
- **A quote must travel with its own sentence** (N17), and a paraphrase keeps the filing's scope words (N19).
- **The background style reference copies its own room.** Drawn with the reference picture, most non-office scenes came back
  with its desk, lamp and bookshelf, and chalkboards kept growing digits. Draw non-office scenes without the reference, with a
  "clearly a drawing, not a photograph" style line; swap chalkboards for pictures (video 2, 74 backgrounds, 64 redraws, $0).
- **A redrawn real person drifts to a different face.** Video 2's 2023 Huang failed three times as a fresh drawing; the fix was
  to show the approved reference drawing itself (refs/huang_63.jpg) as a framed portrait. Draw one reference per age first
  and reuse it; never redraw a likeness from words twice.
- **Each picture-fix round makes new small faults** (cards clipped at the frame edge, a likeness slipping). After every fix
  round, a focused fresh review of only the changed steps, then the showrunner looks at the changed sheet.
- **Measure the opening's loudness before sending it** (hook_mix came out at -13.4 LUFS; normalised to -16).

## Video 2 (NVIDIA), opening test v1 (14 Dec 2026): Albert's notes
- "The opening repeats the 2 dates": "its fiscal 2026, the year to January 2026" says one date twice. One date per line; the
  fiscal-year label goes on screen, not in the voice.
- "the bar runs off the screen. It's not in scale and has no purpose": a chart must be to scale, inside the frame, and make
  the point (here: small bar against big bar = 31 times). A bar that grows past the frame reads as a banner.
- "still feels like sentences being spoken and not joined up in a smooth delivery": each sentence was voiced on its own, so
  the pitch and pace reset every line. Trial: voice whole passages in one generation (see the video's status, section 8).
  (Correction (added 14 Dec 2026, setup review): section 8 of a status page is now a stub. The joined-voice trial is in the video's section 4b and section 7; the trial stays on trial until Albert says yes.)


## Video 2 (NVIDIA): the same lessons as numbered rows (added 14 Dec 2026)
The bullets above stay. These rows carry the same lessons in the table format so `python3 scripts/evals.py lessons` counts
them; the coach turns each into a check or a golden case.
| # | What went wrong (version) | Found by | Guard now | Kind |
|---|---|---|---|---|
| 59 | The opening said one date twice ("its fiscal 2026, the year to January 2026") (video 2, opening v1) | Albert ("The opening repeats the 2 dates") | F29; one fact once per line, one date per line in the viewer's terms; the scriptwriter's row in `channel/AGENT_STANDARDS.md` | Gate 3 + cold review |
| 60 | A bar ran off the screen, not to scale, with no purpose: it read as a banner (video 2, opening v1) | Albert | P22, P23; every chart to scale, inside the frame, making the voice's comparison; `pipeline/qa/visual_review_prompt.md` | Gate 7 |
| 61 | Each sentence voiced on its own, so pitch and pace reset every line: "not joined up" (video 2, opening v1) | Albert | V13; passages voiced joined (on Albert's yes); R13 | Gate 8 |
| 62 | An opening with too little movement, and too slow: 3 visible changes in 25 s against the pilot's 22 in 45 s (video 2, opening v2) | Albert ("too less, too slow, not interesting, not captivating") | P26; R1 addition; `pipeline/qa/pace_check.py --opening` before Albert sees it | Auto (gate 9) |
| 63 | Pace was counted on the plan, not on the render, so a busy plan hid a still picture (video 2, opening v2) | Albert's watch | R1 addition (14 Dec 2026): pace is measured on the render with `pipeline/qa/pace_check.py`; `scripts/pre_albert.py` | Auto |
| 64 | The animation was too fast at 7-11 s: three pictures in 4 s each carrying a new number or comparison, so the viewer could not take it in (video 2, opening v3) | Albert ("too fast it doesnt let the view process it") | P27; a number or comparison picture holds ~2.5 s or more; stills check of every card with a number; pace has a floor and a ceiling | Manual (stills) |
| 65 | Three cold-review rounds (80, 83, 83) read the script by sampling; a whole-video sweep afterwards found 38 REAL (repeated facts, a choppy read, charts) (video 2, drafts 4-4b) | a fresh sweep after Albert's notes | a whole-video sweep that reads every line, run on the final draft, not only the sampled rounds (our reading; the coach is to propose a lines-read count for the cold-review prompt, which is not edited here) | Manual |
| 66 | A showrunner edit widened what a source said ("broke U.S. law or NVIDIA's own policies"); only the fresh fact review caught it (video 2, draft 5) | fresh fact review | the showrunner's edit goes through `fact_diff.py` and the same fact review as anyone's (`channel/AGENT_STANDARDS.md`, Showrunner row) | Gate 4 |
| 67 | A redrawn real person drifted to a different face (2023 Huang failed three times; P50 failed twice more) (video 2, pictures) | pictures reviews, rounds 1-4 | P24; show the approved reference drawing, never redraw a likeness from words twice | Gate 7 |
| 68 | Reviewers were given stale files and reviewed an old version as if current (video 2) | the showrunner, on reading the reports | reviews are of the CURRENT version only; every reviewer brief carries the script's sha (`channel/AGENT_STANDARDS.md`, Showrunner row) | Manual |
| 69 | Albert, 14 Dec: "You're making a lot of mistakes that should not have happened. We've already gone over this already in our repo." (our reading: agents were not reading the repo's own rules first) | Albert | `channel/AGENT_STANDARDS.md`, read first by every agent; the "First, every run" line in each agent file; `.claude/hooks/user-prompt-submit.sh` logs corrections; `scripts/pre_albert.py` | Manual + gate |

## Corrections added 14 Dec 2026 (setup review; the rows above stay as written)
Stage order: written once, in `channel/AGENT_STANDARDS.md` section 2a (the sections of `content/_template/status.md`). [stage-order: 4 > 4b > 5 > 6 > 7 > 9]
- Row 64 (Albert's v3 note): the note is longer than the quote in that row; it is in full in `channel/SCRIPT_FLAWS.md` P27 and `memory/CORRECTIONS.md`. The 2.5 s hold is our reading, not a number he gave.
- Row 69: it says `.claude/hooks/user-prompt-submit.sh` logs corrections. The hooks did not fire once in the cloud session of 14 Dec 2026, so that guard did not run. What does run: `python3 scripts/approve.py record` (writes his word in one form and into `memory/APPROVALS.md`) and `python3 scripts/state.py write` (where we are, regenerated).
- Row 65 (a sweep that reads every line): the viewer test and the sweep are not the same thing; the sweep was manual.
- Dates: work written "15 Dec 2026" on this page was done on 14 Dec 2026 US Eastern (ours, awaiting Albert; `channel/QUALITY_STANDARD.md` section 2, "Dates").
- Row 69 again (15 Dec 2026 ET): Albert came back to this lesson three more times on 14 Dec 2026 (his exact words are in `memory/CORRECTIONS.md`), ending with a request for a review of the whole setup by several agents. The answer is the setup review of 14-15 Dec 2026 (`research/process/2026-12-14_setup_review/`). What now runs, each with a test that fails without it: a repeated flaw id blocks the end of a session (`tests/test_learn_flow.py`); every content agent reads its own lesson card first (`tests/test_agents_cards.py`); a review goes through `scripts/review.py` and counts its rounds (`tests/test_review_flow.py`, `tests/test_gate_decision.py`); a change reaches main only through `scripts/ship.sh` on a green check (`tests/test_machinery_ship.py`); the state pages are generated (`tests/test_state_generated.py`). Our reading, not his words: the lesson is closed only when a video is made with fewer repeats; the scorecard (`python3 scripts/evals.py scorecard --by-video`) is where that will show.

## Video 2 (NVIDIA), full cut (16 Dec 2026; filed 17 Dec 2026 ET, after the render, in the order Albert asked for: render first, then file)
Albert asked at 22:45 ET on 16 Dec 2026: "Are you self learning and updating our rules and checklists as we make these mistakes ??" (`sessions/active/video-nvidia-jensen-huang.md`, hand notes). Each row has a checklist line (`channel/CHECKLIST.md`, `content/_template/status.md`) and an INBOX row (`evals/INBOX.md`).
| # | What went wrong (version) | Found by | Guard now | Kind |
|---|---|---|---|---|
| 70 | Stopping a render killed only `render_video.py`; its children (chunks.py, shoot.py, ffmpeg, headless Chrome) kept writing, a second run wrote the same chunk files, and two chunks broke; one with zero frames passed an ffprobe duration test (video 2, full cut) | the lead, after the render failed | `pipeline/render/engine/render_lock.py`: one render per work folder (a lock with the pid; a second run refuses while that pid runs; a stale lock is cleared); `render_video.py --stop WORK` ends the whole tree; `chunks.py` films each chunk to a temp name unique to its process and caches it only with the exact frame count; a 0-frame cache file is refused (`tests/test_pipeline_render_guard.py`) | Auto |
| 71 | A picture held 9.4 s into the Chapter 4 break (7:37) was found only by `final_check.py` after a 40-minute render (video 2, full cut) | final_check.py | `pipeline/qa/plan_holds.py` (P20): each picture's time on screen estimated from the plan and the voice timings before any filming; 8 s+ into a chapter break FAILs, 5 s+ WARNs; run by `contract_check.py --stage render` (HOLDS) and by `render_video.py` before it films the body. On the plan before the n45 fix it gives 10.0 s into the break (FAIL); after it, 7.6 s inside the chapter (LOW), where final_check measured 7.2 s LOW (`tests/test_pipeline_plan_holds.py`) | Auto (before the render) |
| 72 | A notes-only fix to `script.md` (header, a Sources line) changed the script's sha and made every saved review stale right before the voice (video 2) | the lead | gate 4 / 5 line in the checklist and the template: a notes-only fix waits until after the full render or goes in with the next scored draft. Not a script check: the sha turning every review stale on any edit is the guard working as meant; the mistake is when the edit is made (INBOX row) | Manual |
| 73 | Voice tools failed on the first real joined body: `launch_job.py --fetch` logged the cost and downloaded nothing; `pick_takes.py` wanted the take folders, not their wav subfolders; the combined `voice/sentences.json` was joined by hand (video 2, body voice) | the lead | `pipeline/voice/launch_job.py --fetch JOB_ID PREFIX --into DIR` downloads and unpacks `PREFIX/wav.tar` or `wav_seeds.tar`; `pick_takes.py` names the parent when given a wav folder; `assemble_joined.py body` writes `sentences.json` = hook + body; the full sequence in `pipeline/voice/README.md` (`tests/test_pipeline_voice_tools.py`) | Auto |
| 74 | The pictures review ran 4 rounds against the limit of 3, and the full render went ahead without Albert's decision on that box, because he asked for the full version to review (video 2) | contract_check ROUNDS-PICTURES (FAIL, already there) | a fact, not a fix: the video's status.md section 6 says it was rendered for his review with the pictures-rounds decision still open, and his watch is the review; `contract_check.py` and `pre_albert.py` still FAIL until he decides (no ask for it exists in `ops/asks.yaml` yet: the showrunner's to raise) | Manual (his decision) |
| 75 | `listen_check.py` marked 40 of 114 body sentences "to listen to" (rushed or flat endings), and no rule says what happens next (video 2, body voice) | listen_check.py | PROPOSAL, ours, awaiting Albert, NOT IN FORCE: before the render the voice producer re-voices or re-picks every NUMBER? (already 0 allowed), every UNCLEAR? on a name or a number, and every RUSHED END? or ENDS FLAT/RISING? on the last sentence of a paragraph or chapter (where the viewer hears the end); the rest go to Albert's watch as a list with times, and the count is compared with the benchmark's 49. The question to him is INBOX row i036 | Proposal |

## Video 2 (NVIDIA), Albert's watch of full video v1 (chat, 17 Dec 2026 00:38 ET; filed the same day; the rows above stay as written)
His nine notes, in his words, are in `memory/CORRECTIONS.md` and the video's `status.md` section 9. Each row has a checklist line (`channel/CHECKLIST.md`, `content/_template/status.md`) and an INBOX row (`evals/INBOX.md`).
| # | What went wrong (version) | Found by | Guard now | Kind |
|---|---|---|---|---|
| 76 | Every date was prepared as a bare number before the month ("22 January" -> "twenty-two January"); the voice rushed it and the month was lost: Albert heard "twenty two", "five march", "thirty one" at 2:46, 3:03, 5:50, 7:00, 7:49, 8:32, 11:52 and 12:50 (8 of the 9 dates; the ninth, 13 September, has the same fault) (V14; NVIDIA full video v1) | Albert | `pipeline/voice/prep_lines.py` `spoken_dates()`: "the twenty-second of January", "January the twenty-second" (splitter v1, the Buffett pilot, keeps its old reading); `contract_check.py --stage voice` DATES FAILs on any `say` in voice/lines.json with a cardinal number word right before a month (run by `scripts/pre_albert.py`); on the lines as voiced for v1 it finds all 9, on the re-prepared lines 0 (`tests/test_pipeline_spoken_dates.py`); the 9 lines re-voiced | Auto |
| 77 | An incomplete word near 10:00 ("a voice slip up error incomplete word") reached Albert; our reading, not yet confirmed by ear: passage 57, "Back in the CUDA years", where Whisper heard "Cootie" for "CUDA". listen_check only lists such a word as "to listen to", and the body listen-back of 16 Dec 2026 was not saved in the video's audits/, so it cannot be shown whether it was flagged (V4, V11; NVIDIA full video v1) | Albert | Not automatic yet: the body listen-back saved in audits/ before the render, and every flagged line holding a name, product name (CUDA, DGX) or date listened to (checklist and template lines); passage 57 re-voiced. Whether flags of this kind must be re-voiced before the render is the open question of row 75 (INBOX i036); this row's INBOX row is i040 | Manual |

## Video 2 (NVIDIA), the v2 fix of 17 Dec 2026 (dates and CUDA re-voiced; Albert watched full video v2 and had no more notes, 02:18 ET; filed the same day, added 17 Dec 2026; the rows above stay as written)
Albert, 17 Dec 2026 02:18 ET: "Okay, so I have no more notes so far, but go ahead and update our processes, checklists, and learnings for every respective agent and the repo and everything else." Each row has a checklist line (`channel/CHECKLIST.md`, `content/_template/status.md`) and an INBOX row (`evals/INBOX.md`).
| # | What went wrong (version) | Found by | Guard now | Kind |
|---|---|---|---|---|
| 78 | Whisper "small" with no prompt wrote a spoken "the twenty-second of January" as "22 January" and "CUDA" as "cootie", so its text could not prove how a date or a name was said; `pick_takes.py` picked takes on that text, and the picks of passages 14, 41 and 46 needed a close listen by ear and with medium.en; the pick for passage 57 was heard "cootie" while other takes said CUDA (V14, V4; NVIDIA v2 fix) | the lead, re-picking the retakes | `pipeline/voice/spoken_forms.py` says which forms a sentence must be heard saying (a date as "the 22nd of January", a known name as itself) and whether a heard text shows them; `pick_takes.py` hears every take of a date line (and of a line where small missed a name) again with medium.en and keeps only takes heard saying the form, else marks the line CLOSE-LISTEN; `listen_check.py --close` hears every date and known-name sentence with medium.en and flags FORM? (`tests/test_pipeline_close_listen.py`) | Auto |
| 79 | The body listen-back of 16 Dec 2026 was left in /tmp and never saved in the video's audits/, so nobody could see whether "cootie" had been flagged before the render (NVIDIA full video v1) | the lead, looking for it after Albert's note | every listen report carries a Stamp line (the sentences file's sha256, by content); `contract_check.py --stage render` LISTEN-BODY FAILs unless `audits/<date>_listen_body.md` and `audits/<date>_listen_close.md` are saved and stamped with the current `voice/body_sentences.json`, and WARNs on each FORM? left; run by `scripts/pre_albert.py --render` through contract_check (`tests/test_pipeline_close_listen.py`) | Auto |
| 80 | Retaking 10 passages of a joined body was done by hand: a subset file, four jobs, a pick, subset row N mapped back to passage K by eye, copied over the previous pick folder, re-assembled; the previous full pick lived only in /tmp, so a workspace reset would have meant re-voicing the whole body (NVIDIA v2 fix, about 45 minutes) | the lead | `pipeline/voice/retake_passages.py` `subset` (rows or words; each row keeps `full_row`) and `swap` (previous full pick copied to a NEW folder, retake row N put over passage K, refuses to write over the old pick or a missing wav; `retake.json` records it); the procedure in `pipeline/voice/README.md` (`tests/test_pipeline_retake.py`). Keeping every pick folder on Hugging Face is a rule line only until a tool does it (INBOX row) | Auto (the swap); Manual (the upload) |
| 81 | Albert's times are video times; `voice/sentences.json` restarts at 0 for the body (voice time, about 25 s, the hook's length, behind the video), so reading t0 there lands on the wrong sentence | the lead, mapping his v1 notes | `pipeline/qa/at_time.py content/<video> 2:46 ...` names the sentence playing at a video time (the review pack's timeline: hook durations, then the body shifted by them) (`tests/test_pipeline_at_time.py`) | Auto |
- (added 17 Dec 2026) Row 74 follow-up: the pictures-rounds question is now in `ops/asks.yaml` as `nvidia-pictures-rounds` (blocks: first-upload; not asked yet; raised 17 Dec 2026). Nobody answers it for him.
- (added 17 Dec 2026) Row 77 follow-up: passage 57's retake was close-listened as "CUDA" with medium.en before v2, and Albert's v2 watch had no more notes. The close listen (row 78) and the saved, stamped listen-back (row 79) are the checks that would have shown "cootie" before v1 went to him.

- (Added 17 Dec 2026, one-record review) Row 71: `plan_holds.py` now FAILs at **4.5 s** and WARNs at 3.5 s for a hold that runs into a chapter break (not the 8 s / 5 s the row states); thresholds table: channel/AGENT_STANDARDS.md section 3a.

## Video 3 (SpaceX), before the full cut (19 Dec 2026; filed the same day; the rows above stay as written)
| # | What went wrong (version) | Found by | Guard now | Kind |
|---|---|---|---|---|
| 82 | Row 29 came back. 23 of 26 drawn backgrounds kept the generator's paper margin and ink frame line (about rows 45-57 and 714-722 of 768). The prompts lacked "no border, no frame", unlike NVIDIA's, and no file was cropped. The body camera (`page_tmpl.html`) shows source rows 40-727 at zoom 1.0, and every drawn scene started there. So the cream margin and the black line showed at the top and bottom edges for about the first 20-25% of each drawn scene. Seven pictures rounds missed it because their stills sit later in each step; round 7 could only list it as "not checked" (finding 11) | the lead, testing round 7's finding 11 on a pre-film chunk (a frame 1.2 s into a drawn scene) | `pipeline/qa/border_check.py` checks every drawn scene at its start zoom, and every cover at its fixed crop (exit 1; `contract_check.py --stage render` prints BORDER; in the art-director's stage checks). SpaceX drawn scenes start at zoom 1.09 (`spec.py` SLOW), and P49's cover is cropped inside its frame (orbit_satellite_v2). For new pictures, prompt "no border, no frame", or crop the frame in the file | Gate 6-7 |
| 83 | The viewer test (round 8) failed R14 on two contracts (c96 cloud $14.1bn, c149 Starshield over $6bn) that had been on screen since pictures round 6, because the viewer test reads the script only and the p46 picture note still said "not drawn". PL72 keeps notes-only edits out until a scored draft, so the notes lagged the screens for a whole day; fact round 26 had flagged the lag as cosmetic | the viewer test, checked by the lead against the p46 card | after each pictures fix batch, the scriptwriter brings the picture notes in line with the screens in the next scored draft; a note that says an R14 item is "not drawn" while the screen draws it is REAL, not cosmetic (open: a NOTE-SCREEN diff in contract_check) | Gate 4, 6 |
| 84 | Albert accepted the viewer test as it stands (rounds box, 13:52 ET), and engine.gate_decision said gate 4 was clear, but contract_check --stage voice still FAILED VALUE_REVIEW, so the voice launch refused what he had accepted: two checks answered "may this move" differently | the lead, launching the voice re-take | contract_check check_cold_viewer reads versions.round_check accepted, the same answer as the engine (19 Dec 2026) | Gate 4-5 |
- (added 19 Dec 2026, 14:30 ET) Row 83: the NOTE-SCREEN check now exists: `pipeline/qa/note_screen.py` (contract_check NOTE-SCREEN at render and upload, a WARN for now; the scriptwriter and the art-director run it after every pictures fix batch). Albert, 19 Dec 2026 14:14 ET: "Set this agent up into our processes".
| 85 | plan_holds passed P15 (0 FAIL) while the seam check on the real timings found a 5.6 s hold into the chapter 1 break, twice: the first fix was a tag drawn UNDER a full-frame cover (page_tmpl.html draws tags before cards), and the stamp it relied on was still half faded in. plan_holds counts every step as "new on screen", whatever covers it | the seam check of the pictures pack (HIGH 3:13.4-3:19.0), the lead on render frames | a fix for a hold uses stamps or items drawn after cards when a cover is up; the seam check on the pictures pack, not plan_holds alone, is the proof (seam_stills) | Gate 7b |
| 86 | The disk filled at 15:19 mid-render (old renders of earlier videos in /tmp, 25 GB, and stale chunks in WORK); the render and the pictures pack died and restarted | the render failing at the concat | render_video.py and pictures_pack.py refuse to start under 6 GB free and list the biggest folders (disk preflight); delivered videos' temp renders are removed (ENGINE.md, 19 Dec 2026) | Gate 10 |
| 87 | Albert's "Yes" to "run pictures round 8?" was first recorded on the section-4 rounds box (the viewer's), which turned his accept of the viewer test into a no for gate 4 | the lead, checking gate_decision after the launch still refused | record a rounds word on the box of the kind he answered (section 4 = cold and viewer, section 6 = pictures); one more round = --no; check gate_decision for both sections after recording (ENGINE.md) | Gate 4, 6 |
| 88 | pace_check said 6.2 changes a minute (longest 41.6 s) on the finished file but 14.6 (18.2 s) on the pack's probe of the same page, and the slow stretches were found only after the render, at pre_albert | pre_albert PACE FAIL on the delivered cut | the pack runs the pace check on its probe before filming; the tool must give the same answer at any size (render-engineer, 19 Dec 2026) | Gate 7b, 10 |
- (added 19 Dec 2026, 17:25 ET) Row 88: the cause was the frame rate (a build of a card or bar over a second never crossed the scene threshold at 30 fps). pace_check now resamples to 5 fps and 320 px, so the file and the probe agree (SpaceX: 15.8 a minute, longest 18 s, 40 stretches over 8 s); the pictures pack writes the pace verdict at the top of map.md before any filming (tests/test_pace_invariant.py).

## Video 3 (SpaceX), Albert's watch of full video v1 (chat, 19 Dec 2026 17:52 ET; filed the same day; the rows above stay as written)
| # | What went wrong (version) | Found by | Guard now | Kind |
|---|---|---|---|---|
| 89 | Screens without information: code-drawn document pages of grey placeholder lines (2:14, 2:19) and drawn scenes with nothing to read; 8 pictures rounds passed them because no rule asked for something to read on every screen | Albert, watching v1 | RULES R15; an information check on every step (render-engineer, 19 Dec 2026); the pictures review asks it | Gate 6-7 |
| 90 | Numbers without context: chapter 5-6 gave many figures without saying what each measures or why it matters ("building" what? "investments" into what?), and "months later" had no date to count from | Albert, watching v1 | RULES R15; the scriptwriter's context check and the cold review ask every number for its context | Gate 2-4 |
| 91 | The pace felt slow next to NVIDIA (15.8 against about 26 changes a minute); the pace target of 15 let it pass | Albert, watching v1 | NVIDIA full v2 is the picture bar (R15); the pack's pace check runs before filming | Gate 7b |
| 92 | The showrunner had the voice-producer regenerate voice/lines.json in the video folder while the viewer test ran; the save rejected the review and round 9 was counted (the second voided viewer round in a day, after PL row 74-era tool edits) | review.py save (REJECTED) | nothing is written into a video folder while one of its reviews runs, generated voice files included: prep work goes to a zz copy (review.py save) | Gate 4 |
| 93 | A period word drifted: chapter 5 said "only Starlink was paying its own way" (nine months) while chapter 7 said AI made a profit in the third quarter; the viewer heard a contradiction (cold r8) | the cold and viewer reviews of 3w/3x | every figure or claim names its period (quarter, nine months, year) when another chapter speaks of the same business | Gate 2-4 |
| 94 | Plain-word glosses were written from general knowledge, not the filings: "short-term" for an 18-month bridge loan, contracts that "arrive" (the filing says "recognized"), the board "set up" a committee on the day it was only announced (source-researcher, 3w/3x) | the cold and viewer reviews of 3w/3x | a gloss is a claim: every plain-word explanation has a ledger row and source like any figure | Gate 2-3 |
| 95 | The script's Sources section fell 25-69 places behind the spoken text across three drafts (cold r8) | the cold and viewer reviews of 3w/3x | the Sources section is rebuilt with every draft (scriptwriter's linters) | Gate 3 |
| 96 | The script's own '## Changes' section carried the last review's score into the next fresh review (cold r9, viewer r10 both flagged it): a fresh reviewer must not see earlier verdicts | the cold and viewer reviews of 3w/3x | the review launch strips '## Changes' (and earlier scores) from the frozen copy, or Changes lives in drafts/ | Gate 4 |
| 97 | SpaceX v2: pictures rebuilt on draft 3x while the script was still changing; 19 paragraphs re-cut after 3y was accepted (~40 min lost), and the fact review (reads visuals/) then waits on pictures, so the voice waits too | 19 Dec 2026, Albert: "Why so long" | pictures start only on a script Albert accepted; proposal: split the fact review into script facts (gates the voice) and screen facts (gates the render) | Process |
| 98 | Pictures r9 and r10: MEANS stamps and other overlays covered titles, kickers, cards and source lines (7+ screens, two rounds); no script could see an overlap | pictures reviews r9/r10, 19 Dec 2026 | overlay_overlap.py fails any stamp over text, an edge, the Analyst or a chart (tests/test_overlay_overlap.py) | Pictures |
| 99 | A stale voice/lines.json made the pictures pack fail deep in build.py with a step-count error, and agents worked round it with /tmp wrappers | art-director hand-back, 19 Dec 2026 | pictures_pack refuses a lines.json that differs from script.md (tests/test_pack_lines_stale.py) | Pictures |
| 100 | Each fact-fix round brought new errors (r28 fixes -> r29: cash split, Anthropic source, a note): fixes were written from memory of the finding, not from the source line | fact reviews r28/r29, 19 Dec 2026 | every fix sentence quotes its exact source line in drafts/changes_log.md before it lands; the source-researcher checks it | Gate 4 |
| 101 | The page template reads stamp r=0 as its default -4 degree tilt, so 'flat' MEANS stamps tilted and were clipped at the top edge | art-director, 19 Dec 2026 | flat stamps use r=-0.1; template change to o.r ?? -4 waits for the next template refilm | Pictures |
| 102 | A panel id with digits (cust345) was read by contract_check NUMBERS as an on-screen number | art-director, 19 Dec 2026 | no digits in panel or card ids | Pictures |
| 103 | approve.py could not record the same short answer ('Yes') to a new question on one day, so Albert's word was nearly lost | showrunner, 19 Dec 2026 | approve.py record --again; ledger row keyed by source (tests/test_approve_flow.py) | Process |
| 104 | Ten pictures rounds and four fact rounds: each fresh review found a new class of fault because the rule lived only in words | Albert, 19 Dec 2026 23:32 ET | after every review, each REAL class a script can see becomes a check (with a test) before the next round | Process |
| 105 | Card source lines named a document that does not hold the card's figure (grew, cashin, bridge; anthropic in r29): written from the topic, not from the claims row; rounds 29-30 missed two | fact reviews r29/r31, 19-20 Dec 2026 | a card's source line is built from its claims rows' sources (own sums say "our arithmetic"); proposal: a check that every figure on a card has a claims row whose source the card names | Pictures |
| 106 | Document-page cards (styled as a filing) highlighted our own summary words under the filing's label (sec, prospectus, Customer B page) | fact review r33, 20 Dec 2026 | docpage_quotes.py fails a document-page highlight not found word for word in research/sources/ (tests/test_docpage_quotes.py; in contract_check pictures) | Pictures |
| 107 | The fact review's Screen sha covers spec.py and hook_page.py only, so 31 card changes in panels.py/charts.py did not mark the fact review stale; docpage_quotes accepts a quote found in any saved file | fact review r34, 20 Dec 2026 | proposal: Screen sha also hashes panels.py, charts.py and backgrounds/; docpage_quotes matches the file the card names (change between videos, it re-stamps every review) | Process |
| 108 | The SpaceX v2 render was started in the background and the workspace stopped it after the reply ended, twice (about 1 hour lost) | 20 Dec 2026, Albert: "is there a process in place" | renders run only through scripts/render_fg.sh in the foreground, in slices that resume from the chunk cache; render-engineer card | Render |

(Dated note on row 108, 20 Dec 2026 02:50 ET: slices that killed the render made it restart its final encode each time. render_fg.sh now starts the render once and only waits in slices; exit 3 means call it again at once in the same turn, and never end the turn while a render runs.)
| 109 | SpaceX v2 at 4:06: fixed-size cards with text pinned to the top left half of each card and the bottom third of the frame as bare grid; info_check only asks for something to read, not how much of the frame is used | Albert's v2 note, 20 Dec 2026 03:32 ET (screenshot) | proposal: cards size to their content, centred, larger type, a picture in spare space; a fill check (content under ~55% of frame or a card over 40% empty fails); waits for his v2 notes | Pictures |
