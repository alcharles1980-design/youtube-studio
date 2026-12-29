Area: listen-back of a finished narration as a cloud job, with the launch look-ups page lines
REAL findings: 0
Reviewed: 63f30da7ffcea506f580bffd6e257216366ef902 (change = origin/main..63f30da7; the cloud pictures part up to a49d02c5 as reviewed before)

| id | label | finding | proof |
|---|---|---|---|
| L5 | cosmetic | RIGHTS rows 1, 10 and 17 list as Missing some points that the new evidence beside them answers: the 0.1.7 licence text and the watermark question (row 1), the part of the name search now done (row 10), and whether a likeness can be removed (row 17). | Read the rows beside the research file's "Proposed lines". |
| L6 | safe-but-noted | LAUNCH point 9 gives `voice-ai-disclosure` as a decision only the owner can make, but the one yes of `launch-safe-settings` also closes it. The keep-or-switch choice stays open in `voice-switch-if-unclear`, so nothing is decided for him. | `ops/asks.yaml`; LAUNCH section 8. |
| L7 | safe-but-noted | Point 9 offers his own recording. It leaves out the research warning that a real person's voice makes the proposed "did not clone or imitate any real person's voice" statement false. Say so when he is asked. | Research file, D0. |
| L8 | safe-but-noted | The new line in `tests/optional_imports.txt` is true: no test loads faster_whisper through `quote_join_check.py`. The import sits in `main()`, which no test calls; the tests use only `targets` and `report`, with a stand-in for hearing. | Ran `test_cloud_listen.py` with faster_whisper blocked: all pass, no attempt to load it. `test_machinery_deps.py` (the guard) passes. |

**Since my last report:** that line is the only change under tests, pipeline and scripts. The rest is records.

**The earlier findings, checked at 79f0780e (same code)**
- **Older cut judged against new timings:** repeated with the real job code, `media_sync`, placement and contract check (fake hub, stubbed check programs). All 7 checks are NOT RUN, no new sound is left in `voice/`, no report is placed, and both LISTEN-BODY lines say FAIL. The result is the same when the right wav is already on disk. With matching timings, all 7 run and both lines pass.
- **Summary:** it now says "Result: FLAT" and "joins: 5 of 86 under 1.00".
- **Nothing usable placed:** a run that would have passed now ends as no verdict, for listen and pictures alike.
- **Earlier job's files:** cleared even when the later job sent none.
- **Same idea elsewhere:** `media_sync` makes every refusal before it writes, for sounds and pictures.

**Second real SpaceX run**
- The sound hashes match media.json v6, and ESTIMATE and ACTUAL ($0.008) are booked.
- SCRAPS and LISTEN-BODY pass on the real folder, with the 4 FORM? lines matched to saved answers.
- Earlier reports and the answers file are intact.

**Pages**
- The changed lines in RIGHTS, POLICY, LAUNCH and asks say what the research file says.
- No answer is invented: the voice, name and settings asks are all still open.
- No rule of his is loosened.

**Tests:** 20 files passed at 79f0780e. At this commit I ran the two named above and `rules.py check`; all pass.

**Not checked:** the full suite, any paid job or any speech model. The web sources were not reopened. The work copy is clean.

Verdict: PASS
