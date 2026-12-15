# Verification C (pipeline), commit e7f1d58, fresh verifier, 15 Dec 2026
Scratch clones /tmp/setup_review/v_C (and v_C2 for broken-test runs). No paid job, no --go, no network, nothing written to /tmp/wt/INT or /home/claude/youtube-studio.

## VERDICT: FIX FIRST (narrow)
Why: the money guard can be satisfied by a hand-typed ledger row, and by an environment variable that swaps the ledger. No `approve.py check` runs in the launcher. All 14 first-review findings re-test as FIXED or PARTLY. Nothing found that lets a stale film or voice pass the packet, the pilot rebuilds, and every control tested fails when broken.
Strict reading of your criterion ("money without a RECORDED approval"): a forged row is a "recorded" row, but it is not Albert's word. If you read it that way it is OPEN-high, not FIX FIRST. Your call; I put it first below.

## 14-row table
| # | Finding | Result | Evidence |
|---|---|---|---|
| 1 | --round-jobs 0 / -4 | FIXED | `launch_job.py pref L --hook-only --round-jobs 0` -> "REFUSED: --round-jobs 0 ... counted as at least 4", rc 1; -4 same. `--timeout 99999` -> "REFUSED ... between 60 s and 14400 s", rc 1 |
| 2 | --hook-only with no section "Hook" | FIXED | scratch video, section renamed "Hook: the bet": voices 5 lines (from spec HOOK_PARAGRAPHS), not 121. Spec removed and no "Hook" rows: "LAUNCH: --hook-only cannot find the hook ... Nothing was uploaded" |
| 3 | round size and approval | PARTLY | Default round prints "worst case this job (timeout 90 min) $0.60; ... whole round of 4 job(s) $2.40", refused without approval. Body job, gate 4 open (NVIDIA): "STAGE GUARD: gate 4 ... open". Scratch ledger rows made with approve.py record, words "TEST ONLY not Albert yes": matching yes row dated today = accepted (dry); dated yesterday = accepted; row marked no = refused; other video = refused; 8 Dec = refused; two matching rows = refused; row naming $0.50 against $1.60 = refused; no $ in box = refused; $1.60 row vs $2.40 round = refused. Still open: no sum of today's costs.csv (see O1-O3) |
| 4 | MADE-FROM record of another film | FIXED | record only for a.mp4, run on b.mp4: "FAIL MADE-FROM: no b.mp4.inputs.json"; film_sha256 zeroed: "describes another film ... not these bytes"; hook_durs.json sha edited: "changed after the video was made"; script.md edited: FAIL; hook_mix.wav altered: FAIL |
| 5 | Pilot rebuild | FIXED | `prep_lines.py` pilot script -> `cmp` IDENTICAL to voice/lines.json (176 rows). `build.py` pilot: rc 0, prints two "NOTE legacy exception (build_step_count, paragraph 27 / 71) ... reason" lines, "body page: 280 beats". Added a 5th entry to legacy_exceptions.json: test_pipeline_pilot fails ("not exactly the four pinned entries"). New folder from content/_template with pilot spec+lines: "BUILD: script paragraph 27 ... has 4 sentences but the spec gives 3 picture steps". (Caveat O4.) |
| 6 | voice_check NVIDIA body | FIXED | `voice_check.py content/2026-12-14-nvidia-jensen-huang --stage render`: "FAIL body: stale voice: 96 of 134 lines changed since voicing; first: now: ..." rc 1 (body.wav copied from the real folder) |
| 7 | deps test, README paths, pronounce.json | FIXED | `tests/test_machinery_deps.py` rc 0. Both videos have voice/pronounce.json (plus template). check_repo now runs every tests/test_*.py by glob (TEST_FILES, line 270), so the pipeline tests run in CI; the "missing file ... pronounce.json" failure is gone. (check_repo is still red on a fresh clone for other reasons: O7) |
| 8 | Body pace WARN | FIXED | `pace_verdict(False, ...)` on /tmp/v6render/phone-720p.mp4: "(None, 'WARN: body pace under the R1 numbers ... this video 101 visible changes in 1004.4 s = 6.0 a minute; the approved pilot body measures 4.9 a minute, longest gap 32.5 s. ... not a failure.')". A 25 s slow clip with --opening: "PACE: FAIL", pace_verdict -> ('PACE: FAIL (see above)', None). pace_targets.json has a `measured_on` block that says what each number was measured on (pilot v6 phone copy 14 Dec; the 0.30 cut-off "tuned on TWO files only ... a guess") |
| 9 | Number holds on the real film | FIXED | `opening_check.py "/tmp/NVIDIA opening v4.mp4" --holds-only --video-dir ...`: "2 declared, all hold 2.5 s+ ...: PASS" with "NOTE 215.9 billion ... cut at 6.00 s (score 0.38) inside the hold 3.8-7.02 s, declared the same figure: <reason>"; second hold PASS. same_figure removed: "FAIL ... a full scene change at 6.00 s (score 0.38) inside the hold 3.8-7.02 s", rc 1. Second window set to 7.02-11.5: FAIL at 10.37 s and 11.10 s. Set to 7.02-9.0: FAIL "held 1.98 s, under 2.5 s". hook_page.py restored after each |
| 10 | Hook count default 9 | FIXED | `grep` finds no `else 9` / `, 9)`; publish_prep.py:36 calls hook_count. hookcount.py on pilot / NVIDIA / template: 9 / 5 / 4 |
| 11 | "4 + 1" | FIXED | spec `HOOK_PARAGRAPHS = 4 + 1` -> 5; `HOOK_PARAGRAPHS: int = 6` -> 6; `= 5` -> 5 |
| 12 | Spoken-number check | FIXED | number_check(text, say) on every row: NVIDIA 121 rows, 0 flags; pilot 176 rows, 0 flags; with digit transcripts (text vs text) 0 flags. Swapped ("31 times in 13 years" heard as thirteen/thirty-one): (True, ['13']). "31 percent in 13 days" heard "13 percent in 31 days": flagged. Doubled "31 31 times": (True, ['31 (heard twice)']). Ordinals / decades: "8th, 1960s" vs "eighth, nineteen sixties": no alarm. Wrong decimal 215.6 for 215.9: flagged |
| 13 | Record names narration and source | FIXED | `write_record(...)` -> "narration": {"hook": {"file": "hook_mix.wav", "sha256": "b59f1b28...", "from": "the video folder (voice/)"}}; with a file under WORK/hf: "from": "Hugging Face (downloaded into WORK/hf)". render_video.py:76 and :112 pass it. pre_albert prints it as a NOTE |
| 14 | Partial upload failure | FIXED | job_full.safe_upload exercised with a stub: failing partial -> returns False, logs "gave up after 3 tries; the job went on"; failing final (last=True) -> raises OSError; flaky once -> True. Used at lines 51 and 53 |
Also: cf_image: `cf_image.py klein9 out.png p` -> "REFUSED model 'klein9': only klein4 ... --not-for-publication", rc 1, no request; test_pipeline_cf_image all good. safety_check prints "NOTE logo file nvidia_wordmark.svg is listed in visuals/logos/SOURCES.md: allowed where Albert asked for it ... (POLICY section E)". (safety_check also shows 1 FAIL, ACCUSATION-NO-ROW c198, a script/claims matter, not the pipeline.)

