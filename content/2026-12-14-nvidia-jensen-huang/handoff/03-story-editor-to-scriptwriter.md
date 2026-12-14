# Handoff: story-editor to scriptwriter (14 Dec 2026, revision 4: final outline)

1. **Done:** `outline.md` revision 4 is ready. Fresh reads scored 66, then 73, then 77 ("ready: yes, with the fixes listed"); this revision applies those fixes. Shape: a cold open, 7 chapters and an ending, about 13.5 minutes. The `metadata.json` structure block is updated to 7 chapters, twist 39%, 13.5 min, with the money picture in chapter 5, and the two `status.md` boxes are re-noted. Per the coordinator, there is no further outline read; the script's cold review is the next gate.

2. **Checks run:** none by command; this agent has no shell. By hand:
   - every cited id exists and matches its `fact`;
   - chapter 6 uses only the rows the showrunner allowed;
   - the metadata matches the codebook values allowed by `ours_problems`.
   Run `python3 tests/check_repo.py` and `contract_check.py --stage script` before writing.

3. **Open doubts:**
   - There is no row yet for a plain gloss of a graphics "standard" (chapter 1, beat 3); it has been asked for. Until it exists, say only what c12 says.
   - Three plain-word glosses rest on our reading of a row:
     - "cloud provider" (from c226's own words);
     - "rack-scale systems" as "whole cabinets of computers" (c180);
     - Mellanox's networking inside those racks (c180, c234).
   - Seven chapters is above the template's 3-6.
   - The planned change is worded differently from the brief.

4. **For the next stage:**
   - **Spoken figures (at most three a chapter; everything else is screen only or cut):**
     - Cold open: $215.9 billion (c97); 31 times (c126).
     - Ch. 1: 63% and 31% (c18); $200 million (c209); 12 times (c29).
     - Ch. 2: about $2.50 of research for $1 of profit, across the whole company in fiscal 2007-12, not CUDA's cost (c56); two game cards (c57); 15.3% against 26.2% (c58).
     - Ch. 3: about 5% (c189, in the bridge); 93% of its cash and securities (c247); gaming down 27% (c241).
     - Ch. 4: $11.00 billion (c213); $13.51 billion (c217); more than half from large cloud providers (c226).
     - Ch. 5: 31 times since fiscal 2017 (c126); 56 cents of every dollar (c130); $96.6 billion buybacks against $65.1 billion research (c139, c138), after one plain sentence explaining "buyback".
     - Ch. 6: three dates only: 11 November, 22 November, 9 December (c143, c147, c163).
     - Ch. 7: 22% and 14% (c84); three years of shifting export rules (c164).
     - Ending: $293.7 billion against fiscal 2026 (c76, c97), said as a fact about the filing just before the end; then the last image, the 1993 table, with 90% of fiscal 2026 sales from data centres (c82).
   - **Scenes:**
     - Taipei, 27 May 2023: Huang's NTU commencement speech (c19). The quotes c20, c19 and c32 all come from it, so they may be set there as a flash-forward.
     - Dated moment: 5 Apr 2016, the DGX-1 launch (c231, c232). There is no place in the row: do not name one.
     - The 1993 Denny's table (c03): give the year only.
     - The co-founders come back only in the ending's table picture; no later row places them.
   - **Rows that may be quoted (exact words inside the row's `quote` only):**
     - c04 (coffee)
     - c19 (only Huang's quoted words)
     - c20
     - c25 ("the world's first GPU", as NVIDIA's words)
     - c32
     - c168
     - c173 ("opened", attributed)
     - c177 ("simply by waiting for faster GPUs")
     - c232
     - c236 ("AI is at an inflection point": the only Huang quote in chapter 4)
     - c171 ("excel at parallel workloads", optional)
   - **Chapter 6:**
     - It is a plain dated report, never framed as a risk.
     - Its bridge is "In November 2026, the man who made the three bets left the company and came back."
     - In one breath: what the 10-Q says the investigation concerns (no customer or other person named), that it is not finished, that government bodies are investigating, and that the lawsuits are claims, not findings.
     - Then the three dates, Kress as interim CEO, and the unanimous reinstatement "satisfied about his ability to lead". Then the figures stand (c156).
     - No adjective of ours, and no November word anywhere else in the video.
   - **Must not be said:**
     - "lack of candor", "tone at the top", the customer's name, any other person's name or detail;
     - the hearings, the subpoena, the White House assurances;
     - that CUDA caused the fiscal 2009-10 losses;
     - that c84's buyers are cloud companies (c178);
     - "first" for the deep-learning mention (say "by fiscal 2015");
     - any outside product or company as the 2023 trigger;
     - fiscal 2023 as a setback of the data-centre bet;
     - a mix-up of the three Mellanox figures (c233, c73, c74);
     - "$40,000", "$200", "30 days" or a Denny's month;
     - Crayon's "$500 million", "$5 million", "one month of payroll", "1 million units", "$20 million every hour", "1992", the interns analogy, "cheap supercomputer".

5. **Definition of done met:** Yes, apart from one item. Every chapter has its turn, bridge and last-line picture; the angle is stated in one line; every number carries an id; the fresh read has been applied. The one open item is the "standard" gloss row; until it arrives, use the fallback named in outline.md.
