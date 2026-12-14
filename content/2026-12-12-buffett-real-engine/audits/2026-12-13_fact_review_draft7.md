# Fact-integrity review, fresh agent (13 Dec 2026), draft 7 (the v6 script)

**Fact integrity: FAIL.** Every number, date and quote matches the Sources section (50 items checked; KNOWN-WRONG empty).
It fails on three claims made in words that no Sources line supports. Each is a one-line fix; no new research needed.
These lines are in the published v6 audio, so fixing them means a v7. Albert decided 13 Dec 2026 20:40 ET: no v7; v6 stays as is (pilot only).

## REAL findings
1. **Line 67 (new in draft 7):** "For years, nobody had measured how much of his record came from that money, and how much from
   his own picks. In 2018, three researchers did." No source says nobody had measured it, and the script's own notes (line 116)
   mention the same authors' 2013 working paper. fact_diff showed "0 changes" because the sentence has no number in it.
   Fix: "How much of his record came from that money, and how much from his own picks? Three researchers set out to measure it.
   Andrea Frazzini, David Kabiller and Lasse Heje Pedersen published their answer in 2018, in a paper called Buffett's Alpha."
2. **Line 96:** "...underwriting profit fell by more than 40 percent... Greg Abel ... had already warned about GEICO in his first
   letter." "Already" links the Q3 drop to GEICO; no source makes that link (N13). On screen, spec.py 304-305 puts
   "Q3 UNDERWRITING PROFIT: DOWN OVER 40%" straight before "HE HAD WARNED ABOUT GEICO".
   Fix: "Greg Abel, who has run Berkshire since January 2026, wrote about GEICO in his first letter, in February 2026."
   Card: "HIS FIRST LETTER: GEICO".
3. **Lines 33 and 64:** "Berkshire did something almost no other insurer did. A typical insurer parks its float in safe bonds" /
   "Most insurers keep their float in bonds". No Sources line covers other insurers. Fix: add a source, or scope it:
   "unusual for an insurer" and drop "almost no other".

## Safe-but-noted (fix with a v7 if made)
- Sources lines that are thin (N15): the full 2004 "Float is wonderful" quote; Davidson, the janitor and "4 hours" in the 1995
  letter line; 1964 and Stanton in the 2014 letter line; Ringwalt's letter year.
- The sister company: no source says it came in the same 1967 deal for $8.6M; add the letter's wording or drop the clause.
- The pie card's "1980-2017 AVERAGE" period is not in its source; the BNSF card cites the 2010 annual report for a 2009 figure.
- "Plenty of other insurers regularly lose money" (line 83) and "which made even its ordinary borrowing cheap" (line 86): soften or source.
- The bracket note at line 83 names a chart spec.py no longer draws (cosmetic).

## Round-3 items: 7 fixed, 2 partly fixed (Ringwalt and sister company; the Close link, now REAL 2), card checks still open.

## Process gap
`pipeline/qa/fact_diff.py` sees only numbers, so a new claim made in words passes it. After every rewrite, every changed
sentence must also be read for claims (now a box in the template's status.md, gate 4, and PILOT_LESSONS row 50).
