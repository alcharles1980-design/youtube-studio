# MEMORY.md — what the team has learned (durable only)

One line per learning, dated, newest at the bottom. Leave out task status; that goes in sessions/.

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
- 2026-12-10 · A time-based 'retro since N minutes' gate is bypassed by committing; gate on a content fingerprint instead _(main, claude-opus-5-5)_
- 2026-12-10 · Supabase RLS with no policies returns 0 rows to anon, so health checks need a server-side read key _(main, claude-opus-5-5)_
- 2026-12-10 · GitHub Actions: a step's own env is not visible to its if: condition; set it at job level _(main, claude-opus-5-5)_
- 2026-12-10 · Guardrail scanners must exclude their own rule files and test fixtures, or the repo cannot commit itself _(main, claude-opus-5-5)_
- 2026-12-10 · .env.example must be allowed by secrets-file rules; only real .env files are secret _(main, claude-opus-5-5)_
- 2026-12-10 · Check each repo's real visibility (list_repos) before choosing install flags; positive-minds-cms and recipe-studio are public _(session/post-push, claude-opus-5-5)_
- 2026-12-10 · In Claude cloud sessions the GitHub API is authenticated by the session proxy for attached repos: use curl, not gh (its GH_TOKEN is invalid); no PAT needed _(session/post-push, claude-opus-5-5)_
- 2026-12-10 · Shallow clones don't track other branches: fetch with 'origin BR:BR' and widen remote.origin.fetch before switching _(session/post-push, claude-opus-5-5)_
- 2026-12-10 · Workflows that write to other repos must be manual-only until the pilot passes, and skip quietly when their token is missing _(session/post-push, claude-opus-5-5)_
- 2026-12-10 · Shell: bash -n checks only the FIRST file; an apostrophe inside a double-quoted ${var:+word} breaks parsing; nested heredocs with the same end marker cut the outer one short; xargs breaks on apostrophes (use sed)
- 2026-12-10 · Mature repos already have their own handover/decisions/learning: map them (adapter) rather than adding copies _(v5.2-adapter, claude-opus-5-5)_
- 2026-12-10 · Tests that read gitignored build outputs fail in a fresh clone: render first in CI or skip clearly _(v5.2-adapter, claude-opus-5-5)_
- 2026-12-10 · Installs must not carry the template's own state (skill backlog, decisions, feeds) into a new repo _(v5.2-adapter, claude-opus-5-5)_
- 2026-12-10 · gitleaks-action: on pull_request needs pull-requests: read (else 'Resource not accessible'); on push/PR it scans only that push's commits, so schedule a full-history scan _(v5.2-adapter)_
- 2026-12-10 · Opt-in workflows must skip quietly when their secret is missing (seen twice: sync and claude-review) _(v5.2-adapter, claude-opus-5-5)_
- 2026-12-10 · git core.hooksPath is per-clone config, not committed: switch it on at session start or fresh clones run without guardrails _(v5.2-adapter, claude-opus-5-5)_
- 2026-12-12 · Upstream yt-* skills read ~/.claude/youtube/voice.md; repo keeps channel/voice.md, so run scripts/sync_voice.sh in a fresh workspace _(agent-team-setup, claude-opus-5-5)_
- 2026-12-12 · A repo made from the template carries every other project's charters, feeds and cards; strip them in the first setup commit _(agent-team-setup, claude-opus-5-5)_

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

## Corrections from Albert
- Moved to `memory/CORRECTIONS.md` (verbatim, no line limit; 14 Dec 2026). `scripts/learn.py` appends there.
