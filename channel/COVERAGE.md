# Coverage matrix: which rule or flaw has an automatic check (14 Dec 2026, setup review)

Saved from review 07 (`research/process/2026-12-14_setup_review/07_rules_docs.md`, section 3), read at commit 16f6db0 on 14 Dec 2026. Updated 15 Dec 2026 ET for the tools that exist in the work copy at commit 32c48c3 (the six builders' work combined, not yet on main): the P27 row and the "Tools added since" section at the end; every other row still describes 16f6db0. It
answers one question for each rule (R), flaw (F, M, N, V, P) ID: **does a tool give a verdict, does only a reviewer's prompt
mention it, or does it live in memory alone?** Today's coverage is a snapshot: re-run the review's `cov.py` after any new
check and update the date. IDs F, M, N, V, P are reserved for flaws; review faults are written RF-n.

Read it as: "memory only" rows are where the same mistake can come back unseen. The coach (`evals/README.md`) takes the
ordered list at the end, most valuable first, and turns each into a check or a golden case.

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
| P27 | number picture shown too briefly | P pace_check WARN FAST (0.8 s); A `NUMBER_HOLDS` in `visuals/hook_page.py` tested by `pipeline/qa/opening_check.py` (2.5 s, the hook only; added 15 Dec 2026) | test_pace_fast, tests/test_pipeline_holds.py | visual l.50 | render-eng, qc | no |

## The ten that would pay most to automate, in order (for the coach)
Same order as review 07. Each is a check that a script can make; nothing here is decided or built yet.
1. **R2 hook timing:** read the hook's word timings (voice/hook_words.json). The first number must come by 10 s and the main question (a "?" line or one marked `question: true`) by 30 s. This is the pilot's known miss (37 s).
2. **P27 number-card hold (done for the hook on 15 Dec 2026: `NUMBER_HOLDS`, `pipeline/qa/opening_check.py`; still open for the body):** in contract_check's render stage, any spec step whose text contains a digit and is on screen under 2.5 s is a FAIL (finding 7).
3. **P13 background reuse:** count `bg` across spec.py and hook_page.py; FAIL over 2 (paper excepted). About 10 lines of code.
4. **V9 / R13 speed-up:** assemble.py writes the atempo it used; pre_albert FAILs above 1.04.
5. **V13 joins:** listen_check prints the pitch jump and gap at every sentence join, which is now measured by hand in audits/*voice_trial_joined.md.
6. **F27 attribution tic:** ai_tells counts "says / by our arithmetic / according to" per 1,000 words and flags more than N.
7. **F6 / F26 spoken lists:** ai_tells flags ": a, b, c" and three-item "X, Y, or Z" lists in spoken lines so they get read aloud. They are named in Albert's v5 notes.
8. **P22 / P23 frame edges:** build.py asserts every overlay box is at least 3 vh inside the frame and every bar height is at most the chart area (audit row 10 calls this "later"; it is the cheapest single check for two of Albert's 14 Dec notes).
9. **N20 "first / record / never before":** ai_tells lists every such phrase. contract_check requires its claims row to carry `levels_checked: quarter, year` (i001 covers only the prompt).
10. **M16 one firm, two names:** ai_tells flags a sentence that has both "they" and "the insurer / company / firm / bank" (heuristic: read aloud).

## Tools added since the snapshot (15 Dec 2026 ET; in the work copy at 32c48c3, not yet on main)
| Fault the pilots showed | Check now | Where |
|---|---|---|
| P27 number held too briefly in the opening | `NUMBER_HOLDS` read from the hook page and tested on the rendered hook | `pipeline/qa/opening_check.py` |
| A review launched without the tool outputs its prompt needs; a report not in the one form; rounds not counted | `launch` refuses on a missing input and stamps six lines; `save` checks the report and logs the round; the fourth scored round of a gate needs Albert's word | `scripts/review.py` |
| An approval box ticked with an agent-written reason; his words never recorded | `record` writes his word in one form and a ledger row; `check` fails on a word typed in by hand | `scripts/approve.py`, `memory/APPROVALS.md` |
| State pages hours behind the work | `check` fails when the generated state files differ from what `write` would produce | `scripts/state.py` |
| A video file that exists only on one machine | `pre_albert.py` refuses a file not listed in `media.json` with its sha256 and not on Hugging Face | `scripts/pre_albert.py` |

