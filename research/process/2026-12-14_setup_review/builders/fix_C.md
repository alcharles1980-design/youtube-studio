# Fix C (pipeline) notes, 14 Dec 2026. Work copy /tmp/wt/C, branch fix/pipeline, nothing committed.

## Closed (review id -> change -> test)
- 1 hook count -> pipeline/voice/hookcount.py (spec.py HOOK_PARAGRAPHS + Hook rows of lines.json, must agree, no default); used by assemble.py, stills_prep.py, build.py (also stops if body times go backwards / start late). -> tests/test_pipeline_hook_count.py
- 2 NUMBER? -> listen_check.words_to_digits + number_check (words heard as numbers, dropped numbers, years). -> tests/test_pipeline_numbers.py
- 3/4 narration vs timings + one narration file -> pipeline/qa/voice_check.py (pick_narration: hook_mix.wav else hook.wav; 0.5 s check; sha256 printed); used by render_video (--opening and full, no copy step) and pre_albert. -> test_pipeline_voice.py, test_pipeline_media.py
- 5 build.py: step count vs sentence count stops with paragraph number and both counts; prep_lines no longer splits at ":".
- 6/7/8 prep_lines: H100/B200/3M/401k; commas after numbers kept; per-video voice/pronounce.json (NVIDIA names moved; lines.json proven byte-identical after the move, then only the comma/colon changes); 0 rows exits 1. -> test_pipeline_voice.py
- 9 pipeline/voice/assemble_joined.py (general, `say` recorded, pdurs), README "Joined passages". Reproduction: hook_raw.wav BYTE-IDENTICAL, sentence times identical, master differs max 0.009 amplitude (room-tone noise). NOTE the final hook used takes/v2nvjoin/wav/000.wav and 001.wav (not pick/wav/001.wav, which is another take).
- 11 hook_durs.json now has pdurs (per paragraph); template hook_page reads it.
- 12 media.json folder: NVIDIA filled; placeholder folder is an error in voice_check.media_folder, export_video, media_prune, render fallback.
- 13/14/15 launch_job rewritten: worst case for the whole round counted BEFORE upload, refuses > $1.00 without --albert-ok, refuses empty/placeholder lines, writes cost row at launch, --fetch fills actual, --settle fills blanks; reference clip uploaded per prefix with sha check; job_full uploads a partial tar every 25 lines and prints pip freeze.
- Stage guard (post-mortem 6.4): body job refused while gate 4 has an open box or opening not approved; --hook-only.
- 17/18 render_video exits with final_check's code (and P27 holds); final_check fails on ffmpeg/ffprobe failure or short decode; seam_stills, pace_check fail loud.
- 19 prep_backgrounds by content sha (.sha stamp). 21 pick_takes line numbers, takes_<OFF>.json, clear error. 25 media_prune needs master too.
- P27 -> pace_check.py --scenes (CUT_SCORE 0.30: real cuts 0.33-0.64, punches/cards 0.03-0.26 on NVIDIA v3/v4); opening_check.py --video-dir reads NUMBER_HOLDS (ast), FAILs on hold < 2.5 s, cut inside, or digits with no declaration; render_video runs it on opening and master. -> test_pipeline_holds.py
- pre_albert: voice check, P27, media sha256 on media.json AND Hugging Face (--offline = WARN), made-from record by content (render_video writes <video>.inputs.json), state.py check when it exists, saves audits/<date>_pre_albert_<mode>.md (N17).
- N12 pipeline/qa/pace_targets.json (numbers unchanged, pilot measured). N13 loudness tests for sfx.normalise, sfx.mix, assemble.py master in test_pipeline_media.py (all land on -16).

## Findings for Albert
- NVIDIA opening v4 FAILS P27 as declared: 215.9 stretch 3.8-7.02 has a full cut at 6.0 s (scenes 2.2 s + 1.0 s); the 31-blocks hold 7.02-10.35 (3.3 s) passes.
- Pilot: HF body.wav (91.68 MB = 955 s) matches its timings; LOCAL voice/body.wav is 940.65 s (stale, 14.4 s short). Pilot hook.wav is 0.51 s longer than hook_sentences (limit 0.5): FAIL by 0.01 s.
- Pilot pace (v6 phone copy): opening 29.3/min, longest gap 6.5 s (fails the 4 s rule); body 4.9/min, longest 32.5 s (fails 15/min, 8 s). The band is his to set.
- NVIDIA build.py now stops: 3 paragraphs where script sentences and spec steps differ (script p45, p69, p74 = spec entries 40, 64, 69). New lines.json (119 rows) must be prepared again before the body voice; hook rows' say unchanged.
- Template script placeholder paragraph = 2 sentences but spec has 3 steps (template would stop build).

## Not closed
#10 NVIDIA hook word times still constants (added an assert on T only); #16 shared spoken-paragraph parser/"## Notes" (versions.py is another builder's); #20 chunk key (shoot.py hash would re-film every cache), fonts; #22 sfx gain/seed (would change the approved hook_mix sound: Albert's call); #23-24, #26-28 not mine/not done; pace of other launchers (pipeline/hf_wan_launch.py not in my files); pip pins: no log recorded versions (pip -q); job_full now prints pip freeze, pin huggingface_hub (and the rest) from the next successful job log. pre_albert.made_date still uses mtime for untracked files because tests/test_pre_albert.py pins that behaviour.

## For another builder
- scripts/engine.py start: set media.json "folder" to f"videos/{folder_name}/" (replace the '<this folder name>' placeholder) when copying _template.
- tests/test_pre_albert.py: stop pinning mtime in made_date test; check_repo: fail on '<' in any media.json folder; run tests/test_pipeline_*.py.
- Manual hook_mix copy mentioned in: content/_template/status.md line 89 ("Full render ... hook_mix.wav copied over WORK/voice/hook.wav first"), content/_template/README.md:106, channel/PRODUCTION_PROCESS.md:86, channel/QUALITY_STANDARD.md:89, NVIDIA status.md:106 and README.md:63, pilot README.md:67.
- Move GEICO / General Re from prep_lines.CB to content/2026-12-12-buffett-real-engine/voice/pronounce.json ({"respell": {"GEICO's": "Guy-co's", "GEICO": "Guy-co", "General Re": "General Ree"}}) then delete them from CB.
- Template script.md next-video placeholder should be 3 sentences like its spec.
- Status/UPLOAD pages: media.json files entries are now {what, sha256, size}.

## Albert decides
- Is a four-job voice round one run or four for the $1 rule? (coded: the round). Note the 14 Dec NVIDIA rounds cost ~$0.10 per job actual vs $0.30 estimates.
- The pace band (pilot fails the newer numbers). Whether hooks may pass with P27 failure on 215.9.

## Uploaded to Hugging Face (Greattests/youtube-studio-media, videos/2026-12-14-nvidia-jensen-huang/)
voice/hook.wav 2,420,858; voice/hook_mix.wav 4,841,638; previews/opening-v4-hook.mp4 6,103,899; voice/hook_joined_inputs.tar 12,421,120; voice/stale/body_draft4.wav 82,896,290 (stale, labelled). sha256 in media.json.

## Run
python3 tests/test_pipeline_{numbers,hook_count,voice,holds,media}.py (each standalone); old-code proof: each fails in /tmp/old_C.
