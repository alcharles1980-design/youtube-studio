# Status and checklist: How Warren Buffett Turned Insurance Into $176 Billion

(Dated line, 15 Dec 2026 ET (setup review): this page follows the 13 Dec 2026 template for its finished stages. Only the template boxes of stages not yet finished (package, safety, upload, after publishing) are added below; nothing is added to a finished section.)

**Now:** v6 is final and is the channel's benchmark (channel/BENCHMARK.md). Albert watched it on 13 Dec 2026 ("really good"). QA report `audits/2026-12-13_qa_report_v6.md`: 0 CRITICAL, 0 HIGH. **Waiting on Albert since 13 Dec 2026:** (1) the wording of thumbnail A (gate 11b, below); (2) the YouTube channel being created (`channel/LAUNCH.md`); (3) Albert's final yes on the package at upload (UPLOAD.md; chapters are v6's).
The boxes follow the template's checklist (rebuilt 13 Dec 2026 from the old 12 Dec list so it shows the final state). The
pilot was made before gates 1, 1b, 7b, 9, 10b, 10d and 12 existed; where a gate came later, the box says what was done.
Final file: 16:44 (1004.4 s), 1920x1080, 30 fps.

## 0. Start
- [x] Branch and session per change (git history); "Now" line kept current

## 1. Topic and research (gate 1)
- [x] Research: topic from search demand (Buffett died 1 Dec 2026; searches +511%), 12 Dec. `research/research.md` added 13 Dec after the fact with the same tool and the research done at the time
- [x] Rival videos watched with Gemini (repo root: research/video-notes/05-buffett_00.md, 05-buffett_01.md); their gaps (no float mechanism, undated figures) became the angle (R4)
- [~] Patrick Boyle's "How Economists Finally Cracked Warren Buffett" not watched (an extra R4 check suggested 12 Dec): waived, not needed for v6
- [x] Packaging: packaging.md (title candidates scored, A and B, thumbnail words, three searches), 13 Dec
- [x] Albert said yes to the topic and angle (12 Dec) and to title A (13 Dec: the researched title became A)
- [x] Brief written (brief.md)

## 2. Story outline (gate 1b)
- [x] outline.md written 13 Dec after the fact from draft 7 (the gate came out of this video's mistakes)
- [x] n/a for the pilot: no fresh-agent outline read before writing (the gate did not exist); the script's three cold reviews covered story order

## 3. Script (gates 2-3)
- [x] Hook: biggest number by 0:10; question at 0:42 (R2 says 0:30: Albert's accepted exception for this video only, 13 Dec 02:42 ET)
- [x] Fairness: the paper's own counterpoint (public stock picks did best) and the authors' AQR disclosure (R5)
- [x] Channel's own view ("our arithmetic", "in our view"); no advice; ends with the education-only line
- [x] ai_tells.py run on every draft; KNOWN-WRONG 0 (BENCHMARK); audits/ai-sound-audit.md
- [~] Sources line for every number, date, name and quote (waived for the pilot): every number matches, but the draft-7 fact review lists one unsourced claim (other insurers' bonds) and thin lines (sister company in the 1967 deal; Davidson, janitor, 4 hours; 1964/Stanton; Ringwalt's letter year). Accepted for the pilot (Albert, 13 Dec 2026: no v7)
- [x] Checked against SCRIPT_FLAWS A/B/C; flow review audits/2026-12-12_flow_review.md (12 REAL fixed)

## 4. Script cold review (gate 4)
- [x] Three rounds (audits/2026-12-13_scorecard-round1-3.md). Round 3 on draft 5: overall 80, fact integrity FAIL; its fact findings fixed in drafts 6 and 7. After three rounds Albert decided (13 Dec 02:42 ET): keep the approved opening; 80 < 85 accepted for the pilot only
- [x] Fresh fact-integrity review of draft 7 (13 Dec 2026, audits/2026-12-13_fact_review_draft7.md): **FAIL** on three claims made in words (line 67 "nobody had measured"; line 96 "had already warned"; lines 33/64 "almost no other insurer"). Numbers all match Sources. Albert decided 13 Dec 2026 20:40 ET: no v7, v6 stays as is (accepted exception for the pilot only)
- [x] fact_diff.py after every rewrite (audits/2026-12-13_fact_diff_draft4-7.txt): only intended changes

## 5. Lines (gate 5)
- [x] voice/lines.json from prep_lines.py: 176 lines, 2,695 words (hook 119); say.py --check read-back reviewed; numbers spoken naturally

## 6. Pictures (gates 6-7b)
- [x] 63 background files (55 used in v6), FLUX.2 klein 4B with style references; prompts in visuals/background_prompts.py; audited for lettering, empty halves, era (15 redrawn 12 Dec; v5 redraws *_v5)
- [x] lobby_1951: the modern monitors are gone (checked 13 Dec 2026: rotary phone and lamp only)
- [x] 17.5 picture changes a minute (280 beats, 70 paragraphs)
- [x] Named people drawn and labelled beside their own card (v5 fixes P17-P19)
- [x] Chapter bridges, late steps on last lines, first cards after the cut (v6 spec, draft-7 sync)
- [x] Check stills looked at before each render; overlap check (10 fixed 12 Dec)
- [x] Captions and cards match the script (R12), re-synced to draft 7
- [x] Pictures cold reviews on v5 (findings became flaws P17-P19); the review files themselves were not saved in audits/ (BENCHMARK notes this)
- [x] Seam and hold check on v6 (audits/2026-12-13_seams_v6.md): 0 HIGH, 4 MEDIUM (answered below), seam sheets looked at

## 7. Voice (gate 8)
- [x] Four takes a line at the R13 settings (v5, $1.85); v6 re-voiced 8 changed lines ($0.12)
- [x] Takes picked together (pick_takes.py); hook gaps by meaning (voice/hook_gaps.json); -16.2 LUFS
- [x] Listen-back: body audits/2026-12-13_v6_listen_body.md (49 of 167 lines to listen to; 0 real number misreads after normalising); hook: audits/2026-12-13_v5_listen_hook.md (hook audio unchanged since v5); the JSON files the QA report was built from are saved beside them
- [x] Hook punches and sparse effects (voice/hook_punch.json, hook_sfx.json)
- [x] Seam check run on pages built from the real v6 timings

## 8. Opening test (gate 9)
- [x] v5 opening test approved by Albert 13 Dec 2026 04:17 ET (Hugging Face render/v5-opening-test.mp4); the hook is unchanged since. `drafts/opening_test2_superseded/` is an earlier opening-test timing set (superseded; kept as history) [that test file was cleared from Hugging Face on 13 Dec 2026, step 18c; gone for good since the history was squashed that night]
  Setup review, 14 Dec 2026 ET (added; the box above is unchanged): the words Albert used to approve v5 on 13 Dec 2026 were never recorded in the repo, so this box cannot be written in the one form `**Albert (D Mon YYYY):** "his words"`, and `python3 scripts/engine.py check` prints a STOP for it. Albert has been asked to confirm the approval in one line; when he does, record it with `python3 scripts/approve.py record content/2026-12-12-buffett-real-engine --box "v5 opening test approved" --words "<his exact words>"`. Nothing is ticked or closed for him.
  (Dated correction, 15 Dec 2026 ET (final fixes): the command in the line above lacks its required flag. The full command is `python3 scripts/approve.py record content/2026-12-12-buffett-real-engine --box "v5 opening test approved" --words "<his exact words>" --source "<where and when he said it>"`. Nothing is ticked or recorded for him.)

## 9. Render and checks (gates 10-10d)
- [x] v6 render: partial re-render from v5 (15 of 70 paragraphs filmed), 16:44
- [x] Frames spot-checked; sound in sync
- [x] Final-file check (audits/2026-12-13_final_check_v6.md): 0 CRITICAL, 0 HIGH, 5 MEDIUM (answered below)
- [x] Watch-and-listen review: n/a for v6 (tested on v5, audits/2026-12-13_gemini_review_v5.md; not a gate)
- [x] QA report (audits/2026-12-13_qa_report_v6.md): 0 CRITICAL, 0 HIGH, 50 MEDIUM (answered below)
- [x] It is the benchmark (channel/BENCHMARK.md)
- [x] Albert watched v6 in full, 13 Dec 2026: "really good"; no new notes. His 8 v5 notes went into RULES / SCRIPT_FLAWS / PILOT_LESSONS

## 10. Package (gate 11)
- [x] Thumbnail A (thumbnail/make_thumbnail.py, "BUFFETT'S SECRET / $176 BILLION") and B (thumbnail/make_thumbnail_b.py, drawn caricature); both 1280x720
- [x] Title A and B in metadata.json and UPLOAD.md; $176 billion is in Sources
- [x] Description, 11 tags (was 12: `warren buffett death` removed 13 Dec, compliance review), 3 hashtags, 8 chapters from v6's timings, pinned comment, A/B pairs (metadata.json ab_test)
- [x] package_check.py: 0 FAIL, 2 WARN (title B scores 76; "buffett's alpha" is not in the first two lines: accepted)
- [x] Upload extras (gate 11b, added 13 Dec 2026): `pipeline/publish/publish_prep.py` made `captions.srt` (271 captions from the voice timings; six checked against the v6 audio with Whisper) and the "Upload-day extras" block in UPLOAD.md. The end card holds 8.8 s (the new aim is 15-20 s: waived for the pilot, no v7)
- [ ] **Albert decides** the wording of thumbnail A (compliance review, finding 1): "BUFFETT'S SECRET / $176 BILLION" beside title B's "Fortune" reads as his own wealth, but the $176 billion is Berkshire's float. Suggested: "BUFFETT'S BORROWED / $176 BILLION". Also his choice: a neutral face for the mascot on thumbnail B (finding 6) (asked 13 Dec 2026)
- [ ] Platform rules read against this video (`channel/POLICY.md`, `channel/RIGHTS.md`): the altered-content answer matches the pictures (drawn real people named; AI-made pictures); no advice wording in title, thumbnails, description or pinned comment; children's setting still "not made for kids"; any logo, wordmark or drawn likeness has its row; any music has its licence written in `media.json`. The voice statement does not say "copies no real person" until Albert has answered `channel/RIGHTS.md` question 1 (where the reference voice came from). The opening's picture `omaha_street` was made through Kie.ai, not the recorded model (`channel/RIGHTS.md` row 5, question 6)
- [ ] Safety and policy check (gate 11b): `pipeline/qa/safety_check.py` 13 Dec 2026: 0 FAIL, 5 WARN (answered below). Fresh-agent review `audits/2026-12-13_compliance_review.md`: "Fix first" on four package and document findings; three fixed the same day; finding 1 is the box above. Re-run both after Albert's decision: "Clear to publish"
- [ ] Albert's final yes on the whole package, at upload time
- (Dated line, 31 Dec 2026 ET, packager; not a tick) The package was brought up to the current standard; the ticked boxes above describe the 13 Dec version, and this is what holds now. Thumbnails: both remade at $0 from the film's own drawings, laid out like SpaceX concept 3, checked at phone size: A "BUFFETT'S / MONEY MACHINE" (new words, not yet put to him; no dollar figure), B "BUFFETT'S / OTHER PEOPLE'S MONEY" (same words, no mascot). Description rewritten (all three searches in lines 1-2), 14 tags, same titles, chapters and pinned comment; chapter starts looked at on frames of v6; `captions.srt` made again, unchanged. `package_check.py`: 0 FAIL, 2 WARN (title B scores 76, his choice; title A's $176 billion is not named as float beside thumbnail B: ask `pilot-title-a-float`; the description now says it is not his own wealth). `safety_check.py`: 0 FAIL, 5 WARN: three answered below; the other two are the ordinary words "settled" and "ill" about insurance claims, naming nobody. `contract_check.py --stage upload` shows 17 FAIL, all old gaps of the pilot (hook-only ledger, brief lines, held pictures, missing or unstamped reviews), none in the package. Outputs: `audits/2026-12-31_package_checks.txt`. The AI question is his (`yt-ai-question`): UPLOAD.md no longer answers "No" for him. The boxes left open above stay open.
- (Dated line, 31 Dec 2026 ET, packager; not a tick) The AI question is answered, which replaces what the line above says about it: No, decided by Albert, 31 Dec 2026 17:32 ET, in his words "3. No". Set in UPLOAD.md and `metadata.json` (`ai_disclosure`: false).

## 11. Store (gate 12)
- [x] Hugging Face: 13 files (final/upload-1080p.mp4, master, thumbnails A and B, previews, voice); media.json matches (checked 13 Dec)
- [x] content/INDEX.md: nothing missing. Note: the local voice/hook.wav and body.wav (git-ignored) are older copies; the current narration is on Hugging Face

- [x] Old media cleared (process step 18c): plan of 13 Dec 2026 listed 5 files, 387 MB (previews v3, v4, v5; two test renders); **Albert said yes** to the list (**Albert (13 Dec 2026):** "Yes", 22:23 ET); `apply --yes` run; 8 files, 2.7 GB remain; the plan now shows nothing to delete. History squashed the same night on his word ("Do it", 22:24 ET): 29 commits to 1, all 10 files checked identical; older versions are gone for good

- [ ] GitHub tidied (process step 18d): superseded files in `drafts/` listed for Albert; **Albert said yes** to the list (date); removed in one commit; `audits/` kept

## 12. Publish and learn
- [ ] Uploaded by Albert - video id:
- [ ] After-upload checks (UPLOAD.md extras): audience still "not made for kids"; captions track live; playlist; end screen (Subscribe + one video)
- [ ] **Albert started** the A/B test ("Title and thumbnail", the two pairs in UPLOAD.md)
- [ ] First 48 hours: replies drafted and sent to Albert, who posts them and pins the comment; his numbers logged (`python3 scripts/scoreboard.py add 2026-12-12-buffett-real-engine 48h ...`)
- [ ] A/B result logged in packaging.md
- [ ] 7-day review: numbers logged; /yt-retention on the export
- [ ] 28-day review: numbers logged; `scoreboard.py report` flags acted on (channel/GROWTH.md section 5)
- [ ] Lessons written back after publishing

## Answers to MEDIUM and WARN items
- Safety check (13 Dec 2026), 5 WARN: (1) "Know what your money costs you, and never put yourself where you can be forced to sell...": a principle said to the viewer; accepted for the pilot, new videos say lessons as what the story shows. (2) "died" in the opening: one factual, sourced, non-graphic line; check the monetisation icon after upload. (3) and (4) thumbnail A's "$176 BILLION" beside Buffett's name and title B's "Fortune": Albert's decision (section 10). (5) end card 8.8 s: waived for the pilot.
- Final check, 5 held pictures of 8-10 s (camera drift only): 7:44, 9:28, 9:38, 11:05, 12:21. Accepted for v6: each sits under one long explaining sentence with the camera moving; Albert did not flag them. BENCHMARK lists them as the bar to beat (5 or fewer).
- Seam check, 4 MEDIUM: the same holds as 9:28, 9:38, 11:05, 12:21 (accepted, as above).
- QA report, 50 MEDIUM: listen-back flags (RUSHED END, UNCLEAR, ENDS RISING) on v5 takes Albert heard and accepted in v5 and v6, plus the 5 holds above.
- coins_klein4 is used 3 times (two back-to-back hook scenes, which read as one shot, and once in the body): accepted.

## Where the big files are
Hugging Face dataset `Greattests/youtube-studio-media` (private), folder `videos/2026-12-12-buffett-real-engine/`; list in media.json.

## Spend
About $2.40 in all: voice v5 $1.85 and v6 $0.12 (sessions/costs.csv); v1-v4 about $0.40 (images on Cloudflare, test voices on a T4, Kie.ai tests $0.06; before costs were logged line by line).
