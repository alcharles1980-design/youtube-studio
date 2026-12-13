# Flow review, 12 Dec 2026

1. Own pass: 33 lines rewritten so the script reads as one person talking (R10). Examples: "Cheaper than lending to the safest borrower" fixed (it meant the opposite); "Put simply", "Our view:", colon lists and stacked starts removed.
2. Independent cold review (reviewer agent, fresh context; it had not seen the script): 21 findings, 12 REAL. All REAL findings and most of the cosmetic ones are fixed. The main ones:
   - "third year running" contradicted "tenth in a row" (2012), so the line now says "that year too";
   - "buy it all back" became "before Berkshire owned the whole company";
   - the Ringwalt clause no longer reads as if he founded the company with the sister company;
   - stock-picking now "suggests ... something real";
   - "copy it" became "copy him";
   - the pile now "didn't shrink" (the old reasoning didn't explain growth);
   - the duplicate "hand it back" line is gone;
   - "35 percent" no longer appears twice (it is now two thirds / a third);
   - Stanton / Buffett "he" ambiguity fixed;
   - "through 2026" became "into next year".
   - Not changed: the Lasse Heje pronunciation is already respelled in say.py.
3. ai_tells.py: no R10 fragments. Spec overlay steps checked against the new sentence counts: nothing lost.

## Second pass, 12 Dec 2026 (Albert: "the coins arrive now, the storms arrive later... doesn't even seem natural")
1. The whole script was rewritten from bullet-point narration (short, flat statements in a row) into a story: cause and
   effect linked, length varied, each fact tied to why it matters. New flaw F12.
2. Second cold review (fresh agent): the rewrite worked; the remaining issues were fixed:
   - the hook's time order ("Years before that, a team of researchers took his record apart, and they found no magic");
   - "which" attached to the wrong figure (2012 / tenth year);
   - a stale "3 YEARS RUNNING" tag;
   - 46 million vs 46 billion a minute apart;
   - "into next year";
   - a list after a colon;
   - five sentences of 35-40 words split;
   - 11 filler words cut;
   - the four numbered reasons linked ("Then there's the borrowing itself", "Above all, it took time").
   New flaws F13 (overcorrection: long chained lines and filler), M6b and M11; ai_tells.py now flags the filler words.
3. Now 164 sentences, mean 16 words; R10 / filler checks empty; overlay steps regrouped to the new sentences (nothing lost).

## Visuals synced to the new script, 12 Dec 2026 (Albert: "go over the slides and the imagery... then have a reviewer")
- Own pass:
  - 16 captions changed to match the narration;
  - cards moved to the right sentence;
  - 6 overlaps fixed;
  - the 1976 office redrawn without computers;
  - the timeline now finishes before the cut.
- Independent visual review (fresh agent, all 70 scenes as stills; estimated timings): 19 findings. Fixed:
  - the 1951 lobby redrawn with the student, janitor and Davidson each drawn, and labels by the right person;
  - Davidson's office redrawn at the right ages;
  - the savings pie ("over half, about $10,000 in GEICO");
  - the ownership pie (two thirds / a third);
  - chapter card 3 ("What the researchers found");
  - the Abel quote split in two, with a stamp;
  - the "strip away the legend" scene gets three blocks;
  - "(claims + costs) ÷ premiums";
  - the margin-call card moved to its sentence;
  - BNSF sources combined;
  - the hook's "$0" caption.
  - Engine: name cards can sit on the right (x); pies can show words (big, rest).
- Left for later (cosmetic):
  - a linear, growing float chart (P45);
  - some long single-sentence scenes still hold one picture for 9-13 s (P25, P46, P52, P68, P76), because overlays change only at sentence breaks;
  - some half-empty paper frames;
  - repeated backgrounds;
  - fake lettering in some older pictures;
  - the 1986 reinsurance scene has modern screens.
