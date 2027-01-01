# Status report and opening precheck: the later change (design only, not built)

Saved work: branch ops/status-report at ae34d3d48a1e513de04fe526d25b33a9a1d35028.

## Every fault of the three rounds (REAL)
Round 1 (69328e7f, the tool wrote ticks)
1. A check wrote a tracked file; step_done.sh could push a board ahead of the status page.
2. An empty brief or outline passed as filled.
3. An outline read that said FAIL was judged by its file name and ticked the box.
4. Wording and Sources boxes were wider than the rule behind them (2 of 5 lists; VERIFY left).
5. The pre-Albert record was dated by its commit, so a stale one counted.
6. A hook voiced again after the review still counted.
7. False FAILs on a blank twist field and on legitimate angle brackets.
8. Twelve refusals could be switched off with every test passing.
Round 2 (bab7df1b, report only)
9. Blank viewer questions passed.
10. An opening review of an outdated cut was provable.
11. The pre-Albert record left out voice/lines.json.
12. The opening stage dropped the known-wrong wording check.
Round 3 (ae34d3d4)
13. The opening precheck passed an old film after a picture was replaced.
14. Saved precheck rows stayed provable when the check now failed (new costs.csv row; changed check code).
15. An opening with body voice stayed provable after body.wav was remade.
Noted, not blocking: rows recorded after the run, not before; card_sources wrongly dropped for scene films; the evidence did not name its film; other "says nothing" answers ([the question], XXX, tbd).

## Why
Faults 5, 6, 10, 13, 14, 15 are one: each result kept a hand-picked list of what it had read, and every list was short.

## Design
1. A result is "proven" only if it was saved with a manifest: path and sha256 of EVERY input the check read. That covers the video's tracked files, shared files outside the folder (costs, limits, allow lists, gate log, status words), the check's own code with what it imports, and, for git-ignored media, the content hash held in a TRACKED media manifest.
2. The list is recorded, not written by hand: run each check under one wrapper that logs every file it opens (sys.addaudithook, as media_listed.py does) and inherit it into child processes. Reads that cannot be traced (ffmpeg, chromium, network, clock) must be declared by the check; a check with an undeclared one never yields "proven". Listings are hashed too, so an added or removed file counts.
3. Hashes are taken before the run and again after it. Any difference: nothing is saved.
4. The film's record carries the same manifest for everything the film was built from (all voice files, every picture). Review launch records and the pre-Albert record copy it and name the film's sha256.
5. The report recomputes every entry now. Missing, changed, not in a manifest, or not recomputable: OPEN, with the first such path. No saved PASS is trusted otherwise; where a check is cheap, run it now instead.
6. One function does save and compare, used by all callers. The report writes nothing.
7. A box has a rule only if its whole wording is covered by checks that meet 1 to 5. Judgement boxes (pictures review without a film manifest, rhythm, "read by a fresh agent" without a saved verdict) have none.

## Tests to write first
One generic test per rule: run it, change each manifest entry in turn (and add a file), expect OPEN. A guard test fails when a check reads a file missing from its manifest. Then the 15 cases above.

## Before building
Ask whether it is worth it: on the real videos the report proved 4 to 5 boxes on one and 0 on another. Ticking those by hand may stay cheaper.
