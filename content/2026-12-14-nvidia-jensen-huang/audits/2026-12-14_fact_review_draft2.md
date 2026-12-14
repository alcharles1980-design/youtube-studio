# Fact review, script draft 2 (14 Dec 2026): Facts: Fix first

Fresh fact-checker, read-only; saved by the showrunner. About 200 items checked; every kept source opened; 15 quotes word
for word (one lower-case "it" at L19); all 36 pulled rows match edgar_NVDA.csv. Draft 1's six REAL findings: all fixed.
contract_check 0 FAIL; facts.py PASS; KNOWN-WRONG empty.

## REAL (2)
1. **L54 "SoftBank kept the money NVIDIA had paid up front": GOES FURTHER / NO ROW.** The 8-K: "the Sellers will retain the
   $1.25 billion prepaid"; the signing payment was $2bn to the Sellers and Arm (on screen just before), so the line implies
   SoftBank kept all $2bn. Introduced by the showrunner's own edit after the writer's diff was saved (owned; lesson logged).
   Fix: "SoftBank kept part of the money NVIDIA had paid up front, and NVIDIA kept its licence to use Arm's designs." (says on c251)
2. **L76 "There are two reasons profit grew faster than sales": GOES FURTHER.** The two give about 25 of the 31.5 points; overhead
   (9.6% to 2.1% of sales) and other income also moved. Fix: "Two things helped profit grow faster than sales."

## Cosmetic
c240's fact field says "prepayment" (its note says charge) · L19 the blog says the Denny's, not the booth, suited them ("The
place suited them, he said, because...") and "It" capital · L13 "told from NVIDIA's own reports" (the 2012 paper is also used).

## Safe-but-noted
c249's note lacks the "processor designer" gloss the Sources line claims · L55 "cut prices" vs "pricing programs" ·
L57 "since NVIDIA began reporting the two apart": our copies show tables only from fiscal 2014; safer "in the market figures
NVIDIA has published since fiscal 2014" · L77 the 93% is on the 10-Q's new categories (add a note) · L90 "former or current
customer" · L65 "overnight success" is framing · visuals/spec.py is still the template: the picture review re-checks screen figures.
