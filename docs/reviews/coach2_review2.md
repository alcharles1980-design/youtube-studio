Area: coach's second pass: scene facts, scraps, credits, lesson rows
REAL findings: 0
Reviewed: 183ca0a47fca28835196f24cb0d3eefe0635dc07 (change = origin/main..183ca0a4)

| id | label | finding | proof |
|---|---|---|---|
| F1 | closed | The end line is no longer read as a source line. | v6's built page as a new film, with "Facts:" lines and the file's end line put in: 0 faults, 56 lines pass. Without them, still caught. |
| F2 | closed | Signs are compared, in bars and sums. | On v7's plan, `+$3.3bn` for the AI loss and `+$4.5bn` in the sum both FAIL. |
| F3 | closed | Bars and rings are held to the scale of their labels. | Sales drawn from 5 but labelled $14.6bn: FAIL. A 36% ring drawn as 0.6: FAIL. |
| F4 | closed | A body-only scrap report no longer passes. | On copies of the NVIDIA, Buffett and v7 voices: film report PASS, body-only FAIL. |
| N1 | closed | Another figure from the row's words now warns. | v7: 4 warnings (p26.2.1, p34.2.1, p38.1.0, p53.1.0), none blocking. |
| N2, N3 | closed | i132 is open again; a video with no scene file gives one plain line. | Row read; NVIDIA and Buffett run. |
| N4 | safe-but-noted | A minus figure with no minus and no loss word FAILs, even if its bar is drawn downwards. None of the real films does this, and the message names the cause; adding a minus or "loss" clears it. | Test chart: "AI, $3.3bn", value -3.3. |

**Right films, dated as new videos**
- **v7 plan:** 64 drawn figures pass, 0 SCENE FAILs; panels, split bar, units and row names stop nothing. SCRAPS correctly asks for a new report, as the saved ones carry no timing stamp.
- **SpaceX v6:** stopped on p40.1.1, where two bars name the wrong row, and on its old source lines. Both are true faults; v7 has fixed them.
- **NVIDIA, Buffett:** only the SCRAPS warning, no crash.
- **Made-up right charts and sums:** 22 of 26 pass, covering mixed units, percent falls, hedged and round numbers, and four ways of writing a sum. The other four:
  - two are the minus figure without a minus or a loss word;
  - one names no row;
  - one shows a remainder its row does not hold.

**Lesson rows:** I re-read the changed rows (i061, i132, i594, i617). Their new proofs match what I saw. My earlier reading of all dropped and duplicate rows stands.

**Tests**
- The scene, v5, scrap, plan-gate, contract, package, inbox and rules tests pass.
- `test_money_messages.py` passes in a clean checkout. It trips only when a `WORK/` folder exists, on main too, so this change does not cause it.
- **Not confirmed:** `tests/check_repo.py` did not finish here in 590 s, and main's did not in 270 s. GitHub's run must settle it.

My copies are removed; the work copy is unchanged.

Verdict: PASS
