# Reviewer 05: bug hunt in the production code (voice, render, audio, QA tools, scripts, per-video visuals)
Repo /home/claude/youtube-studio, branch process/setup-review @ 16f6db0. All runs happened in the clone /tmp/setup_review/clone_05 (checked out at 16f6db0). Nothing in the repo was changed.

## Verdict: FIX FIRST
The tools work on the pilot, which they were tuned to. They are not yet safe for video 3. Three kinds of fault hide errors instead of stopping:
- **A wrong hook count gives a wrong body silently.** The shared voice and timing tools default to the pilot's 9 hook paragraphs, and the body builder (build.py) accepts the mismatch without complaint (shown below).
- **The number check misses wrong numbers heard as words.** listen_check flags nothing when Whisper writes a wrong number as a word or drops it.
- **Nothing checks the narration file against its timing file.** The pilot's own local body.wav is 14.4 s shorter than its sentences.json.

On top of that, several things the pipeline needs exist only by hand or only on one machine:
- the joined-passage hook assembler (in a git-ignored folder);
- the hook_mix copy step;
- media.json's folder;
- the NVIDIA hook's word times (hard-coded);
- the respellings (inside shared code).

The Hugging Face launcher prints the worst-case cost but does not enforce the $1 limit, and it will launch a job on an empty lines file.

