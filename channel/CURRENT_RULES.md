# Current rules, per stage (generated; do not edit by hand)

Built by `python3 scripts/rules.py build` from the rule pages (`rules.py check` fails when stale). The pages keep every line; this is one line per rule as it stands NOW. Repeats of one rule (flaw id, lesson row, checklist box) are one line; corrected and NOT-IN-FORCE lines are left out and listed at the end. Line ends: `[file]` = the check, test or golden case that names the rule, `[no check]` = none does; then sources as page:id or page:"heading" (RU RULES, SF SCRIPT_FLAWS, PL PILOT_LESSONS, CL CHECKLIST, AS AGENT_STANDARDS, PP PRODUCTION_PROCESS, EN ENGINE, all in channel/). The page wins over this summary.
Rules: 385. Left out on purpose: 11. Could not place: 8.

## 0. Start
(key `start`; 0 rules)
- (none placed)

## 1. Topic and research (gate 1)
(key `research`; 10 rules)
- **R9** Research is not copying -> RU:R9 +1
- **PL94** Plain-word glosses were written from general knowledge ... [no check] -> PL:PL94 +1
- Facts (source-researcher): contract_check --stage script; facts.py check; dates get their own value-less row -> AS:[Every stage: what]
- Topic (scout): prevideo.py no "NO DATA"; 10 title candidates linted 85+ (title.py); top ... -> AS:[Every stage: what]
- Answers one money question a normal person has ... -> CL:[Topic]
- Fits one of the nine winning formats (explain ... -> CL:[Topic]
- Proof it works: a similar video beat its ... -> CL:[Topic]
- We add something others don't: our own numbers ... -> CL:[Topic]
- Written for one viewer (retirees and savers pay ... -> CL:[Topic]
- steps 2b (the claims ledger) and 15b (the ... -> PP:[]

## 2. Story outline (gate 1b)
(key `outline`; 6 rules)
- **R8** Clean structure and ending -> RU:R8 +1
- **R14** Every company story covers how it makes ... -> RU:R14 +3
- **R27** A company story is told through its ... -> RU:R27 +2
- **PL93** A period word drifted: chapter 5 said ... [no check] -> PL:PL93 +1
- Long videos 12-16 minutes (or the blueprint's range) ... (later: this page says 12-16, channel/CONTENT_GUIDE.md says 11-17; no ...) -> CL:[Body]
- Every box in the structure checklist at the ... -> CL:[Structure]

## 3. Script (gates 2-3)
(key `script`; 104 rules)
- **R3** Every number on screen is right, dated ... -> RU:R3 +1
- **R4** Explain the mechanism properly: that is our ... -> RU:R4 +1
- **R5** Fair on anything contested -> RU:R5 +1
- **R10** Narration sounds like a person talking, not ... -> RU:R10 +5
- **R15** Every screen informs, and every number is ... -> RU:R15 +4
- **R16** Every financial number is followed by its ... -> RU:R16 +1
- **F1** Headline fragment: a "sentence" ... -> "176 billion dollars ... [contract_check] -> SF:F1
- **F2** Announcer cue or label -> "Let's put some ... [ai_tells] -> SF:F2
- **F3** Filler phrase -> Cut it and ... [ai_tells] -> SF:F3
- **F4** Stacked statements that should ... -> "When researchers took ... [ai_tells] -> SF:F4 +1
- **F5** Same unusual word or ... -> Say it once ... [ai_tells] -> SF:F5
- **F6** List read out after ... -> "whole businesses, like ... [contract_check] -> SF:F6
- **F7** Clipped parallel pair (AI ... -> "So the coins ... [known_wrong.tsv] -> SF:F7 +1
- **F8** Forced triplet or "not ... -> Two items, or ... [no check] -> SF:F8
- **F9** Section jump with no ... -> "Warren Buffett, the ... [test_agents_merge_lease] -> SF:F9
- **F10** A sentence too long ... -> Split at the ... [test_machinery_ship] -> SF:F10
- **F11** Voice switches person in ... -> "...and you might ... [no check] -> SF:F11
- **F12** Bullet-point narration: a run ... -> "Every January, a ... [no check] -> RU:[R13 Punchy, but] +1
- **F13** Overcorrection: after joining choppy ... -> Split at the ... [no check] -> SF:F13 +1
- **F14** Flat rhythm or opener ... -> Vary the length ... [ai_tells] -> SF:F14
- **F15** Self-answered short question, used ... -> At most one ... [ai_tells] -> SF:F15
- **F16** Fake suspense or sensational ... -> Let the real ... [ai_tells] -> SF:F16
- **F17** Mic-drop endings as a ... -> Use one where ... [ai_tells] -> SF:F17
- **F18** Participial tails -> Make it its ... [ai_tells] -> SF:F18
- **F19** False agency and inflated ... -> Put the person ... [ai_tells] -> SF:F19
- **F20** Vague attribution or quantity -> Name the source ... [ai_tells] -> SF:F20
- **F21** Formula closers and outlook ... -> End on a ... [ai_tells] -> SF:F21
- **F22** The same 4-word phrase ... -> Say it once ... [ai_tells] -> SF:F22
- **F23** Stock AI vocabulary -> Plain words [ai_tells] -> SF:F23
- **F24** A sentence that leans ... -> A listener who ... [no check] -> SF:F24
- **F25** A channel-context phrase that ... -> "This video is ... [ai_tells] -> SF:F25 +1
- **F26** A spoken list whose ... -> Two reasons, each ... [no check] -> SF:F26 +3
- **F27** Attribution tic: every line ... -> Speak the source ... [no check] -> SF:F27
- **F28** The climax number left ... -> Speak the story's ... [no check] -> SF:F28
- **F29** The same fact said ... -> One date per ... [ai_tells] -> SF:F29 +2
- **F30** Sales said as money ... -> Say "sales"; use ... [no check] -> SF:F30
- **M1** Says the opposite of ... -> "borrowing more cheaply ... [known_wrong.tsv] -> SF:M1 +1
- **M2** Unclear "it", "he", "his" -> "asked Buffett what ... [test_agents_merge_lease] -> SF:M2
- **M3** Wrong object -> "copy him" / ... [no check] -> SF:M3
- **M4** Reasoning that doesn't prove ... -> "It didn't shrink... ... [no check] -> SF:M4
- **M5** Word implies a false ... -> "45 years before ... [no check] -> SF:M5
- **M6** Clause attaches to the ... -> "paid 8.6 million ... [no check] -> SF:M6
- **M7** Turns one way, then ... -> "One finding cuts ... [no check] -> SF:M7
- **M8** Wrong metaphor -> "The railway has ... [no check] -> SF:M8
- **M9** Same figure used for ... -> "about two thirds... ... [no check] -> SF:M9
- **M10** Same point made twice ... -> Keep one [no check] -> SF:M10
- **M11** Time order unclear: sounds ... -> "Years before that ... [no check] -> SF:M11
- **M12** A pointer word with ... -> Name them: "spotting ... [no check] -> SF:M12 +1
- **M13** A seam: one line ... -> Make the turn ... [no check] -> SF:M13
- **M14** Time runs backwards in ... -> Tell events in ... [ai_tells] -> SF:M14
- **M15** A phrase a listener ... -> Words that can't ... [known_wrong.tsv] -> SF:M15 +1
- **M16** One company called two ... -> One name throughout ... [no check] -> SF:M16 +1
- **M17** An action given to ... -> Give the action ... [known_wrong.tsv] -> SF:M17 +1
- **M18** A word that names ... -> "...as big as ... [known_wrong.tsv] -> SF:M18 +1
- **M19** A chapter that starts ... -> Open each chapter ... [final_check] -> SF:M19 +2
- **M20** A setback named only ... -> Tell the attempt ... [no check] -> SF:M20 +1
- **M21** The title's main character ... -> Name the person ... [no check] -> SF:M21
- **M22** A comparison "turned around" ... -> Say both ratios ... [known_wrong.tsv] -> SF:M22
- **N1** The script contradicts itself [fix_rounds] -> SF:N1 +1
- **N2** The source's own wording ... [fix_rounds] -> SF:N2 +1
- **N3** Stale or wrong relative ... [fix_rounds] -> SF:N3 +1
- **N4** A number not checked ... [contract_check.yaml] -> SF:N4
- **N5** An unsourced quote [no check] -> SF:N5
- **N6** The source note and ... [versions] -> SF:N6
- **N7** Overclaim a sharp viewer ... -> "Berkshire got to ... [known_wrong.tsv] -> SF:N7
- **N8** A finding's mechanism misattributed ... -> State the source's ... [versions] -> SF:N8
- **N9** A money flow said ... -> "the money behind ... [known_wrong.tsv] -> SF:N9
- **N10** Words that go stale ... -> Name the year ... [ai_tells] -> SF:N10
- **N11** A fact changed by ... -> python pipeline/qa/fact_diff.py git:<old>:script.md ... [contract_check] -> SF:N11 +1
- **N12** A number keeps its ... -> Re-read the source ... [fact_diff] -> SF:N12
- **N13** An unsupported link between ... -> State both facts ... [known_wrong.tsv] -> SF:N13
- **N14** One year's truth said ... -> Scope it: "And ... [known_wrong.tsv] -> SF:N14
- **N15** A source note too ... -> Every Sources line ... [safety_check] -> SF:N15 +1
- **N16** A rewrite brings back ... -> Before saving any ... [approve] -> SF:N16 +1
- **N17** A quote moved out ... -> Say a quote ... [pre_albert] -> SF:N17
- **N18** A "because" or "grew ... -> State what happened ... [known_wrong.tsv] -> SF:N18
- **N19** A paraphrase that widens ... -> Keep the filing's ... [known_wrong.tsv] -> SF:N19
- **N20** A "first" checked at ... -> For any "first" ... [contract_check] -> SF:N20
- **PL14** Most fixes were structural, so the script ... [no check] -> PL:PL14
- **PL21** A reviewer "failed" a correct fact (the ... [no check] -> PL:PL21
- **PL39** The pilot's numbers and words written into ... [no check] -> PL:PL39
- **PL95** The script's Sources section fell 25-69 places ... [no check] -> PL:PL95 +1
- **PL96** The script's own '## Changes' section carried ... [no check] -> PL:PL96 +1
- **PL100** Each fact-fix round brought new errors (r28 ... [contract_check] -> PL:PL100 +1
- **PL102** A panel id with digits (cust345) was ... [card_sources] -> PL:PL102 +1
- **PL103** approve.py could not record the same short ... [approve] -> PL:PL103 +1
- **PL105** PILOT_LESSONS 105 -> card source line comes from ... [card_sources] -> PL:PL105 +1
- **PL106** Document-page cards (styled as a filing) highlighted ... [contract_check] -> PL:PL106 +1
- **PL111** PILOT_LESSONS 111 -> event scenes only where the ... [card_sources] -> PL:PL111 +1
- **PL112** SpaceX v3: scenes with a subject (satellites ... [scene_events] -> PL:PL112 +1
- **PL132** SpaceX v3 draft 4: the pace cutaway ... [no check] -> PL:PL132 +1
- **PL184** spend_check summed both the ESTIMATE and the ... [spend_check] -> PL:PL184 +1
- **PL217** Nothing checked that a quote was really ... [contract_check] -> PL:PL217 +1
- **PL218** A hand-typed filing number was never compared ... [test_xbrl_match] -> PL:PL218 +1
- **PL235** A shortened label lost its noun and ... [card_sources] -> PL:PL235 +1
- **PL236** Screens too crowded to read were found ... [legibility] -> PL:PL236 +1
- Decisions that wait on Albert (chief-of-staff; added 31 Dec 2026): python3 scripts/chief.py check PASS; every decision names its reason, its evidence ... -> AS:[Every stage: what]
- Worked example with real numbers, or two people ... -> CL:[Body]
- Covers the strongest objection (what a sharp viewer ... -> CL:[Body]
- One or two light jokes -> CL:[Body]
- No "wait for the end" teasing -> CL:[Body]
- on trial) Every number, date and quote has ... -> CL:[Rules (channel/RULES.md, from]
- Row 69: it says .claude/hooks/user-prompt-submit.sh logs corrections. The ... -> PL:[Corrections added 14]
- after the script lands and before the first ... -> PP:[Phase 2. Script]

## 4. Script cold review (gate 4)
(key `cold-review`; 15 rules)
- **R11** Every script gets a cold review against ... -> RU:R11 +1
- **PL65** Three cold-review rounds (80, 83, 83) read ... [no check] -> PL:PL65
- **PL66** A showrunner edit widened what a source ... [no check] -> PL:PL66
- **PL84** Albert accepted the viewer test as it ... [no check] -> PL:PL84 +1
- **PL87** Albert's "Yes" to "run pictures round 8?" ... [no check] -> PL:PL87 +1
- **PL92** The showrunner had the voice-producer regenerate voice/lines.json ... [no check] -> PL:PL92 +1
- **PL107** PILOT_LESSONS 107 -> after any card change, run ... [no check] -> PL:PL107 +1
- **PL233** Fact reviews of the screens failed round ... [precheck] -> PL:PL233 +1
- Reviews (cold-reviewer, fact-checker, compliance-officer, viewer test, pictures review): 85+ and facts OK on the final draft; viewer test PASS ... -> AS:[Every stage: what]
- Earlier: "you've missed all of this after telling ... -> AS:[Albert's corrections that]
- Story outline (outline.md) reviewed before the script; script ... -> CL:[Rules (channel/RULES.md, from]
- Row 65 (a sweep that reads every line) ... -> PL:[Corrections added 14]
- Row 69 again (15 Dec 2026 ET): Albert ... -> PL:[Corrections added 14]
- these are the five gating approvals. The template ... -> PP:[]
- "Change the rule you can do 7 rounds ... -> RU:[R11 Every script]

## 4b. Opening (hook only; gate 9, Phase 2b of channel/PRODUCTION_PROCESS.md)
(key `opening`; 10 rules)
- **R2** Hook: a huge number made concrete, then ... -> RU:R2 +1
- **P25** A number card that ... -> No number card ... [no check] -> SF:P25
- **P27** Too fast to take ... -> Fast cuts for ... (later: his v3 note is in full in channel/SCRIPT_FLAWS.md ...) [chart_complete] -> RU:[R1 Pace: the] +5
- **PL81** Albert's times are video times; voice/sentences.json restarts ... [at_time] -> PL:PL81 +1
- **PL220** Review and patch loops: the cloud path ... [fix_rounds] -> PL:PL220 +1
- **PL234** An opening filmed seven times: each review ... [legibility] -> PL:PL234 +1
- Added 22 Dec 2026, docs/QUALITY_SYSTEM.md Q12; applies when ... -> EN:[Faster production: parallel]
- 30 ET ("yes, you can work on that ... -> PP:[]
- for a video with his topic message on ... -> PP:[Phase 2b. Hook]
- the pictures pack and the listen-back named in ... -> PP:[Phase 2b. Hook]

## 5. Lines (gate 5)
(key `lines`; 1 rules)
- **PL99** A stale voice/lines.json made the pictures pack ... [pictures_pack] -> PL:PL99 +1

## 6. Pictures (gates 6-7b)
(key `pictures`; 75 rules)
- **R1** Pace: the picture changes every 2-4 seconds -> RU:R1 +3
- **R6** People: named, drawn, never photographed -> RU:R6 +1
- **R7** Visual language (what works, in our style) -> RU:R7 +1
- **R12** The pictures are checked against the script ... -> RU:R12 +1
- **R17** Documentary pictures, not presentation slides: variety and ... -> RU:R17 +1
- **R18** Documentary imagery: varied, moving, real; text that ... -> RU:R18 +3
- **R19** Visibly different pictures, about twice as many ... -> RU:R19 +2
- **P1** Fake lettering in AI ... -> Look at every ... [ledger_drawn] -> SF:P1 +1
- **P2** Half-empty frame -> Look at every ... [ledger_drawn] -> SF:P2
- **P3** Wrong-era objects or people -> Look at period ... [test_picture_versions] -> SF:P3
- **P4** Style reference copied -> One reference plus ... [no check] -> SF:P4
- **P5** Cards hidden under the ... -> render_video.py --stills [seam_stills] -> SF:P5 +2
- **P6** On-screen text out of ... -> Grep spec.py and ... [no check] -> SF:P6 +1
- **P7** An overlay step lost ... -> The step check ... [no check] -> SF:P7
- **P8** The picture suggests the ... -> Draw every person ... [no check] -> SF:P8 +1
- **P9** AI pictures with a ... -> Crop the border ... [test_kb] -> SF:P9
- **P10** A chart label or ... -> Read every chart ... [no check] -> SF:P10
- **P11** One overlay held over ... -> One overlay per ... [no check] -> SF:P11 +1
- **P12** Half-empty paper frame: a ... -> Give every paper ... [no check] -> SF:P12 +1
- **P13** Same background used again ... -> At most twice ... [no check] -> SF:P13
- **P14** A chart that undercuts ... -> Linear scale unless ... [no check] -> SF:P14
- **P15** Text wrapping badly or ... -> Shorten or widen ... [no check] -> SF:P15 +2
- **P16** A source line that ... -> Primary source first ... [no check] -> SF:P16
- **P17** A counter animation that ... -> Start the count ... [no check] -> SF:P17 +1
- **P18** A named person's card ... -> Draw the named ... [no check] -> SF:P18
- **P19** A stamp running past ... -> Check every changed ... [seam_stills] -> SF:P19
- **P20** A picture that sits ... -> A new step ... (later: plan_holds.py now FAILs at 4.5 s into a ...) [contract_check] -> SF:P20 +5
- **P21** A muddy transition: the ... -> Clean cut at ... [final_check] -> SF:P21 +1
- **P22** A chart not to ... -> Every chart drawn ... [chart_complete] -> RU:[R7 Visual language] +5
- **P23** A card, stamp or ... -> Keep every overlay ... [no check] -> SF:P23
- **P24** A real person redrawn ... -> Draw one approved ... [no check] -> SF:P24 +1
- **P28** The same image, setting ... -> Every image once ... [contract_check] -> SF:P28 +3
- **P29** Camera motion in place ... -> Each picture shows ... [no check] -> SF:P29 +2
- **P30** Pictures flashing by with ... -> Scenes of one ... [no check] -> SF:P30 +3
- **P31** A bent, cut or ... -> Every made picture ... [no check] -> SF:P31 +3
- **P32** A label repeated on ... -> No ILLUSTRATION label ... [scene_facts] -> SF:P32 +3
- **PL82** Row 29 came back. 23 of 26 ... [border_check] -> PL:PL82 +1
- **PL97** PILOT_LESSONS 97 -> pictures start only on a ... [contract_check] -> PL:PL97 +1
- **PL98** Pictures r9 and r10: MEANS stamps and ... [overlay_overlap] -> PL:PL98 +1
- **PL101** The page template reads stamp r=0 as ... [no check] -> PL:PL101 +1
- **PL104** Ten pictures rounds and four fact rounds ... [no check] -> PL:PL104 +1
- **PL109** PILOT_LESSONS 109 -> content fills the frame, no ... [contract_check] -> PL:PL109 +1
- **PL113** SpaceX v3: fact-safe generic scenes became ~80% ... [overlay_overlap] -> PL:PL113 +1
- **PL114** SpaceX v3: subject scenes matched by keyword ... [scene_events] -> PL:PL114 +1
- **PL115** The pictures pack's check copy took only ... [pictures_pack] -> PL:PL115 +1
- **PL134** map.md printed the raw HTML of a ... [test_map_card_words] -> PL:PL134 +1
- **PL150** SpaceX v3: the same few scenes and ... [unique_images] -> PL:PL150
- **PL151** Scenes of real things (rockets, Dragon, factories) ... [archive_sources] -> PL:PL151
- **PL152** Backgrounds sat still for seconds (a parked ... [no check] -> PL:PL152
- **PL161** A picture used for the first time ... [test_r18_imagery_tools] -> PL:PL161 +1
- **PL163** SpaceX v4: the pack said longest still ... [pace_probe] -> PL:PL163 +1
- **PL170** A video branch committed its background images ... [no check] -> PL:PL170 +1
- **PL180** Albert, after SpaceX v3 and v4: 4 ... [near_copy] -> PL:PL180 +1
- **PL181** A picture in a different file can ... [scene_similarity] -> PL:PL181 +1
- **PL182** Pictures came in the same framing and ... [shot_kind] -> PL:PL182 +1
- **PL200** The machine restarted four times in one ... [stepstate] -> PL:PL200 +1
- **PL202** The pictures pack deleted its work folder ... [stepstate] -> PL:PL202 +1
- **PL204** The chunk key hashed one picture file ... [test_chunks_key] -> PL:PL204 +1
- **PL206** Every picture of the video was decoded ... [mem_check] -> PL:PL206 +1
- **PL207** Repeated pictures and layout failures were found ... [pictures_pack] -> PL:PL207 +1
- **PL223** Heavy jobs overlapped on one small machine ... [test_heavy_lock] -> PL:PL223 +1
- Delivers points in the order promised, each with ... -> CL:[Body]
- Every number is right, dated and sourced; every ... -> CL:[Body]
- Simple, clean 2D animation and charts in our ... -> CL:[Look and sound]
- AI disclosure box ticked if realistic AI footage ... -> CL:[Look and sound]
- R18a -> no scene image used twice, a ... -> CL:[Documentary imagery, R18]
- R18b -> every archive item has a visuals/sources.yaml ... -> CL:[Documentary imagery, R18]
- R18c (changed 28 Dec 2026) -> no parallax ... -> CL:[Documentary imagery, R18]
- seam_stills.py: hold map 0 HIGH; every MEDIUM answered ... -> CL:[Before the render]
- Each chapter: bridge line in, a late step ... -> CL:[Before the render]
- order only after the scene plan places each ... -> PP:[Phase 3. Pictures]
- python3 pipeline/render/scene/new_video.py content/<folder> ... makes the start and ... -> PP:[Phase 3. Pictures]
- step 8b, before row 10. -> PP:[Phase 3. Pictures]
- rows 10-11 in one command, python3 pipeline/qa/pictures_pack.py content/<folder> ... -> PP:[Phase 3. Pictures]
- bash scripts/after_voice.sh content/<folder> runs the free gates, then ... -> PP:[Phase 3. Pictures]

## 7. Voice (gate 8)
(key `voice`; 27 rules)
- **R13** Punchy, but it must flow (Albert, 13 ... (later: Albert made joined passages the STANDARD, "It should ...) -> RU:R13 +5
- **V1** Years read as plain ... -> say.py (done) [no check] -> SF:V1 +1
- **V2** Names and abbreviations misread -> PRON list in ... [test_r18_clips_check] -> SF:V2
- **V3** Numbers read like a ... -> prep_lines.py: "a hundred ... [test_card_overlap] -> SF:V3
- **V4** Words dropped or changed -> pipeline/qa/listen_check.py [listen_check] -> SF:V4 +3
- **V5** Even pauses -> assemble.py pause rules [scene_limits] -> SF:V5
- **V6** Lines sound like different ... -> pipeline/voice/pick_takes.py picks the ... [no check] -> SF:V6 +1
- **V7** A statement ends going ... -> pick_takes.py penalises rising ... [no check] -> SF:V7
- **V8** One fixed tiny gap ... -> Gaps by meaning ... [no check] -> SF:V8
- **V9** Sped up too much -> At most ~1.04 ... [no check] -> SF:V9
- **V10** A number dropped or ... -> listen_check.py now compares ... [no check] -> SF:V10 +1
- **V11** A slurred or mis-said ... -> listen_check.py now flags ... [no check] -> SF:V11 +2
- **V12** A last word squeezed ... -> listen_check.py now flags ... [no check] -> SF:V12 +1
- **V13** A sentence-by-sentence read: every ... -> Voice whole passages ... (later: his words are recorded in content/2026-12-14-nvidia-jensen-huang/handoff/10-sweep-to-scriptwriter.md, not in ...) [join_check] -> RU:[R1 Pace: the] +4
- **V14** A date said as ... -> A date is ... [contract_check] -> SF:V14 +6
- **V15** The whole narration is ... -> A tone, pace ... [first_chapter] -> RU:[R13 Punchy, but] +4
- **V16** A distant voice, as ... -> Albert preferred the ... [no check] -> SF:V16 +1
- **V17** A breath or mouth ... -> Every pause of ... [first_chapter] -> SF:V17
- **V18** A scrap of voice ... -> Every take's first ... [contract_check] -> SF:V18 +4
- **V19** A muffled voice (Albert ... -> pipeline/render/engine/voice_sound.py finishes every ... [test_voice_sound] -> SF:V19
- **PL28** False number flags ("a hundred" for 100 ... [no check] -> PL:PL28
- **PL69** Albert, 14 Dec: "You're making a lot ... [test_lessons_inbox] -> PL:PL69
- **PL72** A notes-only fix to script.md (header, a ... [no check] -> PL:PL72 +1
- **PL73** Voice tools failed on the first real ... [test_pipeline_voice_tools] -> PL:PL73 +1
- **PL79** The body listen-back of 16 Dec 2026 ... [contract_check] -> PL:PL79 +1
- No music until Albert picks a licensed track ... -> CL:[Look and sound]
- "too monotonous", "some kind of distant sounding voice" ... -> RU:[R13 Punchy, but]

## 8. Opening test (gate 9)
(key `opening-test`; 7 rules)
- **P26** An opening that looks ... -> Build the opening ... [pre_albert] -> SF:P26 +3
- python3 scripts/pre_albert.py content/<folder> --opening WORK/opening-test.mp4 PASS, the contact ... (later: for a video with his topic message on ...) -> CL:[First 30 seconds]
- Opens on a big number made concrete by ... -> CL:[First 30 seconds]
- Says why it matters to the viewer's own ... -> CL:[First 30 seconds]
- Says what the video will answer ("three reasons" -> CL:[First 30 seconds]
- One line of credibility: who is talking or ... -> CL:[First 30 seconds]
- "too less, too slow, not interesting, not captivating. ... -> RU:[R1 Pace: the]

## 9. Render and checks (gates 10-10d)
(key `render`; 41 rules)
- **R20** Production machinery: restart-proof, measured, content-keyed, two paths ... -> RU:R20
- **PL70** Stopping a render killed only render_video.py; its ... [test_pipeline_render_guard] -> PL:PL70 +1
- **PL74** The pictures review ran 4 rounds against ... [no check] -> PL:PL74 +1
- **PL86** The disk filled at 15:19 mid-render (old ... [no check] -> PL:PL86 +1
- **PL88** pace_check said 6.2 changes a minute (longest ... [no check] -> PL:PL88 +1
- **PL108** The SpaceX v2 render was started in ... [test_render_fg] -> PL:PL108 +1
- **PL110** PILOT_LESSONS 110 -> pace from full screens, not ... [contract_check] -> PL:PL110 +1
- **PL116** Full renders (40+ minutes) were filmed before ... [contract_check] -> PL:PL116 +1
- **PL117** A look at the whole film needed ... [test_speedup_draft_clean] -> PL:PL117 +1
- **PL118** Fresh reviews were launched, and rounds spent ... [precheck] -> PL:PL118 +1
- **PL119** The disk (about 3 GB free) filled ... [deliver] -> PL:PL119 +1
- **PL162** A parallax far plate with the near ... [test_r18_imagery_tools] -> PL:PL162 +1
- **PL171** The disk filled during a long ship ... [test_ship_fast] -> PL:PL171 +1
- **PL201** ETAs were guessed ("about 50 minutes") with ... [stagetime] -> PL:PL201 +1
- **PL205** Pages loaded Anton and Inter from Google ... [test_no_external_fonts] -> PL:PL205 +1
- **PL208** The first cloud render died at once ... [test_cloud_render] -> PL:PL208
- **PL210** A glyph missing from the bundled fonts ... [test_no_external_fonts] -> PL:PL210 +1
- **PL211** ship.sh printed "pending" after the PR had ... [test_ship_status] -> PL:PL211 +1
- **PL212** Status lines were inferred from a process ... [pictures_pack] -> PL:PL212 +1
- **PL213** Local chunks were filmed with whatever Playwright ... [test_chunks_key] -> PL:PL213 +1
- **PL215** PILOT_LESSONS 215 -> the cloud orchestrator keeps one ... [no check] -> CL:[Production machinery, R20]
- **PL219** A claim row could rest on a ... [evidence_check] -> PL:PL219 +1
- **PL221** Tests were added with fixes without ever ... [failfirst] -> PL:PL221 +1
- **PL222** Progress was stated from a process or ... [evidence_lint] -> PL:PL222 +1
- **PL224** Two branches minted the same rule, lesson ... [ids] -> PL:PL224 +1
- **PL232** The film stopped 3 s after its ... [no check] -> PL:PL232 +1
- Checks on the render (qc-inspector): pace_check.py on the render (numbers: section 3a); the five checks ran ... -> AS:[Every stage: what]
- Compared row by row with channel/BENCHMARK.md: nothing worse ... -> CL:[After the render]
- R18f/g/h -> at most 10 AI clips, key ... -> CL:[Documentary imagery, R18]
- R20z (22 Dec 2026) -> the full render ... -> CL:[Production machinery, R20]
- R21f (23 Dec 2026) -> cloud and local ... -> CL:[Production machinery, R20]
- R21g (23 Dec 2026) -> a failed cloud ... -> CL:[Production machinery, R20]
- final_check.py on the master: no held picture running ... -> CL:[After the render]
- qa_report.py: one report in audits/ with no open ... -> CL:[After the render]
- python3 scripts/pre_albert.py content/<folder> --render WORK/final.mp4 PASS, then stills ... (later: it is sent only by the showrunner through ...) -> CL:[After the render]
- reviews that decode a cut (the opening review's ... -> PP:[Phase 5. Render]
- step 14 no longer needs the copy of ... -> PP:[Phase 5. Render]
- never copy it; the render picks voice/hook_mix.wav itself ... -> PP:[Phase 5. Render]
- who does each step, where the "Who" column ... -> PP:[Phase 5. Render]
- the analyst's steps are 18e, 19b and 20-22c ... -> PP:[Phase 5. Render]
- from 17 Dec pipeline/qa/plan_holds.py FAILs at 4.5 s ... -> SF:[Added 17 Dec]

## 10. Package (gate 11, channel/PACKAGING.md)
(key `package`; 25 rules)
- **PL131** SpaceX v3 draft 4: the big-number card ... [card_overlap] -> PL:PL131 +1
- **PL203** Three different sums of costs.csv; a union-merged ... [spend] -> PL:PL203 +1
- **PL216** SpaceX spend read $3.69 for $4.14: minute-stamped ... [no check] -> PL:PL216 +1
- Package (packager), safety (compliance-officer): package_check; safety_check -> AS:[Every stage: what]
- About 10 words, with a clear payoff, a ... -> CL:[Title]
- At most one word in capitals, for stress -> CL:[Title]
- Title and thumbnail say different things that fit ... -> CL:[Title]
- The promise is fully kept in the video -> CL:[Title]
- One big idea, readable on a phone at ... -> CL:[Thumbnail]
- Five words or fewer (three is better), saying ... -> CL:[Thumbnail]
- A face showing a clear emotion (no real ... -> CL:[Thumbnail]
- Or one simple chart, ideally past vs now ... -> CL:[Thumbnail]
- One device at most: a split "vs", an ... -> CL:[Thumbnail]
- Red for danger, yellow for the key word ... -> CL:[Thumbnail]
- Two thumbnails, both in the film's own realistic ... -> CL:[Thumbnail]
- Title A (Albert approved) and B from the ... -> CL:[Packaging (gate 1]
- Thumbnails A and B in the film's own ... -> CL:[Packaging (gate 1]
- Description's first two lines carry the three searches ... -> CL:[Packaging (gate 1]
- package_check.py 0 FAIL; A/B test planned, then logged ... -> CL:[Packaging (gate 1]
- pipeline/publish/publish_prep.py: captions.srt from the voice timings; the "Upload-day ... -> CL:[Safety and upload]
- End card's time on screen noted (aim 15-20 ... -> CL:[Safety and upload]
- pipeline/qa/safety_check.py 0 FAIL, every WARN answered: no advice ... -> CL:[Safety and upload]
- Fresh-agent compliance review (pipeline/qa/compliance_review_prompt.md): "Clear to publish" -> CL:[Safety and upload]
- "Yes..." to deleting scratch chunks and job bundles ... -> PP:[Phase 6. Package]
- title A and thumbnail A repeat each other's ... -> PP:[Phase 6. Package]

## 11. Store (gate 12)
(key `store`; 0 rules)
- (none placed)

## 12. Publish and learn (process phases 6-7)
(key `publish`; 12 rules)
- Results (analyst): numbers logged with scoreboard.py add, report read; each retention drop tied ... -> AS:[Every stage: what]
- Closes with what to watch next, or the ... -> CL:[Ending and after]
- Asks one specific question for the comments -> CL:[Ending and after]
- "Educational only. Not investment advice." -> CL:[Ending and after]
- Pinned comment with sources, and later a sponsor ... -> CL:[Ending and after]
- Scam-bot comments hidden in the first 48 hours -> CL:[Ending and after]
- Retention checked at 7 days (/yt-retention); the lesson ... -> CL:[Ending and after]
- After upload: audience still "not made for kids" ... -> CL:[Ending and after]
- Numbers logged at 48 hours, 7 days and ... -> CL:[Ending and after]
- R18i -> a realistic AI scene or clip ... -> CL:[Documentary imagery, R18]
- no step was changed. Across videos, the project-manager ... -> PP:[Phase 7. Learn]
- "comprehensively review these processes and optimize them starting ... -> PP:[Phase 7. Learn]

## Every stage (cross-cutting)
(key `every`; 52 rules)
- **PL40** A three-seed voice job ran ~2.5 h ... [no check] -> PL:PL40
- **PL41** A worker restart killed a long local ... [no check] -> PL:PL41
- **PL42** The voice job crashed on ONLY; takes ... [no check] -> PL:PL42
- **PL43** A full re-render took ~80 min for ... [no check] -> PL:PL43
- **PL44** The chunk cut started one frame late ... [no check] -> PL:PL44
- **PL45** freezedetect missed held pictures (the camera drift ... [no check] -> PL:PL45
- **PL46** Stale chapter times in metadata.json raised a ... [no check] -> PL:PL46
- **PL47** A Gemini watch-and-listen review caught none of ... [no check] -> PL:PL47
- **PL48** Docs went stale and contradicted each other ... [no check] -> PL:PL48
- **PL49** Albert found eight problems the checks had ... [no check] -> PL:PL49
- **PL50** A rewrite added a claim made in ... [no check] -> PL:PL50
- **PL51** The package gave one thumbnail a dollar ... [no check] -> PL:PL51
- **PL52** A tag (warren buffett death) for something ... [no check] -> PL:PL52
- **PL53** The description named the synthetic voice but ... [no check] -> PL:PL53
- **PL54** The end card is on screen for ... [no check] -> PL:PL54
- **PL55** A lesson said as an instruction to ... [no check] -> PL:PL55
- **PL56** The clip that is the channel's voice ... [test_review_1217_loop] -> PL:PL56
- **PL57** The repo's own check never ran in ... [no check] -> PL:PL57
- **PL58** Old versions piled up on Hugging Face ... [no check] -> PL:PL58
- **PL68** Reviewers were given stale files and reviewed ... [no check] -> PL:PL68
- **PL80** Retaking 10 passages of a joined body ... [test_pipeline_retake] -> PL:PL80 +1
- **PL133** SpaceX v3 draft 4: half-empty paper panels ... [frame_fill] -> PL:PL133 +1
- Training (coach): each new lesson has a golden case that fails today and ... -> AS:[Every stage: what]
- Showrunner: every agent brief starts "Read channel/AGENT_STANDARDS.md and your agent file first" ... -> AS:[Every stage: what]
- Whole operation (project-manager; added 17 Dec 2026): python3 scripts/pm.py check exit code and the REAL list are in ... -> AS:[Every stage: what]
- 2-3 uploads a week, steady -> CL:[Channel]
- One clear series name and look, so videos ... -> CL:[Channel]
- No investment advice, ever: explain, never tell people ... -> CL:[Channel]
- One written form, for every box of his ... -> CL:[Albert's word on]
- these are the gating approvals. His other yeses ... -> EN:[Albert's five approvals]
- 30 ET ("yes, you can work on that ... -> EN:[Albert's five approvals]
- "Build out option 2") Before any question goes ... -> EN:[Albert's five approvals]
- Dated line, 23 Dec 2026 ET, under the ... -> EN:[The brakes (the]
- Dated line, 23 Dec 2026 ET, under the ... -> EN:[The brakes (the]
- the Claude Code hooks, publish_guard.py included, did not ... -> EN:[The brakes (the]
- python3 scripts/review.py launch|save counts the scored rounds from ... -> EN:[The brakes (the]
- continuity/PROTOCOL.md now says a session schedules its own ... -> EN:[Running without anyone]
- "Okay, switch on the overnight engine and increase ... -> EN:[Running without anyone]
- Hand-over of the SpaceX video to the engine. ... -> EN:[Running without anyone]
- the unattended pass is PAUSED from 22 Dec ... -> EN:[Running without anyone]
- for a video with his topic message on ... -> EN:[Working while Albert]
- voice-producer (hook lines and hook voice), art-director (visuals/hook_page.py) ... -> EN:[Working while Albert]
- Added 17 Dec 2026, orchestration and project management) ... -> EN:[Working while Albert]
- Added 17 Dec 2026, structure review; corrects the ... -> EN:[Working while Albert]
- in the project-manager line above.) An answered ask ... -> EN:[Working while Albert]
- Added 17 Dec 2026, structure review; extends section ... -> EN:[Working while Albert]
- Added 17 Dec 2026, structure review.) Section 12's ... -> EN:[Working while Albert]
- Added 19 Dec 2026 (the SpaceX body, first ... -> EN:[Faster production: parallel]
- Dates: work written "15 Dec 2026" on this ... -> PL:[Corrections added 14]
- channel/GROWTH.md. The one-time channel setup: channel/LAUNCH.md. Added 13 ... -> PP:[]
- the skeleton, what is ours, followed every time) ... -> PP:[]
- IDs F, M, N, V and P are ... -> SF:[Added 14 Dec]

## Left out on purpose
- superseded: (Added 14 Dec 2026 (setup review): at most 3 ... -> CL:[Rules (channel/RULES.md, from] (replaced by DL-e6911bd2)
- not in force: PILOT_LESSONS 75 -> PROPOSAL, not in force: re-voice UNCLEAR? ... -> CL:[Look and sound]
- superseded: PILOT_LESSONS 208 -> cloud path hardening (cloud tests; the ... -> CL:[Production machinery, R20] (replaced by R20z)
- superseded: PILOT_LESSONS 209 -> path switch, local by default (test_render_path_switch) -> CL:[Production machinery, R20] (replaced by R20z)
- superseded: PILOT_LESSONS 214 -> the cloud path is off unless ... -> CL:[Production machinery, R20] (replaced by R20z)
- not in force: listen_check.py marked 40 of 114 body sentences "to listen ... -> PL:PL75
- superseded: No way to choose where chunks are filmed; cloud ... -> PL:PL209 (replaced by R20z)
- superseded: Six review rounds each found another way the cloud ... -> PL:PL214 (replaced by R20z)
- superseded: The cloud path was rewritten as one run record ... -> PL:PL215 (replaced by R20z)
- superseded: (Dated line, 18 Dec 2026 ET (Albert, chat 15:32 ... -> RU:[R11 Every script] (replaced by RULES.md:113 ("This replaces the 5 above"))
- not in force: V12 (rushed or flat endings): what happens to listen_check's ... -> SF:[Added 17 Dec]

## Could not place
Dated or rule lines the script could not give a stage (heuristic parsing); read them on their pages.
- R18d -> 6+ named layout types, none over 20% of screen time, at most 2 in ... -> CHECKLIST.md:217 (Documentary imagery, R18 (added 20 Dec ...)
- R18e -> every text box inside its container and clear of other text, measured on the ... -> CHECKLIST.md:218 (Documentary imagery, R18 (added 20 Dec ...)
- PILOT_LESSONS 172 -> run ship.sh --preflight-fast before any full ship; fix all failures together (test_ship_fast) -> CHECKLIST.md:223 (Documentary imagery, R18 (added 20 Dec ...)
- Text overlapped other text or ran out of its card; it reached a review each time -> PILOT_LESSONS.md:249 (Video 3 (SpaceX), Albert's watch of ...)
- AI clips and GPU jobs could spend and use models with no record, and a non-commercial ... -> PILOT_LESSONS.md:250 (Video 3 (SpaceX), Albert's watch of ...)
- Realistic AI scenes or clips could go out without the altered-content label -> PILOT_LESSONS.md:251 (Video 3 (SpaceX), Albert's watch of ...)
- Four full ships of about 25 minutes each stopped at the very end on a missing ... -> PILOT_LESSONS.md:255 (Video 3 (SpaceX), Albert's watch of ...)
- Quality system: stop error loops (Albert, 21 Dec 2026; a standing rule for all work in ... -> RULES.md:261 (R21 Quality system: stop error loops ...)
