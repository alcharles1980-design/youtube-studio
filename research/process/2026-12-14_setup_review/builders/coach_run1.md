# Coach, run 1 (15 Dec 2026, work copy /tmp/wt/INT, branch integrate/setup-review; nothing committed)

## Headline
- **The urgent V13 item is cleared.** It now has a check: `pipeline/qa/join_check.py` + `tests/test_join_check.py`, wired into `pre_albert.py --opening` as a WARN only. `learn.py --check-urgent --dry-run` went from 1 urgent to **0 urgent**.
- **Inbox: 13 open -> 7 open, 0 overdue.** Rows i001, i002, i005, i007, i008 and i015 are closed. Each one names a test or golden case that I showed fails in a scratch copy when its fix is removed.
- **Two weak tests found and fixed:**
  - `tests/test_pre_albert.py` still passed with the spoken-form compare switched off. Its assertion matched voice_check's PASS line. It is now tightened.
  - `tests/test_learn_flow.py` used the real id V13 as its example of a flaw "no check names". It is now a made-up id, Z98.

## Job 1: V13 join check
### What was built
- **`pipeline/qa/join_check.py`** (numpy, plus the stdlib `wave` module).
  - Input: a video folder (`voice/hook.wav` + `voice/hook_sentences.json`) or `WAV SENTENCES.json`. These are the rows `assemble.py` and `assemble_joined.py` write; join i sits at the next row's t0.
  - At each join it prints:
    - the silent gap: frames 35 dB under the file's loud frames, nearest the join;
    - the edge pitch step in semitones: median f0 of the last 0.3 s of voiced frames before the gap against the first 0.3 s after it, looking up to 1.0 s away. Pitch comes from an autocorrelation on 40 ms frames, taking the shortest peak within 15% of the best one;
    - the whole-sentence level step.
  - It prints a summary and the two reference rows.
  - Verdict: "pasted-like" (names flaw V13), "joined-like", or "cannot say". It is a WARN line only, and the tool always exits 0.
  - A measure counts toward the verdict only where the two references separate on it. A gap on its own gives "cannot say": a pause is a choice in hook_gaps.json, not a sign of one generation.
- **`pipeline/qa/join_refs.json`** holds the two reference reads.
  - For each one: what it was measured on and when, plus the hand numbers from the audit.
  - It says plainly that one video and one voice are a thin basis.
- **`tests/test_join_check.py`** builds its own audio with numpy. Cases:
  - `join-glide`: a smooth glide with a 0.05 s gap comes out joined-like, step under 1 st.
  - `join-jump`: a 5 st jump with a 0.5 s gap comes out pasted-like and names V13; step and level step both read about 5 st, gap about 0.5 s.
  - `join-short`: a 5 st reset behind a 0.05 s gap is still pasted-like.
  - `join-warn`: the command exits 0 with a WARN line, and the refs file says it is thin.
  - **Shown to fail without the fix:** in a scratch copy, with the edge pitch and level measures removed, the test fails 5 checks (join-short comes out joined-like). The scratch copy is deleted.
- **`scripts/pre_albert.py`**: step 7b adds one NOTE line in `--opening` mode, `join_check.for_folder(...)`, and never a FAIL. The docstring item 6 was added.
  - `tests/test_pre_albert.py` now asserts that the line is printed and is not a FAIL.
  - With the wiring replaced, the test fails; with it restored, it passes.
- **Other files:**
  - `learning/RESOLVED.md`: `- V13 :: pipeline/qa/join_check.py ... tests/test_join_check.py ...; tests/test_pre_albert.py ... :: 2026-12-15`.
  - `channel/SCRIPT_FLAWS.md` V13 row, check column: an addition dated 15 Dec 2026 at the end of the cell. Nothing was rewritten.
  - `pipeline/qa/README.md`: one table row for the tool.

### Join numbers (read-only, /home/claude/youtube-studio/content/2026-12-14-nvidia-jensen-huang/voice/)
| file | join 1 | join 2 | join 3 | join 4 | mean gap | mean abs step | mean abs level step |
|---|---|---|---|---|---|---|---|
| old_hook.wav (v1, five generations) | 0.28 s, +5.85 st | 0.48 s, +7.44 | 0.39 s, +5.97 | 0.51 s, +2.98 | 0.41 s | 5.56 st | 1.49 st |
| hook.wav (joined trial, two generations) | 0.08 s, +14.1 | 0.17 s, +6.10 | 0.37 s, +7.81 | 0.16 s, +2.42 | 0.20 s | 7.61 st | 0.65 st |

Level steps, old file: -2.58 / +2.89 / +0.36 / -0.11. Joined file: +0.86 / +0.34 / -0.73 / +0.68. Verdicts: the old file is pasted-like, hook.wav is joined-like. This is circular, because these two files are the references.

**What the numbers say:**
- The edge step does not separate the two reads. Joined is higher, 7.61 against 5.56; the hand audit had 4.0 against 4.6 with pyin and 1.0 s windows.
  - A statement ends low and the next sentence starts higher inside one generation too.
  - Join 1 of the joined file ends in creak at 63-70 Hz on "dollars".
- So the verdict rests on two measures that do separate the reads: the gap and the level step. The edge step is printed at every join and will count automatically if future references separate on it.
- Pitch is a proxy, not a listen. Albert's ear stays the real check.
- The /tmp/wt/INT copy has no wav files (git-ignored). The tool there prints "joins not measured (V13)".

## Job 2: inbox rows
Mark-seen: all rows now have `seen`. Status of each row:

