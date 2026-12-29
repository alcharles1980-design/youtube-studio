Area: voice tools of SpaceX v6, second look at the fixes of S1 to S10 (video/spacex-v6-voice)
REAL findings: 0
Reviewed: 496f1abdc7fb195f74fc8dbb5e37bcd88336cbd7 (change = 55fab74f..496f1abd)

| id | label | finding | proof |
|---|---|---|---|
| T1 | safe-but-noted | scrap_check.py:146 "too short for its words" is a plain SystemExit, not WrongWords; one badly truncated take stops the whole assemble, loudly. | 0.5 s of noise on passage 0 |
| T2 | safe-but-noted | scrap_check.py:148 one short word can be found inside other speech; whole wrong passages are refused. Listen-back must catch short ones. | "Banana" scores 1.0 on passages 0 and 1 |
| T3 | safe-but-noted | directed.py:125 the 12 existing job files record no name: keep --from-job 10 for v6. | reading |
| T4 | safe-but-noted | directed.py:102 the new fields change a job file's hash, so an old film prepared again gets a new launch key. | reading |
| T5 | safe-but-noted | scene_limits.py:75 the tail is capped at 20 s but not compared with the built page. | reading |

S1 to S7 are gone. Letter model on the four v6 hook passages: 0.976 to 0.993 against their own words, 0.63 or less against another's. The soft "f" case is cut at 0.51 s, before the word at 0.54 s. The touched tests pass.

Verdict: PASS
