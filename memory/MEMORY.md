# MEMORY.md — what the team has learned (durable only)

One line per learning, dated, newest at the bottom. Leave out task status; that goes in sessions/.
Older dated automatic lines roll to `memory/ARCHIVE.md` when this file nears 150 lines (`scripts/learn.py`): read it too. Albert's own words: `memory/CORRECTIONS.md`.

## Gotchas
- 2026-08 · PostgREST silently caps at 1,000 rows. `&limit=` does not raise it. Paginate with Range headers; for RPCs, limit inside the function.
- 2026-08 · Alpaca returns about 2,000 rows a page whatever `limit` says. Always follow `next_page_token` until it is null.
- 2026-08 · Options trades API: `start=` is required, with no `end`/`feed`. The `c` field is a string, so guard it with Array.isArray.
- 2026-08 · `pg_sleep` while waiting on `pg_net` took the DB offline. Fire, then poll in a later call.

## Mistakes not to repeat
- Fixing two of three call sites. Grep all of them first.
- Asserting a cause before reading the logs.
- Treating passing build or parity checks as proof that a feature works.

## Learnings
<!-- archivist appends here -->
- 2026-12-11 · faster-whisper: pass a 16 kHz wav, not mp4 (14 Dec: PyAV can fail with 'metadata_errors'; decode with soundfile) · Kie.ai 'Credits insufficient' = top up or lower resolution
- 2026-12-11 · Seedance/Wan drift on colour and camera angle (state both early); Wan 2.2 5B suits slow prep shots, Seedance the hero shots

## Learnings (auto)

- 2026-12-12 · `pip install kokoro` fails on Python 3.13 (spacy build); kokoro-onnx + GitHub model files works _(brand-setup, claude-opus-5-5)_
- 2026-12-12 · Design canvases can be edited by Albert in the page: re-read canvas.json before every republish (a 409 conflict happened) _(brand-setup, claude-opus-5-5)_
- 2026-12-12 · Re-running a generator that writes a whole canvas folder overwrites hand-made files; generate per board _(brand-setup, claude-opus-5-5)_
- 2026-12-12 · kokoro pip fails on py3.13; use kokoro-onnx _(handover-and-brand-skill, unknown)_