## Findings
| # | Finding | Evidence | Label | Sev | Smallest fix | Effort | Albert decides |
|---|---|---|---|---|---|---|---|
| 1 | Hook paragraph count is set in three places: `assemble.py` argv[4] (default 9), `stills_prep.py timings` (default 9) and spec.py `HOOK_PARAGRAPHS` (template 4, NVIDIA 5). If they differ, build.py still builds, using hook-clock times for body paragraphs. | Template folder copied in the clone: `stills_prep.py timings V` (default 9), then `build.py`: "body page: 22 beats, 8 paragraphs, 14.4 s". With N=4 the same build gives 29.8 s. No error either way, because `len(body)==len(SPEC)` still holds. Code: assemble.py:6, stills_prep.py:13, build.py:13-17 | REAL | high | Read HOOK_PARAGRAPHS from spec.py in assemble and stills_prep (no default). In build.py, assert that body t0 starts at 0 and never goes down | S | no |
| 2 | listen_check's NUMBER? gate misses a wrong number that Whisper writes as a word, and a number dropped altogether (`bad_num = bool(hn) and ...` is False when nothing is heard as digits) | In the clone: script "That's 31 times..." heard "That's thirteen times..." gives no flag, sim 0.89 (above the 0.85 cut-off, so not even listed). Heard with the number dropped: no flag, sim 0.94. Year and number dropped, "two hundred billion" for 215.9: NUMBER? False, sim 0.69, which qa_report rates only LOW "WORDS DIFFER". listen_check.py:66, qa_report.py:31 | REAL | high | Turn the heard words into digits with a words-to-number step before `nums()`. Flag when the script has numbers and none are heard | S | no |
| 3 | Nothing checks narration wav against sentences.json. The pilot's local `voice/body.wav` (12 Dec) is 940.65 s, but its `sentences.json` / `body_sentences.json` (13 Dec, v6) end at 955.01 s. The render pads the audio (`apad`), so final_check's SYNC check cannot see a drift of up to 14 s | ffprobe against the JSON (command in this session). render_video.py:96-97 (apad/atrim) | REAL | high | In render_video and the opening path, fail when \|wav duration - (last t0+dur)\| > 0.3 s. Record a hash of the wav inside sentences.json | S | no |
| 4 | The opening test and the full render take narration from different places. Opening: `VIDEO/voice/body.wav` first (line 53) and `voice/hook_mix.wav` first (line 46). Full render: `WORK/voice/*.wav`, else HF; it never reads hook_mix. So Albert can approve an opening with effects and fresh audio while the full render quietly uses plain hook.wav, or a stale local body.wav | render_video.py:46-53 vs 77-83. The README step 8 says "copy hook_mix over WORK/voice/hook.wav" by hand | REAL | medium | One function picks the narration, used by both paths: hook_mix if present, otherwise stop. Print the sha of the chosen file | S | no |
| 5 | build.py quietly blanks or drops picture steps when a paragraph's sentence count differs from its `steps` count (`step = spec['steps'][i] if i < len(...) else []`). The sentence splitter also splits at ":" before a capital or a quote mark, which spec writers do not count. | On the current scripts: NVIDIA has 5 paragraphs with more sentences than steps (spec index 22, 34, 40, 64, 69; e.g. "Huang explained the purchase at the time:" + quote); the pilot has 2 (18, 62). Nothing is printed. build.py:41; prep_lines.py:36 | REAL | medium | Print a warning listing every mismatch (or assert unless the entry has `hold=True`). Count sentences with the same splitter in stills_prep's map | S | no |
| 6 | prep_lines puts "a" in front of a number inside a word: "H100" becomes "Ha hundred". Every product code (A100, B200, GB200, 3M, 401k) breaks the same way. It is currently patched one word at a time in the shared `AFTER` table | prep_lines.py:22-27. Output: "the H one hundred its new flagship chip" only because of AFTER["Ha hundred"] | REAL | medium | Apply the "a hundred" rule only when the number stands alone (`(?<![A-Za-z])`); spell digits inside letter+digit tokens one by one | S | no |
| 7 | prep_lines drops the comma after every number (`\d[\d,]*` eats the trailing ","), so the voice loses the pause: "the NV1, came out" is read "the N-V one came out", and the same happens after "RIVA 128," "DGX-1," "H100," | Clone run on the NVIDIA script. prep_lines.py:26 | REAL | low | Regex `\d{1,3}(?:,\d{3})+(?:\.\d+)?\|\d+(?:\.\d+)?` | S | no |
| 8 | Video-specific respellings live in shared code: `CB` (GEICO, General Re) and `AFTER` (NVone, RIVA, DGX, SGI, cuda-convnet) in prep_lines.py. Every new video has to edit the shared file, and one video's fixes can change another video's re-voice | prep_lines.py:8-13 | REAL | medium | `voice/respell.json` in each video folder, merged over a shared base list | S | no |
| 9 | The joined-passage hook assembler (V13, used for the NVIDIA hook Albert is reviewing) exists only in `content/2026-12-14-nvidia-jensen-huang/voice/trial_joined/assemble_joined.py`, which .gitignore:19 (`content/*/voice/*`) excludes. It is missing from every clone and from CI, and it cannot be reproduced | `git check-ignore -v` shows .gitignore:19 | REAL | high | Move it to `pipeline/voice/assemble_joined.py`, add a test and commit it | S | no |
| 10 | NVIDIA hook_page.py hard-codes 30 spoken-word times (`W`) and 18 shot starts (`T`), taken from one take of hook.wav. If the hook is re-voiced, the pictures drift with no error. anchor_punches.py exists to prevent exactly this, but this page does not use it. The page also has no `len(D)` assert, unlike the template | hook_page.py lines 3 and 49-50 of the NVIDIA folder | REAL | medium | Read the times from `voice/hook_words.json` through anchor_punches (or a Whisper word file written by assemble). Assert that the shot times are below sum(D) | M | no |
| 11 | hook_durs holds one duration per hook SENTENCE (assemble.py:37, stills_prep:21), but the template hook_page asserts one per hook PARAGRAPH (`len(D)==len(SCENES)`, docstring "one duration per hook paragraph"). A hook paragraph with two sentences breaks the template, with a misleading message | template hook_page.py:6,38-39; assemble.py:37,53 | REAL | medium | Write `durs` per paragraph (sum its sentences) and keep `sentence_durs` alongside | S | no |
| 12 | `engine.py start` never fills media.json's `folder`. The NVIDIA folder still has `"videos/<this folder name>/"`, so render_video's HF fallback (lines 51, 82), export_video and media_prune all point at a path that does not exist | content/2026-12-14-nvidia-jensen-huang/media.json; engine.py:447-461 (fills metadata, not media) | REAL | medium | Fill `folder` in `start`; check_repo fails on `<` in media.json | S | no |
| 13 | launch_job: the $1 rule is only printed. With `--go` and a worst case above $1 it still launches. It also launches on an empty or 0-line lines.json. The R13 standard (four parallel jobs, about $0.60 worst case each) is $2.40 worst case per voicing round, with no single gate. Spend is logged by hand (the job prints "log the cost..."), and the 11:11 NVIDIA rows still have blank `actual_usd` | Clone: `--timeout 14400` prints "WORST CASE ABOVE $1" and exits 0. An empty lines file gives "0 lines ... dry run" with rc 0. launch_job.py:20-22,35; sessions/costs.csv | REAL | medium | Exit 1 above $1 unless `--approved "Albert D Mon"`; exit 1 when n==0; append the cost row from code (est at launch, actual from inspect_job) | S | yes (does "a run" mean one job or the four-job round?) |
| 14 | The voice job's reference clip is not pinned. Every launch uploads the local `fenrir_ref.wav` to the dataset ROOT, and every job downloads the latest root copy. A clone with a different or corrupt clip silently changes the channel voice for every job launched or still downloading. Lines.json at the same prefix is overwritten in the same way | launch_job.py:28, job_full.py:11 | REAL | low | Upload to `PREFIX/fenrir_ref.wav`; check the sha256 in job_full against a constant | S | no |
| 15 | job_full uploads results only at the end (`wav.tar`). A job that hits its timeout at line 160 of 170 bills the full time and gives nothing back | job_full.py:26-32 | REAL | low | Upload the tar every 25 lines, or `HfApi.upload_folder` in a background thread | S | no |
| 16 | prep_lines voices any `[x] text` line in any section before "## Changes" or "## Sources", including "## Notes". safety_check skips "## Notes", so a line can be voiced and never checked. A script with no sections gives "0 sentences" and exit 0; assemble on an empty lines file also exits 0 and writes empty files | Clone: s2.md with "## Notes / [x] TODO fix the chart." is voiced. prep_lines.py:29-37; safety_check.py:62-68 | REAL | medium | One shared `spoken_paragraphs()` (there is already a spoken_text test) used by prep_lines, safety_check and fact tools; exit 1 on 0 rows | S | no |
| 17 | `render_video.py` ignores final_check's exit code (line 110: `subprocess.run` with no check), prints "done:" and exits 0 when the final file has CRITICAL or HIGH findings. qa_report always exits 0 | render_video.py:110-111; qa_report.py:100 | REAL | medium | `sys.exit(rc)` after the final check; qa_report exits 1 on CRITICAL or HIGH | S | no |
| 18 | final_check ignores ffmpeg's return code. If decoding fails partway, the arrays come back empty or short, no items are found, and the check PASSES (exit 0) | final_check.py:55-58 | REAL | medium | Fail when r.returncode != 0 or when len(g5)/5 < 0.9 x duration | S | no |
| 19 | prep_backgrounds refreshes WORK/bg only when the source is newer (mtime). The chunk key hashes the SOURCE image, not the image actually filmed. A replaced background with an older mtime (from tar, `cp -p`, or an HF download) is filmed from the stale WORK/bg copy and cached under the new key permanently. (Extends the known opening-cache item: this is the body chunk cache) | paths.py:14; chunks.py:47 | REAL | medium | Rebuild WORK/bg when the source hash changes (store a .sha next to it); hash `WORK/bg/*` in the key | S | no |
| 20 | The chunk key leaves out shoot.py (jpeg quality, viewport, wait time), FPS and the fonts. Every page loads Anton/Inter from fonts.googleapis.com at render time. A chunk filmed while that request failed falls back to another font and is reused for good. charts.py uses absolute font paths under /usr/share | page_tmpl.html (Google Fonts link), shoot.py:13, chunks.py:22-23; NVIDIA visuals/charts.py:10-11 | REAL | low | Ship the fonts from `fonts/` as file:// @font-face; put the shoot.py hash in the key | S | no |
| 21 | pick_takes with `PICK_OFFSET` (the README's "two halves in parallel"): `takes.json` writes `line=i` (slice-relative, although the docstring says full numbering), and both halves write the same `OUT/takes.json`, so one half's record is lost. A line with no takes crashes with a bare `max() arg is empty` | pick_takes.py:66,110-111 | REAL | low | `line=i+OFF`; `takes_{OFF}.json`; a clear error for missing takes | S | no |
| 22 | sfx.py: each event's gain `g` is cancelled by renormalising the whole effects track to its peak, so a single event marked `g: 0.3` plays at full level. The seeded RNG is drawn in event order, so adding one effect changes every later effect's sound | sfx.py:14,103-106 | REAL | low | Scale by a fixed reference (the voice peak) and apply g after that; seed each event from (k, t) | S | no |
| 23 | The NVIDIA voice files in git do not match the script that is now there: committed `sentences.json` has 139 rows / 77 body paragraphs and the old promise wording; the fresh `lines.json` has 121 rows / 73. build.py stops ("spec has 73 entries but the script has 77"), so render_video `--opening` falls back to HOOK ONLY. Expected before the body voice, but stale JSON is committed beside current ones with no marker | Clone run of build.py and prep_lines | safe-but-noted | low | Stamp each voice JSON with the script sha it was made from; pre_albert compares the stamps | S | no |
| 24 | prep_lines reads dates in UK order as "on five March two thousand" and "twenty-two January nineteen ninety-nine". A narrator would say "the fifth of March" | Clone run output | cosmetic | low | Read "D Month" as an ordinal with "the ... of" | S | yes (house style) |
| 25 | media_prune deletes `render/` whenever `final/upload*` exists. It never checks that `final/master*` exists, so a master kept only under render/ would go. It is dry-run by default, so this is safe while Albert reads the plan | media_prune.py:28,35 | safe-but-noted | low | Require `final/master-1080p.mp4` as well, and that its size matches media.json | S | no |
| 26 | manifest.py writes `cost_per_share_round_trip: 0.005` (the trading lab's template) into every manifest of a video project | scripts/manifest.py:31 | cosmetic | low | Remove it from this repo's copy | S | no |
| 27 | `engine.py start` is blocked on the main repo today: the pilot's opening approval text ("v5 opening test approved by Albert 13 Dec 2026 04:17 ET ...") is not in the `**Albert (D Mon YYYY):** "..."` form, so the brake stops every new start | Clone: `engine.py start 3` exits 1 with that message | REAL | medium | Rewrite the pilot's box in the required form, quoting his words | S | yes (his words) |
| 28 | facts.py falls back to the User-Agent `contact@example.com` when no SEC UA is set. SEC may answer 403 (rate-limited), and the error wording makes it look like a network fault | facts.py:65-70 | safe-but-noted | low | Stop with a clear message when no UA is configured | S | no |

## What will break on video 3
1. **Hook count.** If the hook has any count other than 9 and someone forgets the N argument, assemble/stills_prep build a wrong body with no error (#1).
2. **New product codes and names.** Codes like "A100" or "3M" are read as "Aa hundred" (#6). Every new name means editing shared prep_lines (#8). Commas after numbers vanish from the read (#7).
3. **media.json.** Its folder is still `<this folder name>` (#12), so the render's HF fallback, export and prune all fail.
4. **Hook voicing.** The joined method that video 2 used is not in git (#9). The template hook_page fails as soon as a hook paragraph has two sentences (#11). Copying the NVIDIA hook_page brings in hard-coded word times (#10).
5. **Hook audio.** If hook_mix is not copied by hand, the final render ships the hook without effects (#4).
6. **Body pictures.** A colon before a quote adds a sentence, and its picture step silently slips (#5).
7. **Charts.** More than 6 bars needs a per-video PIL script with machine-specific font paths (NVIDIA charts.py, #20).
8. **Number gate.** "0 NUMBER?" can pass with wrong numbers (#2).
9. **Starting the video.** `engine.py start` refuses until the pilot's approval line is rewritten (#27).

## Reuse test (template folder made in the clone; `engine.py start` was blocked by #27, so it was copied the same way `start` does)
- What worked without code edits: prep_lines, stills_prep timings (once N=4 was passed by hand) and build.py on the template.
- Files a specialist must write by hand for each video:
  - text and data: script.md, visuals/spec.py, visuals/hook_page.py (the template is a starter);
  - pictures: visuals/background_prompts.py, visuals/backgrounds/*.jpg;
  - voice and hook: voice/hook_gaps.json, voice/hook_words.json, voice/hook_punch.json (or anchor_punches output), voice/hook_sfx.json;
  - metadata: media.json `folder`, metadata.json;
  - extra picture scripts (NVIDIA: charts.py, compose_p29/p50/split/stacks.py);
  - respellings, which go inside shared prep_lines.py.
- How much the NVIDIA visuals share with the pilot (non-blank lines, difflib):

| File | Lines shared | NVIDIA total | Pilot total | Template total |
|---|---|---|---|---|
| hook_page.py | 22 with the pilot, 19 with the template | 135 | 67 | 81 |
| background_prompts.py | 12 with the pilot, 10 with the template | 185 | 87 | 27 |
| spec.py | 73 (mostly the header and comments) | 408 | 322 | – |

  Each hook is effectively written from scratch.
- What should move into the shared engine:
  - a hook scene library, timed from word files rather than constants;
  - a >6-bar chart kind in page_tmpl;
  - the joined-passage assembler;
  - a function that picks the narration, prefers hook_mix and checks its duration;
  - the house-style prompt builder for backgrounds;
  - a respelling file for each video;
  - one spoken-paragraph parser for every tool.

## What is good
- The cost brake reads est_usd when actual_usd is empty and matches rows by branch slug.
- The chunk cache writes through a temp file and `os.replace` (atomic), rounds times to frames, and its frame bounds agree with shoot.py.
- build.py refuses scene kinds with missing data.
- final_check and seam_stills measure holds the same way.
- media_prune is plan-first, needs `--yes`, and never touches files it does not list.
- The voice engine is pinned by version and revision.
- The token goes in as a job secret and never into the environment or the logs.
- Every .py in scope compiles and every .sh passes `bash -n`.
- test_spoken_text, test_pace_fast, test_opening_check, test_pre_albert and test_engine_drift all pass in the clone.

## What I did not check
- No HF job was run, and launch_job was never run with `--go`.
- No full render or chunk film; Playwright filming was not exercised.
- pick_takes, anchor_punches and listen_check were not run end to end on audio (only the number logic was tested).
- export_video `library`, scoreboard/evals/learn, pipeline/publish, gemini_review, and kie/cf/hf_wan clients were not covered.
- The thumbnail scripts and brand.py rendering were only skimmed.
- Network behaviour (Google Fonts offline, SEC) was reasoned from the code, not observed.
