Script sha: 47380006fb9c
Claims sha: f92225b48d96
Revision: db7191c3
Claims blob: 5e10b3c0ad0c62c667ba91d18faf06d2be34ac7a
Spoken sha: 46395da02bfb
Screen sha: 1b646d89da35
Scope: full

Fact integrity: PASS

No spoken sentence is UNSOURCED or an OVERCLAIM. One REAL finding is on screen, not in the voice: old opening cards. It must be fixed before the render, and the screen read again then.

## Findings

1. **REAL (screen only; no false fact).** Scene h04b (`visuals/parts/00_hook.yaml`, `SCENES.yaml`) still belongs to draft 10. Headline "What we'll test"; cards "His answer, set against the filings" and "The man who runs Marvell". The voice now says: "By the end, you'll know what Nvidia got for its money, why we think it paid, and what Marvell's boss gives up in deals like this." The cards promise something the voice does not, and their cue words ("We'll set", "and the story") are gone from the script. Fix: three cards on the new words. Handoff 38 lists it as open.

2. **Safe-but-noted; one for Albert to decide.** Chapter 6: "In those same weeks, Nvidia's own chief executive resigned, and he was reinstated on 22 November 2026." Every word is true (c319 to c322). But a reason is on file and the film is silent about it. Nvidia's 8-K filed 9 Dec 2026 says he "resigned on November 11, 2026 due to his violations of the Company's Code of Conduct and Conflict of Interest Policy". Three things make the silence matter:
   - The man is Jensen Huang, the film's main witness for why Nvidia paid, and the sentence does not name him.
   - It sits between Marvell's 51 percent fall and "The market reacted fairly negatively to the deal", so a listener may guess at a link. No saved source makes one.
   - Chapter 1 says when a filing "gave no cause". Here one was filed, and viewers are not told.

   The question recorded in `memory/DECISIONS.md` (line 236) does not show that Albert was told of the filed reason, so the c321 note "Albert approved the line without it" says more than that record does. The line can stand. If he wants the reason in: "In those same weeks, Jensen Huang resigned as Nvidia's chief executive. Nvidia later said he had broken its code of conduct and its conflict of interest policy. He was reinstated on 22 November 2026." That needs c321 made a spoken row. No link to Marvell or Lumentum may be said.

3. **Safe-but-noted (THIN).** Card "11 November 2026: resigns". The source line names the 8-Ks filed 12 and 23 November. The saved copy of the first is its press release, dated 12 November, which does not carry the 11th. The date is right: the filing of 9 December states it (c321). Fix: save the cover page of the 12 November 8-K, or add "and 9 December" to the source line.

4. **Cosmetic.** Picture note, chapter 6, paragraph 2: "from Nvidia's Forms 8-K, no reason given". It reads as if Nvidia gave none, untrue since 9 December. Reword: "the card gives no reason; Nvidia's filing of 9 Dec 2026 does (c321)".

5. **Safe-but-noted.** Hook: "what Marvell's boss gives up in deals like this". What is handed over is shares and rights in Marvell, not anything of Murphy's own. Tighter: "what Marvell gives up in deals like this".

6. **Safe-but-noted.** Two lines go stale: the 9 February 2027 votes, and "no date yet as of 30 December 2026" for the next results. Huang's status also needs one more look at EDGAR on upload day.

Findings: 6
REAL: 1

## Items

I searched for the quote of every non-own row named in the script in its saved source: all found, none missing. I read the context of the main quotes, and compared the spoken sentences with their rows.

| Item | Mark |
|---|---|
| Hook: $2 billion cash; $8.19 billion sales; about a quarter (24.4%) | SOURCED |
| "About five weeks before" (25 Feb to 31 Mar, 34 days); Marvell on Nvidia's networking list | SOURCED |
| "The announcement gave no reason for the cash" (one line on the money) | SOURCED |
| New hook sentence: promise kept in chapter 4 and the Payoff | OK, see 1 and 5 |
| "Switzerland of the industry", connectivity, Dreamhouse, "bet the whole future" | SOURCED, match the recording transcript |
| Chapter 1: founding, Seagate, jury, $750 million, committee, SEC 2019 (neither admitted nor denied), 1 April 2016 | SOURCED |
| Chapter 2: age 43, 22 years, sales fall 36%, about 900 jobs, one in six | SOURCED |
| Podcast lines | SOURCED as reported speech, no quotation marks |
| Cavium, Avera, Inphi; five losses, $2.68 billion; write-down above the loss in the last two years; 3.5 times | SOURCED; sums redone |
| Nvidia's shares: up to 21.778 million, 2.4%, no redemption right, no vote for directors | SOURCED |
| CNBC quotes (c273 to c277) and Taipei quotes (c16) | SOURCED, in their own context |
| Google: 29 July agreement, 240 x $500 million = $120 billion, January 2033, $18 billion a year, $8.1 billion, none vested | SOURCED; sums redone |
| "All four of the biggest US cloud companies" | SOURCED |
| Lumentum: dinner 11 August, agreed 1 November, 4.5 shares, about a third, $52 billion | SOURCED |
| 51% fall, 28 October to 20 November ($251.65 to $122.28) | SOURCED |
| Huang resigned (11 November, inside "those same weeks"); reinstated 22 November (given its own date) | SOURCED, see 2 and 3 |
| UBS: the analyst's words; "I don't think there's any sense in waiting" and "mutual investment" are Murphy speaking | SOURCED |
| Nvidia's votes 2.4% and 3.1%; 12.9 + 21.8 = 34.7 million; 2.6% | SOURCED; sums redone |
| "Record quarter for sales" (unit said); 22% customer, 46% distributor, the two warnings, "you never know" | SOURCED |

The relative dates all work out.

Deals: the rows for the Nvidia, Google, Amazon and Lumentum deals name the other party's filing, read 30 Dec 2026. I opened only the saved copies.

## Tool runs

- **ai_tells:** KNOWN-WRONG empty; SAME FACT TWICE empty.
- **fact_diff:** 0 gone, 6 new. All come from the two intended sentences or from counting repeats; no old figure changed.
- **contract_script:** 0 FAIL, 25 WARN. LEDGER-CHANGED named c319 to c322; I opened all four saved filings and each quote is there. The two CLAIM-WORDS screens are fine beside their next cards. c217 and c218 are not spoken.
- **facts_check:** PASS, 90 rows.

Handoff note:
1. Done: full review of draft 11. Facts: PASS.
2. Checks: see Tool runs.
3. Open doubts: whether Albert knew of Nvidia's filed reason when he approved the chapter 6 line (finding 2).
4. Next stage: art-director replaces the h04b cards; showrunner puts finding 2 to Albert before the voice.
5. Definition of done met: yes for the spoken draft; the screen must be read again after h04b changes.
6. Suggestion: see the last line.

Suggestion: make contract_check fail at the render stage when a scene's `spoken` text in SCENES.yaml is not in script.md word for word.
