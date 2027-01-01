# 26 source-researcher -> art-director (2026-12-31)
1. **Done:** all 259 of 259 screens of draft 9 audited against the saved source of each row: `audits/2026-12-31_screen_audit_draft9.md` (155 PASS, 104 FAIL). `claims.yaml`: screen use recorded as `used_in: scene <id>`; 3 rows added (c316 inference, c317 enterprise value, c318 valuation multiple), sources saved and stamped. script.md and visuals not touched.
2. **Checks run:** `card_sources.py`: 8 FAIL before, 0 now; `precheck.py --stage script`: "PASS: 0 FAIL of 6 checks"; `quote_ground.py` 0 FAIL. The new headlines, screen words, source lines and rows below were put into a throwaway copy: card_sources 0 FAIL, quote_ground 0 FAIL, scene_facts 0 FAIL, card_sweep 0 FAIL. The graphic labels were not tried there.
3. **Open doubts:** (a) long source lines (c1d, c6h, c7hb) were not measured on a page. (b) c317 and c318 are reference glossaries, marked secondary; c316 has no date on its page, so it carries the day read. (c) "UBS analyst": the transcript names him, Timothy Arcuri; naming him is optional.
4. **For the next stage:** make every change in the table, then the fact review of the screens. Claims blob changed, so the last fact review is stale for the ledger too.
5. **Definition of done met:** yes for the audit; the screens pass only after the changes below.
6. **Suggestion:** NEW: join_scenes should build each scene's source line from its pictures' `rows` (most of these FAILs are lines copied from a neighbouring scene when long scenes were split).

