# Process audit, 14 Dec 2026 (fresh reviewer, read-only): 17 gaps, 15 REAL

Asked by Albert, 14 Dec 2026: "check what other mistakes like this have we made in terms of our process flow and flaws.
Think of the things you've missed and not checked, and put the right processes in place so we efficiently do this work."
Saved by the showrunner from the reviewer's report. Status of each fix is tracked in the right-hand column.

| # | Gap | Smallest fix | Status |
|---|---|---|---|
| 1 | The opening test comes after all body pictures and the body voice; Albert's notes on the opening then made them stale | Opening test straight after gate 4 (hook text, hook voice, hook page only); body pictures and voice after Albert's yes | done 14 Dec (QUALITY_STANDARD, PROCESS, template, AGENT_STANDARDS) |
| 2 | `render_video.py --opening` exits before any check; `sfx.py` never re-levels after the mix (-13.4 LUFS); final_check range -17..-12 passes it | `--opening` runs pace_check, loudness, 1 s contact sheet; `sfx.py` ends with loudnorm -16 | tools round (builder) |
| 3 | Cold review samples findings (1,000-word cap, ranked); 3 rounds 80/83/83, then a sweep found 38 REAL | Two parts: an exhaustive sweep by flaw class, then the scored read; ai_tells flags a sentence with two date expressions | prompt done 14 Dec; ai_tells check in tools round |
| 4 | Reviews and sheets don't record which version they read; draft 5b had no fact review; stale lines.json and stills reviewed | Every review records the script/spec/lines hashes; contract_check and pre_albert FAIL when the latest fact review is not of the current script | tools round |
| 5 | The scriptwriter and showrunner edit claims `says`; contract_check checks the writer against their own edit | contract_check lists every row whose says/quote changed since the reviewed revision; the fact-checker re-opens them | tools round |
| 6 | Pace counted in the plan; seam_stills skips the hook; NUMBERS skips hook_page.py | seam_stills films the hook and reports pace; NUMBERS covers hook_page.py | tools round |
| 7 | "step i appears with sentence i": joining sentences removes picture anchors (V13 vs R1) | Steps anchored to word timings or frac; R1/F12 line: re-plan steps after joining sentences | rule line done 14 Dec; engine change later |
| 8 | Nothing blocks spend before a gate closes; status boxes and Now line stale; engine misroutes | contract_check --stage voice FAILs unless gate-4 boxes are ticked or carry Albert's words; engine check WARNs on stale Now/boxes | tools round |
| 9 | Template changes don't reach videos already in production | engine check WARNs when a live status.md lacks template boxes | tools round |
| 10 | Scale, clipping and overlaps only by eye | Playwright bounding-box pass at each step; bars through one to-scale helper | later (engine) |
| 11 | The pictures prompt never gives the reviewer visuals/refs/; refs have no recorded approver | Prompt line; refs recorded with approver and date | done 14 Dec |
| 12 | Reviewers told to run tools they don't have; "listen" asked of agents with no audio | Showrunner attaches tool outputs to every brief; "listen" replaced by measured proxies, Albert's ear named as his | done 14 Dec (standards card, prompts) |
| 13 | pre_albert.py: mtime freshness, wrong files for --opening, fails open on a relative path, relative video path, loudness range | Fix as listed | tools round |
| 14 | The opening test is the hook only (25-30 s), not the 45 s R1 measures | --opening renders 45 s | tools round |
| 15 | The gate list in ~8 copies drifts (loudness has three targets) | Template boxes are the one list; a lint checks AGENT_STANDARDS flaw ids appear in the template and the relevant prompt | targets aligned 14 Dec; lint in tools round |
| 16 | "7b" means two things; three numbering schemes | Rename PROCESS step to 7c; one mapping table | done 14 Dec |
| 17 | Unclear whether new checks are binding (QUALITY_STANDARD 5 vs same-day wiring) | A check that only measures a rule Albert already stated is binding at once; the blind test is for new style rules | done 14 Dec |

Already solid: contract_check CLAIMS/QUOTES/VALUE; fact_diff; seam_stills and final_check hold maps; listen_check NUMBER?;
R13 take picking; known_wrong.tsv in ai_tells; the engine's approval and budget brakes; publish_guard; read-only reviewers;
handoff notes; pace_check; AGENT_STANDARDS section 3.
