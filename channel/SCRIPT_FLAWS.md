# Known flaws: the list every script, voice-over and video is checked against

Started 12 Dec 2026, from Albert's notes on the first video (the Buffett "real engine" pilot) and an independent cold review.
**Add every new flaw that Albert or a reviewer finds, with its real example, in the same session** (rule R11).
Each entry gives an ID, what is wrong, a real wrong/right pair and how to check it. `pipeline/qa/ai_tells.py` checks
the ones marked [auto]; the rest need a person or a fresh-context reviewer reading aloud.

## A. Spoken style: it must sound like one person talking (rule R10)

| ID | Flaw | Wrong (real example) | Right | Check |
|---|---|---|---|---|
| F1 | Headline fragment: a "sentence" with no verb | "176 billion other people's money." / "Cheaper than lending to the safest borrower in the world." | "176 billion dollars of other people's money." / "That means Berkshire was borrowing more cheaply than the US government itself." | [auto] R10 FRAGMENTS |
| F2 | Announcer cue or label | "Put numbers on it." "Our view: ..." "The third reason? Trust." | "Let's put some numbers on it." "In our view, ..." "The third reason is trust." | [auto] R10, FILLER / LABELS |
| F3 | Filler phrase | "Put simply, Buffett had..." | Cut it and say the thing. | [auto] FILLER / LABELS |
| F4 | Stacked statements that should be one thought | "Researchers took his record apart. They found no magic." | "When researchers took his record apart, they found no magic." | Read the passage aloud; [auto] SAME OPENER for "And... And..." |
| F5 | Same unusual word or phrase close together | "huge, unusual risks", then "huge and unusual risk", then "big, strange risks"; "lesson" twice in four lines | Say it once, then vary or drop it. | [auto] UNUSUAL WORD REPEATED (check by ear) |
| F6 | List read out after a colon | "whole businesses: railways, power companies, factories, shops." | "whole businesses, like railways, power companies, factories and shops." | Read aloud |
| F7 | Clipped parallel pair (AI rhythm) | "The coins arrive now. The storms arrive later." | "So the coins arrive now, and the storms come later." | [auto] SAME-LENGTH RUNS, by ear |
| F8 | Forced triplet or "not X but Y" flourish | (none left in the pilot) | Two items, or a plain sentence | [auto] TRIPLETS, NOT-X-BUT-Y |
| F9 | Section jump with no bridge | "...died on December 1st." straight after "It started in 1967..." | "Warren Buffett, the man who built it, died..." | Read the hook and every chapter start aloud as one passage |
| F10 | A sentence too long to follow by ear | A 45-word "Strip away the legend..." line with a colon | Split at the colon into two real sentences | [auto] long(>=25) count; read aloud |
| F11 | Voice switches person in one example | "Borrow 100 dollars... and the insurer might end the year..." | "...and you might end the year..." | Read aloud |
| F13 | Overcorrection: after joining choppy lines, sentences of 30+ words chained with "and", and filler ("really", "actually", "exactly", "effectively", "simply", "fairly", "of course") creeping in | "...settle, and reinsurers, the companies that insure other insurers, can end up holding..." (40 words) | Split at the second "and"; cut the filler word | ai_tells.py long(>=25) count; read aloud |
| F14 | Flat rhythm or opener monotony | Sentence-length variation (CV) under 0.35; 5+ sentences in a row of nearly equal length; under 60% distinct first words (Buffett v4: 0.42, many lines opening "Berkshire", "The", "In") | Vary the length; start lines differently; keep most spoken sentences to one breath (about 8-25 words) | [auto] RHYTHM |
| F15 | Self-answered short question, used as a habit | "Why was it so stupid? Because..." | At most one in a video; otherwise just say it | [auto] SELF-ANSWERED |
| F16 | Fake suspense or sensational phrasing | "Here's the kicker", "The result? ...", "You won't believe", "Everything changed" | Let the real fact carry the surprise; at most once, at the biggest reveal | [auto] FAKE SUSPENSE |
| F17 | Mic-drop endings as a habit | Most paragraphs ending on a punchy 2-4 word line | Use one where it earns it; let most paragraphs end on the content | [auto] MIC-DROP |
| F18 | Participial tails | "..., highlighting the risk", "..., underscoring how..." | Make it its own clause with a real subject | [auto] PARTICIPIAL |
| F19 | False agency and inflated verbs | "The market decided...", "The data tells us...", "serves as", "boasts" | Put the person or the number in the sentence; use "is" or "has" | [auto] FALSE AGENCY |
| F20 | Vague attribution or quantity | "Experts say", "studies show", "several", "a number of" | Name the source; give the number | [auto] VAGUE |
| F21 | Formula closers and outlook cliches | "Looking ahead...", "poised to", "only time will tell", "No X. No Y. Just Z." | End on a planted callback or a concrete consequence | [auto] FORMULA |
| F22 | The same 4-word phrase said twice by accident | (Callbacks on purpose are fine: "the money he picked them with") | Say it once, or make the repeat deliberate | [auto] REPEATED 4-WORD |
| F23 | Stock AI vocabulary | "delve", "pivotal", "tapestry", "seamless", "moreover", over 3 per 1,000 words (finance terms like "leverage" are fine when used as the finance term) | Plain words | [auto] AI-WORD DENSITY |
| F24 | A sentence that leans on the one before or narrates the picture | "This means that...", "As you can see on screen..." | A listener who drifted for 3 seconds must still follow each sentence; the voice says what the picture can't | Read aloud |
| F25 | A channel-context phrase that isn't true yet | "As always, this is for education only" in the channel's first video | "This video is for education only..." Say "as always", "welcome back", "last video" only when it is true. | [auto] CHANNEL-CONTEXT |
| F26 | A spoken list whose middle item sounds like a new sentence | "A few take years, because someone disputes the bill, a lawyer gets involved, or the damage only shows up much later." (Albert, v5 watch-through) | Two reasons, each joined: "...because someone disputes the bill and lawyers get involved, or because the damage only shows up much later." Read every list of three or more aloud. |
| F12 | Bullet-point narration: a run of short, flat statements, each its own sentence, with no storyteller linking them (Albert: "just doesn't even seem natural") | "Every January, a hundred families each pay it one coin to cover their roofs for the year. The coins arrive now. The storms arrive later. Over the year a few roofs get damaged..." | "Every January, a hundred families each drop one coin into its box, and in return the stall promises to fix their roofs if a storm damages them that year. The coins all come in at the start of the year, but the storms don't, and that gap in timing is where this whole story begins." Tell it as a story: link cause and effect (because, so, but, which means), vary sentence length, and say why each fact matters. | Read each paragraph aloud: three or more short sentences in a row is a warning sign; script mean sentence length under ~14 words is too choppy (ai_tells.py first line) |
| F27 | Attribution tic: every line says who said it ("by our arithmetic" six times, "NVIDIA says" about ten in one script; added 14 Dec 2026, video 2 round 1) | "...31 times, by our arithmetic." / "NVIDIA's annual report says..." line after line | Speak the source for quotes, for a company's own boasts and once for our main sum; the on-screen source line carries the rest. | read aloud; count the phrases |
| F28 | The climax number left on screen only (added 14 Dec 2026, video 2 rounds 2-3) | "sales were almost double that quarter" with the $13.51bn only on a card | Speak the story's biggest number at its climax; move a lesser figure to screen to keep three a chapter. | cold review |
| F29 | The same fact said twice in one line (added 14 Dec 2026, Albert on video 2's opening: "repeats the 2 dates, which is not very efficient or useful") | "215.9 billion dollars of sales for its fiscal 2026, the year to January 2026" | One date per line, in the viewer's terms ("in the year to January 2026"); a company's own label ("fiscal 2026") goes on screen, not in the voice. | known_wrong.tsv (`fiscal \d{4}, the year to`); cold review |

Note, 14 Dec 2026 (setup review): the F12 row gives Albert's words as "just doesn't even seem natural". The saved record of that message (`content/2026-12-12-buffett-real-engine/audits/2026-12-12_flow_review.md`, line 18) reads "the coins arrive now, the storms arrive later... doesn't even seem natural". The word "just" is not in the saved record; read it as our paraphrase.

## B. Meaning slips: the sentence says something it doesn't mean

| ID | Flaw | Wrong (real example) | Right |
|---|---|---|---|
| M1 | Says the opposite of the point | "Cheaper than lending to the safest borrower" (it meant cheaper than what that borrower pays) | "borrowing more cheaply than the US government itself" |
| M2 | Unclear "it", "he", "his" | "Stanton asked what price he would sell at." / "his division" (Buffett's or Jain's?) | "asked Buffett what price he'd sell his shares at" / "Jain's division" |
| M3 | Wrong object | "why can't you just copy it?" (the money) / "when they measured it" | "copy him" / "measured his record" |
| M4 | Reasoning that doesn't prove the claim | "It grew with the business, because when one policy paid out, a new one replaced it" (that explains not shrinking) | "It didn't shrink..., so it grew with the business" |
| M5 | Word implies a false fact | "45 years to buy it all back" (he never owned it all) | "45 years before Berkshire owned the whole company" |
| M6 | Clause attaches to the wrong noun | "founded by Jack Ringwalt, together with a smaller sister company" | "paid 8.6 million dollars for National Indemnity... and a smaller sister company" |
| M7 | Turns one way, then straight back | "One finding points the other way. So his skill was real." | "One finding cuts the other way... That suggests his stock picking added something real." |
| M8 | Wrong metaphor | "The railway has been paying it back" (not a loan) | "The railway has paid off ever since" |
| M9 | Same figure used for two different things nearby | "35 percent" of liabilities, then "35 percent" in public shares | "about two thirds... about a third" |
| M6b | A "which" clause in a list of figures attaches to the wrong one | "73 billion by 2012, which Buffett said was the tenth year in a row of profitable underwriting" | "73 billion by 2012, the year Buffett said his insurers made an underwriting profit for the tenth year in a row" |
| M11 | Time order unclear: sounds as if B happened after A | "...died on December 1st. When researchers took his record apart..." (the paper is from 2018) | "Years before that, a team of researchers took his record apart, and they found no magic." |
| M10 | Same point made twice in a row | "never had to be paid back all at once" then "never had to hand it back in a hurry" | Keep one |
| M12 | A pointer word with nothing to point back to | "spotting those companies first" (no companies named nearby) | Name them: "spotting businesses like GEICO before others did". |
| M13 | A seam: one line settles a point, the next reopens it as if it hadn't | "That doesn't make him just a formula." then "But if it's that simple, why...?" | Make the turn match: "But if the method can be written down, why doesn't every investor copy it?" |
| M14 | Time runs backwards in a chain of events | "In 1986, he hired Ajit Jain..." then "Then, in 1976, GEICO came back" | Tell events in date order, or mark the jump back ("Ten years earlier..."). [auto] TIME RUNS BACKWARDS |
| M15 | A phrase a listener can hear as a slip | "Over the year a few roofs do get damaged" heard as a missing "s" ("over the years") | Words that can't be misheard: "During the year, a few roofs do get damaged..." |
| M16 | One company called two names in one sentence | "If it's over 100, they lost money, and the insurer has to hope..." ("they" and "the insurer" sound like two firms) | One name throughout: "...the insurer lost money on its policies, and has to hope..." |
| M17 | An action given to the wrong subject (a product, a market, a number doing what a person or firm does) | "Some kinds of insurance hold on to money for a very long time" (insurers hold money, not insurance) | Give the action to who does it: "With some kinds of insurance, the insurer holds on to the money for a very long time." [auto] KNOWN-WRONG |
| M18 | A word that names the thing, not the business | "Berkshire could take on something as big as a railway" (sounds like the tracks) | "...as big as a railway company." |
| M19 | A chapter that starts with no bridge from the last one | "...and that cash bought still more." / "Three researchers... published a paper" (Chapter 3 starts cold) | Open each chapter with one line that links it to the last: "For years, nobody had measured how much of his record came from that money... In 2018, three researchers did." |
| M20 | A setback named only by its cost: the viewer hears the write-off but never the attempt (added 14 Dec 2026, video 2 round 1) | "NVIDIA also wrote off the money it had paid toward buying Arm" (the deal itself never told) | Tell the attempt first, with its date and its number, then why it ended, then the cost. Setbacks are story beats, not footnotes. | cold review |
| M21 | The title's main character never acts: the company does every move and the named person only speaks in quotes (added 14 Dec 2026, video 2 round 3) | Title "Jensen Huang's Three Bets"; voice: "NVIDIA brought out... NVIDIA unveiled... NVIDIA announced" | Name the person at each decision in sourced words ("with Huang still its chief executive", his own quote that day); never invent motives; or retitle. | cold review |
| M22 | A comparison "turned around" across two different pairs (added 14 Dec 2026, video 2 round 3) | "research was 2.5 times profit... that order has turned around: buybacks now run ahead of research" | Say both ratios plainly, each with its own pair; no "turned around". | cold review |

## C. Facts and numbers (rules R3, R5, R9)

| ID | Flaw | Example from the pilot |
|---|---|---|
| N1 | The script contradicts itself | 2010 "third year running" vs 2012 "tenth in a row" of underwriting profit |
| N2 | The source's own wording overstated | "Stock picking wasn't the main engine" (the paper doesn't say that) |
| N3 | Stale or wrong relative dates | "first full year without Buffett" (it is Abel's first full year in charge); "through 2026" said in December 2026 |
| N4 | A number not checked against its source | Sharpe 0.76 (it is 0.79, FAJ 2018) |
| N5 | An unsourced quote | "lucky to be worth half" (dropped) |
| N6 | The source note and the script disagree | Notes said "over half of ~$10,000 net worth"; the script said "about 10,000 dollars, more than half of his savings" |
| N7 | Overclaim a sharp viewer can attack, often in the hook | "Berkshire could invest all of it" (insurers must hold reserves; much sits in T-bills) | "Berkshire got to invest that money" |
| N8 | A finding's mechanism misattributed to its source | "calm stocks pay more because investors prefer exciting ones" (the paper's reason: investors who can't borrow buy riskier stocks and push their prices up) | State the source's own reason; check the paper, not memory |
| N9 | A money flow said too directly | "the money underneath the deal" (BNSF was bought by the parent, partly with shares, not straight from float) | "the money behind Berkshire" |
| N10 | Words that go stale on a date | "last year", "since January", "late February" or a death date with no year, in a video watched in 2027; "without Buffett" for a year he was still chairman | Name the year; check every relative date against the upload date |
| N11 | A fact changed by a rewrite | A flow pass changed the reason calm stocks pay more; "35 percent" became "about a third" | `python pipeline/qa/fact_diff.py git:<old>:script.md script.md` after every rewrite; every listed change must be intended and match Sources |
| N12 | A number keeps its value but changes what it refers to, and the Sources note gets edited to match | "$10,000, over half of his savings" vs the old note "over half of ~$10,000 net worth": the reviewer flagged it; the re-check showed the script was right ($10,282 invested, ~65% of net worth) and the old note wrong | Re-read the source before changing either side; fact_diff.py now lists Sources edits; the reviewer reads every changed sentence with a number |
| N13 | An unsupported link between two true facts | "...and the third quarter's drop fits that warning" (the source never connects them) | State both facts and let the viewer connect them, or cite a source that makes the link. |
| N14 | One year's truth said as a rule | "Berkshire got to invest that money, and it cost them nothing" (true of 2025, not of every year: about half of 38 years were profitable) | Scope it: "And in 2025, instead of paying for it, Berkshire was paid..." |
| N15 | A source note too thin to re-check | "Abel's letter on GEICO" with no wording or date; reinsurer "50 years" with no source | Every Sources line gives the document, its date and the figure or exact words used. No source, no claim: soften it ("for decades") or cut it. |
| N16 | A rewrite brings back a flaw already on this list | Draft 4 of the pilot, fixing round-1 findings, brought back N7 ("as if it were its own"), N9 ("that money went into a railway"), N10 ("without Buffett") and F7 ("The storms don't.") | Before saving any rewrite, re-read this file's Wrong examples. `ai_tells.py` now flags wording in `pipeline/qa/known_wrong.tsv`: add a line there for every new flaw whose wrong wording could come back. [auto] KNOWN-WRONG |
| N17 | A quote moved out of its source sentence, so it seems to say something else (added 14 Dec 2026, video 2 fact review) | "...Alphabet, Amazon and Microsoft... 'if customers develop their own internal solution'" (in the 10-K the clause sits in the export-controls sentence) | Say a quote beside what its own sentence is about; note that context on the row. | fact review reads the quote's sentence |
| N18 | A "because" or "grew X times because" with no source, or a cause outside the measured window (added 14 Dec 2026, video 2) | "So NVIDIA grew 31 times because, three times, it paid first" (the 31 times covers fiscal 2017-26 only; no source gives the cause) | State what happened in order and let the viewer link it (N13). | known_wrong.tsv |
| N19 | A paraphrase that widens the filing's words (added 14 Dec 2026, video 2) | "whether any law or company policy was broken" (10-Q: "U.S. law or our policies"); "launched" for a company release given to its CEO | Keep the filing's scope words (U.S., typically, unveiled) in the paraphrase. | fact review |
| N20 | A "first" checked at one level of detail only (added 14 Dec 2026, video 2) | "for the first time data centres outsold gaming": true by full year, but one quarter in 2020 already had data centres ahead (NVIDIA release, 19 Aug 2020) | For any "first", "record" or "never before", check every level the company reports (quarter and year), and say the unit aloud ("the first full year"). | fact review |

## D. Voice (synthetic narrator)

| ID | Flaw | Example | Fix |
|---|---|---|---|
| V1 | Years read as plain numbers | "nineteen hundred eighty-six" | say.py (done) |
| V2 | Names and abbreviations misread | AAA, AQR, Ajit, GEICO's, Byrne, Lasse Heje; Chatterbox says "GE-ico" | PRON list in say.py; "Guy-co" respelling in prep_lines.py |
| V3 | Numbers read like a calculator | "one hundred seventy-six" | prep_lines.py: "a hundred and seventy-six" |
| V4 | Words dropped or changed | Whisper listen-back | `pipeline/qa/listen_check.py` |
| V5 | Even pauses | Same gap everywhere | assemble.py pause rules |
| V6 | Lines sound like different readings pasted together | Best take picked per line on its own: pitch jumped 4 semitones between lines 2 and 3 of the hook | `pipeline/voice/pick_takes.py` picks the whole read together: small pitch jumps between neighbours |
| V7 | A statement ends going up, like a question | "...died on December 1st, at the age of 96" ended rising (end pitch 1.95x the line's) | pick_takes.py penalises rising ends on statements |
| V8 | One fixed tiny gap between all lines | 0.12 s after every hook line: lines ran into each other | Gaps by meaning: ~0.18 s when the next line continues the thought, ~0.30-0.45 s at a turn (voice/hook_gaps.json) |
| V9 | Sped up too much | atempo 1.07 on the whole hook: rushed | At most ~1.04; get energy from the takes and the gaps, not speed |
| V10 | A number dropped or changed in a take | "$76 billion" for "a hundred and seventy-six"; the old listen check treated all numbers alike and missed it | listen_check.py now compares the numbers themselves |
| V11 | A slurred or mis-said word that still transcribes right | 8:01 "Risks like that...": the picked take slurred "Risks" and "paid"; Whisper's confidence 0.64 / 0.63 against 0.92+ in the other takes (Albert, v5 watch-through) | `listen_check.py` now flags UNCLEAR? words (confidence under 0.60, content words); listen to each and swap the take |
| V12 | A last word squeezed and a statement that doesn't fall | 9:23 "...as big as a railway": "railway" in 0.28 s, pitch flat at the full stop; several v5 statements end rising 30%+ | `listen_check.py` now flags RUSHED END? and ENDS RISING? / ENDS FLAT?; pick another take |
| V13 | A sentence-by-sentence read: every sentence voiced as its own generation, so pitch and pace reset at each join and it sounds like lines pasted together, not a documentary narrator (Albert, 14 Dec 2026: "still feels like sentences being spoken and not joined up in a smooth delivery"; first raised 12-13 Dec 2026, R10, R13) | Video 2 opening v1: five hook sentences, five separate generations, a reset at each of the four joins | Voice whole passages (two to four sentences that belong together) in ONE generation, then split by word timings for the pictures (trial from 14 Dec 2026; standard once Albert says yes); write sentences that lean on each other (F12) | measure the pitch jump and gap at every join (audits/<date>_voice_trial_joined.md); Albert's ear on the opening test; added 15 Dec 2026 (coach): `python3 pipeline/qa/join_check.py content/<folder>` measures the gap and the pitch step at every hook join against the two reference reads in pipeline/qa/join_refs.json, one WARN line in `scripts/pre_albert.py --opening`, never a FAIL until Albert sets the standard (tests/test_join_check.py) |
| V14 | A date said as a bare number before the month (added 17 Dec 2026; Albert, NVIDIA full video v1, chat 17 Dec 2026 00:38 ET) | "22 January" prepared as "twenty-two January": the voice rushes it and it is heard as "twenty two", the month lost; Albert flagged 8 of the 9 dates in the video (2:46, 3:03, 5:50, 7:00, 7:49, 8:32, 11:52, 12:50); his words are in `memory/CORRECTIONS.md` | A date is said as a narrator says it: "the twenty-second of January", "January the twenty-second" (`pipeline/voice/prep_lines.py` `spoken_dates()`; not for splitter v1, the Buffett pilot) | `python3 pipeline/qa/contract_check.py content/<folder> --stage voice` DATES FAILs on any `say` in voice/lines.json with a cardinal number word right before a month (`tests/test_pipeline_spoken_dates.py`); listen to every date in the listen-back |

## E. Pictures and render

| ID | Flaw | Example | Check |
|---|---|---|---|
| P1 | Fake lettering in AI backgrounds | Gibberish signs | Look at every background; prompts forbid lettering |
| P2 | Half-empty frame | Subject squeezed to one side | Look at every background |
| P3 | Wrong-era objects or people | Modern ceiling tiles, exit sign and monitors in the 1951 lobby; computers in the 1976 GEICO office; flat screens in the 1986 reinsurance scene (open); Davidson drawn at ~70 when he was ~50 | Look at period scenes |
| P4 | Style reference copied | Same picture with small changes | One reference plus "new composition" |
| P5 | Cards hidden under the headline strip or name card | 10 overlaps fixed | `render_video.py --stills` |
| P6 | On-screen text out of step with the voice | After a script change, a card still says "COPY IT?" | Grep spec.py and hook_page.py for the changed words |
| P6b | On-screen card or the script's visual note repeats a fact the script has since corrected (or contradicts a later spoken fact) | 'UNDERWRITING PROFIT: 3RD YEAR RUNNING' left on screen after the line was fixed | Grep the spec for every fact changed in the script |
| P8 | The picture suggests the wrong person: a name card or "this is Buffett" stamp beside the wrong figure | The 1951 lobby showed only an old janitor, with "LORIMER DAVIDSON" and "STUDENT: WARREN BUFFETT, 20" beside him | Draw every person the narration names in that scene; put each label next to its own person (name cards can now sit on the right, `x`) |
| P9 | AI pictures with a drawn frame border, or the camera zoom cutting off a key person | The new 1951 pictures came with a border; the executive was cut off at zoom 1.2 | Crop the border off before saving; check the still at the end of the zoom |
| P10 | A chart label or caption that states a different number or claim from the narration | Pie "HIS ~$10,000 OF SAVINGS: 55% GEICO" (says GEICO got $5,500); "65% / 35%" when the voice says "two thirds"; "CLAIMS + COSTS ÷ PREMIUMS" (wrong maths) | Read every chart label against the sentence it sits on; pies can now show words (`big`, `rest`) |
| P11 | One overlay held over a long sentence (R1) | A 30-word quote card held for 15 s | One overlay per sentence; split long quotes |
| P12 | Half-empty paper frame: a headline and a corner face over a large blank area | P18, P44, P63, P64, P72 in the pilot | Give every paper scene one central drawn object or chart |
| P13 | Same background used again and again | The coin mountain four times; P23 and P50 nearly the same cards on the same picture | At most twice per video, and never with near-identical captions |
| P14 | A chart that undercuts the point it illustrates | Float chart on a log scale makes 1998-2025 look flat while the voice says the pile kept growing; title "bar heights are not to scale" (open) | Linear scale unless the range forces log; the chart must show what the sentence says |
| P15 | Text wrapping badly or touching | One word alone on a second line ("IT", "TOUCH", "WITH"); a chart butting against the headline strip; a face touching a card | Shorten or widen; look at the stills at phone size |
| P16 | A source line that is weak or out of step | A 2026 news site as the only source for a 2010 deal; the source line changing while the previous card is still up | Primary source first (annual report, letter, paper); one combined line per scene |
| P7 | An overlay step lost when sentences are merged | Steps outnumber sentences in a paragraph | The step check in the cold-review steps below |
| P17 | A counter animation that shows a meaningless start value, or a first state that contradicts the narration | Hook line 4 card showed "$0 / what it cost Berkshire" (it cost less than nothing) and then "PAID +$0.0B" while the count started | Start the count at the flip from a real value; the first state asks the question ("?") instead of stating a number. |
| P18 | A named person's card beside an unnamed or wrong figure, or a named person not drawn at all | v5 review: AJIT JAIN beside a headless figure with an older man's face nearby; RINGWALT beside two passers-by; GREG ABEL beside an empty building | Draw the named person (right age, era and background) and put the card next to him; regenerate the background if needed. |
| P19 | A stamp running past the frame edge, or two stamps / a stamp and the headline strip on top of each other | v5: "LEVERAGE..." on top of "A BUMPY RIDE"; the headline covering "ABEL'S FIRST FULL YEAR"; a longer Q3 stamp past x 1920 | Check every changed stamp on a still; longer text needs a new x. |
| P20 | A picture that sits still for more than ~4 s, worst just before a chapter break | 10:15-10:21: the money-machine scene unchanged for 6 s while the chapter ended | A new step on the last line of every chapter; `stills_prep.py` map shows each sentence's step: none for 4+ s = add one. After the render `final_check.py` measures it in the file (HELD PICTURE INTO CHAPTER): on v5 it found this one and a second, 13:07-13:14 before "Why you can't just copy it" |
| P21 | A muddy transition: the old scene, the new scene's card and the chapter label fading over each other | 10:21: "Buffett's Alpha" card half-arrived inside the cross-fade, with "Chapter 3" on top | Clean cut at a chapter: the chapter title on its own, the new scene's first card after the cut. Check a still 0.5 s either side of every chapter break |
| P22 | A chart not to scale, running off the frame, or with no point (Albert, 14 Dec 2026: "the bar runs off the screen. It's not in scale and has no purpose, ends up looking like a banner on the right side") | Video 2 opening v1: one bar grew past the top edge, alone on the right | Every chart drawn to scale, every bar and label inside the frame with headroom, centred, and showing the comparison the voice makes (small bar beside big bar for "31 times") | stills at several moments of every chart; pictures review |
| P23 | A card, stamp or tag clipped at the frame edge (video 2 pictures review round 4) | "HUANG, CEO FROM DAY ONE" with the tops of the letters cut | Keep every overlay at least 3 vh inside every edge; check each changed step's still | stills; pictures review |
| P24 | A real person redrawn from words drifts to a different face (video 2: the 2023 Huang failed three times) | A tie and a long narrow face where the reference has a leather jacket and a round face | Draw one approved reference per age first (visuals/refs/) and reuse it; after two failed redraws, show the reference drawing itself | compare side by side with the ref before accepting |
| P25 | A number card that shows a placeholder or changes colour while it animates (video 2 opening v2 stills) | "$ ... BILLION" while the bar grows; the bar turns from yellow to red | No number card until the voice says the number; one colour from the first frame (extends P17) | hook stills sheet |
| P26 | An opening that looks busy in the plan but barely moves on screen (Albert, 14 Dec 2026, on video 2's opening v2: "too less, too slow, not interesting, not captivating. It needs heavy user engagement captivation.") | The plan counted ~30 beats; the rendered opening showed 3 visible changes in 25 s and one 14.8 s stretch with no cut (pilot v6: 22 in 45 s) | Build the opening as a fast montage: a new picture or big graphic every 1-2 s, everything moving, the number made concrete and visual (R2); measure the RENDER, not the plan | `python3 pipeline/qa/pace_check.py opening-test.mp4 --opening` (25+ a minute, no gap over 4 s) and on the full render (15+ a minute, no gap over 8 s) |
| P27 | Too fast to take in: a comparison or number cut away before the viewer can read it (Albert, 14 Dec 2026, opening v3: "At 7 to 11 seconds the animation is too fast it doesnt let the view process it") | 31 blocks stack, one block, a nine-year line: three pictures in 4 s, each carrying a new idea | Fast cuts for mood pictures; a picture that carries a number or comparison holds at least ~2.5 s, and long enough to read its words aloud at speaking speed. pace_check counts changes; this is the upper limit | Albert's watch; stills: any card with a number on screen under ~2.5 s |

Full note, 14 Dec 2026, 21:20 ET (setup review: the one full copy on the rule pages; also in `memory/CORRECTIONS.md`): "At 7 to 11 seconds the animation is too fast it doesnt let the view process it the rest is good the opening image should also feature the nvida logo too". The shorter quote in the P27 row above stops after "it"; other pages stop after "the rest is good". The 2.5 s hold is our reading of the first part, not a number he gave. Checked by `NUMBER_HOLDS` in `visuals/hook_page.py` and `pipeline/qa/opening_check.py`; `pace_check.py` only warns on runs of changes less than 0.8 s apart.

## How to review the pictures (after every script change, before every render)
- At every chapter break, take stills 0.5 s before, at, and 0.5 s after the cut: no three layers fading together (P21), and the
  scene before it changes on its last line (P20).
1. Rebuild voice/lines.json and print the map of every sentence to its overlays; fix any caption that no longer matches (P6, P6b, P10).
2. Render check stills of every scene with estimated timings, without re-voicing: copy the video folder to
   `content/zz-<name>/` (git-ignored via .git/info/exclude), write voice/sentences.json and hook_durs.json from
   lines.json at about 2.6 words a second, then run `render_video.py content/zz-<name> WORK --stills`. Make contact
   sheets: six stills per sheet, each labelled with its paragraph.
3. Look at every sheet for section E. Then have a fresh-context reviewer agent check the sheets and the map with
   `pipeline/qa/visual_review_prompt.md` (rule R12). Fix every REAL finding, re-shoot the changed scenes, and save
   the review in `content/<video>/audits/`.
4. Add every new kind of picture flaw to this section.

## How to review a script (before every voicing)
1. **Outline first** (gate 1b): `outline.md` exists and Albert or a reviewer has seen it before drafting.
2. `python pipeline/qa/ai_tells.py script.md`: R10 FRAGMENTS, FILLER, CHANNEL-CONTEXT, TIME RUNS BACKWARDS and KNOWN-WRONG
   must be empty; read every other flag aloud and fix or justify it.
3. Read the whole script aloud as one passage, then hunt sections A, B and C line by line. For section C, put every number,
   date, name and quote next to its Sources line (N4, N15): no source line, no claim.
4. After ANY rewrite: `python pipeline/qa/fact_diff.py git:HEAD:<script> <script>`. Every change it lists must be intended
   and sourced; save the output in `content/<video>/audits/`. A Sources line edited to match the script is a warning (N12):
   re-read the source first.
5. **Scorecard cold review** (rule R11): a fresh-context reviewer agent that has not seen the script works from
   `pipeline/qa/cold_review_prompt.md`. Pass = 85 or more with fact integrity PASS. Fix every REAL finding and re-score,
   at most 3 rounds; after that the open findings go to Albert. A reviewer can be wrong too: check its fact claims against
   the source before changing the script (the pilot's $10,000 "fail" was the old note's error). Save each round in `audits/`.
  (Added 14 Dec 2026 (setup review): `scripts/review.py launch` refuses the fourth scored round without Albert's word.)
  (Dated line, 18 Dec 2026 ET (Albert, chat 15:32 ET: "Lets make a standing rule of 5 review rounds without my additional approval"): the limit is now **5 scored rounds**, then Albert decides, for every scored review (cold, viewer, pictures, opening): `max_fix_rounds` 5 in `ops/engine.json`. Rounds 4 and 5 run without asking him; from the sixth, `scripts/review.py launch` refuses without his word. Where this page says 3 rounds, read 5.)
  - R11 -> 18 Dec 2026 20:12 ET: at most 7 scored rounds, then Albert decides (RULES)
6. After edits: rebuild voice/lines.json, check that no overlay step is lost and that the on-screen words still match (P6, P7).
7. Add any new flaw to this file the same session, with its example and, where it can be caught by code, a check in
   `ai_tells.py` or `fact_diff.py`, and its wrong wording in `pipeline/qa/known_wrong.tsv`.

## Added 14 Dec 2026 (setup review)
- IDs F, M, N, V and P are reserved for flaws on this page. Faults found by a review of the setup are written RF-n, so a search for an ID finds only the flaw.
- The tables for F26 (4 cells), M20-M22 (5 cells in a 4-column table) and the section D header are malformed; read the Check column by the row's own text. The columns were not rewritten.

## Added 17 Dec 2026 ET (video 2 full cut, 16 Dec 2026; the rows above stay as written)
- P20 (a picture held into a chapter break): now also caught from the plan, before any filming: `python3 pipeline/qa/plan_holds.py content/<folder>` (run by `contract_check.py --stage render`, HOLDS, and by `render_video.py` before the body is filmed): 8 s+ into a break FAILs, 5 s+ WARNs. A card re-drawn in the same place with only a new kicker is not a change (that is how 7:37 hid: `channel/PILOT_LESSONS.md` row 71). seam_stills.py and final_check.py stay the measures.
- V12 (rushed or flat endings): what happens to listen_check's "to listen to" flags before a render is not decided; our proposal, not in force, is `channel/PILOT_LESSONS.md` row 75 (INBOX i036 asks Albert).
- V14 (dates, 17 Dec 2026): the row is in section D above; the cause was `prep_lines.py` turning "22 January" into a bare cardinal before the month. The check is DATES in `contract_check.py --stage voice` (also run by `scripts/pre_albert.py`), with `tests/test_pipeline_spoken_dates.py`; on the NVIDIA lines as voiced for v1 it finds all 9 dates, on the re-prepared lines 0.
- V4 / V11 (listen-back), dated note 17 Dec 2026: an incomplete word near 10:00 of NVIDIA full video v1 reached Albert ("10 mins approx a voice slip up error incomplete word"). Our reading, not confirmed by ear: passage 57, "Back in the CUDA years", where Whisper heard "Cootie" for "CUDA". listen_check lists a word Whisper hears differently as "to listen to", never a FAIL, and the body listen-back of 16 Dec 2026 was not saved in the video's audits/, so nobody can show whether it was flagged. Until a rule exists (`channel/PILOT_LESSONS.md` row 77, INBOX row i040): save the body listen-back in audits/ and listen to every flagged line that holds a name, a product name (CUDA, DGX) or a date before the render.

## Added 17 Dec 2026 ET (video 2, the v2 fix; Albert watched full video v2 and had no more notes, 02:18 ET; the rows above stay as written)
- V14 / V4 (how a date or a name is HEARD): Whisper small's text cannot prove it ("the twenty-second of January" written "22 January"; "CUDA" written "cootie"). The proof is the close listen: `python3 pipeline/qa/listen_check.py voice/body.wav voice/body_sentences.json audits/<date>_listen_close.md --close` (medium.en, every date and known-name sentence; FORM? when the form is missing). `pick_takes.py` now keeps only takes heard saying the form (`pipeline/voice/spoken_forms.py`). `channel/PILOT_LESSONS.md` rows 78-79; `tests/test_pipeline_close_listen.py`.
- V4 / V11 note of 17 Dec above, follow-up: the body listen-back and the close listen are now saved and stamped, and `contract_check.py --stage render` LISTEN-BODY FAILs without them (PILOT_LESSONS 79).

- (Added 17 Dec 2026, agent audit) Correction to the plan_holds note above that says it FAILs at 8 s and WARNs at 5 s: from 17 Dec `pipeline/qa/plan_holds.py` FAILs at **4.5 s** and WARNs at 3.5 s for a hold that runs into a chapter break (final_check marks 5.0 s HIGH; the plan estimate runs ~0.4 s short). One threshold table: channel/AGENT_STANDARDS.md section 3a.
