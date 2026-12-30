Area: voice
REAL findings: 0
Reviewed: f35bb71d2f6f1f41fba871efe0243e59dc12bcad (change = origin/main...f35bb71d)

| id | label | finding | proof |
|---|---|---|---|
| G1 | safe-but-noted | Chapter 1 can still be bought again unchanged when the job split moves: prepare run again with another `--jobs`, or later chapters grown so much that chapter 1 gets one job instead of two. Its job files then differ, so launch sends them, and the new takes write over the old ones on the hub. Main does the same and buys everything again; launch prints the job count. On the SpaceX lines the later text would have to grow by about 2,360 characters (18%) to move the split at 8 jobs. A few cents a job. Possible later step: keep the chapter 1 split when its passages have not changed. | Made film, 4 jobs: a long new line in chapter 2, and separately `--jobs 6`, each buy jobs 1 and 2 again, on this head and on main. |
| G2 | safe-but-noted | Once jobs past chapter 1 are fetched, running launch again stops at job 3 with paidjob's refusal. Loud, nothing bought. Main stops the same way at job 1. `--from-job` gets past it. | Cut-off fetch, then full fetch, then launch. |
| G3 | safe-but-noted | If fetch dies after unpacking a CHANGED job and before it copies rows.json, that folder holds new sound with old words and old measures until fetch is run again, while the run record already says fetched. Running fetch again mends it: the words differ, so the cached measures are dropped. The window is a moment, and main has it too, without the mending. | Read in fetch; the dropping of the cache is tested. |
| G4 | cosmetic | The check key now takes the whole settings file and the name, so a change to a later chapter's setting also makes the advice say "another voice", and an old job file that records no name counts as v5. Only the advice line is affected while the switch is off. | Read in key_of and key_of_rows. |
| G5 | cosmetic | Two mutants survive test_first_chapter: judging by the oldest run record instead of the newest, and losing the ONLY setting when the job settings are built. The code is right on both today. | 11 mutants, 9 caught. |

(Is the round 1 finding gone? Yes. I ran prepare, launch and fetch end to end with the real launcher and the real run records on a made hub, chapter 1 = jobs 1 and 2. Chapter 1 paragraphs moved to a livelier setting: jobs 1 to 4 bought. New hook words: 1 to 4 bought. A second --name: 1 to 4 bought under its own prefix, and its fetch works. When only one of the two chapter jobs changed, only that one was bought again and the other was left out, truthfully.)

(Second purchase? Only the regrouping in the first row. Honest skip: 1 and 2 first, then only 3 and 4, then nothing. Cut-off fetch, job 1 fetched and job 2 not: launch leaves out 1, adopts 2, buys 3 and 4. Chapter jobs never fetched: adopted, only 3 and 4 bought. Run records lost, as on another machine: the jobs are found on the hub, only 3 and 4 bought. Settings changed and changed back: nothing bought, a loud stop at job 3. Added passages with --new-only: only the new job. The key of a voice job is built from the same values as before, so jobs already on record are still recognised.)

(Does any step stop that ran before? None found. The skip no longer needs a first-chapter record, so the stop after an unmeasured or never assembled chapter, noted in round 1, is gone too. A damaged run record makes the skip answer no, and the launcher then refuses, as on main.)

(Switch still off, limits and recorded numbers unchanged since round 1. No existing voice check changed.)

(Tests in the export: test_first_chapter, test_pipeline_launch, test_pipeline_directed_extra green. No paid or cloud job was run.)

Verdict: PASS
