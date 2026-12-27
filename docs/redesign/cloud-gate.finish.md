<!-- Copy of the finish line agreed with Albert for the last counted review of change request 175 (memory/DECISIONS.md, 27 Dec 2026 00:06 ET). It may not be loosened. -->
# Finish line for the last counted review of the cloud gate core (change request 175)
Agreed by Albert, 27 Dec 2026 00:06 ET: "Yes", to "do you want a fixed finish line for the last review? I'd write down exactly which decisions and kinds of breakage must have a test. Those and any real fault still block, and anything outside the list becomes a follow-up." Written 00:08 ET, before the final version existed. It may not be loosened afterwards.

## What blocks
1. **Any real fault in the code**, anywhere the change touches or makes worse: with the code as it is, on a path reachable without forgery, a wrong verdict, a red lost or hidden, money spent or booked wrongly, a limit escaped, a secret leaked, a crash, a commit stuck with no stated way out, or a page that leads to a wrong action.
2. **A missing test in the grid below**: a line of this change that makes one of the DECISIONS can be broken in one of the KINDS, every cloud and paid-job test file stays green, and the reviewer shows the wrong outcome by running it.
3. **An earlier real finding** of passes 1 to 4 or practice 1 and 2 whose fix can be undone with the tests green.

## Decisions (D)
- D1 the state of a job; D2 the state of a slot; D3 the verdict and the exit code, for the gate and for `suite` and `tests`
- D4 every red seen is kept: written, read again, and in the verdict, also after a crash, an outage or a shorter listing, and also of jobs that are not in the commit's plan (added 01:15 ET 27 Dec, stricter)
- D5 buy or not: which slots, how often, once per key, under the lock, after listing again
- D6 the price asked, the $0.50 cap (which jobs count, at what worst case), the money guard's amount and kind
- D7 what is booked: once per job, amount, machine, time limit, month, line; also a job found after its launch was abandoned (added 01:15 ET 27 Dec, stricter)
- D8 which program, commit, files and machine a job gets; no token in what is sent
- D9 the job program: the began marker before the first test, the counts of reds and open steps, the end line, the exit codes that are red
- D10 the count of tests really run, for the ACCEPTED FORMS only
- D11 which test files are repeated and which are named NOT COVERED
- D12 accept-lost and abandon: on which states, and what they prove

## Kinds of breakage (K), one edit at a time
- K1 a condition flipped, dropped, or made always true or false; one clause of an and/or dropped
- K2 one element of a list, tuple or set of states, codes or names removed, or one added from the same family
- K3 an argument, default or constant replaced by another value of the same kind already used nearby, or by the value the tests happen to use
- K4 a comparison or limit moved by one step, or its direction changed
- K5 two neighbouring steps swapped, where their order matters
- K6 a lock, an atomic write, or a re-read under a lock removed
- K7 an exception caught one level too wide or too narrow
- K8 a loop or slice one short, or only the first or last item used

Outside the grid (a follow-up, registered in learning/PROBLEMS.md, not a block): two or more edits at once; wording of messages, unless it names a wrong next step; speed; code this change does not touch and does not make worse; test-file forms that are not accepted (below).

## Accepted forms of a test (D10), instead of chasing forms one by one
A test is a `def` or `async def` whose name begins with `test` (and `runTest`), written in the file, at any depth, in a class or not. Every one the file defines must be entered, counted by name and first line. A file with no such `def` follows the spec's rule for plain files. A lambda or a name made while running (setattr, globals(), type(), a loop or `with` target) is NOT an accepted form: docs/CLOUD_GATE.md says so in one sentence, and the refusal of a lambda bound to a test name stays as a courtesy, not as a guarantee. Missing one of those forms is a follow-up.

## Stricter than the approved design (27 Dec 2026, practice check 7, P1 and N2)
Stricter than R1 (the standalone commands keep a red in the job's paid-job record): every check job (gate, `suite`, `tests`; not `pictures`) also carries the Hub label `ys_commit=<full commit id>`, and the gate and `suite` list the commit's jobs by it (and by the run records here), observe every one of them and take their reds. A job that is no slot of the command counts when it is red, as RUNNING or PENDING while it runs or cannot be read, and as UNPROVEN until `--accept-lost` (practice check 8, N1); when one of them is red the gate buys nothing (Q1); its running cost counts towards the $0.50 cap. While the list cannot be read there is no PASS and nothing is bought. It cannot hold a sound commit: only a red holds (a red is for good, also one from an outside cause or an older job program; the next step is a new commit), a running or unreadable job holds only until it is over or read, an unproven one until `--accept-lost`, and a lost launch ends with `abandon`. Jobs bought before this have no such label and keep the earlier path.

## Changed by Albert, 27 Dec 2026 18:38 ET (for counted pass 6, the last)
His words: "Yes go ahead", to the lighter plan in memory/DECISIONS.md of that day. Only item 1 above (a real fault in the code as it is) blocks. Items 2 and 3 (missing tests) are follow-ups in learning/PROBLEMS.md.
