Script sha: 2f73a22d3af7
Claims sha: a9c5cd8e9cd6
Revision: 7e7ce04c
Claims blob: 8141c51c59fcd5d3a8e2ac817f4f324d99fdcdad
Spoken sha: a030b872033a
Screen sha: 713215fa9294
Scope: changed-lines of 2026-12-31_fact_review_draft9.md

Fact integrity: PASS

No REAL finding. Paragraph 35 now names Ellison, and its reason, demand, now rests on his own words in a saved source. I compared the script, ledger, screens and voice text with the last passing round (round 9, 2 January 2027, revision 76f2bb22). Lines unchanged since then were not checked again.

## Findings

1. Cosmetic. Scene b6 (paragraph 35), card "The reason he gives: demand". The picture's rows are c301 and c237, and the source line names diginomica, CRN Asia and the Academy interview. The new row c302 (SiliconANGLE, 11 June 2025), the only one that ties the spending to demand, is in the script's Sources section but not on this screen.
   - Nothing shown is wrong: the named sources carry his remarks on demand.
   - Optional fix if the scene is rebuilt anyway: add c302 to the picture's rows and "SiliconANGLE, 11 June 2025" to the source line.

Findings: 1
REAL: 0

## Items

| Changed item | Source opened | Mark |
|---|---|---|
| "Why would Ellison build on this scale, in his eighties?" | c01, saved Academy biography: born "August 17, 1944". He was 80 in July 2025 and turned 81 that August | SOURCED. Only "he" became "Ellison"; it is our question, not put in his mouth |
| "The reason he gives is demand." (words unchanged, new row c302) | SiliconANGLE page opened live: "capex is going to go up because the demand right now seems almost insatiable". The page gives the words to Ellison, on the call | SOURCED. The THIN mark of round 9 is closed |
| c302: speaker, date, title, link | Same page, dated 11 June 2025; title and link match | SOURCED |
| c302: saved copy | The excerpt matches the live page word for word; its sha256 equals the one in `research/evidence.sha256` | SOURCED |
| c301 and c237, cited beside it | Saved excerpts: "The demand is astronomical." and "People are running out of inferencing capacity", both Ellison's | SOURCED |

Limits written in c302, both kept by the script: no recording was heard, so the line is a paraphrase and not a played quote; the remark came before the July 2025 agreement and named no customer, and the script does not tie it to that agreement or to OpenAI.

Nothing else factual changed:
- Script: one sentence in paragraph 35 and its two Sources lines.
- Ledger: the wording list of c01 and the new row c302. No other figure, quote or date moved.
- Screens: in b6, the spoken text, the cue words "Why would Ellison" and one label start time (567.33 to 567.46 seconds). No words shown on screen changed.
- Voice text: the same one-word change in four files. The notes in `voice/lines.json` now name the same sources as the script, which closes round 9's finding 3.
- `visuals/relevance.md`: the old sentence and the removed picture are gone, which closes round 9's finding 4.
- The live script and ledger are identical to the frozen copy.

While comparing revisions I also saw the lines added to `drafts/changes_log.md`, which the brief leaves out on purpose. I did not rely on them; every mark above comes from the source itself.

## Tool runs

- fact_diff: 0 gone, 1 new (the name "Ellison", intended). Two Sources lines changed; both re-read and right.
- contract_check: 0 FAIL, 60 WARN. 102 of 102 spoken numbers and 30 quotations are in the ledger; 265 evidence files match. LEDGER-CHANGED names c01 and c302; both were opened again. The warning that c302 is a secondary source is fair, and the row says so. The CLAIM-WORDS and COUNTERPARTY lines concern unchanged rows.
- ai_tells: KNOWN-WRONG and SAME FACT TWICE are empty. It lists two self-answered questions against a guide of one, including this paragraph's; that is style, for the cold reviewer.
- facts_check: PASS, 121 SEC rows.

Handoff note:
1. Done: changed-lines fact review of draft 15: paragraph 35, rows c01 and c302, scene b6 and the voice text, against saved sources and the live SiliconANGLE page.
2. Result: Facts: PASS. 0 REAL.
3. Open doubts: none that block.
4. For the next stage: round 9 reported that the recorded voice still said the old line. I did not listen to audio; confirm passage 46 is voiced from the new text before any cut.
5. Definition of done met: yes, for the changed lines.
6. Suggestion: see the last line.
Suggestion: have card_sources.py warn when a spoken sentence gains a ledger row that the card showing the same words does not list.
