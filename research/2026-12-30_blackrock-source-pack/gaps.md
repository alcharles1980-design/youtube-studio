# Gaps, expiry dates and traps (30 Dec 2026)

Written with Claude. Source numbers: `sources.csv`.

## Easy to get wrong
1. **"Owns" against "manages".** There are three layers: the saver owns shares of a fund, the fund owns the company shares, BlackRock runs the fund and usually votes. "BlackRock owns a slice of Apple" is wrong in plain speech; "funds run by BlackRock hold" is right. US filing forms call this "beneficial ownership", which means voting or selling power, not whose money it is. Fink himself said "we own these stocks" in 2017 (quotes.md, no. 4).
2. **"Not BlackRock's" is not "no power".** The film must show both: the money is clients', most of the votes are BlackRock's.
3. **The sentence "has no economic interest" in the 10-K** covers UK pension accounts and related collateral only, not the $15 trillion.
4. **BlackRock among its own largest owners** (6.17%) means its funds hold BlackRock shares for clients.
5. **Vanguard's zero** is a change of reporting, not a sale.
6. **"Pass-through voting"** in the 2026 proxy (item 4) is about a subsidiary's rules, not clients' votes.
7. **"$6.6 million"** for Barclays' business in the [June 2009 filing](https://www.sec.gov/Archives/edgar/data/1364742/000134100409001192/blackrock_8k.htm) is a slip; use the December 2009 filing (S07).
8. **Fees:** 15 cents per $100 is an average. Never set it beside one fund as if it were that fund's price.
9. **Coal case words:** "alleged". The 30 Oct 2026 order narrowed the case; nobody has won it. BlackRock's 10-Q of 4 Nov 2026 describes the August 2025 ruling and does not mention the October one.
10. **Number of states:** the 10-K says thirteen sued; the case database says eleven. Count them in the current complaint.
11. **Client voting:** our 10.5% is of index shares. The same report says clients with more than three quarters of all public shares leave the vote to BlackRock's standard policy. Different bases; say which.

## Could not verify
- **The size of the 1986 loss.** "$100 million" is common in the press; no first-hand source found. Do not say it.
- **Vanguard's and State Street's present stakes in BlackRock.** The Senate staff report said about 12% together in 2022. Kuwait's count is from 2020, BlackRock's funds' from 2024.
- **The full 19-state letter** (Arizona's copy: 404) and **Texas's August 2022 listing**.
- **Axios's own report of Aspen** (403) and any recording of quotes 1 to 4, 8, 10 and 12.
- **When Fink's 2018, 2020, 2025 and 2026 letters came out, to the day:** the pages do not show it.
- **What New York City decided** after its 2026 search. The old contract was due to end 31 Dec 2026.
- **PNC's, Merrill's and Barclays' exits as shareholders**, and PNC's purchase in the 1990s: not looked up.
- **Fink's 2024 letter** on retirement: not opened. No congressional testimony by Fink was found or searched for in depth.
- Whether the Vanguard settlement terms bind anyone else: the settlement was not read, only the dismissal and footnote 1 of the October order.

## What expires
| What | When | Do |
|---|---|---|
| $15.5 trillion, nine-month figures, shares outstanding | fourth-quarter results, expected mid-January 2027 (last year: 15 Jan). No date found yet | replace rows 1 to 5, 9, 10, 25, 26, or date them on screen |
| All 2025 yearly figures | 10-K, expected late February 2027 (last year: 25 Feb) | redo our sums |
| Fink's shares and pay, largest owners | proxy, expected April 2027 | replace rows 27 to 30 |
| Voting figures | next report, expected autumn 2027 | keep the date on screen |
| New York mandate | any day | check before script lock and before upload |
| Coal case | any day | read the docket before script lock and before upload |
| Fund fee | can change any time | re-read in the week of upload |

## How this was gathered
- 59 web calls of 60 (47 page fetches, 12 searches). No logins, no paid tools. Two refusals: Axios (403), Arizona Attorney General (404).
- All 25 sources are first-hand documents. Read on someone else's site: S14 (law school forum), S22 (case database). Read in part: S16. S08 is the host's transcript. Press is used only for quotes 8 and 10 and for New York's 2026 search.
- Whole documents were not kept in the repo. `claims.yaml` work will need saved copies with checksums.
