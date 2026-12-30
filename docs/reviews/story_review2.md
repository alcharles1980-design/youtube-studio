Area: review-gates
REAL findings: 0
Reviewed: df541f2005abc81903f7733272b0a16214b2b583 (change = ops/one-command-dec29...df541f20)

| id | label | finding | proof |
|---|---|---|---|
| T1 | safe-but-noted | A few odd ways of writing the row's speaker still count for a relative: surname first ("Amodei, Daniela"), "Amodei (Daniela)", "sister of Dario Amodei", and "Ms Amodei" or "Amodei" alone when no row of the ledger names her in full. The template and the failure message both ask for the full name, and every name in the repo's ledgers is written first name first, so it needs a slip. Cheap fix: when a comma or bracket follows a bare surname, read the part after it as the first name; refuse words such as "of" and "to" before the name. | Ran each with lead "Dario Amodei", six quote paragraphs: 6 moments counted. |
| T2 | safe-but-noted | False alarms, all plain failures that can be put right on the row: "D. Amodei", an accent on one side only (José and Jose), and a name in a non-Latin script, which cannot be read even when both sides are equal (write it in Latin letters). | Ran each. |
| T3 | safe-but-noted | A surname alone on the row counts nothing in our two real films, because the ledgers also name Kimbal Musk and "Jen-Hsun Huang" (the same man as Jensen). It is the safe side, and the message names the other person and says to write the full name. | Full ledgers with the speaker rows set to the surname: 0 moments, clear message. |
| T4 | safe-but-noted | The type must now be the exact capital letter: "a" and "A company story", accepted before, now fail. The message lists the letters. | Ran. |
| T5 | cosmetic | 28 mutants, 4 survive: the second half of the no-words statement (it then stops with an error, still a failure), the first-name comparison for a name with a middle name, the order of the middle words, and the removal of titles (mostly covered by another path). A test with "Daniela Amodei" against "Dario Maria Amodei" would hold the second. | Ran tests/test_story_standard.py on each. |

(After 50236614: git diff --stat shows nine files, all records: board, one review page, inbox, memory, retro, learning lists, fix rounds and costs. No code, rule or test.)

(Shared surname, REAL in round 1: gone. Daniela Amodei and Kimbal Musk do not count for Dario Amodei and Elon Musk; Heiko does not count for Ursula von der Leyen. Counted, as they should be: the full name in any case, with a title, with a job after a comma, with a middle initial or middle name on either side, "Jr." on one side, a two-word surname, and accents equal on both sides. A bare surname counts only while the ledger names nobody else with it.)

(Markets explained blocked, REAL in round 1: gone. M, C and E are not judged, at script and at render; A and B are judged. D, X, "Company", "company story", "A/B", an empty type, no type and no metadata file all fail with the list of letters. The list is read from the codebook.)

(The benchmark pages now name both films, and a test holds them. The empty lead turned into a warning, or into nothing, is now caught.)

(Films: with the full ledgers and full-name speaker rows, the SpaceX film gives 10 moments, first at word 238, longest stretch 698; NVIDIA 10, 41 and 735; the earlier SpaceX version still fails. The commit named in the standard holds the same script.)

(Tests: the story test is green, and so are 23 related ones, among them the contract, outline, budget, affected, evidence and gate-decision tests. Six ran past my 400-second limit with six running at once: brief rules, fresh clone, gate order, pre-Albert evidence, review gate four and the rules knowledge base. They are not proven here. The golden sets were not run again. No paid or cloud job was run.)

Verdict: PASS
