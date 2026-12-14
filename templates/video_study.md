# Study for this video (our own research)

Albert, 14 Dec 2026: a video may carry results from the research lab, and research run for the video itself.
Copy this file to `content/<folder>/research/study.md` and fill the first three parts BEFORE looking at any result.
Rules: `data/SOURCES.md` ("Our own research") and `channel/VALUE.md` section 2.

## 1. The question (one sentence a viewer would ask)

## 2. The method, in plain words
- What is counted, on what, over which period:
- The data it uses, and where that data comes from (`data/SOURCES.md` row):
- What would count as "yes" and what as "no":
- Where it runs: this folder (public data we pulled ourselves) / the research lab (market data: its own protocol, an EXP number):

## 3. Written before the result was seen
- Date (YYYY-MM-DD):
- By:

## 4. The result (filled in after the run)
- What came out, with the period and the number of cases:
- What it does NOT show (limits, what was left out):
- Kept file: `python3 pipeline/facts/facts.py keep <result file> --out content/<folder> --as video_study --source "<this study, one line>"`
- Run again by a second agent on (date), same numbers: yes / no

## 5. How the script may say it
In the past tense, with the period and the count ("in the 1,181 cases between 2025 and 2026 ..."). Never as a rule
for the future, never as something the viewer should do (`channel/POLICY.md`: no advice). A result that found nothing
is said as plainly as one that found something.
