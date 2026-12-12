# Pilot audit: voice, pronunciation and script (12 Dec 2026)

## Voice-over fixes (now automatic for every video: brand skill `scripts/say.py`, used by `voice.py`)
| What | Before | Now |
|---|---|---|
| Years 1100-1999 (1951, 1964, 1967, 1976, 1986, 1998...) | "nineteen hundred eighty-six" | "nineteen eighty-six" |
| Years 2010+ (2012, 2014, 2017, 2025, 2026) | "two thousand twenty-five" | "twenty twenty-five" (Albert's choice) |
| Years 2000-2009 (2004, 2008) | "two thousand four" | unchanged (natural) |
| Decades ("the 1960s") | "nineteen hundred sixty-z" | "nineteen sixties" |
| 0.79 / 0.49 | "zero point seven nine" | "point seven nine" |
| AAA | "A-A-A" | "triple A" |
| AQR | "acker" | "A. Q. R." |
| Ajit (Jain) | "AJ-it" | "uh-JEET" |
| GEICO's | "guy-co" (the 's dropped) | "guy-cos" |
| Jack Byrne | "bye-un" | "burn" |
| Lasse Heje Pedersen | "lass heej" | "LAH-seh HAI-eh" |
Checked and fine: GEICO, BNSF, Berkshire Hathaway, Buffett, Omaha, National Indemnity, Seabury Stanton,
Lorimer Davidson, Jack Ringwalt, Greg Abel, McKinsey, Frazzini, Sharpe ratio, decimals (1.7, 18.6), "December 1st".
Not years (left as numbers): amounts with dollars/percent/people, numbers with commas or decimals.

## New checks before any render
1. Read-back list: `python .claude/skills/capital-unwrapped-brand/scripts/say.py --check script.md`
   (every number, year, abbreviation and listed name, and how it will be spoken).
2. Listen-back: `python pipeline/qa/listen_check.py voice.wav sentences.json` transcribes the finished voice-over
   with Whisper and lists sentences that don't come back as written. Pilot v2: 5 of 208 flagged, all formatting
   only ("$11.50" vs "11 dollars and 50 cents") plus Whisper's spelling of Frazzini / Kabiller. No garbled lines.

## Script fixes (draft 2, also in the doc)
1. Promise claimed every number came from Berkshire or the research; some come from news sources.
   Now: "Every number on screen has its source in the corner."
2. "about 10,000 dollars in total" was ambiguous (sounded like the amount invested). Now: his savings came to about $10,000.
3. "Many insurers lose money on their policies most years" was unsourced. Now: "Plenty of insurers regularly lose money".
4. Abel's warning said "into 2026" (stale in December 2026). Now: "through 2026".
5. "The next report will be the first full year without Buffett" was wrong: he stopped being CEO at the end of 2025.
   Now: "Abel's first full year in charge". On-screen stamp changed to match.

## Earlier in the day (for the record)
- Hook opened on a small number; now opens on $176 billion (rule R2).
- "Stock picking wasn't the main engine" overstated the paper; now "no magic... a simple style, powered by that pile of money".
- Sharpe ratio corrected to 0.79 (FAJ 2018).

## Still open
- Thumbnail text: "IT WASN'T LUCK" or "THE REAL ENGINE" (Albert).
- Opening chapter-list background (desk) has a blank strip at one side: regenerate when next touched.
- Some chart scenes are plain (paper background, little motion): candidates for richer treatment in v3.