- 2026-12-12 · Gemini /watch: whole long videos time out here; send 5-minute parts (--start/--end). Free tier = 20 parts a day _(video-notes, claude-opus-5-5)_
- 2026-12-12 · YouTube blocks yt-dlp from this workspace (429, then bot check) after ~30 searches; use Gemini for watching, not downloads _(video-notes, claude-opus-5-5)_
- 2026-12-13 · A writer's own pass misses meaning slips; a fresh-context cold review found 12 REAL issues incl. a self-contradiction _(review-flaws, unknown)_
- 2026-12-13 · Cold visual review caught the wrong man labelled as Buffett and pie labels contradicting the narration; AI backgrounds come with drawn borders _(qa-visuals, unknown)_
- 2026-12-13 · Best take per line sounds pasted (pitch jumps); one fixed tiny gap runs lines together; atempo 1.07 rushes; one take said $76 billion and the number-blind listen check missed it _(punchy-hook, unknown)_
- 2026-12-13 · Scorecard caught 8 real slips our earlier passes missed; a reviewer can also be wrong (the $10,000 'fail' was the old note's error): always re-check the source _(writing-upgrades, unknown)_
- 2026-12-13 · My own rewrite reintroduced 4 listed flaws; cold-start test found a crashing voice job and Buffett text in the shared engine _(script-v5-and-docs, unknown)_
- 2026-12-13 · A 3-seed voice job is ~2.5 h and hits the timeout: one seed per job; worker restarts kill long local jobs: split CPU work into slices _(buffett-v5, unknown)_
- 2026-12-13 · Text-only listen checks miss slurred words and squeezed endings; word confidence and end pitch catch them _(watch-notes-v5, unknown)_
- 2026-12-13 · freezedetect misses held pictures with camera drift; measure 1 s change on a tiny grey copy _(final-qa, unknown)_
- 2026-12-13 · chunk cuts at exactly a/fps start a frame late; seek half a frame early and psnr-check against a fresh render _(final-qa, unknown)_
- 2026-12-13 · Gemini Flash models all 503 or quota-limited today; gemini_review untested _(final-qa, unknown)_
- 2026-12-13 · chunk keys must compare times in frames; 1 ms jitter made 49 of 70 paragraphs look changed _(v6, unknown)_
- 2026-12-13 · final_check chapter times must come from the render, not metadata.json _(v6, unknown)_
- 2026-12-13 · Gemini 3.6 Flash review on v5: 0 of 4 notes, 3 false slips; not a gate _(v6, unknown)_
- 2026-12-13 · Counting overlay steps can't find holds (70 false on v5): film the page at 5 fps and measure like the file _(benchmark-v6, unknown)_
- 2026-12-13 · A cold-start reviewer found seam_stills failed on a fresh work folder (needed hook_durs) and the template checklist ordered voice before pictures _(benchmark-v6, unknown)_
- 2026-12-13 · YouTube bot check blocks full video pages from cloud; read list pages only (youtubetab:approximate_date) _(content-guide-2026-12-13, claude-opus-5-5)_
- 2026-12-13 · Google Trends is relative per call; changes on scores under 0.5 are noise (OpenAI +225% was +18%); anchor every group on one name _(content-guide-2026-12-13, claude-opus-5-5)_
- 2026-12-13 · Empty yt-dlp search = failed request, not zero demand; retry _(content-guide-2026-12-13, claude-opus-5-5)_
- 2026-12-13 · Crowding counts (videos over 500K) change with search wording; use 2-3 phrasings _(content-guide-2026-12-13, claude-opus-5-5)_
- 2026-12-14 · Account skill needs its scripts bundled; prevideo.py now writes to $YTR_REPO, the repo, or the current folder _(skill-yt-video-research-account, claude-opus-5-5)_
- 2026-12-14 · A new decision (content mix) left the old numbers in 5 other files; grep for the old figure after any decision _(repo-audit, unknown)_
- 2026-12-14 · HF download cache files are read-only: copy with copyfile and chmod _(video-folders, unknown)_
- 2026-12-14 · The pilot's thumbnail A repeats the title and has 8 words: the new lint caught it _(packaging, unknown)_
- 2026-12-14 · A template scene kind with fixed words leaks one video's text into the next; carry-forward lets later steps omit data but the first step must have it _(before-video-2, unknown)_
- 2026-12-14 · fact_diff sees only numbers; a rewrite added an unsourced word claim that passed every check until a fresh fact review _(folder-audit, unknown)_
- 2026-12-14 · export_video.py built content/content/<folder> from a relative path and still reported nothing missing _(folder-audit, unknown)_
- 2026-12-14 · A fresh agent's cold start in a scratch copy found 9 real faults that every check had passed (two pages starting a video in opposite ways, a due review behind a new start, proposals enforced as gates); a second fresh review of the FIXES found 6 more. Review the fixes too, not only the first build. _(system-review, claude-fable-5-2)_
- 2026-12-14 · A check that never ran in CI can fail on a fresh clone: git-ignored generated files (learning/QUEUE.md) exist only locally. Test in a copy made from git ls-files before wiring a check into CI. _(system-review, claude-fable-5-2)_
- 2026-12-14 · A file that CI compares (content/BOARD.md) must not depend on today's date: put anything dated in engine.py next/check, and keep the board to what the files say. _(system-review, claude-fable-5-2)_
- 2026-12-14 · A guard that reads tool names must split camelCase and read words in any order (insert_video, uploadVideo); run it over every real connector tool name in the session (196 names -> exactly the 8 that publish). _(system-review, claude-fable-5-2)_
- 2026-12-14 · YouTube 2026: from 1 Feb 2027 the Partner Programme needs 8,000 watch hours; the 16 Jul 2026 clarification names AI personas on finance as unable to earn. We never advise and the narrator never poses as a person or expert (channel/POLICY.md re-check). _(system-review, claude-fable-5-2)_
- 2026-12-14 · A storage review must list what is actually in the store, not only what the repo says: superseded previews and test renders had no clean-up step _(media-prune, claude-fable-5-2)_
- 2026-12-14 · voice/sentences.json is in voice time; video time needs the hook's length added (review pack first cut in the wrong place) _(specialist-agents, unknown)_
- 2026-12-14 · a repo-level check must pass on a folder made a minute ago from the template, or it blocks the push that claims a video (fresh review finding 1) _(specialist-agents, unknown)_
- 2026-12-14 · number parsing: 10,000 split in two and 17% lost its sign in the first contract check; golden cases now hold both _(specialist-agents, unknown)_
- 2026-12-14 · A review that checks completeness and consistency never finds what is absent or unproven: ask an outsider what is missing, and ask what each rule rests on _(structure-and-value, unknown)_
- 2026-12-14 · A fix can make a new fault: 'take the largest EDGAR tag' fixed sales and broke profit and equity (the larger tag counts minority owners). Review the fixes too, with a fresh agent _(structure-and-value, unknown)_
- 2026-12-14 · A test case that expects a substring can pass whether or not its fix works: show every new case FAILS with the fix removed, and use expect_not for a check that must stay quiet _(structure-and-value, unknown)_
- 2026-12-14 · Agreement between two coders is overstated if a field both left blank counts as agreement _(structure-and-value, unknown)_
- 2026-12-14 · Recording an owner's decision: quote his words as his, and mark our reading and our own conditions as ours. Four pages had our conditions under 'Albert, 14 Dec 2026' _(albert-decisions-and-transcripts, unknown)_
- 2026-12-14 · Rewriting a catalogue row dropped a protection that was in the old row (graded lab results only): diff the old text for conditions before replacing it _(albert-decisions-and-transcripts, unknown)_
- 2026-12-14 · A glob like name.* matches name.v2.* too: --replace could delete another kept result _(albert-decisions-and-transcripts, unknown)_
- 2026-12-14 · YouTube blocks full video pages from the cloud workspace (429/403); our own way to read inside a video is the watch route, 20 requests a day free, renewed at midnight Pacific _(albert-decisions-and-transcripts, unknown)_
- 2026-12-14 · A daily allowance counts requests, not successes: a runner must count failed tries against its limit _(albert-decisions-and-transcripts, unknown)_
- 2026-12-14 · engine.py start ignored an unknown option (--dry) and started a video for real; unknown options must stop a command _(video/nvidia-jensen-huang, unknown)_
- 2026-12-14 · A subagent that calls WebFetch on a link it was only given in its prompt stops and waits for the owner's approval: give agents kept copies or the shell route for official pages, and tell them not to use WebFetch _(video/nvidia-jensen-huang, unknown)_
- 2026-12-14 · The topic's own note said 'CEO exit Nov 2026 (re-check)': the research gate found live investigations and a reinstated CEO in NVIDIA's filings. Read the company's latest 8-Ks and 10-Q before any title is proposed _(video/nvidia-jensen-huang, unknown)_
- 2026-12-14 · The first outline was a list of figures after chapter 2: no person, no decision, no cause for bet three. Ask the source-researcher for the MOMENT and the CAUSE in the company's own dated words before the outline is written, and cap spoken figures at three a chapter _(video/nvidia-jensen-huang, unknown)_
- 2026-12-14 · A chapter about a living person must not sit under a question like 'what could undo it', and a quoted judgement without its subject reads as insinuation: state once what the filing says, with its status words beside it _(video/nvidia-jensen-huang, unknown)_
- 2026-12-14 · The archive-session job archived a video's session file at its first merge; it now leaves a session whose Status is not done _(video/nvidia-jensen-huang, unknown)_
- 2026-12-14 · Old EDGAR .txt filings carry the SEC's public key in their header and trip the secret scanner: cut the header when keeping a copy _(video/nvidia-jensen-huang, unknown)_
- 2026-12-14 · contract_check refuses a spoken date on a row whose value is an amount: give dates their own value-less row _(video/nvidia-jensen-huang, unknown)_
- 2026-12-14 · my own one-line edit (SoftBank kept the money) widened the source; re-run the fact diff after any showrunner edit _(video/nvidia-jensen-huang, unknown)_
- 2026-12-14 · the background style reference copies its own room into every scene: draw non-office scenes without it _(video/nvidia-jensen-huang, unknown)_
- 2026-12-14 · do not git stash while agents are writing in the working tree _(video/nvidia-jensen-huang, unknown)_
- 2026-12-14 · redrawing a real person from a text prompt drifts to a different face; when a likeness fails twice, use the approved reference drawing itself _(video/nvidia-jensen-huang, unknown)_
- 2026-12-14 · each picture fix round created new small faults (edge clipping, a likeness regression): check every changed step's still for edges and likeness before handing back _(video/nvidia-jensen-huang, unknown)_
- 2026-12-14 · the opening's hook mix came out at -13.4 LUFS: always measure and normalise hook_mix to -16 before rendering _(video/nvidia-jensen-huang, unknown)_
- 2026-12-15 · Each fix round on gate tools opened a new fail-open; a fresh confirmation review after every tool change caught them _(video/nvidia-jensen-huang, claude-opus-5-5)_
- 2026-12-15 · A spoken line cut for a fact reason stayed on screen in spec.py: grep spec.py for cut words _(video/nvidia-jensen-huang, claude-opus-5-5)_
- 2026-12-12 · NexLev free plan allows 50 MCP calls a week across all tools (plus 5 niche searches a day); budget calls, and for name/clash checks scrape youtube.com search directly (research ytsearch approach)
- 2026-12-12 · A free @handle does not make a channel name unique: generic finance names had 9-18 channels with the exact display name; always search channel names, not just handles
- 2026-12-13 · Content standard: channel/QUALITY_STANDARD.md is the minimum for every video and post. A writer's own pass misses meaning slips and contradictions; fresh-agent cold reviews (script and pictures) caught 12 + 19 + 21 issues on the pilot.
- 2026-12-13 · Narration: headline fragments and bullet-point narration sound robotic in a synthetic voice; overcorrecting gives 40-word lines and filler. Read the whole script aloud as one passage.
- 2026-12-13 · After any script change, captions, chart labels and visual notes go stale (a "3rd year running" card outlived the fix). Map every sentence to its overlays and re-check.
- 2026-12-13 · AI backgrounds: fake lettering, modern objects in period scenes, wrong ages, drawn frame borders. Look at every one and crop borders.
- 2026-12-13 · Voice: picking the best take per line sounds pasted (pitch jumps); pick takes together (pick_takes.py). One fixed tiny gap runs lines together; space by meaning. Speed-up over ~4% sounds rushed. The number-blind listen check missed "$76 billion": numbers are now compared.
- 2026-12-13 · Overlay key 'f' is the face expression; the timed-reveal key is 'frac'.
- 2026-12-13 · Outside skill packs can carry risky extras (a login agent running Claude unattended with mail access; git hooks that amend commits; skills that apply themselves to all writing). Read for ideas, write our own code, install nothing without a security read.
- A fix can undo an older fix (pilot draft 4 brought back N7, N9, N10, F7): after any rewrite, run ai_tells KNOWN-WRONG and re-read SCRIPT_FLAWS' Wrong examples.
- A cold reviewer can be wrong on a fact (the $10,000 "fail"): re-check the source before changing the script, and say which was wrong.
- Test docs by cold start: a fresh agent planning a NEW topic from the repo found a crashing voice job and Buffett text baked into the shared render engine that passing checks never showed.
- A take can say the right words badly: check Whisper's word confidence and the ending pitch, not just the text (v5: slurred 'Risks', squeezed 'railway').
- QA of a render: freezedetect alone misses a "held" picture, because the camera drift keeps it moving; measure change over 1 s on a 64x36 grey copy (below ~1.5 for 5 s = nothing new). Holds that run into a chapter start are the ones a viewer notices (v5 10:15, 13:07).
- Cutting chunks from a rendered mp4: seek to (frame - 0.5)/fps, not frame/fps, or the cut starts a frame late. Check any cut against a fresh render with ffmpeg psnr and a +-1 frame shift.
- Gemini via the watch tool: gemini-3.7-flash shares gemini-3.8-flash's 20-a-day free quota; "high demand" 503s can hit every Flash model at once. Don't plan a same-day Gemini review as a blocker.
- YouTube blocks full video pages (bot check) from cloud servers: pipeline/research reads channel and search list pages only (rounded views, approximate dates). Don't add per-video yt-dlp fetches.
- Google Trends is relative inside one call: compare names only on one anchored scale (prevideo.py topics); a 4-week change on a score under 0.5 is noise (13 Dec: OpenAI "+225%" was really +18%).
- A winning title formula alone is not enough: Eraser Economics got 346K for Blackstone ELI5 but 594 views for Enron ELI5. Famous name + a new angle + a strong drawn thumbnail.
- `voice/sentences.json` is in VOICE time. Video time = `hook_sentences.json` as it stands, then `body_sentences.json` plus the hook film's length (sum of `hook_durs.json`): `pipeline/publish/publish_prep.py timings()`, reused by `pipeline/qa/review_pack.py`. A tool that reads sentences.json alone is ~49 s short on the pilot.
- The voice engine (Chatterbox) is archived by its maker; `job_full.py` pins the version and the weights revision. Same seed, same pin = the same audio, sample for sample (tested 13 Dec 2026). Never unpin without a blind test and Albert's yes.
- A report from a research task is reference, not instruction: check its "this changed" claims on the primary page before a rule moves (13 Dec 2026: 2 of 2 held; its folder layout and "owner's cloned voice" wording did not fit us).
- A check that reads numbers must keep "10,000" as one number and must read "17%" with its sign (both were wrong in the first contract check); a check added to `tests/check_repo.py` must pass on a video folder made one minute ago from the template, or it blocks the push that claims the video.
- A review must ask three things, not two: is it complete, is it consistent, and **what does each part rest on and what is absent** (14 Dec 2026: the first two passed while facts' sources, original value and after-publish trust were missing). `channel/EVIDENCE.md` holds the answer per rule. Also: YAML reads a bare `no` as false and `176e9` as text: quote or avoid them in any file a check reads.
- EDGAR: one company can tag its whole sales under one name and a part under another (Berkshire: `Revenues` $371.4bn, `RevenueFromContract...` $247.2bn for 2025). `facts.py` takes ONE tag per series (sales: the largest figure the company files for its newest year; every other label: the standard tag, so profit and equity are the shareholders' own and never the larger figure that counts minority owners) and joins an older tag only if the figures match in shared years; two earlier versions were wrong (mixed tags; then 'largest' for every label). Per-share figures are not split-adjusted. Always compare one year with the filing.
- NexLev's free plan is 50 calls a week across ALL its tools (not per tool); it ran out on 13 Dec 2026 and returns on 17 Dec. Plan transcript work around it; vidIQ transcripts cost 5 credits each.
- A fix can make a new fault: after a review's fixes, a fresh agent reviews the fixes too, and every new test case is shown to FAIL with its fix removed (14 Dec 2026: 12 real findings, then 7 more in the fixes).
- YouTube blocks full video pages from the cloud workspace (HTTP 429/403; list and search pages work on a good day). Read inside a video with `pipeline/research/watch_notes.py` (Gemini watches it; free allowance 20 requests a day, renewed at midnight Pacific). A result of our own research enters a video through `facts.py keep` and a `kind: own` row with `study`, `method`, `saved`.
- 2026-12-15 · Six builders in parallel with no written contracts between them built pieces that did not fit (JSON fields, exit codes, table columns, a test reading live data another builder then changed). Round 2 wrote the contracts first and combined with two failing tests instead of five. _(process/setup-review, claude-fable-5-2)_
- 2026-12-15 · A check that passes in the work copy can fail in a clean copy: an ignored folder (sessions/ledger) existed locally and not in a fresh clone. The new push hook caught it on its first real use. The last check before a push must run on a clean checkout that has GitHub's real main. _(process/setup-review, claude-fable-5-2)_
- 2026-12-15 · A test that pins today's live data breaks on the next honest change (which three questions were asked; a file sent but not stored): tests build their own fixture and assert a rule. _(process/setup-review, claude-fable-5-2)_
- 2026-12-15 · Every fix round on gate tools opened new holes: 7 of 7, then 5 of 5, then 1 of 1 fresh reviews said fix first. Write down what the tool is for (the honest path is one command, a sloppy mistake is caught, a departure is visible) and list deliberate forgery as out of scope, or the rounds never end. _(process/setup-review, claude-fable-5-2)_
- 2026-12-15 · Two restarts of the session's server stopped running agents mid-task. What saved the work: agents write to disk as they go, the lead keeps a state file on disk with each agent's id and work copy, and a stopped agent is resumed with a message to its id. _(process/setup-review, claude-fable-5-2)_
- 2026-12-15 · scripts/approve.py ask and record do not update ops/asks.yaml (the asked date, the answered status): the lead set them by hand on 15 Dec. Until the tool does it, an answered question still shows as waiting. _(process/setup-review, claude-fable-5-2)_
- 2026-12-15 · The lead force-pushed its own backup branch once (rule: never force-push): use a new branch name for each backup. The lead also committed builders' work with the hooks switched off during integration; with the hooks on, the last commits were stopped for a missing owner line and had the board rebuilt. _(process/setup-review, claude-fable-5-2)_
- 2026-12-15 · The register of 15 Dec (207 findings at e7f1d58): 78 closed with proof, 76 partly, 26 open, 26 Albert's; of 50 serious ones 25 closed, 23 partly. Half-closed serious findings include: the Claude Code hooks do not run in the cloud workspace, nothing forces the use of ship.sh, the reading load per agent did not shrink. _(process/setup-review, claude-fable-5-2)_
- 2026-12-15 · A correction of Albert's that matches an existing lesson row must carry that row's id (PL69 here), not NEW: with NEW the repeat can only be seen by similar wording and cannot be resolved by a RESOLVED line. _(process/setup-review, claude-fable-5-2)_
- 2026-12-15 · The retro freshness check cannot pass in one go when the learning loop files a new inbox row: evals/INBOX.md, evals/LESSONS_INDEX.md, content/BOARD.md and projects/youtube-studio/STATE.md are written by the loop and the state tool but count as work in scripts/fingerprint.sh. A second, closing retro was needed. Either leave those generated files out of the fingerprint or have learn.py re-stamp the retro it has just processed. _(process/setup-review, claude-fable-5-2)_
- 2026-12-15 · The local repo check read git-ignored scratch (content/zz-*/ folders, a trial script under content/<video>/voice/) and failed in the work copy while a clean copy passed. A check must judge what git holds (tracked files, plus new files that are not ignored): tests/check_repo.py and tests/test_machinery_deps.py now ask git; tests/test_check_tracked_only.py proves both directions. _(process/setup-review, claude-fable-5-2)_
- 2026-12-15 · A tool that makes its own commit (scripts/review.py launch) was refused on GitHub's runner, which has no git name or email set; this machine has one, so every local run passed. A tool commit must carry its own name (-c user.name, -c user.email), and a test must run it with an empty home (tests/test_review_no_identity.py). _(process/setup-review, claude-fable-5-2)_
- 2026-12-17 · PL70: stopping a render by killing render_video.py alone left chunks.py, shoot.py, ffmpeg and Chrome writing; a second run wrote the same chunk names and two chunks broke (one 0-frame chunk passed an ffprobe duration test). Now: render_lock.py (one render per work folder), render_video.py --stop WORK, chunks cached only with the exact frame count _(video/nvidia-jensen-huang, claude-opus-5-5)_
- 2026-12-17 · PL71: a 9.4 s hold into the Chapter 4 break (7:37) was found only by final_check after a 40-minute render. Now: pipeline/qa/plan_holds.py estimates holds from spec.py and sentences.json before filming (contract_check HOLDS, render_video.py stops on a FAIL); a card re-drawn in place with only a new kicker is not a change _(video/nvidia-jensen-huang, claude-opus-5-5)_
- 2026-12-17 · PL72: a notes-only script.md fix (header, Sources line) changed the script sha and made every saved review stale right before the voice. Notes-only fixes wait until after the full render or go in with the next scored draft (checklist line; no script check) _(video/nvidia-jensen-huang, claude-opus-5-5)_
- 2026-12-17 · PL73: launch_job.py --fetch logged cost but downloaded nothing; pick_takes.py wanted take folders not wav subfolders; sentences.json was joined by hand. Now fixed in the tools, sequence in pipeline/voice/README.md _(video/nvidia-jensen-huang, claude-opus-5-5)_
- 2026-12-17 · PL74: the pictures review ran 4 rounds against the limit of 3 and the render went ahead for Albert's review with that decision open; written as a dated fact in status.md section 6; no pictures-rounds ask exists in ops/asks.yaml yet _(video/nvidia-jensen-huang, claude-opus-5-5)_
- 2026-12-17 · PL75: listen_check marked 40 of 114 body sentences to listen to and no rule says what happens next; a proposal (ours, not in force) is PILOT_LESSONS 75 and INBOX i036 asks Albert _(video/nvidia-jensen-huang, claude-opus-5-5)_
- 2026-12-17 · A test that writes a fixed date ('15 Dec 2026') breaks two days later; tests must take today from scripts/clock.py _(video/nvidia-jensen-huang, unknown)_
- 2026-12-17 · A README that names a per-video file must write content/<video>/..., or the repo check reads it as a missing repo file _(video/nvidia-jensen-huang, unknown)_
- 2026-12-17 · Whisper small writes a spoken 'the twenty-second of January' as '22 January': use medium.en to prove a date's spoken form _(video/nvidia-jensen-huang, unknown)_
- 2026-12-17 · A close listen on a clip cut at the sentence edge can miss 'the ... of'; re-hear in the finished video before acting _(video/nvidia-jensen-huang, unknown)_

## Corrections from Albert
- In `memory/CORRECTIONS.md`: part 1 his exact words (each with its source), part 2 what he said in our words, part 3 what did not come from him. No working lesson is kept there; those are above.