| row | status | id | how it was shown to fail without the fix (scratch copy) |
|---|---|---|---|
| i001 | **closed** | golden:contract_check/n20a | check_first_claims skipping every sentence -> `evals.py run` MISS n20a (231 of 232) |
| i002 | **closed** | test:tests/test_review_flow.py | (1) MISSING INPUTS rejection off -> the i002 assertion fails; (2) launch skipping ai_tells and fact_diff -> fails (KeyError ai_tells) |
| i005 | **closed** | test:tests/test_pre_albert.py | spoken-form compare off -> the test PASSED (weak assertion). I tightened it to `FAIL FRESH: the spoken form`; now it fails with the compare off and passes with it on. Recording `say` in assemble_joined is covered by tests/test_pipeline_voice.py |
| i007 | **closed** | test:tests/check_repo.py (runs `versions.py selftest`) | screen_sha() returning 'none' -> selftest FAIL (Screen sha, stalescreen, R24), exit 1 |
| i008 | **closed** | test:tests/test_pipeline_round2.py | made-from record built from today's files instead of `<video>.inputs.json` -> 3 checks fail. Also test_pre_albert fails 3 checks when made_date() uses the file time |
| i015 | **closed** | test:tests/check_repo.py (runs `fact_diff.py selftest`) | sources_quotes_not_spoken() returning [] -> selftest FAIL, exit 1. Scope: quotes introduced as spoken, not filing quotes |
| i003 | open, due 21 Dec | - | NUMBER_HOLDS (tests/test_pipeline_holds.py) catches full cuts inside a declared hold. It does not see animation inside a scene, which is what the row asks for. **Smallest check:** `pace_check --motion`: mean frame difference per 0.5 s inside each NUMBER_HOLDS span, under a ceiling set from opening v3 at 7-11 s; a synthetic test with a static card against a sliding bar |
| i004 | open, due 21 Dec | - | No check exists. **Smallest check:** a check_repo lint that audit .md names match `YYYY-MM-DD_<kind>[_draftNN[a-z]][_rN].md`, with a fixture holding one bad name |
| i006 | open, due 21 Dec | - | Parts 1 and 2 are held: fact_diff selftest `screen_leftovers` (fails when broken: shown) and the Screen sha (i007). Part 3, "screen 'first' cards carry attribution (N20)", has no check. **Smallest check:** golden contract_check case n20c: a spec.py card with FIRST backed by a row with `first_contradicted_at`, missing the unit -> WARN N20 |
| i009 | open, due 21 Dec | - | No check. **Smallest check:** a golden contract_check case: a line that says "In 2023" with no row carrying that year -> FAIL text names the value-less row to add |
| i014 | open, due 21 Dec | - | The code exists: ai_tells.py reads from the first `## ` heading and drops Sources and Changes. No golden case or test locks it. **Smallest check:** an ai_tells golden case with a tell word only in the header note -> `expect_not`; mutate the `_body` line to show it fails |
| i016 | open, due 22 Dec | - | This needs a decision on an agent card (test loop). **Smallest lock:** a test_agents_cards assertion that reviewer.md and AGENT_STANDARDS section 2 route gate 4 the same way. Or drop it, with the reason and who decided |
| i017 | open, due 22 Dec | - | Card and skill disagree on vidIQ. **Smallest lock:** after one wording is chosen, a test_agents_skills assertion that scout.md and yt-video-research SKILL.md hold the same phrase |

## Job 3: runs (all in /tmp/wt/INT)
- Tests:
  - test_join_check PASS
  - test_pre_albert all good
  - test_learn_flow all good (after the Z98 change)
  - test_clock_use all good
  - test_machinery_deps all good
- `evals.py run`: 232 of 232 cases pass.
- `cards --write` changed 4 cards (cold-reviewer, fact-checker, showrunner, voice-producer). `cards --check`: current. `lessons --check`: current; the index is unchanged.
- `learn.py --verify-corrections`: 0 problems. `--check-urgent --dry-run`: 0 urgent, exit 0. `inbox --count`: 7 open, 0 overdue.
- py_compile passes on join_check.py, pre_albert.py, test_join_check.py, test_pre_albert.py and test_learn_flow.py, one at a time.
- I did not run tests/check_repo.py as a whole; the lead runs it.

## Files changed
- New: pipeline/qa/join_check.py, pipeline/qa/join_refs.json, tests/test_join_check.py.
- Modified: scripts/pre_albert.py, tests/test_pre_albert.py, tests/test_learn_flow.py, learning/RESOLVED.md, channel/SCRIPT_FLAWS.md (V13 cell, dated addition), evals/INBOX.md, pipeline/qa/README.md, learning/agents/{cold-reviewer,fact-checker,showrunner,voice-producer}.md (generated).
- No agent card, skill, script.md, claims.yaml, spec.py, hook_page.py, status.md or settings file was touched.

## Not done (say so)
- No retro was written and no handoff note was made in the video's handoff/ folder: the lead commits, and the brief named this file as the report.
- No level was changed.

## Proposals only (cards and skills, through the test loop later)
1. Add `join_check.py` to the Voice row of `channel/AGENT_STANDARDS.md` section 2 and to voice-producer's checks. Lock it with a test_agents_cards assertion. The V13 standard itself waits for Albert.
2. Widen join_refs.json with every new hook, both reads where they exist. If the edge step starts to separate the reads, the verdict uses it automatically.
3. For future inbox closes: a test that asserts on bare words a PASS line can also print is not a check (the i005 case). The rule should be that a close needs a shown mutation. The `--failed-without` text holds it today.
4. Test fixtures should use made-up flaw ids, never real ones (the V13 example in test_learn_flow).
