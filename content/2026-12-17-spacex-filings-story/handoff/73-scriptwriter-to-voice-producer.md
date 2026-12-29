# Handoff 73 (28 Dec 2026): scriptwriter to fact-checker, cold-reviewer and voice-producer

1. **Done:** draft 6b replaces 6a (handoff 72; where they differ, this one is right). Changed since 5d: p6, p8, p13, p14, p17, p20, p22, p26, p35, p47. p28 and p60 are back to the 5d words. p47 now tells the December 2026 catch and quotes Musk on reuse. voice/lines.json rebuilt with prep_lines.py (the old one is voice/lines_5d_prev.json); new voice/v6_joined_lines.json and voice/v6_direction.json, whose `changed_passages` list the ones to voice.
2. **Checks run:** audits/2026-12-28_scriptwriter_checks_draft6b.txt.
3. **Open doubts:** (a) 2,793 words, about 17:30 at v5's pace, over the 17:00 aim. (b) c237 is a new row; c236 and c237 are second-best sources, accepted by the showrunner. Neither half of the Starship is reported as flown again: check before upload. (c) p14 "game over" is his 2014 telling; its card must show 30 March 2014.
4. **For the next stage:** directed.py reads and writes the v5_ file names, so point it at the v6 files. v5_settings.json still holds the v5 tone groups and the p6 and p8 word splits: check those for the new text. The spoken lines carry no quote marks, so the change of tone comes only from the direction. Test new names: CBS, Seattle, Senate, Russia, Mars.
5. **Definition of done met:** script, lines and linters yes; length no (about 30 s over).
6. **Suggestion:** NEW: directed.py should take the direction and joined-lines file names as arguments, not fixed v5_ names.
