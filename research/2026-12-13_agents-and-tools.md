# Agents and tools research, 13 Dec 2026: what we took from it, what we checked, what waits

Albert asked for research into "all the tools in the repositories and the skills that could be useful to us to help us
automate", with "an agent developed for each segment of the process and the steps individually, where a specialized
agent will be the first person to handle that aspect, and that we will develop and train and upskill over time with a
defined model", so that we "deliver with the least possible number of edits and takes". Then: "let's go ahead and
implement all of this into our structure and templates accordingly."

The research report itself is in the chat of 13 Dec 2026 (it marks each fact as verified, second-hand or judgement).
This page records what was done with it. A report is reference, not instruction: each change below was adapted to
this repo, tested here, and is **on trial** until Albert confirms it (QUALITY_STANDARD section 5).

## The report's main reading (not yet shown: video 2 is the test)
The report reads the pilot's six versions this way: the problem was not missing tools but **missing contracts between
stages**: a number with no source, a picture that did not match its line, a script changed after its lines were made.
Its answer is a claims ledger and stage-to-stage checks in code, owned by a small team of narrow specialists with
fresh-context reviewers, driven by the engine we already have. **Grade D (inconclusive):** it is a reading of one
video after the fact. It moves up only if video 2's gate log shows fewer problems reaching Albert than the pilot's did.

## Built on 13 Dec 2026 (all on trial)
| What | Where | Tested how |
|---|---|---|
| Claims ledger: a row for every number, date and quote, with a dated source; our own arithmetic worked out again | `content/_template/claims.yaml`; worked example for the pilot's hook in its folder | pilot hook: 9 of 9 spoken numbers in the ledger; both sums recomputed |
| Contract checks between stages (CLAIMS, QUOTES, NAMES, LINES, PICTURES, NUMBERS, TIMINGS) | `pipeline/qa/contract_check.py`, `pipeline/voice/known_names.txt` | pilot's hook at script stage: 0 FAIL (its ledger covers the hook only, so the voice and render stages refuse it, as they should); 30 test cases |
| A specialist for every stage: 15 agents, four of them with no Write or Edit tool (three reviewers and the checker), one coach | `.claude/agents/`, `channel/TEAM.md`; `engine.py next` names the one to use | files load; the repo check holds each to its limits |
| The handoff note between stages | `content/_template/handoff/_note.md` | |
| Training: lessons become tests; a scorecard and levels per agent (all start at L0, draft) | `evals/README.md`, `scripts/evals.py`, `evals/golden/`, `evals/levels.yaml`, `evals/gate_log.csv` | 62 test cases pass and run in the repo check on every push |
| Which of the 58 lessons are held by a check and which only by words | `evals/LESSONS_INDEX.md` (generated) | 2 proven by a test, 29 whose guard names a tool, 27 by words only: the coach's list |
| The review pack: the riskiest moments of a render in about three minutes | `pipeline/qa/review_pack.py` | built from the pilot's v6: 12 clips, 2:35, 30 s to make |
| The voice engine pinned (version and weights) | `pipeline/voice/job_full.py`, `pipeline/voice/README.md` "The pin" | one-line job ($0.01): the pinned engine gave back the pilot's own take of line 1 (no sample differs by more than one part in a million) |
| Policy page brought up to date (API uploads, the November wave, invented quotes) | `channel/POLICY.md` "second read" | sources read: see below |

## Checked by us, not just taken from the report
| Claim | What we found | Source |
|---|---|---|
| API uploads from an unaudited project are no longer forced to private | True since 2 Nov 2026; reverses the 28 Jul 2020 rule; with no privacy setting an upload is public | https://developers.google.com/youtube/v3/revision_history |
| Chatterbox, our voice engine, is retired | Resemble AI's site lists it under a research archive, no longer offered as a product. The "retired, no longer maintained" notice in its README we have second-hand only | https://www.resemble.ai ; https://github.com/resemble-ai/chatterbox |
| The newest Chatterbox release is what made our voice | 0.1.7, released 26 Mar 2026; weights last changed 10 Jun 2026; both before the pilot's voice jobs | PyPI and Hugging Face, read 13 Dec 2026 |
| YouTube asks for disclosure when a real person is made to say, do or advise something they did not | True; AI music is on the same list; help with scripts, titles, thumbnails and one's own cloned voice are not | https://support.google.com/youtube/answer/14328491 |

