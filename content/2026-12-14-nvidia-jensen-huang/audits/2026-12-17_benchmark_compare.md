# Benchmark comparison: NVIDIA full video v2 against the Buffett pilot v6 (channel/BENCHMARK.md), 17 Dec 2026

Made by the showrunner's agent from files on disk, row by row. Sources: audits/2026-12-17_final_check_v2.md (the master file),
audits/2026-12-17_pre_albert_v2.txt (pace_check on phone-720p.mp4), audits/2026-12-17_listen_body.md, audits/2026-12-17_qa_report_v2.md,
audits/2026-12-17_plan_holds.txt, voice/lines.json, the scorecard and viewer-test files of draft 5d.

| Measure | v6 | NVIDIA v2 | Verdict |
|---|---|---|---|
| Length | 16:44 | 13:33 (813.5 s; hook 25.2 s) | meets (11-17 min) |
| Words | 2,695 in 176 lines | 2,109 words in 119 lines (about 156 a minute of narration) | meets (~150 a minute; shorter video) |
| Visual changes | 17.5 a minute (plan count) | 10.0 a minute measured on the file (135 in 813.5 s); longest gap 33.0 s; pace_check FAIL against R1 (15+, no 8 s gap) | BELOW the target. pre_albert says the approved pilot measures 4.9 a minute on the same file-based measure, so it is above the pilot as measured, but below R1. Albert sets the band; he watched v2 and gave no note on pace |
| Opening gap / loudness / holds | not measured | hook 25.2 s, narration and timings agree to +0.02 s; two declared number holds hold 2.5 s+; hook mix -16.0 LUFS | meets |
| Chapter breaks | 7, each a bridge and a clean cut | 7 chapters; plan_holds: 1 WARN (a picture held 3.7 s into the break at 11:10.5-11:14.2) | meets with one WARN (P20), unanswered |
| Holds into a chapter (HIGH) | 0 | 0 HIGH in the final file (final_check) | meets |
| Holds 8 s+ (MEDIUM) | 4-5 | 0 MEDIUM; 5 LOW holds of 5.0-7.2 s (1:32.6, 3:12.8, 5:54.2, 7:38.6, 11:31.8) | beats |
| Loudness / true peak | -16.2 / -1.1 | -16.3 LUFS / -3.9 dBTP, none clipped | meets |
| Sync, black, dead air | none | no freezes, 0 CRITICAL; the only silence over 2 s is the end (808.7-813.5 s) | meets |
| Number misreads | 0 | 0 NUMBER? lines (listen_body); Albert's v1 date notes fixed and the 22 February line re-heard right | meets |
| Listen-back flags | 49 of 167 | 41 of 114 body sentences listed (QA report: 38 MEDIUM, 8 LOW, nearly all small.en spelling or US/UK variants such as "data centre"/"center") | beats on the count (41 vs 49; the share is higher, 36% vs 29%). Not every flag was listened to by an agent: the close listen (medium.en) covered the 78 date and name lines and left 4 FORM? lines that were answered |
| Script scorecard | 80, facts FAIL | 87, fact integrity PASS (draft 5d); viewer test PASS | beats |
| Known-wrong wordings | 0 | ai_tells KNOWN-WRONG empty (draft 5d, saved) | meets |
| QA report | 0 CRITICAL, 0 HIGH | 0 CRITICAL, 0 HIGH, 38 MEDIUM, 8 LOW | meets on severity; the MEDIUMs are not each answered one by one |
| Cost | about $1-2 | voice jobs for this video are logged in sessions/costs.csv (body $0.33, date retakes $0.10 actual); images on the free tier; well inside Albert's $5 | meets |
| Albert's notes on the version shown | v5: 8; v6: none | v1: 9 notes (dates, one voice slip); v2: none ("no more notes so far", 17 Dec 02:18 ET) | v2 meets; the first cut did not |

Not met, stated plainly: pace (10.0 a minute against R1's 15), the picture review is unstamped for the current screens (PICTURES-REVIEW)
and the pictures-rounds decision is Albert's (ask nvidia-pictures-rounds, open).
