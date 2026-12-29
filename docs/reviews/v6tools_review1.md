Area: voice tools of SpaceX v6 (scrap_check, directed.py), silent end, last gate's pace (video/spacex-v6-voice)
REAL findings: 7
Reviewed: 873e976579006437223fe3f3066ed7499884aa3c

| id | label | finding | proof |
|---|---|---|---|
| S1 | REAL | scrap_check.py:168 passes having measured nothing. Fix: fail on no sentences or empty words. | `[]` as sentences.json: "PASS: 0 scraps in 0 takes", exit 0 |
| S2 | REAL | scrap_check.py:115 has no score check, so wrong text passes. Fix: refuse a low mean letter score. | v6 passage 3 against "Completely different words about cooking a large fish": no findings |
| S3 | REAL | scrap_check.py:71 trim can cut a soft first consonant. Fix: cap the cut at first - .03; mirror at the tail. | planted scrap plus a -44 dB "f", first = 0.54 s: cut at 0.61 s |
| S4 | REAL | directed.py:91 --new-only reads "already voiced" only from j*/rows.json, which fetch never writes. Fix: read the job files too; refuse an empty takes folder. | run twice: jobs 2-4, then 5-7, for the same words |
| S5 | REAL | directed.py:115 --name v6 without --from-job sends every old job under new prefixes. Fix: record name/new-only in the job file; refuse the rest. | stubbed run: spxv6a1 to a7 |
| S6 | REAL | directed.py:189-207 uncached old takes are measured with the old row against the new passages. Fix: map by words before measuring. | 75 of 81 old numbers mean other words now; read from code, not run |
| S7 | REAL | directed.py:50 quote softening also applies to the default v5. Fix: opt-in. | paragraphs 12 and 49 |
| S8 | safe-but-noted | directed.py:206/297 cached analyses without `scraps` count as clean. | reading |
| S9 | safe-but-noted | directed.py:115/137 --from-job 99 launches 0 jobs, exit 0. | reading |
| S10 | safe-but-noted | scene_limits.py:71 the tail comes from SCENES.yaml, not the built page, and is uncapped. | reading |
| S11 | cosmetic | directed.py:541 words placed inside the scrap stay as zero-length entries. | 16 in v6 |

The voiced v6 is not harmed: 4 of the 19 trimmed openings read back, first words all spoken. No fault found in pre_albert.py. The four named test sets pass.

Verdict: FIX FIRST
