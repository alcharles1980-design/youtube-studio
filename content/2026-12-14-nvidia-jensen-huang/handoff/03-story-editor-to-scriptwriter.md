# Handoff: story-editor to scriptwriter (14 Dec 2026, revision 3)

1. **Done:** `outline.md` revision 3 is written after fresh reads that scored 66 and then 73. It uses rows up to c248.
   - **Shape:** cold open, 7 chapters and an ending, about 14 minutes.
   - **Spine:** three times NVIDIA paid first for a buyer who had not arrived yet, and the third (the data centre) is where the 31 times came from.
   - **The last third's question**, spoken in the "but" bridge into chapter 5: "Every bet so far was paid for before it paid. Now that the third one has paid, where is the money going, and what could still undo it?" Chapter 5 answers where the money goes, chapter 6 the man, chapter 7 the buyers.
   - **Chapter 3** is a decision under pressure: Mellanox cost 93% of NVIDIA's cash and securities (c247), agreed in a year sales fell (c131). Then fiscal 2023's 55% profit fall, with its causes (c240-c245).
   - **Chapter 4** opens on Huang's February 2023 "inflection point" words (c236, c237) before the forecast (c213, c239).
   - **Chapter 1** is down to seven beats: one line of background per founder, "standard" glossed, Sega's help as c19 says it.
   - **Chapter 6** is neutral, by the showrunner's POLICY D decision.
   - **Chapter 7** is the 1997 echo plus two risks.
   - **The ending** is one answer sentence, then Huang and the 1993 table, then the fiscal 2027 punch (c76 against c97) as the last fact.
   - Also updated: the `metadata.json` structure block (7 chapters, twist 39%, 14 min) and the two `status.md` boxes. The fresh read stays open.
2. **Checks run:** none by command; this agent has no shell. By hand:
   - every cited id exists and matches its `fact`;
   - chapter 6 uses only the rows the showrunner allowed;
   - the metadata matches the codebook's allowed values.
   Run `python3 tests/check_repo.py` and `contract_check.py --stage script`.
3. **Open doubts:**
   - **The plain-words gloss of "standard"** (chapter 1, beat 3) has no row yet; it is asked of the source-researcher. Until a row exists, say only what c12 says.
   - **Our own framings, to be said as ours:**
     - founders' graphics backgrounds -> a graphics chip;
     - Microsoft, whose standard won, became a customer (c12, c209);
     - Mellanox's networking inside the racks (c180, c234);
     - "the one constant in all three bets" (c235).
   - **Seven chapters is above the template's 3-6**, so that each chapter speaks at most three figures.
   - **The planned change** is worded differently from the brief's. The showrunner or Albert may overrule.
4. **For the next stage:**
   - **Spoken figures:** speak only each chapter's named spoken figures; everything else is screen only.
   - **"$2.50":** say it is all of NVIDIA's research against all its profit in fiscal 2007-2012, not CUDA's cost.
   - **Chapter 6:**
     - say the investigation's subject once, as c142 gives it, without the customer's name or any other person;
     - give the three dates aloud and the second date of each pair on screen;
     - say the board was "satisfied about his ability to lead";
     - one line on what is still open, one line that the figures stand (c156);
     - never quote "lack of candor" or "tone at the top";
     - mention no November event anywhere else in the video.
   - **Chapter 4:** name no outside product or company as the 2023 trigger (c236 note).
   - **Never say:**
     - CUDA caused the fiscal 2009-10 losses;
     - c84's buyers are cloud companies;
     - "first" for the deep-learning mention;
     - anything from Crayon or anything unsourced ("$40,000", "$200", "30 days", "$500 million", "$5 million", "1992", the interns analogy).
   - **Mellanox:** three figures, three meanings (c233, c73, c74).
   - **Say these as NVIDIA's words:** company claims ("world's first GPU", "world's first deep learning supercomputer", "Big Bang") and Huang's forecast (c239).
5. **Definition of done met:** Not yet. Every chapter has its turn, a "but" or "therefore" bridge, and a last-line picture. The angle is stated in one line, and every number carries an id. Two things are open: the third fresh outline read (the showrunner's step before any script sentence), and the row for the "standard" gloss.
