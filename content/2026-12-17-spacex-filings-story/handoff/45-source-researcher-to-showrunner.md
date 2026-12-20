# Handoff: source-researcher to showrunner (19 Dec 2026, ledger for script draft 3v)

1. **Done:** only `claims.yaml` was edited (plus one check report in `audits/`). No git writes.
   - **Says applied, all 10 proposals hold** (drafts/says_proposed_draft3v.yaml), each checked against its saved source:
     - c03: 1 new line. FAA 2Q2006 report: Falcon 1 failed on its initial launch attempt.
     - c50: 1 new line. 8-K line 51: "a term of approximately five years"; rent is paid quarterly.
     - c68: 1 new line, our sum 2.94x ("almost tripling").
     - c76: 1 new line, our sum 13,097 - 3,466 = 9,631m.
     - c83: 1 new line. 10-Q: "Approximately 67% is expected to be recognized within one year".
     - c89: 1 new line. 424B4 line 9167: "We expect Starship will be able to deploy up to 60 V3 satellites per launch". The script's "plans to carry" is a little firmer than "expects ... will be able to"; flagged for the fact-checker, not rejected.
     - c94: 1 new line. The release gives 1.7 GW and "0.6 GW as of September 30, 2025".
     - c141: 1 new line. 424B4 lines 1189-1191: $1.25bn a month, and either party may end the deal on 90 days' notice after the first three months.
     - c158 and c159: 1 new line each.
   - **New rows c158 and c159 accepted, with one change.** Their calc now rests on sourced rows instead of typed numbers:
     - new primary rows c160 (Connectivity capex 1,543m) and c161 (Space capex 1,606m), both from the Q3 release Capex table;
     - c158 = c160 / c53 * 100 = 29.40 cents;
     - c159 = c161 / c52 * 100 = 90.89 cents.
   - **Our-reading lines (handoff 44, line 3):** none of the four had a row. Each now has one, marked "OUR READING" in its fact and note:
     - c162 = "Much of next year's sales is already signed". Calc: c83 x 0.67 / (4 x c51) = 72.4%. That is 42.2bn expected within a year, against about 58bn of sales at the Q3 rate.
     - c163 = the lease means less comes out of the cash pile straight away. 8-K line 51: an initial rent of 15%, about 7.7bn of 51.3bn.
     - c164 = Musk alone could decide any vote of the shareholders. 424B4 line 1216: "power to control the outcome of matters requiring shareholder approval".
     - c165 = a third of sales would go with the customer. Calc: c152 = 34.5%.
   - **Nothing rejected.**
2. **Checks** (on a check copy with script.md replaced by drafts/script_draft3v.md; the copy is deleted; report in `audits/2026-12-19_source-researcher_checks_draft3v.txt`):
   - check_quotes: 134 quotes checked, 0 missing.
   - own_sums: 0 own rows disagree.
   - contract_check --stage script: 0 FAIL, 4 WARN. The warnings are amounts written in words, names, no fact review of 3v yet, and LEDGER-CHANGED for 21 rows.
3. **Open doubts:**
   - **c89:** "plans to carry" against the filing's "expects ... will be able to deploy". It is safer as "expects each Starship launch to carry up to 60". That is the scriptwriter's call.
   - **c162:** the yardstick of four quarters at the Q3 rate is our own, not a forecast.
   - **The live script.md is still 3u.** Until `cp drafts/script_draft3v.md script.md` is run, contract_check on the real folder FAILs on the new says lines (c03, c50, c68, c76, c83, c89, c94, c141, c153, c154 ...).
4. **For the next stage:**
   - Showrunner: land 3v.
   - Fact-checker (fresh context): re-open the 21 rows that LEDGER-CHANGED lists. These are c03, c50, c68, c76, c83, c89, c94, c141, c153-c165.
5. **Definition of done met:** yes for the ledger with 3v landed. 134 of 165 rows are primary sources: 81%, and 100% of the sourced rows. The other 31 are our own sums.
6. **Suggestion:** NEW. contract_check could flag a `kind: own` calc that holds a typed number of 1,000 or more where a sourced row should be named. Example: c158's proposed "1543000000 / c53".

Boxes for the showrunner to tick, each with its evidence:
- **Claims ledger covers draft 3v:** `audits/2026-12-19_source-researcher_checks_draft3v.txt` (0 FAIL on the check copy).

## Addendum, draft 3w (19 Dec 2026, Albert's "Trim to 16 mins")

1. **Done:** 26 of the 27 rows in drafts/says_proposed_draft3w.yaml applied. Six rows had their says emptied and are back to used_in [outline]: c14, c17, c127, c128, c135, c136.
   - **Rejected: c48.** The draft says "on 20 October 2026, SpaceX's board set up a special committee". The 10-Q (line 1429) says only that the committee was announced on the 20 October earnings call ("As announced on our earnings call on October 20, 2026, our board of directors has formed a special committee"); it gives no date for forming it. Fix in the script: "Then, on 20 October 2026, SpaceX said its board had set up a special committee to look at combining with Tesla." The c48 row keeps its 3v says until the script line changes.
