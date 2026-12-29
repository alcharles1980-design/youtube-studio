Area: rule pages, Albert's notes of 28 Dec 2026 23:23 ET, and the joined record files (ops/lessons-dec31)
REAL findings: 2
Reviewed: edeff958a0161d7f6c0bb8a977f9db1e3a5e0a76

| id | label | finding | proof |
|---|---|---|---|
| T1 | REAL | P32 bans the ILLUSTRATION label without saying that scene_check, ai_disclosure and publish_prep read that credit; blanking it can drop the disclosure requirement. | scene_check.py:103, ai_disclosure.py:38, publish_prep.py:101 |
| T2 | REAL | Lesson 232 (last picture 8 s more) contradicts the 6 s picture limit without saying so. | scene_video.picture_max_s; R18 scene line |
| T3 | cosmetic | "failures" stands beside his name; he said milestones, successes, key points. | RULES R27 heading, lesson 230 |
| T4 | safe-but-noted | INBOX i047 and i126 differ by later "seen +1" notes only; no row lost. | row by row against 4b6dab28 and origin/main |

Verdict: FIX FIRST
