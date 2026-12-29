# Handoff 64: scriptwriter to art-director: v4 screen text that draft 5c no longer supports (28 Dec 2026)

1. **Done:** every card of the v4 screens (visuals/r18_body.py; visuals/trial_ch6.py for p45 to p53; the fallback visuals/spec.py) read against script draft 5c. Do not carry the "Wrong or outdated" texts into v5. p = paragraph, 0 to 61. No code was changed.

**Wrong as facts or quotes**
| p | v4 card | Why, and what to write |
|---|---|---|
| 8 | quote card "THOUGHT TO BE A FUEL LEAK" | not the FAA's words: "THOUGHT TO HAVE BEEN CAUSED BY A FUEL LEAK" |
| 15 | quote card "FIRST SUCCESSFUL ORBITAL FLIGHT OF A PRIVATELY DEVELOPED ... LIQUID-FUELLED ROCKET" | the FAA writes "privately-developed and operated liquid-fueled": copy c07 exactly, or do not draw it as a quotation |
| 33 | "MEANS: SALES UP, BUT STILL A LOSS" (script note, now fixed) | 2024 was a profit: "SALES UP, BUT A LOSS IN 2025" |
| 35 | "DAYS LATER: SHARES SOLD AT $135 A SHARE" | the price was already in the prospectus: "SALE CLOSED 15 JUNE 2026, AT $135 A SHARE" |
| 43 | "THE PILE WAS SHRINKING / THE SHARE-SALE MONEY" | the pile also holds bond money: drop the second line, or mark OUR READING. Never show the cash falling alone: government securities rose |
| 47 | quote card "SPACEX SAYS: STARSHIP'S FIRST MISSION TO BRING IN REVENUE" | not a quotation: use "our first revenue-generating Starship mission" (release) |
| 49 | quote card "RENT RUNS OVER ABOUT FIVE YEARS, INTEREST INCLUDED" | our words: a plain card, never a quotation |
| 49 | "SPACEX: LEASES IT BACK" | SpaceX never owned it: "SPACEX RENTS IT" |

**Outdated: the voice no longer says it**
| p | v4 card | 5c says |
|---|---|---|

| 28 | "ROCKET SALES GREW SLOWLY" fits | the cost card now comes under "Starship was the expensive part" |
| 32 | "RETROSPECTIVELY RECAST ..." is a true quote; spec.py "BOTH UNDER THE SAME OWNER: COMMON CONTROL" | "Musk controlled both companies" |
| 33 | "GROWING SALES: NOT THE SAME AS MAKING MONEY"; only the -$2.6B operating result | the net loss, about $4.9B, is the spoken number; the -$2.6B may stay, labelled OPERATING RESULT |
| 34 | "WHAT MADE THE DIFFERENCE: THE AI BUSINESS"; "ONE LOSS THAT BIG / LEFT THE WHOLE GROUP LOSING MONEY" | "Most of the trouble was the AI business"; Starlink's profit couldn't cover it |
| 35 | "ABOUT 4.6x (OUR ARITHMETIC)" | about 4.6 years of sales at the 2025 pace (our arithmetic) |
| 37 | "BOTH ARE MAIN SOURCES OF CASH: 10-Q"; the 93.5 and 6.5 split | not spoken: about 100 billion, most of it cash, the rest lent to governments. The split may stay on screen |
| 38 | "WHERE THE SALES CAME FROM" with three lists; "+161%" | about 2.6 times a year earlier, about 75 percent of the rise from AI (c194, c195). The lists may stay on screen (R14) |
| 39 | "EITHER SIDE MAY END IT AFTER 3 MONTHS"; "WHAT IT BUILDS, IT ALSO RENTS OUT"; "IF IT RAN ITS FULL COURSE" | add ON 90 DAYS' NOTICE; the second is not spoken; "over a full year, about $15B" |
| 41 | "MOST OF IT WAS FOR AI: 84%" | not spoken here any more; p57 says it |
| 42 | "THE BUSINESS COULD NOT YET COVER ITS BUILDING"; "CASH, NOT PROFIT: INCLUDES MONEY PAID UP FRONT" | "about 10 billion dollars short"; add that profit also takes off wear on equipment (c196) |
| 43 | "THE DIFFERENCE CAME OUT OF THE PILE" | "as we read it": mark OUR READING |
| 44 | "SO THE AI BUSINESS IS WHERE THE PILE IS GOING" (marked our reading) | "most of the pile", still OUR READING |
| 45 | "NOT ONE UNUSUAL QUARTER"; "$13.7B" | "it wasn't a one-off"; $13.7B is on screen only |
| 46 | "MUCH OF NEXT YEAR IS ALREADY SIGNED" (no mark) | not spoken: drop, or mark OUR READING (c162) |
| 48 | "EACH STARSHIP LAUNCH: UP TO 60 SATELLITES" | not spoken; if shown: DESIGNED FOR UP TO 60 (PLAN, c89) |
| 49 | "SO LESS COMES OUT OF THE CASH PILE STRAIGHT AWAY"; the $0.91, $0.29, $2.18 bars again; "FURTHER OUT"; no Musk quote | not all paid for up front; do not repeat p44's bars; "Further off"; add "the most epic chip-building effort", Musk, Texas Governor's release (c197), and the prospectus's warning (c190) |
| 50 | "THE BUSINESS THAT PAYS FOR THE OTHERS WAS STILL GROWING" | not spoken: drop |
| 51 | "ONE CUSTOMER OF THE AI BUSINESS (NOT NAMED)" fits | add THE FILING DOES NOT NAME IT; never show Anthropic here |
| 53 | "TWO SOFTER SPOTS" (spec.py also "IN THE LATEST RESULTS") | "Not every number is going up, either" |
| 55 | "GOING FORWARD: A SEPARATE COMPANY" fits | the outcome comes first: "Nothing came of it" |
| 56 | "THREE QUESTIONS OPEN"; "WHICH TERMS / BEYOND PRICE" | two questions; the terms question is cut |
| 57 | "AI COMPUTERS: AN APOLLO-LINKED INVESTOR IS BUYING THE EQUIPMENT" | not spoken; new line, reworded here: SpaceX's building is mostly for AI (exact words in script.md) |
| 58 | "THREE THINGS WILL SHOW WHETHER THAT CAN LAST" | "Three things are still to come" |
| 59 | "AFTER THAT, HE IS FREE TO SELL SOME OF THEM" fits | add THAT MONEY GOES TO HIM, NOT TO SPACEX |
| 60 | "EACH OF THOSE WILL SHOW WHO IS PAYING FOR SPACEX NEXT" | drop (the cold review's fault 1); "its shares would be paying for the next step" |

2. **Checks run:** script side in audits/2026-12-28_scriptwriter_checks_draft5c.txt. The table is my reading; no tool compares cards with the script line by line.
3. **Open doubts:** Not done: V5_LOOK.md still plans p35, p38, p45, p48, p49 and p56 from older words (handoff 63, line 4).
4. **For the next stage:** the script's own picture notes match 5c; the v5 screen text needs its own fact check once it is built.
5. **Definition of done met:** yes for the list; the v5 screens are not built. Boxes to tick: none; the pictures boxes stay open.
6. **Suggestion:** NEW: fact_diff's list of left-behind cards reads spec.py and hook_page.py only; it should also read r18_body.py and trial_ch6.py.