2. **Checks** (on a 3w check copy; `audits/2026-12-19_source-researcher_checks_draft3w.txt`):
   - check_quotes: 0 missing.
   - own_sums: 0 disagree.
   - contract_check: 4 FAIL, all from the c48 line, plus 4 WARN. It reaches 0 FAIL once the line above is changed and c48's says is set to match it.
3. **For the fact-checker:** LEDGER-CHANGED now lists 46 rows.

## Addendum, draft 3x (19 Dec 2026)

1. **Done:**
   - **New rows:** c166-c170 added. Our sums worked out again:
     - c166 = 3,004 / 4,086 = 0.735;
     - c167 = 85,675 / 18,674 = 4.59;
     - c168 = 3 x 1,250 / 7,560 = 0.496;
     - c169 = 2,367 / 1,190 = 1.99. Its calc now names the new sourced row c172, Q3 2025 Connectivity operating income.
     - c170 was checked against the Q2 10-Q table, lines 696-701.
   - **New source:** c171, Apollo's own 10-K, "a high-growth, global alternative asset manager". The saved excerpt is `research/sources/apollo-2026-02-25-10k-excerpt.txt`. It backs "investment firm".
   - **Says applied** for every row in drafts/says_proposed_draft3x.yaml except two phrases.
   - **Rejected phrases (not in the ledger):**
     - c45, "a short-term loan": the bridge loan was dated 2 Mar 2026 and matures 2 Sep 2027 (424B4 line 4200), about 18 months. Suggested: "It used that money to pay off in full a stop-gap loan, a bridge loan, taken out earlier that year".
     - c83, "two thirds of it to arrive within twelve months": the filing says "recognized", meaning counted as sales, and 17.5bn of the backlog is already paid or billed, so "arrive" reads as cash arriving. Suggested: "SpaceX expects about two thirds of it to count as sales within twelve months".
   - **The four phrases now have source lines:**
     - c44: the 424B4 (line 14948) says Musk "had a controlling financial interest in the Company, xAI and X".
     - c147: "investment firm" is backed by c171.
     - c95: the 424B4 defines spectrum as frequencies (line 503) and says Starlink Mobile reaches "everyday smartphones" (line 515).
     - c142: the 424B4 (line 2125) says SpaceX is buying "its AWS-4 and H-block spectrum licenses" from EchoStar.
   - **Flag:** for c56, "profit" means operating income. "operating profit" is safer.
2. **Checks** (check copy, `audits/2026-12-19_source-researcher_checks_draft3x.txt`):
   - check_quotes: 137 quotes, 0 missing.
   - own_sums: 0 disagree.
   - contract_check: 0 FAIL, 4 WARN. The two rejected sentences pass only because neither holds a digit. Each needs the wording change above, then its says added.

## Addendum, draft 3y (19 Dec 2026)

1. **Done:**
   - **New rows:** c173-c176 added.
     - c173 = 1.7 / 0.6 = 2.83;
     - c174 = 1.25bn x 12 = 15bn, said only if the deal runs its full course;
     - c175: quote checked at 424B4 lines 10782-10783;
     - c176: quote checked at lines 1600-1616.
   - **used_in:** c157 and c168 are back to [outline].
   - **Says applied** for every row except two.
   - **Glosses, each with its source line now in the row's note:**
     - c44: lines 14948-14951, "retrospective combination ... for all periods presented".
     - c147: the 8-K, "an entity managed by an affiliate of Apollo"; "Apollo-linked" keeps that scope.
     - c155, c170, c82: "lent to governments" is our plain word for "Government securities". The filing does not name the governments, and 74m of the 38,561m is corporate debt.
     - c151: the quote names upfront payments from customers (deferred revenue).
     - Also noted: c16 (booster landing, line 9699) and c148 (the Q3 10-Q still names Terafab).
   - **Rejected:**
     - **c156**, "about 100 billion dollars in cash, plus money it had lent to governments". The CFO's 100bn already includes the 6.5bn of securities: cash and cash equivalents were 93.5bn. "plus" makes the total about 106.5bn. Change to: "by the end of June 2026, it had about 100 billion dollars in cash and in money it had lent to governments".
     - **c129**, "that it was selling part of the company privately". We hold only the index line of the 2002 Regulation D notice, so the kind of security is unknown. Change to: "In August 2002, SpaceX told the SEC, the US markets regulator, that it was raising money privately, from investors rather than the public".
2. **Checks** (check copy; `audits/2026-12-19_source-researcher_checks_draft3y.txt`):
   - check_quotes: 139 quotes, 0 missing.
   - own_sums: 0 disagree.
   - contract_check: 5 FAIL, all from these two sentences. After the two wording changes, add those lines as the says of c156 and c129, and the check reaches 0 FAIL.