## Part 2: the packet (`pre_albert.py content/2026-12-14-nvidia-jensen-huang --opening "/tmp/NVIDIA opening v4.mp4" --offline`)
Pace PASS: 40 visible changes in 25.2 s = 95.2 a minute; longest stretch 2.9 s; loudness -16.0 LUFS.
NOTEs: hook_sentences records no "say" (WARN); scorecard and viewer-test review files accepted on script sha 09ab7d363d14; PASS hook voice matches script (5 lines); PASS hook narration 25.22 s vs timings 25.20 s; PASS hook pictures; PASS body narration 863.50 s vs 863.48 s (length only); NUMBER HOLDS 2 declared PASS; NOTE 215.9 billion same-figure cut at 6.0 s; WARN --offline previews/opening-v4-hook.mp4 not checked on Hugging Face.
FAILs, with whether true of the real work:
- FAIL MADE-FROM: no "NVIDIA opening v4.mp4.inputs.json" -> TRUE (the film predates the records; it must be re-filmed with render_video.py, or Albert accepts a record-less film).
- FAIL CONTRACT GATE-4 (7 scored cold rounds, no Albert word) -> TRUE.
- FAIL CONTRACT ROUNDS-VIEWER (4 viewer rounds, no Albert word) -> TRUE.
- FAIL CONTRACT GATE-4 (1 box of section 4 not ticked) -> TRUE.
- FAIL VOICE body: stale voice 96 of 134 lines -> TRUE (body.wav is draft 4; status.md says the same).
- FAIL STATE: state files are stale -> ARTEFACT of the scratch clone (no sessions/active file for my branch; STATE.md's "Now" block reads local session files; `state.py write` changes only STATE.md: "90 open" -> "92 open"). My first run also showed BOARD.md stale because my scratch video folder was inside content/; with it removed only STATE.md remained. Not a fault of the real work.
Odd but harmless: "NOTE PASS body ... 863.50 s" prints beside "FAIL VOICE body: stale", because the length check and the text check are separate lines. The opening packet FAILs on the body voice. Audit file written by the run was deleted.

## Part 3: attacks
Launcher (all dry, no --go, COSTS_CSV pointed at scratch; nothing written):
- Wrong flag order (`--hook-only` first), `--timeout=600 --round-jobs=4` (equals form), `..` in the path, a relative path from /tmp with the script run by absolute path, a symlinked lines file, `PYTHONPATH=/tmp`, `--status` of the pilot (ticked) for NVIDIA: every one stopped at the stage guard ("gate 4 ... open") or "--status ... is not this video's own status page". PASS.
- Environment: `APPROVALS_MD=<file>` replaces the approvals ledger (launch_job.py check_money, "tests only"): with a ledger of my own the launcher accepted the approval. HOLE (O1).
- Hand-appended ledger row (no approve.py, no words on status.md, source "none") in a clean clone: launcher accepted it (dry run), `approve.py check` reports it, but the launcher never calls it. HOLE (O1).
- A second launch under $1 (e.g. timeout 600, $0.27) can be repeated without limit: the guard counts one launch, not the day's costs.csv. O2.
pre_albert:
- Cannot get PASS for a different film, a wrong film sha, a changed input or a changed narration (tests above). A film whose pictures changed does pass MADE-FROM: appended junk to a backgrounds/*.jpg after filming -> still "made from exactly the current 8 input files" (RECORD_FILES lists 8 text/audio files, no backgrounds, logos or charts). O5.
- `--offline` turns the Hugging Face check into a WARN, so a PASS offline is possible. O6 (it prints the WARN).
Five tests broken in v_C2 (each restored with git checkout / cp):
1. launch_job round_jobs guard removed -> tests/test_pipeline_launch.py rc 1.
2. launch_job approval date window disabled -> test_pipeline_launch.py rc 1.
3. hookcount "sources disagree" removed -> test_pipeline_hook_count.py rc 1 ("build.py accepted HOOK_PARAGRAPHS 3 against 2").
4. listen_check doubled-number test neutered -> test_pipeline_numbers.py still PASSES (its control does not cover it) but test_pipeline_round2.py rc 1 "a doubled number was not flagged": covered.
5. pre_albert film_sha256 check removed -> test_pipeline_round2.py rc 1. Plus: CUT_SCORE 0.99 -> test_pipeline_holds rc 1 ("pace_check --scenes output wrong"); prep_lines v1 splitter ignored -> test_pipeline_pilot rc 1 ("does not reproduce its saved voice/lines.json"); body-pace WARN made FAIL -> test_pipeline_round2 rc 1 (test_pre_albert does NOT catch that one, round2 does). No control found that cannot fail.
Test runs in v_C (rc 0 each): test_opening_check, test_pace_fast, test_pipeline_{cf_image,holds,hook_count,launch,logos,media,numbers,pilot,round2,voice}, test_pre_albert, test_pre_albert_evidence, test_spoken_text, test_machinery_deps. `python3 scripts/evals.py run`: rc 0, "golden sets: 232 of 232 cases pass".
`tests/check_repo.py` (full) rc 1 after 1685 s: gate_log.csv "1 line(s) that are on main are gone or changed" (clone is not merged with main) and test_c9_clean_tree.py "HUNG: no result in 600 s" (the machine was loaded by other check_repo runs). `--fast` in a clean clone: rc 1 for test_agents_paths ("folder sessions/ledger/ ... does not exist" in .claude/agents/skill-smith.md:10 and .claude/commands/status.md:5) and the same gate_log line.

## OPEN items
| # | Sev | Item |
|---|---|---|
| O1 | high/medium | The launcher trusts memory/APPROVALS.md and the `APPROVALS_MD` env var without running `approve.py check`. A hand-typed row, or a ledger swapped by env var, authorises spend. Fix: remove the env override from production (tests inject via the function arguments, which already exist), and call approve's row check (words on the page and in the source) before accepting. |
| O2 | medium | No cumulative cap: each launch is judged alone, so repeated sub-$1 launches (or hook-only reruns) are unlimited. Add today's costs.csv worst cases for the same video (first review #3, only half done). |
| O3 | low | `--approval` phrase is a substring match on one row; a very short phrase matches any single row of that video with a big enough $ figure. Require the full box text or the row id. |
| O4 | low/medium | legacy_exceptions.json is honoured in any folder and its "video" field is never compared with the folder name; the only guard is tests/test_pipeline_pilot.py (a new video copying the file builds past the step-count check). Compare "video" to the folder name in legacy_exceptions.load. |
| O5 | low/medium | The made-from record does not cover pictures (backgrounds, logos, charts): a film made from since-changed pictures passes MADE-FROM. |
| O6 | low | pre_albert can print PASS with `--offline` (media-on-HF check is only a WARN). |
| O7 | medium (outside pipeline) | check_repo is red in a fresh clone: `sessions/ledger/` named by two agent files does not exist after "session ledger leaves git"; gate_log.csv append-only vs main. CI risk. |
| O8 | medium (pre-existing, acknowledged) | pipeline/hf_wan_launch.py starts an a100-large job (timeout 2700 s) with no cost guard, no approval and no dry mode; it runs on plain execution. Worst case about $1.9 at a100 prices (price not looked up). Guard it or delete it. |
| O9 | low | The same_figure reason (pipeline hold on NVIDIA) states "Albert said this was good (14 Dec 2026)"; no ledger row holds those words (memory/APPROVALS.md has none for "7 to 11 seconds"); it is quoted from status.md only. |
| O10 | cosmetic | "NOTE PASS body" (length) prints beside "FAIL VOICE body: stale"; the opening packet fails on the body voice though it is an opening; the doubled-number control is only in test_pipeline_round2, not test_pipeline_numbers; `KLEIN4` in capitals is refused (strict, fine). |
Count: 10 (1 high-or-medium, 4 medium, rest low/cosmetic).
