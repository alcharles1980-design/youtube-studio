# Failed facts, fact rounds 1 to 5: each checked at its source (31 Dec 2026, showrunner helper)

For the box in `status.md` section 4: "PL21 -> a fact a reviewer fails is re-checked at its source first; say which side was wrong".

This check was done after the fixes, not before them. It reads the saved copies in `research/sources/`, not the live pages, and no recording.
Read today: `script.md` (draft 14, sha d1334e1da33d), `claims.yaml` (sha 369c825ee570), the five fact reviews, and handoffs 16, 23, 25, 27, 29.
Failed facts: round 1 (draft 4) 2, round 2 (draft 6) 2, round 3 (draft 8) 2, round 4 (draft 12) 3, round 5 (draft 14) 0. Nine in all.
"Wrong side": the ledger is wrong when its own fact, quote, note or label was wrong or cut short. The reviewer was wrong in none of the nine.

| # | Round | What the reviewer failed | What the saved source says | Wrong side | Draft 14 now |
|---|---|---|---|---|---|
| 1 | 1 | "We found no source that says how much of xAI's computing runs on these cables" | 1 Jun 2026 call transcript: "I don't think we can point to one where we're fully deployed other than xAI." (no percentage) | Script (the ledger held it, c09) | line 24: "no figure", with his words on the card |
| 2 | 1 | "Credo's filings change the letters each time" | 10-K (15 Jun 2026) has Customer D for both years; 10-Qs of Sep and Dec 2026 have Customer D. Today's A was B in Dec 2025 | Script and ledger (note on c244) | "doesn't always give a customer the same letter" |
| 3 | 2 | "his figure for that next speed was about six" | 9 Dec 2026 transcript: "beyond the 7 m or 6-m reach for 1.6T" | Script and ledger (note on c241) | "seven metres or six" |
| 4 | 2 | "both of Credo's founders"; "Two engineers ... had founded Credo" | IPO prospectus of 27 Jan 2022 names four founders: Brennan, Cheng, Lam, He | Script and ledger (says on c79-c81) | "both helped found Credo"; no count |
| 5 | 3 | Card: orders may be cancelled without penalty, as a general rule | 10-K: "In some cases, our customers may cancel purchase orders on relatively short notice to us and without penalty to them." | Card and ledger (c168's quote began after "In some cases") | card opens "IN SOME CASES" |
| 6 | 3 | Card: "NO LONG-TERM COMMITMENTS" | 10-K: "We generally do not obtain long-term commitments with our customers" | Card | "GENERALLY NO LONG-TERM COMMITMENTS" |
| 7 | 4 | Source line: a call quote tagged as a company release of 10 Oct 2024 | The words are in the 1 Jun 2026 transcript and not in the release | Card source line | transcript named |
| 8 | 4 | Source line: $193.0M and the $28.4M loss tied to a Form 8-K of 1 Jun 2026 | 10-K of 15 Jun 2026: revenue 192,970 and net loss (28,369), thousands; the saved 8-K copy holds neither | Card source line and ledger label (c249) | "Form 10-K, 15 Jun 2026" |
| 9 | 4 | Source line: $540.2M with no document that could hold it | 10-Q of 2 Dec 2026: revenue $540,189 thousand | Card source line | 10-Q of 2 Dec 2026 named |

## Left to put right (not in the script; no frozen file needs a change)
- `brief.md` line 13 and `outline.md` lines 114 and 154 still say Brennan is "not a founder". The prospectus lists him as one (row c260, which forbids that sentence). Owner: story-editor.