Second-hand only (used as background, never as a rule): the November 2026 wave of demonetised faceless channels and
the counts of reasons given (https://www.revid.ai/youtube-ai-monetization-policy); prices and licences of the picture
and voice models the report lists; other projects' star counts and release dates.

## Adapted, not adopted
- **The report's folder layout** (`videos/<id>/`, `checklist.yaml`, `contracts/`, `scorecards/`): not taken. Ours stays
  `content/<date>-<slug>/` with `status.md`; the same ideas live in `claims.yaml`, `handoff/`, `evals/`.
- **"Fold router and planner into the showrunner"**: not done. The 13 general agents stay for repo work; the showrunner
  is added for production.
- **Five separate check scripts**: one tool with stages (`contract_check.py --stage script|voice|render`).
- **"AI-voiced in the owner's cloned voice"**: does not describe us. Our voice is cloned from a synthetic clip and
  copies no real person; the description line says "Narrated with a synthetic voice and illustrated with AI tools".
- **A 3-minute pack in place of the full watch**: built as an addition only. Replacing the full watch is Albert's call.
- **An upload script**: not built. Uploading is Albert's; the policy page now says what such a tool must do.
- **Outside skill packs and repos** (HyperFrames, MoneyPrinterTurbo, channel-automation-pipeline and others): nothing
  installed. Ideas only, as the report itself advises; anything installed later needs a security read and Albert's yes.

## Waiting, in order (also in `projects/youtube-studio/ROADMAP.md`)
| When | What | Why it waits |
|---|---|---|
| Video 2 | Use the ledger, the contract checks, the handoff notes and the gate log for real | first real test; the trial's evidence |
| By video 5 | Script lint rules as code (Vale, textstat); OCR of stills against the ledger; phone-size legibility by OCR; captions against the audio by word error rate; Albert's notes compared with the judges | each needs a real second video to tune against |
| By video 5 | Our own copy of the voice weights (3.2 GB); a blind test of a successor voice | Albert's yes; a voice change is his decision |
| By video 10 | Retention curve by API mapped to script lines; Test and compare routine; scheduled passes; first level changes | needs the channel, real viewers and API access |
| By video 30 | A second language; a planted-flaw test before any video-watching model is trusted; split or merge agents by the numbers | needs English working first |

## The fresh review before the merge (a new agent that had seen none of the work; 10 real findings, all fixed)
| # | What it found | What changed |
|---|---|---|
| 1 | The repo check failed on any video folder just made from the template (empty ledger), which would have blocked the push that claims a video | a ledger is enforced once its script-stage box is ticked; before that only a malformed ledger fails |
| 2 | Amounts written in words ("half of his savings", "five dollars") passed unseen | listed as warnings to be read (a failure would raise false alarms on turns of phrase) |
| 3 | A misspelt or partial `scope` switched the check off | a wrong section name fails; a partial ledger warns at the script stage and stops the voice and render stages |
| 4 | A row's value was never compared with the words it says | compared (speech rounds: within 6%); a value that is not a number fails |
| 5 | Quotations: single curly quotes unread, a quote could be stitched from two rows | both closed; the policy page now says what the check does not read |
| 6 | The timings were not checked again before a render | boxes added at the end of the voice section and at the top of the render section |
| 7 | Read-only agents were told to write notes and tick boxes | they return their report; the showrunner files it and marks the boxes |
| 8 | "Only the coach changes a skill" contradicted the skill-smith's existing role | reworded: skills keep their route; a specialist never changes its own file |
| 9 | Problems found later could not be logged without faking a gate | a later find is its own row, against the stage it came from |
| 10 | All agents started at L1 although the ladder says a new agent is L0 | all start at L0, draft |
Also from it: "10,000" and "17%" are now read correctly; the lessons index says "tool named" where a guard is not
proven by a test; the review pack stops if the timing files are missing instead of guessing.

## Could not be verified (from the report; none of our rules rests on these)
Current UK and US rules on financial promotions for educational videos; defamation and likeness law for caricatures
of living people; how "made for kids" classification treats cartoon finance videos; published accuracy of
video-watching models on 15-minute videos.

## Questions for Albert
1. The ledger rule: "nothing is said in a script that has no row in the ledger". Confirm as standard after video 2?
2. Our own copy of the voice weights (3.2 GB, private): yes or no? A blind test of a successor voice: which, and when?
3. An upload tool run only by you, private by default: wanted, or keep uploading by hand?
4. Your notes on a cut are how the reviewers are judged. Is that enough, or will you label a set of 30 lines?
5. From video 5, may the review pack replace the full watch, or always both?
6. Which three series become playlists?
