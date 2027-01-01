# approve.py `answer`: the later change (not built)

Old code: branch ops/approve-answer, 8d998d5e. Problem row: learning/PROBLEMS.md P125 (open). Reviews: ship_trips_review1-3.md here.

## Faults found
| Round | Fault | Why it happened |
|---|---|---|
| 1 | "not yet, ask me later" with source "." closed pilot-final-package | the tool accepted any words and any source |
| 2 | "I'm not sure", "I don't know", "ok, but not yet" closed asks | a word list judged his sentence |
| 2 | a plain "No" could not be recorded | the same list |
| 2 | pilot-thumbnail-b-face, tied only by `source`, closed with no warning | tie read from one field |
| 3 | the refusal's `record ... <words of that box>` led to ticking thumbnail A's wording with a "Yes" meant for B's face, then closed pilot-thumbnail-a | advice printed for a box the tool did not know |
| 3 | printed command for --means other always failed (--not-yet with --ask) | printed commands were never run by a test |
| 3 | music, voice-ai-disclosure, pair1-fallback could not be closed by any command | loose words ("music", "box", "status page") counted as a tie |

## Design
1. Data first. Every ask about a box carries `video` and `covers` (the phrase is in exactly one box of his, and that box asks one thing). Split
   the pilot's line 79 (thumbnail A wording / thumbnail B face) into two boxes and give pilot-thumbnail-b-face its own `video` and `covers`.
   An ask about no box carries neither.
2. `answer` handles ONLY asks with no `covers`, no `box` and no `video`, and no `content/<folder>/status.md` in `source`. No scanning of
   other words or of page text.
3. For any other ask it refuses. With `video` and `covers` it prints the exact `approve.py record` command for THAT ask's own box and nothing
   else (`--ask` only for yes or no). Without both it prints no command: "tie this ask to a box of its own first".
4. The tool never judges his sentence: `--means yes|no|answered|other` (required). yes, no, answered close; other keeps the words and stays
   open. `answered` is for a choice ("from my phone"). Words, date (not ahead) and a real source are required; ops/asks.yaml is the only file written.
5. A table test over every open ask in ops/asks.yaml: each has exactly one command that closes it, and that command, run on a scratch copy
   with the real status pages, works and ticks only the ask's own box. Every command the tool prints is run by the test, for yes, no and other.
   An ask that fails the table is a data fault to fix in the same change.
6. Keep from the old code: the yaml-safe quoting (the engine's reader knows no escapes) and reading the ask back after writing.
