Area: status
REAL findings: 5

Reviewed: commit 3646c8ca against e3b88639, fresh context, 23 Dec 2026. The builder was editing the same folder during the review, so line numbers and test results are for the commit (`git show` and a clean scratch clone) unless marked "working copy".

| id | label | file:line | finding and evidence |
|---|---|---|---|
| L1 | REAL | channel/ENGINE.md:105; channel/PRODUCTION_PROCESS.md:18; content/_template/status.md:27 | The `approve.py record` command shown on all three pages can never work. `--box "yes to the topic, title A and the angle"` matches no box, because the box reads `**Albert said yes** to the topic, ...` and `boxes()` (scripts/approve.py) compares text with the `**` left in. Run in a scratch clone on a copy of the template, before and after ticking the three research boxes: `--box must match exactly one box; it matched 0`, exit 2. Every new video would therefore stop at this box, which is what the change is meant to prevent. Fix, tested in the same clone: `--box "to the topic, title A and the angle"` records and ticks the box, exit 0. Add a test that runs the printed command on a template copy. |
| L2 | REAL | memory/DECISIONS.md:160; channel/PRODUCTION_PROCESS.md:129; docs/CLOUD_PLAN.md H4 | The clean-up scope is wider than his yes. The question he answered was "delete scratch chunks and job bundles ... after each video is delivered". The pages allow a job bundle to go as soon as its results are collected, which is before delivery. Deletion is irreversible and his. (The review brief also states "after collection"; his recorded question does not.) The chunk half is narrower than his yes and is fine. No harm yet: no tool exists and nothing is deleted. Fix: bundles once results are collected AND the video is delivered. DECISIONS is append-only once on main; if the row stays, add a correcting row. |
| L3 | REAL | docs/FAILURE_LADDER.md:11 and :13 | Rung 2 says "never a **silent** local fallback", and rung 4 says "Keep the last working path in service" with no exception. Together they let an agent fall back to local openly after the cloud fails twice. His rule (memory/DECISIONS.md:144): "make the cloud work and not fall back to working locally here"; R20z (channel/CHECKLIST.md:241): "never falls back to local". Fix: drop "silent"; in rung 4 add that for a cloud step the last working path is the last working CLOUD version, never local. |
| L4 | REAL | docs/PARALLEL_PREFLIGHT.md:8 | It tells builders to push with `git -c core.hooksPath=/home/claude/ys-fm/.githooks push`. That replaces this repo's own pre-push hook with one from an unmerged branch at a machine-only path. The two pre-push files differ: the committed one runs the fast repo test and the guardrail self-tests; the other runs static checks only. That is the hook work-around FAILURE_LADDER.md:30 forbids. The secret scan and the main-push block remain, and GitHub still tests before merge, so exposure is limited. Fix: remove the command; the lighter hook applies when ops/fast-merge is merged. |
| L5 | REAL | channel/ENGINE.md:127 against docs/FAILURE_LADDER.md:11-13 | Two instruction pages say different things for one event. ENGINE: "A tool fails twice on the same step: stop that video, write the blocker in its Now line, move on". The ladder: fix it, redesign, then route around. An agent following ENGINE parks the video. No dated line reconciles them. Fix: a dated line under that row saying the tool failure then goes down the ladder. |
| L6 | safe-but-noted | scripts/slot.sh; tests/test_slot.py | Reproduced: (a) on SIGTERM to slot.sh the command keeps running; the committed script leaves the slot HELD until it ends; the newer copy frees the slot while the orphan still uses CPU; (b) `timeout --foreground` does not stop a command's children, so after a timeout a child `sleep` survived in both versions, and in the committed one kept the slot, so "a hung command cannot hold a slot" is false there. Exit code (7, 124) and arguments with spaces, quotes and `$` pass correctly. The committed test covers neither kill, surviving children nor argument quoting. The working-copy test adds lanes and a background child, but still not kill or quoting. |
| L7 | safe-but-noted | channel/ENGINE.md:105 and the two sister lines | "Through to the first version" sits beside "the other four approvals are unchanged". The opening approval comes before the first version, so a video still stops there. That is the narrow, safe reading, but the question recorded in DECISIONS:154 was "the go-ahead all the way to the first version". Ask him once whether the opening is included; do not widen it without his word. |
| L8 | safe-but-noted | docs/QUALITY_SYSTEM.md:36; docs/FAILURE_LADDER.md:7 | His own answer "3 rounds, then me" is replaced for code, tool and process work by our reading of his later words. The 21:18 ET words support it, it is marked ours, and content round limits are kept. Name it in the next summary so he can overrule it. |
| L9 | safe-but-noted | memory/DECISIONS.md:159 | "Yes..." is recorded "as passed to the builder by the main chat". The dots may mean the message was cut. Check the original for a condition before any deletion tool is built. |
| L10 | safe-but-noted | memory/DECISIONS.md:157 | "Pushes run only the secret scan and static checks" is written as present fact; the hook in this commit still runs the fast suite. True only after ops/fast-merge merges. |
| L11 | cosmetic | docs/CLOUD_PLAN.md:3 | The header says "One correction", but the copy differs in two places (see check 5). The second is dated and self-explanatory. Say "two additions". |
| L12 | cosmetic | memory/CORRECTIONS.md:38-44 | Approvals and choices ("Build it now", "Not now (Recommended)", "Yes...") are logged as `flaw NEW`; earlier rows use `decision NEW` or `rule NEW`. They also open seven inbox rows as if they were faults. |

## Checks asked for

1. Quotes. `tests/test_docs_quotes.py` passes on the commit (42 quotations, all found). All seven are in memory/CORRECTIONS.md, and each DECISIONS line number is right:
   - "My availability is very limited, ..." : DECISIONS 150; also FAILURE_LADDER.md (short form in QUALITY_SYSTEM.md:36)
   - "Yes (Recommended)" : 151
   - "Build it now" : 152
   - "Not now (Recommended)" : 153
   - "yes, you can work on that provision for the first version." : 154; also ENGINE, PRODUCTION_PROCESS, template
   - "Okay, so this is exactly what I was talking about. ..." : 155; excerpt with an ellipsis in CLOUD_PLAN
   - "Yes..." : 159; also PRODUCTION_PROCESS, CLOUD_PLAN
   This shows the quotes match the saved record, not that the record matches the chat.
2. Instruction pages. (a) The approval covers only the first box, and the options exist and take his real words, but the box text is wrong (L1). (b) Nothing is deleted until a tool exists; bundle timing is too wide (L2). (c) AGENTS.md:58 keeps "Albert's approvals and every check".
3. The builder's two fixes (seen uncommitted in the working copy) are the right fixes, not counted. The new wording carries no number and points at QUALITY_SYSTEM.md Q4. On this branch Q4 still says two rounds per area, so the owner's new limit must land there too. The ENGINE deletion line repeats the bundle timing of L2: correct it at the same time.
4. Ladder. Every rung can be done without the owner. None skips a review, test, approval or spend cap. Exceptions: L3 (cloud to local) and L5 (contradiction).
5. CLOUD_PLAN diff: exactly two differences, the header block (lines 3-4, with the H9 correction) and the dated H4 bullet (line 205). Both explained in the file; wording L11.
6. `tests/test_slot.py` passes on the commit (6 of 6). See L6.
7. `tests/test_append_only.py` passes. MEMORY.md is 139 lines, with no line also in ARCHIVE.md and none doubled.

Not checked: GitHub run 51504813076, the full suite, and the original chat messages.

Verdict: FAIL
