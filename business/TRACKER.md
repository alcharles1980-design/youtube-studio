# Business tracker

## Monthly
| Month | Videos (Shorts / long) | Views | Subs | AdSense $ | Other $ | Spend $ | Net $ |
|---|---|---|---|---|---|---|---|
| 2026-12 | 0 / 0 (pilot final, not uploaded) | 0 | 0 | 0 | 0 | 3.00 logged in sessions/costs.csv by 13 Dec (tests 1.03; pilot voice 1.97) + about 0.40 unlogged before 12 Dec | -3.40 |

## Milestones
- [ ] Channel created (`channel/LAUNCH.md`) · [ ] 1,000 subs + **8,000** public watch hours in 365 days → YouTube Partner Program (the bar from 1 Feb 2027; 4,000 hours only for an application made before that date; `channel/POLICY.md` re-check of 13 Dec 2026)
- [ ] API audit passed (no longer needed for public uploads since 2 Nov 2026; kept for a higher quota) · [ ] first $100 month · [ ] break-even month

## Spend so far (also in sessions/costs.csv)
- 2026-12-10: Wan 2.2 test on Hugging Face A100, $0.74 · 2026-12-10: Seedance 2 Fast test on Kie.ai, $0.29

## Where the numbers come from (13 Dec 2026)
- Per video, at 48 hours, 7 days and 28 days: `python3 scripts/scoreboard.py add ...` -> `business/scoreboard.csv`.
- The channel (subscribers, watch hours in 365 days): `python3 scripts/scoreboard.py channel ...` -> `business/channel_snapshots.csv`.
- `python3 scripts/scoreboard.py report`: progress to the Partner Programme, each video against the others, and what to do about it (`channel/GROWTH.md` section 5). Fill the monthly row above from it.