## Every change (ROWS = the picture's `rows` field)
| Screen | What | Old | New |
|---|---|---|---|
| mv_p01_02 (h02.2) | SOURCE LINE | Facts: Nvidia Form 10-K, 25 Feb 2026. | Facts: Nvidia Form 10-K, 25 Feb 2026; NIST glossary. |
| mv_p02_03 (h03.3) | TEXT | The announcement gives no reason | The announcement: no reason for the cash |
| mv_p02_03 (h03.3) | SOURCE LINE | Facts: joint release, 31 Mar 2026. | Facts: joint release, 31 Mar 2026; Nvidia Form 10-K, 25 Feb 2026. |
| mv_p03_03 (h05b.1) | HEADLINE | A neutral supplier, he says | His phrase: the Switzerland |
| mv_p03_03 (h05b.1) | TEXT | "We are the Switzerland of the industry, and we work with everybody." | "In many ways, we are the Switzerland of the industry, and we work with everybody." |
| mv_p04_02 (pr1.2) | GRAPHIC | of sales, three months to 31 October 2026 | figure: About $3.16bn |
| mv_p04_04 (pr2.2) | SOURCE LINE | Facts: Marvell Form 10-Q, 1 Dec 2026. | Facts: Marvell Form 10-Q, 1 Dec 2026; Nvidia release, 11 Mar 2019. |
| mv_p05_01 (pr3.1) | HEADLINE | Not mainly the AI chips | Not mainly AI chips, he says |
| mv_p05_01 (pr3.1) | ROWS | none | c180 |
| mv_p05_02 (pr3.2) | SOURCE LINE | none | Facts: Marvell's keynote video, 2 Jun 2026. |
| mv_p05_04 (pr3b.2) | SOURCE LINE | none | Facts: Marvell's keynote video, 2 Jun 2026; NIST glossary. |
| mv_p06_03 (pr4.3) | SOURCE LINE | none | Facts: Marvell, Remembering Sehat Sutardja, 18 Sep 2024. |
| mv_p06_03 (pr4.3) | ROWS | none | c94 |
| mv_p07_02 (c1a.2) | SOURCE LINE | Facts: Marvell, Remembering Sehat Sutardja, 18 Sep 2024. | Facts: Marvell, Remembering Sehat Sutardja, 18 Sep 2024; IEEE Spectrum, 29 Oct 2010. |
| mv_p09_01 (c1d.1) | ROWS | none | c269 |
| mv_p09_02 (c1d.2) | ROWS | none | c112 |
| mv_p09_04 (c1d.4) | SOURCE LINE | Facts: US District Court, W.D. Pennsylvania, judgment of 7 May 2014; Marvell Form 8-K, 17 Feb 2016. | Facts: US District Court judgments, 14 Jan 2013 (jury verdict, 26 Dec 2012) and 7 May 2014; Marvell 8-K, 17 Feb 2016; 10-K, 28 Mar 2017. |
| mv_p10_01 (c1f.1) | HEADLINE | The sales inquiry ends | The inquiry into some sales ends |
| mv_p10_02 (c1f.2) | TEXT | The question: how sales were recorded | The question: how some sales were recorded |
| mv_p10_03 (c1fb.1) | TEXT | "Identified no fraudulent activity" | "identified no fraudulent activity" |
| mv_p10_05 (c1fb.3) | TEXT | "Significant pressure on sales and finance personnel to meet revenue targets" | "significant pressure on sales and finance personnel to meet revenue targets" |
| mv_p10_06 (c1g.1) | GRAPHIC | paid to settle the SEC charge, September 2019 | label: penalty Marvell agreed to pay the SEC, September 2019 |
| mv_p11_01 (c1h.1) | HEADLINE | Both founders are out | Two founders lose their jobs |
| mv_p15_01 (c2e.1) | ROWS | none | c136 c137 |
| mv_p16_01 (c2f.1) | HEADLINE | About 900 jobs cut | A plan to cut about 900 jobs |
| mv_p16_01 (c2f.1) | ROWS | c143 | c143 c125 |
| mv_p16_02 (c2f.2) | GRAPHIC | jobs announced, roughly one in six (our sum) | figure: About 900 jobs; label: in the plan, roughly one in six of January 2016 staff (our sum) |
| mv_p16_02 (c2f.2) | SOURCE LINE | Facts: Marvell Form 8-K, 2 Nov 2016; Form 10-K, 28 Mar 2019; our sum. | Facts: Marvell Forms 8-K, 20 Jun and 2 Nov 2016; Form 10-K, 28 Mar 2019; our sum. |
| mv_p17_01 (c3a.1) | ROWS | none | c138 |
| mv_p17_02 (c3a.2) | TEXT | December 2016: a slide with 4 names | December 2016, he says: 4 names on a slide |
| mv_p17_04 (c3a.4) | TEXT | Marvell went on to buy 3 | Marvell went on to buy 3, he says |
| mv_p18_02 (c3b.2) | GRAPHIC | for Cavium, announced November 2017 | figure: About $6bn |
| mv_p18_04 (c3c.2) | SOURCE LINE | Facts: A Bit Personal podcast, 20 Feb 2026. | Facts: A Bit Personal podcast, 20 Feb 2026; BDC glossary, 17 Sep 2024. |
| mv_p18_04 (c3c.2) | ROWS | c145 | c145 c317 |
| mv_p19_02 (c3d.2) | SOURCE LINE | Facts: Marvell Form 10-K, 28 Mar 2019; Form 8-K, 29 Oct 2020; keynote, 2 Jun 2026. | Facts: Marvell Form 10-K, 28 Mar 2019; Marvell's keynote video, 2 Jun 2026. |
| mv_p19_03 (c3db.1) | ROWS | c149 c298 | c149 |
| mv_p19_04 (c3db.2) | TEXT | Parts that carry data as light | Parts that help carry data as light |
| mv_p19_04 (c3db.2) | SOURCE LINE | Facts: Marvell Form 10-K, 28 Mar 2019; Form 8-K, 29 Oct 2020; keynote, 2 Jun 2026. | Facts: joint release (Form 8-K), 29 Oct 2020. |
| mv_p19_05 (c3e.1) | ROWS | c150 c298 | c150 c149 |
| mv_p20_01 (c3f.1) | TEXT | "Both worked out as homerun combinations for us" | "both worked out as homerun combinations for us" |
| mv_p20_02 (c3g.1) | ROWS | none | c158 c159 c160 c161 c162 |
| mv_p20_03 (c3g.2) | SOURCE LINE | Facts: Marvell Forms 10-K, 2023 to 2026; our sum. | Facts: Marvell Forms 10-K, 9 Mar 2023, 13 Mar 2024, 12 Mar 2025 and 11 Mar 2026; our sum. |
| mv_p20_03 (c3g.2) | ROWS | none | c163 |
| mv_p20_05 (c3gb.2) | GRAPHIC | of net losses over five years (our sum) | figure: About $2.68bn |
| mv_p20_05 (c3gb.2) | SOURCE LINE | Facts: Marvell Forms 10-K, 2023 to 2026; our sum. | Facts: Marvell Forms 10-K, 9 Mar 2023, 13 Mar 2024, 12 Mar 2025 and 11 Mar 2026; our sum. |
| mv_p21_02 (c3i.2) | TEXT | Partly bought: Cavium brought $487.1m | Partly bought: Cavium, $487.1m by Feb 2019 |
| mv_p21_02 (c3i.2) | SOURCE LINE | Facts: Marvell Forms 10-K, 28 Mar 2017 and 11 Mar 2026; our sum. | Facts: Marvell Forms 10-K, 28 Mar 2017, 28 Mar 2019 and 11 Mar 2026; our sum. |
| mv_p21_03 (c3ib.1) | GRAPHIC | net profit, year to January 2026 | figure: About $2.67bn |
| mv_p21_04 (c3ib.2) | SOURCE LINE | Facts: Marvell Forms 10-K, 28 Mar 2017 and 11 Mar 2026; our sum. | Facts: Marvell Form 10-K, 11 Mar 2026. |
| mv_p21_05 (c3j.1) | ROWS | none | c141 |
| mv_p21_06 (c3j.2) | ROWS | none | c163 c164 c165 |
| mv_p21_07 (c3j.3) | SOURCE LINE | none | Facts: Marvell Forms 10-K, 28 Mar 2017 and 11 Mar 2026; Form 8-K, 31 Mar 2026; our view. |
| mv_p22_03 (c4a.3) | TEXT | Cloud giants would build their own | Cloud giants would build their own, he says |
| mv_p22_03 (c4a.3) | SOURCE LINE | Facts: A Bit Personal podcast, 20 Feb 2026; Marvell Form 10-K, 11 Mar 2026. | Facts: A Bit Personal podcast, 20 Feb 2026. |
| mv_p22_05 (c4ab.2) | SOURCE LINE | Facts: A Bit Personal podcast, 20 Feb 2026; Marvell Form 10-K, 11 Mar 2026. | Facts: A Bit Personal podcast, 20 Feb 2026; Marvell Forms 10-K, 23 Mar 2020 and 11 Mar 2026. |
| mv_p22_05 (c4ab.2) | ROWS | c305 c301 | c305 |
| mv_p23_01 (c4b.1) | HEADLINE | Amazon signs for five years | A five-year deal with Amazon |
| mv_p23_01 (c4b.1) | GRAPHIC | Five-year agreement with AWS, custom AI products  | timeline label: Announced: five-year agreement with AWS, custom AI products |
| mv_p23_01 (c4b.1) | ROWS | c83 c81 | c83 |
| mv_p23_03 (c4c.2) | SOURCE LINE | Facts: Tom's Hardware, April 2026. | Facts: Tom's Hardware, 2 Apr 2026. |
| mv_p23_04 (c4cb.1) | TEXT | "To reduce their dependence on Nvidia GPUs" | "to reduce their dependence on Nvidia GPUs" |
| mv_p23_04 (c4cb.1) | SMALL LINE | GPUs: Nvidia’s main AI chips | small line: GPUs: the AI chips Nvidia sells |
| mv_p23_04 (c4cb.1) | SOURCE LINE | Facts: Tom's Hardware, April 2026. | Facts: Tom's Hardware, 2 Apr 2026; Nvidia Form 10-K, 25 Feb 2026. |
| mv_p23_05 (c4d.1) | TEXT | On that reading: $2bn to a rival’s helper | On that reading: $2bn to its buyers' helper |
| mv_p23_05 (c4d.1) | ROWS | c02 | c02 c27 |
| mv_p23_06 (c4d.2) | TEXT | It helps Nvidia’s buyers buy less | On that view, it helps buyers buy less |
| mv_p23_06 (c4d.2) | SOURCE LINE | Facts: Marvell Form 8-K, 31 Mar 2026; Tom's Hardware, April 2026. | Facts: Marvell Form 8-K, 31 Mar 2026; Tom's Hardware, 2 Apr 2026. |
| mv_p24_04 (c4f.1) | TEXT | Not a loan: no money back | Not a loan: no right to the money back |
| mv_p25_06 (c4h.3) | TEXT | They will also send data by light | They will also work on data by light |
| mv_p25_06 (c4h.3) | SOURCE LINE | Facts: joint release, 31 Mar 2026; proxy statement, 13 May 2026. | Facts: joint release, 31 Mar 2026. |
| mv_p25_07 (c4hb.1) | HEADLINE | What the board said, and did not | What the papers say, and do not |
| mv_p25_07 (c4hb.1) | TEXT | "Personally working" on it, his board says | "personally working" on it, his board says |
| mv_p25_08 (c4hb.2) | TEXT | Still no reason given for the cash | The release gives no reason for the cash |
| mv_p26_03 (c4ib.1) | TEXT | "Is an expansion of our ecosystem" | "is an expansion of our ecosystem" |
| mv_p26_05 (c4ib.3) | TEXT | With Marvell: made to customers’ needs | With Marvell: chips made to buyers' needs |
| mv_p26_05 (c4ib.3) | SOURCE LINE | Facts: CNBC, 31 Mar 2026. | Facts: CNBC, 31 Mar 2026; joint release, 31 Mar 2026. |
| mv_p26_08 (c4jb.1) | TEXT | "An infusion of capital" | "an infusion of capital" |
| mv_p26_09 (c4jb.2) | ROWS | c273 | c02 c273 |
| mv_p27_02 (c4k.2) | SOURCE LINE | Facts: Marvell's keynote video, 2 Jun 2026; Marvell Form 8-K, 31 Mar 2026. | Facts: Marvell's keynote video, 2 Jun 2026. |
| mv_p27_05 (c4kb.3) | TEXT | Not about the $2bn, but it fits | Our reading: not about the $2bn, but it fits |
| mv_p27_05 (c4kb.3) | SOURCE LINE | Facts: Marvell's keynote video, 2 Jun 2026; Marvell Form 8-K, 31 Mar 2026. | Facts: Marvell's keynote video, 2 Jun 2026; CNBC, 31 Mar 2026; Marvell Form 8-K, 31 Mar 2026; our reading. |
| mv_p27_05 (c4kb.3) | ROWS | c16 c02 | c16 c274 c02 |
| mv_p28_03 (c5a.3) | SOURCE LINE | Facts: Marvell Form 8-K, 19 Aug 2026. | Facts: Marvell Forms 8-K, 31 Mar and 19 Aug 2026. |
| mv_p28_05 (c5b.2) | TEXT | Broadcom: to develop and supply the TPU | Broadcom: to develop and supply future TPUs |
| mv_p28_07 (c5bb.2) | ROWS | c61 | c61 c316 |
| mv_p28_08 (c5bb.3) | SOURCE LINE | Facts: Broadcom Form 8-K, 6 Apr 2026; Marvell Form 8-K, 19 Aug 2026. | Facts: Marvell Form 8-K, 19 Aug 2026; Nvidia glossary, read 31 Dec 2026. |
| mv_p28_10 (c5c.2) | TEXT | All four of the biggest US cloud firms | All four big US cloud firms, Murphy says |
| mv_p29_01 (c5d.1) | HEADLINE | A warrant for 59 million shares | A warrant: up to 59 million shares |
| mv_p29_02 (c5d.2) | GRAPHIC | Up to 59m Marvell shares, at a fixed price | figure: Up to about 59m |
| mv_p29_09 (c5f.3) | SOURCE LINE | Facts: Marvell Form 8-K, 19 Aug 2026; Forms 10-K, 11 Mar 2026; our sums. | Facts: Marvell Form 8-K, 19 Aug 2026; our sum. |
| mv_p29_10 (c5fb.1) | HEADLINE | More each year than all its sales | A year of that beats all its sales |
| mv_p29_11 (c5fb.2) | GRAPHIC | $18bn Needed a year (our sum); $8.19bn All Marvell's sales, year to Jan 2026 | bar 1: About $18bn |
| mv_p29_11 (c5fb.2) | SOURCE LINE | Facts: Marvell Form 8-K, 19 Aug 2026; Forms 10-K, 11 Mar 2026; our sums. | Facts: Marvell Form 8-K, 19 Aug 2026; Form 10-K, 11 Mar 2026; our sums. |
| mv_p30_06 (c5h.3) | SOURCE LINE | Facts: Marvell joint prospectus, 22 Dec 2026; our sum. | Facts: joint prospectus, 22 Dec 2026; Marvell Form 8-K, 19 Aug 2026; Form 10-Q, 1 Dec 2026; our view. |
| mv_p30_06 (c5h.3) | ROWS | c75 | c71 c75 |
| mv_p30_07 (c5i.1) | HEADLINE | What the accounts say it’s worth | What the accounts valued it at |
| mv_p30_07 (c5i.1) | TEXT | Booked at $8.1bn on the day | Valued at $8.1bn on the day |
| mv_p30_07 (c5i.1) | ROWS | c70 | c70 c63 c64 |
| mv_p30_08 (c5i.2) | SOURCE LINE | Facts: Marvell Form 10-Q, 1 Dec 2026. | Facts: Marvell Form 10-Q, 1 Dec 2026; Form 8-K, 19 Aug 2026. |
| mv_p31_03 (c6a.3) | SOURCE LINE | Facts: joint prospectus, 22 Dec 2026. | Facts: joint prospectus, 22 Dec 2026; Lumentum Form 8-K, 2 Mar 2026. |
| mv_p31_03 (c6a.3) | ROWS | c312 | c39 |
| mv_p31_05 (c6ab.2) | SOURCE LINE | Facts: joint prospectus, 22 Dec 2026. | Facts: Marvell Form 10-Q, 1 Dec 2026. |
| mv_p31_06 (c6b.1) | HEADLINE | AI is moving to light | His case: AI is moving to light |
| mv_p31_07 (c6b.2) | SOURCE LINE | Facts: joint prospectus, 22 Dec 2026; Marvell release, 2 Nov 2026; Form 8-K, 20 Nov 2017. | Facts: Marvell release, 2 Nov 2026; Lumentum Form 8-K, 2 Mar 2026. |
| mv_p31_07 (c6b.2) | ROWS | c312 | c39 |
| mv_p31_08 (c6bb.1) | HEADLINE | A third of the company | About a third of the company |
| mv_p31_08 (c6bb.1) | GRAPHIC | 33% of the joined company to Lumentum's owners, if it closes | ring: About 33% |
| mv_p31_09 (c6bb.2) | GRAPHIC | 25% Cavium, 2017; 33% Lumentum, 2026 | bar 1 label: Cavium, 2017 (expected); bars: About 25%, About 33% |
| mv_p31_09 (c6bb.2) | SOURCE LINE | Facts: joint prospectus, 22 Dec 2026; Marvell release, 2 Nov 2026; Form 8-K, 20 Nov 2017. | Facts: joint prospectus, 22 Dec 2026; Marvell and Cavium joint release (Form 8-K), 20 Nov 2017. |
| mv_p32_03 (c6c.3) | GRAPHIC | price tag at 20 November share prices, estimated | figure: About $52bn |
| mv_p32_03 (c6c.3) | ROWS | c196 c195 | c196 |
| mv_p32_04 (c6d.1) | ROWS | c203 | c203 c194 |
| mv_p32_06 (c6d.3) | SOURCE LINE | Facts: UBS conference transcript, 2 Dec 2026. | Facts: UBS conference transcript, 2 Dec 2026; Marvell Form 10-Q, 1 Dec 2026. |
| mv_p32_07 (c6e.1) | HEADLINE | Why now? | Down more than the market, he said |
| mv_p32_08 (c6e.2) | ROWS | c258 | c258 c318 |
| mv_p32_09 (c6e.3) | SOURCE LINE | Facts: UBS conference transcript, 2 Dec 2026; joint prospectus, 22 Dec 2026; our sum. | Facts: UBS conference transcript, 2 Dec 2026; CFA Institute, price multiples. |
| mv_p32_12 (c6eb.3) | ROWS | c32 c199 | c32 c197 c199 |
| mv_p33_01 (c6f.1) | ROWS | c37 | c42 c283 |
| mv_p33_02 (c6f.2) | SOURCE LINE | Facts: Lumentum Form 8-K, 2 Mar 2026; Nvidia Form 10-K, 25 Feb 2026. | Facts: Lumentum Form 8-K, 2 Mar 2026; Marvell Form 8-K, 31 Mar 2026; joint prospectus, 22 Dec 2026. |
| mv_p33_06 (c6h.1) | HEADLINE | “There’s mutual investment” | Nvidia paid two on its own list |
| mv_p33_06 (c6h.1) | ROWS | c37 c01 | c01 c37 c23 |
| mv_p33_07 (c6h.2) | SOURCE LINE | Facts: UBS conference transcript, 2 Dec 2026; Lumentum Form 8-K, 2 Mar 2026. | Facts: Nvidia Form 10-K, 25 Feb 2026; Lumentum Form 8-K, 2 Mar 2026; Marvell Form 8-K, 31 Mar 2026; Form 10-Q, 1 Dec 2026. |
| mv_p33_09 (c6hb.2) | SOURCE LINE | Facts: UBS conference transcript, 2 Dec 2026; Lumentum Form 8-K, 2 Mar 2026. | Facts: UBS conference transcript, 2 Dec 2026. |
| mv_p35_01 (c6j.1) | TEXT | No filing adds them, so we did | No filing we read adds them, so we did |
| mv_p35_03 (c6j.3) | GRAPHIC | from Nvidia's Lumentum stake, if converted (our sum) | figure: About 12.9m shares |
| mv_p35_03 (c6j.3) | SOURCE LINE | Facts: Marvell Form 8-K, 31 Mar 2026; Lumentum Form 8-K, 2 Mar 2026; our sum. | Facts: Lumentum Form 8-K, 2 Mar 2026; joint prospectus, 22 Dec 2026; our sum. |
| mv_p35_04 (c6jb.1) | SOURCE LINE | Facts: Marvell Form 8-K, 31 Mar 2026; Lumentum Form 8-K, 2 Mar 2026; our sum. | Facts: Marvell Form 8-K, 31 Mar 2026; Lumentum Form 8-K, 2 Mar 2026; joint prospectus, 22 Dec 2026; our sum. |
| mv_p35_06 (c6k.2) | GRAPHIC | Marvell shares, at most (our sum) | figure: About 34.7m shares |
| mv_p35_07 (c6k.3) | SOURCE LINE | Facts: joint prospectus, 22 Dec 2026; our sum. | Facts: joint prospectus, 22 Dec 2026; Marvell Form 8-K, 31 Mar 2026; Lumentum Form 8-K, 2 Mar 2026; our sums. |
| mv_p35_08 (c6kb.1) | TEXT | About 2.6% of the joined company | About 2.6% of the joined firm's shares |
| mv_p35_08 (c6kb.1) | GRAPHIC | 2.6% of the joined company (our sum) | ring label: of the joined company's ordinary shares (our sum) |
| mv_p35_09 (c6kb.2) | SOURCE LINE | Facts: joint prospectus, 22 Dec 2026; our sum. | Facts: joint prospectus, 22 Dec 2026; Marvell Form 8-K, 31 Mar 2026; Lumentum Form 8-K, 2 Mar 2026; our sum. |
| mv_p36_02 (c7a.2) | SOURCE LINE | Facts: Marvell results and earnings call, 1 Dec 2026; our sum. | Facts: Marvell results release (Form 8-K), 1 Dec 2026. |
| mv_p36_03 (c7ab.1) | HEADLINE | A much bigger forecast | A raised forecast |
| mv_p36_05 (c7ab.3) | SOURCE LINE | Facts: Marvell results and earnings call, 1 Dec 2026; our sum. | Facts: Marvell earnings call, 1 Dec 2026; Form 10-K, 11 Mar 2026; our sum. |
| mv_p37_02 (c7b.2) | SOURCE LINE | Facts: Marvell Form 10-Q, 1 Dec 2026; our sum. | Facts: Marvell Form 10-Q, 1 Dec 2026. |
| mv_p37_03 (c7bb.1) | GRAPHIC | 46% of sales: one distributor, not named | label: of sales, Aug to Oct 2026: one distributor, not named |
| mv_p37_04 (c7bb.2) | GRAPHIC | 68% from those two names (our sum) | label: from those two names, Aug to Oct 2026 (our sum) |
| mv_p37_06 (c7c.2) | TEXT | Orders can be cancelled at short notice | Many orders can be cancelled at short notice |
| mv_p39_01 (c7e.1) | ROWS | c02 | c02 c23 |
| mv_p39_03 (c7e.3) | SOURCE LINE | Facts: CNBC, 31 Mar 2026; joint release and Marvell Form 8-K, 31 Mar 2026. | Facts: CNBC, 31 Mar 2026; Marvell Form 8-K, 31 Mar 2026; Nvidia Form 10-K, 25 Feb 2026. |
| mv_p39_06 (c7eb.3) | SOURCE LINE | Facts: CNBC, 31 Mar 2026; joint release and Marvell Form 8-K, 31 Mar 2026. | Facts: Tom's Hardware, 2 Apr 2026; our reading. |
| mv_p39_08 (c7ec.2) | SOURCE LINE | Facts: CNBC, 31 Mar 2026; joint release and Marvell Form 8-K, 31 Mar 2026. | Facts: joint release, 31 Mar 2026; Marvell's keynote video, 2 Jun 2026; our reading. |
| mv_p40_03 (c7f.3) | TEXT | And bought into a laser maker in March | Nvidia bought into a laser maker in March |
| mv_p40_03 (c7f.3) | SOURCE LINE | Facts: CNBC, 31 Mar 2026; joint release, 31 Mar 2026; Lumentum Form 8-K, 2 Mar 2026. | Facts: joint release, 31 Mar 2026; Lumentum Form 8-K, 2 Mar 2026. |
| mv_p40_03 (c7f.3) | ROWS | c37 c01 | c37 c39 |
| mv_p40_05 (c7fb.2) | TEXT | "A fantastic investment for us" | "a fantastic investment for us" |
| mv_p40_06 (c7fb.3) | SOURCE LINE | Facts: CNBC, 31 Mar 2026; joint release, 31 Mar 2026; Lumentum Form 8-K, 2 Mar 2026. | Facts: CNBC, 31 Mar 2026; our reading. |
| mv_p40_06 (c7fb.3) | ROWS | c27 | c276 c28 |
| mv_p41_02 (c7g.2) | TEXT | Big win at the start: a toy | Big win at the start, he says: a toy |
| mv_p41_02 (c7g.2) | SOURCE LINE | Facts: Marvell's keynote video, 2 Jun 2026; Forms 8-K, 2 Dec 2024 and 19 Aug 2026. | Facts: Marvell's keynote video, 2 Jun 2026. |
| mv_p41_05 (c7h.1) | ROWS | none | c01 |
| mv_p41_06 (c7h.2) | SOURCE LINE | Facts: Marvell Forms 8-K, 2017 to 2026; Form 10-Q, 1 Dec 2026. | Facts: Marvell Forms 8-K, 2 Dec 2024, 31 Mar and 19 Aug 2026; Form 10-Q, 1 Dec 2026; our view. |
| mv_p41_07 (c7hb.1) | TEXT | Cavium's and Inphi's owners: paid in shares | Cavium, Inphi owners: partly paid in shares |
| mv_p41_07 (c7hb.1) | ROWS | c261 c298 | c261 c149 |
| mv_p41_09 (c7hb.3) | SOURCE LINE | Facts: Marvell Forms 8-K, 2017 to 2026; Form 10-Q, 1 Dec 2026. | Facts: Marvell Forms 8-K, 20 Nov 2017, 29 Oct 2020, 2 Dec 2024, 31 Mar and 19 Aug 2026; Nvidia Form 10-K, 25 Feb 2026. |
| mv_p41_09 (c7hb.3) | ROWS | c01 | c01 c23 |
| mv_p42_01 (cz1.1) | TEXT | Two moments will tell us more | Two moments should tell us more |
| mv_p42_02 (cz1.2) | SOURCE LINE | Facts: joint prospectus, 22 Dec 2026; Marvell investor calendar, read 30 Dec 2026. | Facts: joint prospectus, 22 Dec 2026. |
| mv_p42_04 (cz1b.2) | SOURCE LINE | Facts: joint prospectus, 22 Dec 2026; Marvell investor calendar, read 30 Dec 2026. | Facts: Marvell investor calendar, read 30 Dec 2026; Form 10-Q, 1 Dec 2026. |
| mv_p43_01 (cz2.1) | ROWS | c60 | c01 c60 |
| mv_p43_02 (cz2.2) | SOURCE LINE | Facts: Marvell Forms 8-K, 2 Dec 2024, 31 Mar and 19 Aug 2026; Marvell's keynote video, 2 Jun 2026. | Facts: Marvell Forms 8-K, 31 Mar and 19 Aug 2026; Marvell's keynote video, 2 Jun 2026. |
| mv_p43_02 (cz2.2) | ROWS | c60 | c01 c60 |
| mv_p43_04 (cz2b.2) | SOURCE LINE | Facts: Marvell Forms 8-K, 2 Dec 2024, 31 Mar and 19 Aug 2026; Marvell's keynote video, 2 Jun 2026. | Facts: Marvell Form 8-K, 31 Mar 2026; Nvidia Form 10-K, 25 Feb 2026. |
| mv_p43_06 (cz2c.2) | SOURCE LINE | Facts: Marvell Forms 8-K, 2 Dec 2024, 31 Mar and 19 Aug 2026; Marvell's keynote video, 2 Jun 2026. | Facts: Marvell's keynote video, 2 Jun 2026. |
