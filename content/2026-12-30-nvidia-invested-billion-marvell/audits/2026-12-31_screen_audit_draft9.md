# Screen audit, draft 9: every screen's words against the saved source of its row (source-researcher)
Read: visuals/SCENES.yaml at f0bf7e61, claims.yaml, research/sources/. Each screen's words were set beside its row and the row's saved source. This is the researcher's own audit, not the fact review.
How to read it: a headline fault is charged to the scene's FIRST screen; a source-line fault to its LAST screen, because that is where the line is drawn; "rows" are the rows the screen should carry. A quotation may open with a capital when it starts a clause; a fragment from mid-sentence keeps the source's small letter.

## Opening (p0 to p6)
- mv_p00_01 (h00.1) PASS "$2 billion, in cash" | c02 marvell-2026-03-31-8k-nvidia-preferred.txt
- mv_p00_02 (h00.2) PASS "A stake in Marvell, 31 March 2026" | c01 marvell-2026-03-31-8k-nvidia-preferred.txt
- mv_p00_03 (h01.1) PASS "About a quarter: our sum" | c02 marvell-2026-03-31-8k-nvidia-preferred.txt; c140 marvell-2026-03-11-10k.txt; c290 our sum: c02 / c140 * 100
- mv_p01_01 (h02.1) PASS "Nvidia annual report, 25 February 2026" | c23 nvidia-2026-02-25-10k-excerpt.txt
- mv_p01_02 (h02.2) FAIL "Networking: gear that links computers" | SOURCE LINE: "Facts: Nvidia Form 10-K, 25 Feb 2026." -> Facts: Nvidia Form 10-K, 25 Feb 2026; NIST glossary. (the plain words on networking rest on c272 (NIST)) | rows c272 nist-glossary-network-excerpt.txt
- mv_p02_01 (h03.1) PASS "Why pay a competitor?" | a question or our own words: no fact of its own
- mv_p02_02 (h03.2) PASS "A company its own report calls a competitor" | c23 nvidia-2026-02-25-10k-excerpt.txt
- mv_p02_03 (h03.3) FAIL "The announcement gives no reason" | TEXT: "The announcement gives no reason" -> The announcement: no reason for the cash (it gives reasons for the partnership; only the cash has none (c11)) | SOURCE LINE: "Facts: joint release, 31 Mar 2026." -> Facts: joint release, 31 Mar 2026; Nvidia Form 10-K, 25 Feb 2026. (screen 2 (its own report) is Nvidia's 10-K, c23) | rows c11 nvidia-2026-03-31-press-release-marvell.txt
- mv_p02_04 (h04.1) PASS "Jensen Huang, who runs Nvidia" | a question or our own words: no fact of its own
- mv_p02_05 (h04.2) PASS "Asked on CNBC, 31 March 2026" | c273 cnbc-2026-03-31-huang-murphy-interview-captions-excerpt.txt
- mv_p02_06 (h04.3) PASS "His answer, set against the filings" | a question or our own words: no fact of its own
- mv_p02_07 (h04.4) PASS "The man who runs Marvell" | a question or our own words: no fact of its own
- mv_p03_01 (h05.1) PASS "Matt Murphy, chief executive, Marvell" | c286 recordings-heard-2026-12-30-keynote-and-cnbc.txt
- mv_p03_02 (h05.2) PASS "2 June 2026, on a stage in Taipei" | c286 recordings-heard-2026-12-30-keynote-and-cnbc.txt
- mv_p03_03 (h05b.1) FAIL "We are the Switzerland of the industry, and we work with everybody." | HEADLINE: "A neutral supplier, he says" -> His phrase: the Switzerland ("neutral" is our word, not his; "he says" gave it to him) | TEXT: ""We are the Switzerland of the industry, and we work with everybody."" -> "In many ways, we are the Switzerland of the industry, and we work with everybody." (his hedge "in many ways" was cut and the W made a new sentence (c286)) | rows c286 recordings-heard-2026-12-30-keynote-and-cnbc.txt
- mv_p03_04 (h05b.2) PASS "How neutral can Marvell be now?" | a question or our own words: no fact of its own
- mv_p04_01 (pr1.1) PASS "Marvell designs chips, others make them" | c182 marvell-2026-03-11-10k.txt
- mv_p04_02 (pr1.2) FAIL "$3.16bn of sales, Aug to Oct 2026" | GRAPHIC: "of sales, three months to 31 October 2026" -> figure: About $3.16bn (the exact figure is $3.155bn (c170)) | rows c170 marvell-2026-12-01-8k-results.txt
- mv_p04_03 (pr2.1) PASS "$84 of every $100: data centres" | c175 marvell-2026-12-01-10q.txt
- mv_p04_04 (pr2.2) FAIL "Data centres: huge halls of computers" | SOURCE LINE: "Facts: Marvell Form 10-Q, 1 Dec 2026." -> Facts: Marvell Form 10-Q, 1 Dec 2026; Nvidia release, 11 Mar 2019. (the plain words on data centres rest on c280) | rows c280 nvidia-2019-03-11-release-datacenter-excerpt.txt
- mv_p05_01 (pr3.1) FAIL "You might guess AI chips" | HEADLINE: "Not mainly the AI chips" -> Not mainly AI chips, he says (it is Murphy's account; the headline stated it as fact) | rows c180 marvell-2026-06-02-computex-keynote-captions-excerpt.txt [rows: none -> c180]
- mv_p05_02 (pr3.2) FAIL "Data centre business, by Murphy" | SOURCE LINE: "none" -> Facts: Marvell's keynote video, 2 Jun 2026. (no source line; c180) | rows c180 marvell-2026-06-02-computex-keynote-captions-excerpt.txt
- mv_p05_03 (pr3b.1) PASS "The vast majority of our revenue actually comes from connectivity" | c180 marvell-2026-06-02-computex-keynote-captions-excerpt.txt
- mv_p05_04 (pr3b.2) FAIL "Connectivity: parts that carry data" | SOURCE LINE: "none" -> Facts: Marvell's keynote video, 2 Jun 2026; NIST glossary. (no source line; c180 and c272) | rows c272 nist-glossary-network-excerpt.txt
- mv_p06_01 (pr4.1) PASS "What did Murphy bet on?" | a question or our own words: no fact of its own
- mv_p06_02 (pr4.2) PASS "And what did he hand over?" | a question or our own words: no fact of its own
- mv_p06_03 (pr4.3) FAIL "It began at a kitchen table" | SOURCE LINE: "none" -> Facts: Marvell, Remembering Sehat Sutardja, 18 Sep 2024. (no source line and no row; the kitchen table is c94) | rows c94 marvell-2024-09-remembering-sutardja-excerpt.txt [rows: none -> c94]
Result: 27 screens, 18 PASS, 9 FAIL.

## Chapter 1 (p7 to p11)
- mv_p07_01 (c1a.1) PASS "Sehat Sutardja, born in Indonesia" | c90 ieee-spectrum-2010-10-29-sutardja-excerpt.txt
- mv_p07_02 (c1a.2) FAIL "A certified radio repairer by 13" | SOURCE LINE: "Facts: Marvell, Remembering Sehat Sutardja, 18 Sep 2024." -> Facts: Marvell, Remembering Sehat Sutardja, 18 Sep 2024; IEEE Spectrum, 29 Oct 2010. (born in Indonesia is IEEE Spectrum (c90)) | rows c91 marvell-2024-09-remembering-sutardja-excerpt.txt
- mv_p07_03 (c1b.1) PASS "February 1995" | c93 ieee-spectrum-2010-10-29-sutardja-excerpt.txt; c94 marvell-2024-09-remembering-sutardja-excerpt.txt
- mv_p07_04 (c1b.2) PASS "With Weili Dai and Pantas Sutardja" | c93 ieee-spectrum-2010-10-29-sutardja-excerpt.txt
- mv_p08_01 (c1c.1) PASS "Working chips by Christmas 1995" | c97 ieee-spectrum-2010-10-29-sutardja-excerpt.txt
- mv_p08_02 (c1c.2) PASS "Dai phoned directory information" | c98 ieee-spectrum-2010-10-29-sutardja-excerpt.txt
- mv_p08_03 (c1c.3) PASS "Every disk drive maker she could name" | c98 ieee-spectrum-2010-10-29-sutardja-excerpt.txt
- mv_p08_04 (c1c.4) PASS "First customer: Seagate" | c99 ieee-spectrum-2010-10-29-sutardja-excerpt.txt
- mv_p09_01 (c1d.1) PASS "Sales grew into the billions" | c269 marvell-2017-03-28-10k-excerpt.txt [rows: none -> c269]
- mv_p09_02 (c1d.2) PASS "Early 2016: trouble from two sides" | c112 marvell-2016-02-17-8k-cmu-settlement.txt [rows: none -> c112]
- mv_p09_03 (c1d.3) PASS "A jury had already found against it" | c111 court-2013-01-14-cmu-v-marvell-judgment-on-jury-verdict.txt; c315 court-2014-05-07-cmu-v-marvell-final-judgment.txt
- mv_p09_04 (c1d.4) FAIL "A patent case: Carnegie Mellon University" | SOURCE LINE: "Facts: US District Court, W.D. Pennsylvania, judgment of 7 May 2014; Marvell Form 8-K, 17 Feb 2016." -> Facts: US District Court judgments, 14 Jan 2013 (jury verdict, 26 Dec 2012) and 7 May 2014; Marvell 8-K, 17 Feb 2016; 10-K, 28 Mar 2017. (the jury's verdict is the judgment of 14 Jan 2013 (c111); the sales and the second trouble had no document) | rows c111 court-2013-01-14-cmu-v-marvell-judgment-on-jury-verdict.txt
- mv_p09_05 (c1e.1) PASS "$750m to settle, February 2016" | c112 marvell-2016-02-17-8k-cmu-settlement.txt
- mv_p09_06 (c1e.2) PASS "More than a quarter of a year’s sales" | c306 our sum: c112 / c285 * 100; c112 marvell-2016-02-17-8k-cmu-settlement.txt; c285 marvell-2017-03-28-10k-excerpt.txt; c269 marvell-2017-03-28-10k-excerpt.txt
- mv_p10_01 (c1f.1) FAIL "1 March 2016: board committee reports" | HEADLINE: "The sales inquiry ends" -> The inquiry into some sales ends (it covered some sales, not all (c113, c114)) | rows c113 marvell-2016-03-01-8k-audit-committee.txt
- mv_p10_02 (c1f.2) FAIL "The question: how sales were recorded" | TEXT: "The question: how sales were recorded" -> The question: how some sales were recorded (same) | rows c113 marvell-2016-03-01-8k-audit-committee.txt
- mv_p10_03 (c1fb.1) FAIL "Identified no fraudulent activity" | TEXT: ""Identified no fraudulent activity"" -> "identified no fraudulent activity" (the company's words start mid-sentence) | rows c113 marvell-2016-03-01-8k-audit-committee.txt
- mv_p10_04 (c1fb.2) PASS "But: some sales booked too early" | c114 marvell-2016-03-01-8k-audit-committee.txt
- mv_p10_05 (c1fb.3) FAIL "Significant pressure on sales and finance personnel to meet revenue targets" | TEXT: ""Significant pressure on sales and finance personnel to meet revenue targets"" -> "significant pressure on sales and finance personnel to meet revenue targets" (same) | rows c114 marvell-2016-03-01-8k-audit-committee.txt
- mv_p10_06 (c1g.1) FAIL "2019: $5.5m settlement with the SEC" | GRAPHIC: "paid to settle the SEC charge, September 2019" -> label: penalty Marvell agreed to pay the SEC, September 2019 (the release says it agreed to pay; not that it had paid (c118)) | rows c118 sec-2019-09-16-release-2019-175-marvell.txt
- mv_p10_07 (c1g.2) PASS "The charge: investors were misled" | c119 sec-2019-09-16-release-2019-175-marvell.txt
- mv_p10_08 (c1g.3) PASS "Neither admitted nor denied" | c118 sec-2019-09-16-release-2019-175-marvell.txt
- mv_p11_01 (c1h.1) FAIL "1 April 2016: the board ends their jobs" | HEADLINE: "Both founders are out" -> Two founders lose their jobs (there were three founders, and the same filing says both stay on the board of directors: "out" is too much (c115)) | rows c115 marvell-2016-04-05-8k-leadership.txt
- mv_p11_02 (c1h.2) PASS "The two founders who ran it" | c115 marvell-2016-04-05-8k-leadership.txt
- mv_p11_03 (c1h.3) PASS "Sehat Sutardja and Weili Dai" | c115 marvell-2016-04-05-8k-leadership.txt
- mv_p11_04 (c1h.4) PASS "The filing gave no cause" | c115 marvell-2016-04-05-8k-leadership.txt
- mv_p11_05 (c1h.5) PASS "Who would take the job now?" | a question or our own words: no fact of its own
Result: 27 screens, 19 PASS, 8 FAIL.

## Chapter 2 (p12 to p16)
- mv_p12_01 (c2a.1) PASS "Named chief executive in June 2016" | c125 marvell-2016-06-20-8k-murphy-appointed-excerpt.txt
- mv_p12_02 (c2a.2) PASS "At 43, after 22 years at Maxim" | c126 marvell-2016-06-20-8k-murphy-appointed-excerpt.txt; c127 marvell-2016-06-20-8k-murphy-appointed-excerpt.txt
- mv_p12_03 (c2b.1) PASS "A Bit Personal podcast, February 2026" | c129 abitpersonal-2026-02-20-murphy-captions-excerpt.txt
- mv_p12_04 (c2b.2) PASS "Marvell needed him more, by his account" | c129 abitpersonal-2026-02-20-murphy-captions-excerpt.txt
- mv_p12_05 (c2b.3) PASS "His account: a bet on himself" | c130 abitpersonal-2026-02-20-murphy-captions-excerpt.txt
- mv_p13_01 (c2c.1) PASS "$2.3bn of chips, year to January 2017" | c139 marvell-2017-03-28-10k-excerpt.txt
- mv_p13_02 (c2c.2) PASS "Down from $3.6bn two years before" | c269 marvell-2017-03-28-10k-excerpt.txt; c285 marvell-2017-03-28-10k-excerpt.txt; c139 marvell-2017-03-28-10k-excerpt.txt
- mv_p13_03 (c2c.3) PASS "More than a third had gone" | c270 our sum: (1 - c139 / c269) * 100
- mv_p14_01 (c2d.1) PASS "His first week, by his account" | c133 recordings-heard-2026-12-30-keynote-and-cnbc.txt
- mv_p14_02 (c2d.2) PASS "Their big success: a toy" | c133 recordings-heard-2026-12-30-keynote-and-cnbc.txt
- mv_p14_03 (c2db.1) PASS "Marvell was designed into the first Wi-Fi-connected Barbie Dreamhouse." | c131 marvell-2026-06-02-computex-keynote-captions-excerpt.txt
- mv_p14_04 (c2db.2) PASS "That was our big design win." | c131 marvell-2026-06-02-computex-keynote-captions-excerpt.txt
- mv_p15_01 (c2e.1) PASS "Goal: chips for big data centres" | c136 marvell-2026-06-02-computex-keynote-captions-excerpt.txt; c137 marvell-2026-06-02-computex-keynote-captions-excerpt.txt [rows: none -> c136 c137]
- mv_p15_02 (c2e.2) PASS "As named: Google, Amazon, Microsoft, Meta" | c137 marvell-2026-06-02-computex-keynote-captions-excerpt.txt
- mv_p15_03 (c2eb.1) PASS "Data centres: under 10% of sales" | c134 marvell-2026-06-02-computex-keynote-captions-excerpt.txt
- mv_p16_01 (c2f.1) FAIL "November 2016, four months in" | HEADLINE: "About 900 jobs cut" -> A plan to cut about 900 jobs (the filing announces a plan ("will eliminate approximately 900 positions"), c143) | rows c143 marvell-2016-11-02-8k-restructuring.txt; c125 marvell-2016-06-20-8k-murphy-appointed-excerpt.txt [rows: c143 -> c143 c125]
- mv_p16_02 (c2f.2) FAIL "About 900 jobs, roughly one in six" | GRAPHIC: "jobs announced, roughly one in six (our sum)" -> figure: About 900 jobs; label: in the plan, roughly one in six of January 2016 staff (our sum) ("about" (c143) and the base (c307, c308)) | SOURCE LINE: "Facts: Marvell Form 8-K, 2 Nov 2016; Form 10-K, 28 Mar 2019; our sum." -> Facts: Marvell Forms 8-K, 20 Jun and 2 Nov 2016; Form 10-K, 28 Mar 2019; our sum. ("four months in" counts from 11 July 2016 (c125)) | rows c143 marvell-2016-11-02-8k-restructuring.txt; c307 marvell-2019-03-28-10k-employees-excerpt.txt; c308 our sum: c143 / c307 * 100
- mv_p16_03 (c2g.1) PASS "His chosen target: the data centre" | c136 marvell-2026-06-02-computex-keynote-captions-excerpt.txt
- mv_p16_04 (c2g.2) PASS "So we decided to bet the whole future of Marvell on it." | c136 marvell-2026-06-02-computex-keynote-captions-excerpt.txt
Result: 19 screens, 17 PASS, 2 FAIL.

## Chapter 3 (p17 to p21)
- mv_p17_01 (c3a.1) PASS "To get there, he bought companies" | c138 abitpersonal-2026-02-20-murphy-captions-excerpt.txt [rows: none -> c138]
- mv_p17_02 (c3a.2) FAIL "December 2016: a slide with 4 names" | TEXT: "December 2016: a slide with 4 names" -> December 2016, he says: 4 names on a slide (his account only; not checked against the recording (c138)) | rows c138 abitpersonal-2026-02-20-murphy-captions-excerpt.txt
- mv_p17_03 (c3a.3) PASS "Four companies on one slide" | c138 abitpersonal-2026-02-20-murphy-captions-excerpt.txt
- mv_p17_04 (c3a.4) FAIL "Marvell went on to buy 3" | TEXT: "Marvell went on to buy 3" -> Marvell went on to buy 3, he says (same) | rows c138 abitpersonal-2026-02-20-murphy-captions-excerpt.txt
- mv_p18_01 (c3b.1) PASS "November 2017: Marvell to buy Cavium" | c144 marvell-2017-11-20-8k-cavium.txt; c261 marvell-2017-11-20-8k-cavium.txt
- mv_p18_02 (c3b.2) FAIL "About $6bn, cash and shares" | GRAPHIC: "for Cavium, announced November 2017" -> figure: About $6bn ("approximately" (c144)) | rows c144 marvell-2017-11-20-8k-cavium.txt
- mv_p18_03 (c3c.1) PASS "85% of enterprise value, his figure" | c145 abitpersonal-2026-02-20-murphy-captions-excerpt.txt
- mv_p18_04 (c3c.2) FAIL "Enterprise value: debts added, cash off" | SOURCE LINE: "Facts: A Bit Personal podcast, 20 Feb 2026." -> Facts: A Bit Personal podcast, 20 Feb 2026; BDC glossary, 17 Sep 2024. (the plain words on enterprise value rest on c317 (new)) | rows c145 abitpersonal-2026-02-20-murphy-captions-excerpt.txt; c317 bdc-glossary-enterprise-value-2024-09-17-excerpt.txt [rows: c145 -> c145 c317]
- mv_p18_05 (c3cb.1) PASS "He has called it a huge risk" | c146 abitpersonal-2026-02-20-murphy-captions-excerpt.txt
- mv_p18_06 (c3cb.2) PASS "Most of the company on one deal" | c146 abitpersonal-2026-02-20-murphy-captions-excerpt.txt
- mv_p19_01 (c3d.1) PASS "July 2018: the Cavium deal closes" | c148 marvell-2019-03-28-10k-excerpt.txt
- mv_p19_02 (c3d.2) FAIL "2019: the Wi-Fi business is sold" | SOURCE LINE: "Facts: Marvell Form 10-K, 28 Mar 2019; Form 8-K, 29 Oct 2020; keynote, 2 Jun 2026." -> Facts: Marvell Form 10-K, 28 Mar 2019; Marvell's keynote video, 2 Jun 2026. (the 8-K of 29 Oct 2020 holds nothing on this scene) | rows c151 marvell-2026-06-02-computex-keynote-captions-excerpt.txt
- mv_p19_03 (c3db.1) PASS "October 2020: agreement to buy Inphi" | c149 marvell-2020-10-29-8k-inphi-excerpt.txt [rows: c149 c298 -> c149]
- mv_p19_04 (c3db.2) FAIL "Parts that carry data as light" | TEXT: "Parts that carry data as light" -> Parts that help carry data as light (the voice and row c284 say "help") | SOURCE LINE: "Facts: Marvell Form 10-K, 28 Mar 2019; Form 8-K, 29 Oct 2020; keynote, 2 Jun 2026." -> Facts: joint release (Form 8-K), 29 Oct 2020. (only the joint release holds these two; c298 is a later 10-K and is not needed) | rows c284 marvell-2020-10-29-release-inphi-optics-excerpt.txt
- mv_p19_05 (c3e.1) PASS "$10bn, his figure: partly in shares" | c150 marvell-2026-06-02-computex-keynote-captions-excerpt.txt; c149 marvell-2020-10-29-8k-inphi-excerpt.txt [rows: c150 c298 -> c150 c149]
- mv_p20_01 (c3f.1) FAIL "Both worked out as homerun combinations for us" | TEXT: ""Both worked out as homerun combinations for us"" -> "both worked out as homerun combinations for us" (a fragment of his sentence: the source has it in small letters, mid-sentence (c288)) | rows c288 marvell-2026-12-02-ubs-fireside-transcript-425.txt
- mv_p20_02 (c3g.1) PASS "The accounts tell a slower story" | c158 edgar_MRVL.csv; c159 edgar_MRVL.csv; c160 edgar_MRVL.csv; c161 edgar_MRVL.csv; c162 edgar_MRVL.csv [rows: none -> c158 c159 c160 c161 c162]
- mv_p20_03 (c3g.2) FAIL "Our sum, from Marvell’s filings" | SOURCE LINE: "Facts: Marvell Forms 10-K, 2023 to 2026; our sum." -> Facts: Marvell Forms 10-K, 9 Mar 2023, 13 Mar 2024, 12 Mar 2025 and 11 Mar 2026; our sum. (a span of years names no document (c158 to c162)) | rows c163 our sum: c158 + c159 + c160 + c161 + c162 [rows: none -> c163]
- mv_p20_04 (c3gb.1) PASS "A net loss five years running" | c158 edgar_MRVL.csv; c159 edgar_MRVL.csv; c160 edgar_MRVL.csv; c161 edgar_MRVL.csv; c162 edgar_MRVL.csv
- mv_p20_05 (c3gb.2) FAIL "About $2.68bn of losses, our sum" | GRAPHIC: "of net losses over five years (our sum)" -> figure: About $2.68bn (exact sum $2.6802bn (c256)) | SOURCE LINE: "Facts: Marvell Forms 10-K, 2023 to 2026; our sum." -> Facts: Marvell Forms 10-K, 9 Mar 2023, 13 Mar 2024, 12 Mar 2025 and 11 Mar 2026; our sum. (a span of years names no document (c158 to c162)) | rows c163 our sum: c158 + c159 + c160 + c161 + c162; c256 our sum: 0 - c163
- mv_p20_06 (c3h.1) PASS "The charge for bought firms beat the loss" | c246 marvell-2026-03-11-10k.txt; c161 edgar_MRVL.csv; c162 edgar_MRVL.csv
- mv_p20_07 (c3h.2) PASS "A charge on paper: no cash goes out" | c246 marvell-2026-03-11-10k.txt
- mv_p21_01 (c3i.1) PASS "About 3.5 times his first year’s sales" | c139 marvell-2017-03-28-10k-excerpt.txt; c140 marvell-2026-03-11-10k.txt; c141 our sum: c140 / c139
- mv_p21_02 (c3i.2) FAIL "Partly bought: Cavium brought $487.1m" | TEXT: "Partly bought: Cavium brought $487.1m" -> Partly bought: Cavium, $487.1m by Feb 2019 (the figure had no period (6 Jul 2018 to 2 Feb 2019, c291)) | SOURCE LINE: "Facts: Marvell Forms 10-K, 28 Mar 2017 and 11 Mar 2026; our sum." -> Facts: Marvell Forms 10-K, 28 Mar 2017, 28 Mar 2019 and 11 Mar 2026; our sum. ($487.1m is in the 10-K of 28 Mar 2019 (c291)) | rows c291 marvell-2019-03-28-10k-cavium-revenue-excerpt.txt
- mv_p21_03 (c3ib.1) FAIL "$2.67bn net profit that year" | GRAPHIC: "net profit, year to January 2026" -> figure: About $2.67bn (exact $2.6701bn (c164)) | rows c164 marvell-2026-03-11-10k.txt
- mv_p21_04 (c3ib.2) FAIL "$1.8bn pre-tax gain: car chips sold" | SOURCE LINE: "Facts: Marvell Forms 10-K, 28 Mar 2017 and 11 Mar 2026; our sum." -> Facts: Marvell Form 10-K, 11 Mar 2026. (both figures are in this one filing; nothing here is our sum) | rows c165 marvell-2026-03-11-10k.txt; c152 marvell-2026-03-11-10k.txt
- mv_p21_05 (c3j.1) PASS "Our view: far more sales" | c141 our sum: c140 / c139 [rows: none -> c141]
- mv_p21_06 (c3j.2) PASS "But not yet a steady profit" | c163 our sum: c158 + c159 + c160 + c161 + c162; c164 marvell-2026-03-11-10k.txt; c165 marvell-2026-03-11-10k.txt [rows: none -> c163 c164 c165]
- mv_p21_07 (c3j.3) FAIL "So why would Nvidia want in?" | SOURCE LINE: "none" -> Facts: Marvell Forms 10-K, 28 Mar 2017 and 11 Mar 2026; Form 8-K, 31 Mar 2026; our view. (no source line) | rows c01 marvell-2026-03-31-8k-nvidia-preferred.txt
Result: 29 screens, 16 PASS, 13 FAIL.

## Chapter 4 (p22 to p27)
- mv_p22_01 (c4a.1) PASS "One part aimed at Nvidia’s customers" | c247 abitpersonal-2026-02-20-murphy-captions-excerpt.txt
- mv_p22_02 (c4a.2) PASS "2017 or 2018, by his account: AI coming" | c247 abitpersonal-2026-02-20-murphy-captions-excerpt.txt
- mv_p22_03 (c4a.3) FAIL "Cloud giants would build their own" | TEXT: "Cloud giants would build their own" -> Cloud giants would build their own, he says (his conclusion, looking back (c247)) | SOURCE LINE: "Facts: A Bit Personal podcast, 20 Feb 2026; Marvell Form 10-K, 11 Mar 2026." -> Facts: A Bit Personal podcast, 20 Feb 2026. (the 10-K holds nothing on this scene) | rows c247 abitpersonal-2026-02-20-murphy-captions-excerpt.txt
- mv_p22_04 (c4ab.1) PASS "Custom: chips made for one customer" | c181 marvell-2026-03-11-10k.txt; c248 abitpersonal-2026-02-20-murphy-captions-excerpt.txt
- mv_p22_05 (c4ab.2) FAIL "2019: Marvell buys Avera" | SOURCE LINE: "Facts: A Bit Personal podcast, 20 Feb 2026; Marvell Form 10-K, 11 Mar 2026." -> Facts: A Bit Personal podcast, 20 Feb 2026; Marvell Forms 10-K, 23 Mar 2020 and 11 Mar 2026. (Avera is in the 10-K of 23 Mar 2020 (c305)) | rows c305 marvell-2020-03-23-10k-avera-excerpt.txt [rows: c305 c301 -> c305]
- mv_p23_01 (c4b.1) FAIL "A 5-year deal with Amazon Web Services" | HEADLINE: "Amazon signs for five years" -> A five-year deal with Amazon (the filing gives the announcement, not a signing (c83)) | GRAPHIC: "Five-year agreement with AWS, custom AI products " -> timeline label: Announced: five-year agreement with AWS, custom AI products (same) | rows c83 marvell-2024-12-02-8k-aws-warrant.txt [rows: c83 c81 -> c83]
- mv_p23_02 (c4c.1) PASS "The news site Tom's Hardware, April 2026" | c27 tomshardware-2026-04-nvidia-marvell-excerpt.txt
- mv_p23_03 (c4c.2) FAIL "Why cloud firms use Marvell’s designs" | SOURCE LINE: "Facts: Tom's Hardware, April 2026." -> Facts: Tom's Hardware, 2 Apr 2026. (the page is dated 2 Apr 2026) | rows c27 tomshardware-2026-04-nvidia-marvell-excerpt.txt
- mv_p23_04 (c4cb.1) FAIL "To reduce their dependence on Nvidia GPUs" | TEXT: ""To reduce their dependence on Nvidia GPUs"" -> "to reduce their dependence on Nvidia GPUs" (a fragment, mid-sentence (c27)) | SMALL LINE: "GPUs: Nvidia’s main AI chips" -> small line: GPUs: the AI chips Nvidia sells ("main" is in no row; c282 supports these words) | SOURCE LINE: "Facts: Tom's Hardware, April 2026." -> Facts: Tom's Hardware, 2 Apr 2026; Nvidia Form 10-K, 25 Feb 2026. (the small line on GPUs is Nvidia's 10-K (c282)) | rows c27 tomshardware-2026-04-nvidia-marvell-excerpt.txt; c282 nvidia-2026-02-25-10k-gpu-excerpt.txt
- mv_p23_05 (c4d.1) FAIL "On that reading: $2bn to a rival’s helper" | TEXT: "On that reading: $2bn to a rival’s helper" -> On that reading: $2bn to its buyers' helper ("a rival's helper" is in no source: Tom's Hardware says Marvell helps Nvidia's own customers (c27)) | rows c02 marvell-2026-03-31-8k-nvidia-preferred.txt; c27 tomshardware-2026-04-nvidia-marvell-excerpt.txt [rows: c02 -> c02 c27]
- mv_p23_06 (c4d.2) FAIL "It helps Nvidia’s buyers buy less" | TEXT: "It helps Nvidia’s buyers buy less" -> On that view, it helps buyers buy less (Tom's Hardware's view, not a fact (c27)) | SOURCE LINE: "Facts: Marvell Form 8-K, 31 Mar 2026; Tom's Hardware, April 2026." -> Facts: Marvell Form 8-K, 31 Mar 2026; Tom's Hardware, 2 Apr 2026. (date of the page) | rows c27 tomshardware-2026-04-nvidia-marvell-excerpt.txt
- mv_p24_01 (c4e.1) PASS "$2bn bought preferred shares" | c01 marvell-2026-03-31-8k-nvidia-preferred.txt; c02 marvell-2026-03-31-8k-nvidia-preferred.txt
- mv_p24_02 (c4e.2) PASS "Up to 21.8 million ordinary shares" | c03 marvell-2026-03-31-8k-nvidia-preferred.txt
- mv_p24_03 (c4e.3) PASS "About 2.4% of Marvell’s shares" | c45 our sum: c44 / (c43 + c44) * 100; c43 marvell-2026-12-22-424b3-lumentum-excerpt.txt
- mv_p24_04 (c4f.1) FAIL "Not a loan: no money back" | TEXT: "Not a loan: no money back" -> Not a loan: no right to the money back (no redemption right (c08); "no money back" says more) | rows c08 marvell-2026-03-31-8k-nvidia-preferred.txt
- mv_p24_05 (c4f.2) PASS "Votes on some matters, not control" | c42 marvell-2026-12-22-424b3-lumentum-excerpt.txt; c06 marvell-2026-03-31-8k-nvidia-preferred.txt
- mv_p24_06 (c4f.3) PASS "No vote for Marvell’s board of directors" | c06 marvell-2026-03-31-8k-nvidia-preferred.txt
- mv_p25_01 (c4g.1) PASS "31 March 2026: a partnership too" | c10 marvell-2026-03-31-8k-nvidia-preferred.txt; c12 marvell-2026-03-31-8k-nvidia-preferred.txt
- mv_p25_02 (c4g.2) PASS "Marvell: custom chips. Nvidia: the rest" | c12 marvell-2026-03-31-8k-nvidia-preferred.txt
- mv_p25_03 (c4g.3) PASS "NVLink Fusion links the two" | c304 marvell-2026-03-31-8k-nvidia-preferred.txt; c10 marvell-2026-03-31-8k-nvidia-preferred.txt
- mv_p25_04 (c4h.1) PASS "A customer’s own chip, made with Marvell" | c304 marvell-2026-03-31-8k-nvidia-preferred.txt
- mv_p25_05 (c4h.2) PASS "And still with Nvidia parts around it" | c304 marvell-2026-03-31-8k-nvidia-preferred.txt
- mv_p25_06 (c4h.3) FAIL "They will also send data by light" | TEXT: "They will also send data by light" -> They will also work on data by light (they said they "will also collaborate"; not that they will send it (c13)) | SOURCE LINE: "Facts: joint release, 31 Mar 2026; proxy statement, 13 May 2026." -> Facts: joint release, 31 Mar 2026. (the proxy holds nothing on this scene) | rows c13 marvell-2026-03-31-8k-nvidia-preferred.txt
- mv_p25_07 (c4hb.1) FAIL "Personally working" on it, his board says" | HEADLINE: "What the board said, and did not" -> What the papers say, and do not (it is the release, not the board, that gives no reason) | TEXT: ""Personally working" on it, his board says" -> "personally working" on it, his board says (a fragment, mid-sentence (c25)) | rows c25 marvell-2026-05-13-proxy-excerpt.txt
- mv_p25_08 (c4hb.2) FAIL "Still no reason given for the cash" | TEXT: "Still no reason given for the cash" -> The release gives no reason for the cash (Huang gave a reason the same morning (c276): only the release has none (c11)) | rows c11 nvidia-2026-03-31-press-release-marvell.txt
- mv_p26_01 (c4i.1) PASS "CNBC, the morning of the deal" | c273 cnbc-2026-03-31-huang-murphy-interview-captions-excerpt.txt
- mv_p26_02 (c4i.2) PASS "The question: why keep investing?" | c273 cnbc-2026-03-31-huang-murphy-interview-captions-excerpt.txt
- mv_p26_03 (c4ib.1) FAIL "Is an expansion of our ecosystem" | TEXT: ""Is an expansion of our ecosystem"" -> "is an expansion of our ecosystem" (a fragment of his sentence: the source has it in small letters, mid-sentence (c274)) | rows c274 cnbc-2026-03-31-huang-murphy-interview-captions-excerpt.txt
- mv_p26_04 (c4ib.2) PASS "Ecosystem: firms building on Nvidia tech" | c314 marvell-2026-03-31-8k-nvidia-preferred.txt
- mv_p26_05 (c4ib.3) FAIL "With Marvell: made to customers’ needs" | TEXT: "With Marvell: made to customers’ needs" -> With Marvell: chips made to buyers' needs (the word "chips" was missing; "semi-custom asics" (c275)) | SOURCE LINE: "Facts: CNBC, 31 Mar 2026." -> Facts: CNBC, 31 Mar 2026; joint release, 31 Mar 2026. (the plain words on ecosystem rest on the release (c314)) | rows c275 cnbc-2026-03-31-huang-murphy-interview-captions-excerpt.txt
- mv_p26_06 (c4j.1) PASS "Asked about the $2bn of stock" | c276 cnbc-2026-03-31-huang-murphy-interview-captions-excerpt.txt; c02 marvell-2026-03-31-8k-nvidia-preferred.txt
- mv_p26_07 (c4j.2) PASS "We want to have a stake in that future." | c276 cnbc-2026-03-31-huang-murphy-interview-captions-excerpt.txt
- mv_p26_08 (c4jb.1) FAIL "An infusion of capital" | TEXT: ""An infusion of capital"" -> "an infusion of capital" (a fragment of his sentence: the source has it in small letters, mid-sentence (c277)) | rows c277 cnbc-2026-03-31-huang-murphy-interview-captions-excerpt.txt
- mv_p26_09 (c4jb.2) PASS "Both men have an interest in the story" | c02 marvell-2026-03-31-8k-nvidia-preferred.txt; c273 cnbc-2026-03-31-huang-murphy-interview-captions-excerpt.txt [rows: c273 -> c02 c273]
- mv_p27_01 (c4k.1) PASS "2 June 2026: Huang joins Murphy on stage" | c21 marvell-2026-06-02-computex-keynote-captions-excerpt.txt; c16 marvell-2026-06-02-computex-keynote-captions-excerpt.txt
- mv_p27_02 (c4k.2) FAIL "Customers who design their own chips" | SOURCE LINE: "Facts: Marvell's keynote video, 2 Jun 2026; Marvell Form 8-K, 31 Mar 2026." -> Facts: Marvell's keynote video, 2 Jun 2026. (the 8-K holds nothing on this scene) | rows c16 marvell-2026-06-02-computex-keynote-captions-excerpt.txt
- mv_p27_03 (c4kb.1) PASS "You don't have to buy everything from us." | c16 marvell-2026-06-02-computex-keynote-captions-excerpt.txt
- mv_p27_04 (c4kb.2) PASS "Just buy something from us." | c16 marvell-2026-06-02-computex-keynote-captions-excerpt.txt
- mv_p27_05 (c4kb.3) FAIL "Not about the $2bn, but it fits" | TEXT: "Not about the $2bn, but it fits" -> Our reading: not about the $2bn, but it fits (it is our reading (c16, c274)) | SOURCE LINE: "Facts: Marvell's keynote video, 2 Jun 2026; Marvell Form 8-K, 31 Mar 2026." -> Facts: Marvell's keynote video, 2 Jun 2026; CNBC, 31 Mar 2026; Marvell Form 8-K, 31 Mar 2026; our reading. ("it fits" is measured against CNBC (c274)) | rows c16 marvell-2026-06-02-computex-keynote-captions-excerpt.txt; c274 cnbc-2026-03-31-huang-murphy-interview-captions-excerpt.txt; c02 marvell-2026-03-31-8k-nvidia-preferred.txt [rows: c16 c02 -> c16 c274 c02]
Result: 39 screens, 23 PASS, 16 FAIL.

## Chapter 5 (p28 to p30)
- mv_p28_01 (c5a.1) PASS "Nvidia paid for its stake" | c02 marvell-2026-03-31-8k-nvidia-preferred.txt
- mv_p28_02 (c5a.2) PASS "Google: a right to buy Marvell shares" | c63 marvell-2026-08-19-8k-google-warrant.txt
- mv_p28_03 (c5a.3) FAIL "July 2026: a deal for custom chips" | SOURCE LINE: "Facts: Marvell Form 8-K, 19 Aug 2026." -> Facts: Marvell Forms 8-K, 31 Mar and 19 Aug 2026. ("Nvidia paid" is the 8-K of 31 Mar (c02)) | rows c60 marvell-2026-08-19-8k-google-warrant.txt
- mv_p28_04 (c5b.1) PASS "Not the TPU, Google’s own AI chip" | c61 marvell-2026-08-19-8k-google-warrant.txt
- mv_p28_05 (c5b.2) FAIL "Broadcom: to develop and supply the TPU" | TEXT: "Broadcom: to develop and supply the TPU" -> Broadcom: to develop and supply future TPUs ("future generations of TPUs" (c62)) | rows c62 broadcom-2026-04-06-8k-google-tpu.txt
- mv_p28_06 (c5bb.1) PASS "Marvell’s chips work beside it" | c61 marvell-2026-08-19-8k-google-warrant.txt
- mv_p28_07 (c5bb.2) PASS "“AI inference accelerators”: run trained AI" | c61 marvell-2026-08-19-8k-google-warrant.txt; c316 nvidia-glossary-ai-inference-excerpt.txt [rows: c61 -> c61 c316]
- mv_p28_08 (c5bb.3) FAIL "Others handle storage and memory" | SOURCE LINE: "Facts: Broadcom Form 8-K, 6 Apr 2026; Marvell Form 8-K, 19 Aug 2026." -> Facts: Marvell Form 8-K, 19 Aug 2026; Nvidia glossary, read 31 Dec 2026. (the plain words on inference rest on c316 (new); Broadcom holds nothing on this scene) | rows c61 marvell-2026-08-19-8k-google-warrant.txt
- mv_p28_09 (c5c.1) PASS "An “expanded partnership”" | c61 marvell-2026-08-19-8k-google-warrant.txt
- mv_p28_10 (c5c.2) FAIL "All four of the biggest US cloud firms" | TEXT: "All four of the biggest US cloud firms" -> All four big US cloud firms, Murphy says (his claim, and about programs like this one (c80)) | rows c80 marvell-2026-12-01-earnings-call-transcript-425.txt
- mv_p29_01 (c5d.1) FAIL "A warrant: a right to buy shares" | HEADLINE: "A warrant for 59 million shares" -> A warrant: up to 59 million shares ("up to" (c63)) | rows c63 marvell-2026-08-19-8k-google-warrant.txt
- mv_p29_02 (c5d.2) FAIL "Up to 59 million Marvell shares" | GRAPHIC: "Up to 59m Marvell shares, at a fixed price" -> figure: Up to about 59m (58,970,907 (c63)) | rows c63 marvell-2026-08-19-8k-google-warrant.txt; c64 marvell-2026-08-19-8k-google-warrant.txt
- mv_p29_03 (c5d.3) PASS "About 6% of the company" | c77 our sum: c63 / (c78 + c63) * 100; c78 marvell-2026-12-01-10q.txt
- mv_p29_04 (c5e.1) PASS "It works like a loyalty card" | c65 marvell-2026-08-19-8k-google-warrant.txt
- mv_p29_05 (c5e.2) PASS "Each step: $500m of these chips" | c66 marvell-2026-08-19-8k-google-warrant.txt
- mv_p29_06 (c5e.3) PASS "240 steps, one batch of shares each" | c65 marvell-2026-08-19-8k-google-warrant.txt
- mv_p29_07 (c5f.1) PASS "We multiplied that out" | c73 our sum: c65 * c66
- mv_p29_08 (c5f.2) PASS "$120bn of chips to fill the card" | c65 marvell-2026-08-19-8k-google-warrant.txt; c66 marvell-2026-08-19-8k-google-warrant.txt; c73 our sum: c65 * c66; c309 marvell-2026-08-19-8k-google-warrant.txt
- mv_p29_09 (c5f.3) FAIL "By 29 January 2033" | SOURCE LINE: "Facts: Marvell Form 8-K, 19 Aug 2026; Forms 10-K, 11 Mar 2026; our sums." -> Facts: Marvell Form 8-K, 19 Aug 2026; our sum. (the 10-K holds nothing on this scene) | rows c309 marvell-2026-08-19-8k-google-warrant.txt
- mv_p29_10 (c5fb.1) FAIL "About $18bn a year, our sum" | HEADLINE: "More each year than all its sales" -> A year of that beats all its sales (it is the sum's yearly part, not what Google buys now) | rows c310 our sum: c73 / 6.5
- mv_p29_11 (c5fb.2) FAIL "More than twice all sales last year" | GRAPHIC: "$18bn Needed a year (our sum); $8.19bn All Marvell's sales, year to Jan 2026" -> bar 1: About $18bn (exact 18.46 (c310)) | SOURCE LINE: "Facts: Marvell Form 8-K, 19 Aug 2026; Forms 10-K, 11 Mar 2026; our sums." -> Facts: Marvell Form 8-K, 19 Aug 2026; Form 10-K, 11 Mar 2026; our sums. (one 10-K, not several (c140)) | rows c310 our sum: c73 / 6.5; c140 marvell-2026-03-11-10k.txt; c311 our sum: c310 / c140
- mv_p30_01 (c5g.1) PASS "The purchases are “discretionary”" | c67 marvell-2026-08-19-8k-google-warrant.txt
- mv_p30_02 (c5g.2) PASS "Google does not have to buy" | c67 marvell-2026-08-19-8k-google-warrant.txt
- mv_p30_03 (c5g.3) PASS "None earned by 31 October 2026" | c72 marvell-2026-12-01-10q.txt
- mv_p30_04 (c5h.1) PASS "Mid-December 2026: price below $206.58" | c313 marvell-2026-12-22-424b3-lumentum-excerpt.txt; c32 marvell-2026-12-22-424b3-lumentum-excerpt.txt; c64 marvell-2026-08-19-8k-google-warrant.txt
- mv_p30_05 (c5h.2) PASS "It pays only if the shares rise" | c76 our sum: (1 - c32 / c64) * 100
- mv_p30_06 (c5h.3) FAIL "Our view: a discount, paid in rights" | SOURCE LINE: "Facts: Marvell joint prospectus, 22 Dec 2026; our sum." -> Facts: joint prospectus, 22 Dec 2026; Marvell Form 8-K, 19 Aug 2026; Form 10-Q, 1 Dec 2026; our view. ($206.58 is in the 8-K of 19 Aug (c64); the discount reading rests on the 10-Q (c71)) | rows c71 marvell-2026-12-01-10q.txt; c75 our sum: c70 / c73 * 100 [rows: c75 -> c71 c75]
- mv_p30_07 (c5i.1) FAIL "Booked at $8.1bn on the day" | HEADLINE: "What the accounts say it’s worth" -> What the accounts valued it at (the value of one day, 18 Aug 2026, not today's worth) | TEXT: "Booked at $8.1bn on the day" -> Valued at $8.1bn on the day (a "grant date fair value": nothing was booked that day (c70, c71)) | rows c70 marvell-2026-12-01-10q.txt; c63 marvell-2026-08-19-8k-google-warrant.txt; c64 marvell-2026-08-19-8k-google-warrant.txt [rows: c70 -> c70 c63 c64]
- mv_p30_08 (c5i.2) FAIL "Taken off sales as Google buys" | SOURCE LINE: "Facts: Marvell Form 10-Q, 1 Dec 2026." -> Facts: Marvell Form 10-Q, 1 Dec 2026; Form 8-K, 19 Aug 2026. (the 10-Q says only "a customer"; size, price and date in the 8-K show it is Google (c63, c64)) | rows c71 marvell-2026-12-01-10q.txt
- mv_p30_09 (c5j.1) PASS "Amazon got one in 2024" | c81 marvell-2024-12-02-8k-aws-warrant.txt
- mv_p30_10 (c5j.2) PASS "Later, one Marvell does not name" | c84 marvell-2026-12-01-10q.txt
Result: 31 screens, 19 PASS, 12 FAIL.

## Chapter 6 (p31 to p35)
- mv_p31_01 (c6a.1) PASS "Meanwhile: talks on a far bigger piece" | c210 marvell-2026-12-22-424b3-lumentum-excerpt.txt
- mv_p31_02 (c6a.2) PASS "11 August 2026: dinner with Michael Hurlston" | c210 marvell-2026-12-22-424b3-lumentum-excerpt.txt
- mv_p31_03 (c6a.3) FAIL "Lumentum: a laser maker" | SOURCE LINE: "Facts: joint prospectus, 22 Dec 2026." -> Facts: joint prospectus, 22 Dec 2026; Lumentum Form 8-K, 2 Mar 2026. ("laser" is in Lumentum's own 8-K (c39), not in the saved pages of the prospectus or of c312) | rows c39 lumentum-2026-03-02-8k-nvidia-preferred-excerpt.txt [rows: c312 -> c39]
- mv_p31_04 (c6ab.1) PASS "1 November 2026: agrees to buy Lumentum" | c194 marvell-2026-12-01-10q.txt
- mv_p31_05 (c6ab.2) FAIL "Each Lumentum share: 4.5 Marvell shares" | SOURCE LINE: "Facts: joint prospectus, 22 Dec 2026." -> Facts: Marvell Form 10-Q, 1 Dec 2026. (the signing date and the 4.5 shares are both there (c194, c48)) | rows c48 marvell-2026-12-01-10q.txt
- mv_p31_06 (c6b.1) FAIL "His case: AI is moving to light" | HEADLINE: "AI is moving to light" -> His case: AI is moving to light (his claim, stated as fact (c312)) | rows c312 marvell-2026-11-02-8k-lumentum-release-excerpt.txt
- mv_p31_07 (c6b.2) FAIL "Lumentum makes the lasers" | SOURCE LINE: "Facts: joint prospectus, 22 Dec 2026; Marvell release, 2 Nov 2026; Form 8-K, 20 Nov 2017." -> Facts: Marvell release, 2 Nov 2026; Lumentum Form 8-K, 2 Mar 2026. (his case is the release (c312), the lasers Lumentum's 8-K (c39)) | rows c39 lumentum-2026-03-02-8k-nvidia-preferred-excerpt.txt [rows: c312 -> c39]
- mv_p31_08 (c6bb.1) FAIL "Lumentum's owners: about a third" | HEADLINE: "A third of the company" -> About a third of the company ("approximately 33%" (c200)) | GRAPHIC: "33% of the joined company to Lumentum's owners, if it closes" -> ring: About 33% (same) | rows c200 marvell-2026-12-22-424b3-lumentum-excerpt.txt
- mv_p31_09 (c6bb.2) FAIL "Betting Marvell again, as with Cavium" | GRAPHIC: "25% Cavium, 2017; 33% Lumentum, 2026" -> bar 1 label: Cavium, 2017 (expected); bars: About 25%, About 33% (an expectation at signing (c262); both are "approximately") | SOURCE LINE: "Facts: joint prospectus, 22 Dec 2026; Marvell release, 2 Nov 2026; Form 8-K, 20 Nov 2017." -> Facts: joint prospectus, 22 Dec 2026; Marvell and Cavium joint release (Form 8-K), 20 Nov 2017. (the release of 2 Nov 2026 is not used here) | rows c262 marvell-2017-11-20-8k-cavium.txt; c200 marvell-2026-12-22-424b3-lumentum-excerpt.txt
- mv_p32_01 (c6c.1) PASS "28 October 2026: last day before the talk" | c35 marvell-2026-12-22-424b3-lumentum-excerpt.txt
- mv_p32_02 (c6c.2) PASS "Down 51% by 20 November 2026" | c35 marvell-2026-12-22-424b3-lumentum-excerpt.txt; c197 marvell-2026-12-22-424b3-lumentum-excerpt.txt; c198 our sum: (1 - c197 / c35) * 100
- mv_p32_03 (c6c.3) FAIL "Lumentum's price: about $52bn" | GRAPHIC: "price tag at 20 November share prices, estimated" -> figure: About $52bn ("estimated ... $52.0 billion" (c196)) | rows c196 marvell-2026-12-22-424b3-lumentum-excerpt.txt [rows: c196 c195 -> c196]
- mv_p32_04 (c6d.1) PASS "2 December 2026, a month after the deal" | c203 marvell-2026-12-02-ubs-fireside-transcript-425.txt; c194 marvell-2026-12-01-10q.txt [rows: c203 -> c203 c194]
- mv_p32_05 (c6d.2) PASS "Facing an analyst from the bank UBS" | c203 marvell-2026-12-02-ubs-fireside-transcript-425.txt
- mv_p32_06 (c6d.3) FAIL "The market reacted fairly negatively to the deal" | SOURCE LINE: "Facts: UBS conference transcript, 2 Dec 2026." -> Facts: UBS conference transcript, 2 Dec 2026; Marvell Form 10-Q, 1 Dec 2026. ("a month after the deal" counts from 1 Nov (c194)) | rows c203 marvell-2026-12-02-ubs-fireside-transcript-425.txt; c259 marvell-2026-12-02-ubs-fireside-transcript-425.txt
- mv_p32_07 (c6e.1) FAIL "Market down; Marvell's valuation too" | HEADLINE: "Why now?" -> Down more than the market, he said ("Why now?" belongs to the next scene; this one is the analyst's point (c258)) | rows c258 marvell-2026-12-02-ubs-fireside-transcript-425.txt
- mv_p32_08 (c6e.2) PASS "Valuation: share price against the business" | c258 marvell-2026-12-02-ubs-fireside-transcript-425.txt; c318 cfa-institute-price-multiples-excerpt.txt [rows: c258 -> c258 c318]
- mv_p32_09 (c6e.3) FAIL "Fell about twice as much, he said" | SOURCE LINE: "Facts: UBS conference transcript, 2 Dec 2026; joint prospectus, 22 Dec 2026; our sum." -> Facts: UBS conference transcript, 2 Dec 2026; CFA Institute, price multiples. (nothing here is from the prospectus or our sum; the plain words on valuation rest on c318 (new)) | rows c258 marvell-2026-12-02-ubs-fireside-transcript-425.txt
- mv_p32_10 (c6eb.1) PASS "Why now? Customers are deciding" | c204 marvell-2026-12-02-ubs-fireside-transcript-425.txt; c302 marvell-2026-12-02-ubs-fireside-transcript-425.txt
- mv_p32_11 (c6eb.2) PASS "I don't think there's any sense in waiting." | c204 marvell-2026-12-02-ubs-fireside-transcript-425.txt
- mv_p32_12 (c6eb.3) PASS "Mid-December: $149.16, some ground won back" | c32 marvell-2026-12-22-424b3-lumentum-excerpt.txt; c197 marvell-2026-12-22-424b3-lumentum-excerpt.txt; c199 our sum: (1 - c32 / c35) * 100 [rows: c32 c199 -> c32 c197 c199]
- mv_p33_01 (c6f.1) PASS "One investor on both sides: Nvidia" | c42 marvell-2026-12-22-424b3-lumentum-excerpt.txt; c283 marvell-2026-12-22-424b3-lumentum-votes-excerpt.txt [rows: c37 -> c42 c283]
- mv_p33_02 (c6f.2) FAIL "Four weeks earlier: $2bn into Lumentum" | SOURCE LINE: "Facts: Lumentum Form 8-K, 2 Mar 2026; Nvidia Form 10-K, 25 Feb 2026." -> Facts: Lumentum Form 8-K, 2 Mar 2026; Marvell Form 8-K, 31 Mar 2026; joint prospectus, 22 Dec 2026. (Nvidia's 10-K is not used; Marvell's 8-K and the prospectus are (c02, c42, c283)) | rows c37 lumentum-2026-03-02-8k-nvidia-preferred-excerpt.txt; c38 lumentum-2026-03-02-8k-nvidia-preferred-excerpt.txt; c02 marvell-2026-03-31-8k-nvidia-preferred.txt
- mv_p33_03 (c6g.1) PASS "Lumentum was on the same competitor list" | c23 nvidia-2026-02-25-10k-excerpt.txt
- mv_p33_04 (c6g.2) PASS "This time the announcement gave a purpose" | c260 lumentum-2026-03-02-8k-nvidia-preferred-excerpt.txt
- mv_p33_05 (c6g.3) PASS "Plus a multi-billion promise to buy" | c39 lumentum-2026-03-02-8k-nvidia-preferred-excerpt.txt
- mv_p33_06 (c6h.1) FAIL "Two companies on its list, within a month" | HEADLINE: "“There’s mutual investment”" -> Nvidia paid two on its own list (the quotation belongs to the next scene; with this headline the UBS transcript is not needed) | rows c01 marvell-2026-03-31-8k-nvidia-preferred.txt; c37 lumentum-2026-03-02-8k-nvidia-preferred-excerpt.txt; c23 nvidia-2026-02-25-10k-excerpt.txt [rows: c37 c01 -> c01 c37 c23]
- mv_p33_07 (c6h.2) FAIL "Now one wants to buy the other" | SOURCE LINE: "Facts: UBS conference transcript, 2 Dec 2026; Lumentum Form 8-K, 2 Mar 2026." -> Facts: Nvidia Form 10-K, 25 Feb 2026; Lumentum Form 8-K, 2 Mar 2026; Marvell Form 8-K, 31 Mar 2026; Form 10-Q, 1 Dec 2026. (the list is c23, Marvell's stake c01, the purchase c194: none was named) | rows c194 marvell-2026-12-01-10q.txt
- mv_p33_08 (c6hb.1) PASS "There's mutual investment, right?" | c51 marvell-2026-12-02-ubs-fireside-transcript-425.txt
- mv_p33_09 (c6hb.2) FAIL "They put into us and to them." | SOURCE LINE: "Facts: UBS conference transcript, 2 Dec 2026; Lumentum Form 8-K, 2 Mar 2026." -> Facts: UBS conference transcript, 2 Dec 2026. (the Lumentum 8-K holds nothing on this scene) | rows c51 marvell-2026-12-02-ubs-fireside-transcript-425.txt
- mv_p34_01 (c6i.1) PASS "Nvidia gets a vote on both sides" | c42 marvell-2026-12-22-424b3-lumentum-excerpt.txt; c283 marvell-2026-12-22-424b3-lumentum-votes-excerpt.txt
- mv_p34_02 (c6i.2) PASS "About 2.4% and 3.1%: control of neither" | c45 our sum: c44 / (c43 + c44) * 100; c47 our sum: c37 / (c46 + c37) * 100
- mv_p35_01 (c6j.1) FAIL "No filing adds them, so we did" | TEXT: "No filing adds them, so we did" -> No filing we read adds them, so we did (we have not read every filing (c50)) | rows c49 our sum: c37 * c48
- mv_p35_02 (c6j.2) PASS "Each Lumentum share becomes 4.5 Marvell" | c48 marvell-2026-12-01-10q.txt
- mv_p35_03 (c6j.3) FAIL "About 12.9m Marvell shares" | GRAPHIC: "from Nvidia's Lumentum stake, if converted (our sum)" -> figure: About 12.9m shares (12,943,867.5 (c49)) | SOURCE LINE: "Facts: Marvell Form 8-K, 31 Mar 2026; Lumentum Form 8-K, 2 Mar 2026; our sum." -> Facts: Lumentum Form 8-K, 2 Mar 2026; joint prospectus, 22 Dec 2026; our sum. (Marvell's 8-K is not used; the 4.5 swap was not named (c48)) | rows c49 our sum: c37 * c48
- mv_p35_04 (c6jb.1) FAIL "Add the Marvell stake: up to 21.8m" | SOURCE LINE: "Facts: Marvell Form 8-K, 31 Mar 2026; Lumentum Form 8-K, 2 Mar 2026; our sum." -> Facts: Marvell Form 8-K, 31 Mar 2026; Lumentum Form 8-K, 2 Mar 2026; joint prospectus, 22 Dec 2026; our sum. (the 4.5 swap inside the 12.9m was not named (c48)) | rows c49 our sum: c37 * c48; c03 marvell-2026-03-31-8k-nvidia-preferred.txt; c50 our sum: c03 + c49
- mv_p35_05 (c6k.1) PASS "Only if the deal closes and both convert" | c296 our sum: c50 / (c43 + c46 * c48 + c50) * 100
- mv_p35_06 (c6k.2) FAIL "Up to about 34.7m Marvell shares" | GRAPHIC: "Marvell shares, at most (our sum)" -> figure: About 34.7m shares (34,721,867.5 (c50)) | rows c50 our sum: c03 + c49
- mv_p35_07 (c6k.3) FAIL "For the $4bn already paid" | SOURCE LINE: "Facts: joint prospectus, 22 Dec 2026; our sum." -> Facts: joint prospectus, 22 Dec 2026; Marvell Form 8-K, 31 Mar 2026; Lumentum Form 8-K, 2 Mar 2026; our sums. (the shares and the $4bn come from the two 8-Ks (c02, c03, c37, c38)) | rows c257 our sum: c02 + c38
- mv_p35_08 (c6kb.1) FAIL "About 2.6% of the joined company" | TEXT: "About 2.6% of the joined company" -> About 2.6% of the joined firm's shares (ordinary shares only (c296, limits)) | GRAPHIC: "2.6% of the joined company (our sum)" -> ring label: of the joined company's ordinary shares (our sum) (same) | rows c296 our sum: c50 / (c43 + c46 * c48 + c50) * 100
- mv_p35_09 (c6kb.2) FAIL "More of Marvell, far from running it" | SOURCE LINE: "Facts: joint prospectus, 22 Dec 2026; our sum." -> Facts: joint prospectus, 22 Dec 2026; Marvell Form 8-K, 31 Mar 2026; Lumentum Form 8-K, 2 Mar 2026; our sum. (both stakes come from the two 8-Ks (c03, c37)) | rows c296 our sum: c50 / (c43 + c46 * c48 + c50) * 100
Result: 41 screens, 20 PASS, 21 FAIL.

## Chapter 7 and payoff (p36 to p41)
- mv_p36_01 (c7a.1) PASS "The day before: better business news" | c170 marvell-2026-12-01-8k-results.txt
- mv_p36_02 (c7a.2) FAIL "A record quarter for sales" | SOURCE LINE: "Facts: Marvell results and earnings call, 1 Dec 2026; our sum." -> Facts: Marvell results release (Form 8-K), 1 Dec 2026. (the record is in the release (c170); nothing here is our sum) | rows c170 marvell-2026-12-01-8k-results.txt
- mv_p36_03 (c7ab.1) FAIL "Forecast to January 2028: over $22bn" | HEADLINE: "A much bigger forecast" -> A raised forecast (from $20bn to over $22bn is not "much bigger" (c185)) | rows c185 marvell-2026-12-01-earnings-call-transcript-425.txt
- mv_p36_04 (c7ab.2) PASS "Over two and a half times, if it happens" | c185 marvell-2026-12-01-earnings-call-transcript-425.txt; c140 marvell-2026-03-11-10k.txt; c299 our sum: c185 / c140
- mv_p36_05 (c7ab.3) FAIL "A forecast; buyers still have to come" | SOURCE LINE: "Facts: Marvell results and earnings call, 1 Dec 2026; our sum." -> Facts: Marvell earnings call, 1 Dec 2026; Form 10-K, 11 Mar 2026; our sum. ($8.19bn is in the 10-K (c140)) | rows c185 marvell-2026-12-01-earnings-call-transcript-425.txt
- mv_p37_01 (c7b.1) PASS "Few names do the buying" | c230 marvell-2026-12-01-10q.txt; c231 marvell-2026-12-01-10q.txt
- mv_p37_02 (c7b.2) FAIL "One unnamed customer: 22% of sales" | SOURCE LINE: "Facts: Marvell Form 10-Q, 1 Dec 2026; our sum." -> Facts: Marvell Form 10-Q, 1 Dec 2026. (both are the filing's own figures, not our sum) | rows c230 marvell-2026-12-01-10q.txt
- mv_p37_03 (c7bb.1) FAIL "One unnamed distributor: 46%" | GRAPHIC: "46% of sales: one distributor, not named" -> label: of sales, Aug to Oct 2026: one distributor, not named (the figure had no period (c231)) | rows c231 marvell-2026-12-01-10q.txt
- mv_p37_04 (c7bb.2) FAIL "Together: 68%, about two thirds" | GRAPHIC: "68% from those two names (our sum)" -> label: from those two names, Aug to Oct 2026 (our sum) (same (c232)) | rows c232 our sum: c230 + c231
- mv_p37_05 (c7c.1) PASS "Big customers may make their own chips" | c234 marvell-2026-12-01-10q.txt
- mv_p37_06 (c7c.2) FAIL "Orders can be cancelled at short notice" | TEXT: "Orders can be cancelled at short notice" -> Many orders can be cancelled at short notice ("a significant portion" of sales, "relatively short notice" (c235)) | rows c235 marvell-2026-12-01-10q.txt
- mv_p38_01 (c7d.1) PASS "The worry: will AI spending last?" | c238 marvell-2026-12-01-earnings-call-transcript-425.txt
- mv_p38_02 (c7d.2) PASS "We think we've got it captured in terms of the risks, but you never know" | c239 marvell-2026-12-01-earnings-call-transcript-425.txt
- mv_p39_01 (c7e.1) PASS "So why pay a competitor $2bn?" | c02 marvell-2026-03-31-8k-nvidia-preferred.txt; c23 nvidia-2026-02-25-10k-excerpt.txt [rows: c02 -> c02 c23]
- mv_p39_02 (c7e.2) PASS "Huang's answer: it grows Nvidia's ecosystem" | c274 cnbc-2026-03-31-huang-murphy-interview-captions-excerpt.txt
- mv_p39_03 (c7e.3) FAIL "And he wanted a stake" | SOURCE LINE: "Facts: CNBC, 31 Mar 2026; joint release and Marvell Form 8-K, 31 Mar 2026." -> Facts: CNBC, 31 Mar 2026; Marvell Form 8-K, 31 Mar 2026; Nvidia Form 10-K, 25 Feb 2026. ("competitor" is Nvidia's 10-K (c23); the release is not used) | rows c276 cnbc-2026-03-31-huang-murphy-interview-captions-excerpt.txt
- mv_p39_04 (c7eb.1) PASS "Our reading, shared by Tom's Hardware" | c27 tomshardware-2026-04-nvidia-marvell-excerpt.txt
- mv_p39_05 (c7eb.2) PASS "Our reading: stay in the data centre" | c28 tomshardware-2026-04-nvidia-marvell-excerpt.txt; c27 tomshardware-2026-04-nvidia-marvell-excerpt.txt
- mv_p39_06 (c7eb.3) FAIL "Even when the customer designs the chip" | SOURCE LINE: "Facts: CNBC, 31 Mar 2026; joint release and Marvell Form 8-K, 31 Mar 2026." -> Facts: Tom's Hardware, 2 Apr 2026; our reading. (it names Tom's Hardware on screen and not in the line (c27, c28)) | rows c28 tomshardware-2026-04-nvidia-marvell-excerpt.txt
- mv_p39_07 (c7ec.1) PASS "It fits the deal and Taipei" | c10 marvell-2026-03-31-8k-nvidia-preferred.txt; c16 marvell-2026-06-02-computex-keynote-captions-excerpt.txt
- mv_p39_08 (c7ec.2) FAIL "It fits, but that is not proof" | SOURCE LINE: "Facts: CNBC, 31 Mar 2026; joint release and Marvell Form 8-K, 31 Mar 2026." -> Facts: joint release, 31 Mar 2026; Marvell's keynote video, 2 Jun 2026; our reading. (Taipei is the keynote (c16)) | rows a question or our own words: no fact of its own
- mv_p40_01 (c7f.1) PASS "Reading two: light" | c13 marvell-2026-03-31-8k-nvidia-preferred.txt
- mv_p40_02 (c7f.2) PASS "They agreed to work on light together" | c13 marvell-2026-03-31-8k-nvidia-preferred.txt
- mv_p40_03 (c7f.3) FAIL "And bought into a laser maker in March" | TEXT: "And bought into a laser maker in March" -> Nvidia bought into a laser maker in March ("they" did not: Nvidia alone did (c37)) | SOURCE LINE: "Facts: CNBC, 31 Mar 2026; joint release, 31 Mar 2026; Lumentum Form 8-K, 2 Mar 2026." -> Facts: joint release, 31 Mar 2026; Lumentum Form 8-K, 2 Mar 2026. (CNBC holds nothing on this scene) | rows c37 lumentum-2026-03-02-8k-nvidia-preferred-excerpt.txt; c39 lumentum-2026-03-02-8k-nvidia-preferred-excerpt.txt [rows: c37 c01 -> c37 c39]
- mv_p40_04 (c7fb.1) PASS "Reading three: plain money-making" | c276 cnbc-2026-03-31-huang-murphy-interview-captions-excerpt.txt
- mv_p40_05 (c7fb.2) FAIL "A fantastic investment for us" | TEXT: ""A fantastic investment for us"" -> "a fantastic investment for us" (a fragment of his sentence: the source has it in small letters, mid-sentence (c276)) | rows c276 cnbc-2026-03-31-huang-murphy-interview-captions-excerpt.txt
- mv_p40_06 (c7fb.3) FAIL "Nothing we read rules any out" | SOURCE LINE: "Facts: CNBC, 31 Mar 2026; joint release, 31 Mar 2026; Lumentum Form 8-K, 2 Mar 2026." -> Facts: CNBC, 31 Mar 2026; our reading. (the release and Lumentum's 8-K hold nothing on this scene) | rows c276 cnbc-2026-03-31-huang-murphy-interview-captions-excerpt.txt; c28 tomshardware-2026-04-nvidia-marvell-excerpt.txt [rows: c27 -> c276 c28]
- mv_p41_01 (c7g.1) PASS "The other half of the answer: Murphy" | a question or our own words: no fact of its own
- mv_p41_02 (c7g.2) FAIL "Big win at the start: a toy" | TEXT: "Big win at the start: a toy" -> Big win at the start, he says: a toy (his account (c131)) | SOURCE LINE: "Facts: Marvell's keynote video, 2 Jun 2026; Forms 8-K, 2 Dec 2024 and 19 Aug 2026." -> Facts: Marvell's keynote video, 2 Jun 2026. (the 8-Ks hold nothing on this scene) | rows c131 marvell-2026-06-02-computex-keynote-captions-excerpt.txt
- mv_p41_03 (c7gb.1) PASS "He bet its future on data centres" | c136 marvell-2026-06-02-computex-keynote-captions-excerpt.txt
- mv_p41_04 (c7gb.2) PASS "By 2026: Amazon and Google deals" | c83 marvell-2024-12-02-8k-aws-warrant.txt; c60 marvell-2026-08-19-8k-google-warrant.txt
- mv_p41_05 (c7h.1) PASS "Our view: the bet gave something to buy" | c01 marvell-2026-03-31-8k-nvidia-preferred.txt [rows: none -> c01]
- mv_p41_06 (c7h.2) FAIL "He keeps handing over pieces of Marvell" | SOURCE LINE: "Facts: Marvell Forms 8-K, 2017 to 2026; Form 10-Q, 1 Dec 2026." -> Facts: Marvell Forms 8-K, 2 Dec 2024, 31 Mar and 19 Aug 2026; Form 10-Q, 1 Dec 2026; our view. (a span of years names no document; the reading is ours) | rows c85 our sum: c81 + c84 + c63
- mv_p41_07 (c7hb.1) FAIL "Cavium's and Inphi's owners: paid in shares" | TEXT: "Cavium's and Inphi's owners: paid in shares" -> Cavium, Inphi owners: partly paid in shares (they were paid in cash too: "partly" (c261, c149)) | rows c261 marvell-2017-11-20-8k-cavium.txt; c149 marvell-2020-10-29-8k-inphi-excerpt.txt [rows: c261 c298 -> c261 c149]
- mv_p41_08 (c7hb.2) PASS "Amazon and Google: rights to buy in" | c81 marvell-2024-12-02-8k-aws-warrant.txt; c63 marvell-2026-08-19-8k-google-warrant.txt
- mv_p41_09 (c7hb.3) FAIL "And a competitor got a stake" | SOURCE LINE: "Facts: Marvell Forms 8-K, 2017 to 2026; Form 10-Q, 1 Dec 2026." -> Facts: Marvell Forms 8-K, 20 Nov 2017, 29 Oct 2020, 2 Dec 2024, 31 Mar and 19 Aug 2026; Nvidia Form 10-K, 25 Feb 2026. (a span of years names no document; "competitor" is Nvidia's 10-K) | rows c01 marvell-2026-03-31-8k-nvidia-preferred.txt; c23 nvidia-2026-02-25-10k-excerpt.txt [rows: c01 -> c01 c23]
Result: 36 screens, 19 PASS, 17 FAIL.

## Close (p42 to p43)
- mv_p42_01 (cz1.1) FAIL "Two moments will tell us more" | TEXT: "Two moments will tell us more" -> Two moments should tell us more (the voice says "should"; "will" is a promise) | rows c52 marvell-2026-12-22-424b3-lumentum-meetings-excerpt.txt
- mv_p42_02 (cz1.2) FAIL "9 February 2027: votes on Lumentum" | SOURCE LINE: "Facts: joint prospectus, 22 Dec 2026; Marvell investor calendar, read 30 Dec 2026." -> Facts: joint prospectus, 22 Dec 2026. (the calendar is for the next scene) | rows c52 marvell-2026-12-22-424b3-lumentum-meetings-excerpt.txt
- mv_p42_03 (cz1b.1) PASS "Next results: no date yet" | c245 marvell-2026-12-30-ir-calendar-excerpt.txt
- mv_p42_04 (cz1b.2) FAIL "Do sales still run through a few names?" | SOURCE LINE: "Facts: joint prospectus, 22 Dec 2026; Marvell investor calendar, read 30 Dec 2026." -> Facts: Marvell investor calendar, read 30 Dec 2026; Form 10-Q, 1 Dec 2026. (the few names are the 10-Q (c230 to c232); the prospectus is not used) | rows c232 our sum: c230 + c231
- mv_p43_01 (cz2.1) PASS "Nvidia's stake hasn't stopped other work" | c01 marvell-2026-03-31-8k-nvidia-preferred.txt; c60 marvell-2026-08-19-8k-google-warrant.txt [rows: c60 -> c01 c60]
- mv_p43_02 (cz2.2) FAIL "Four months later: the Google deal" | SOURCE LINE: "Facts: Marvell Forms 8-K, 2 Dec 2024, 31 Mar and 19 Aug 2026; Marvell's keynote video, 2 Jun 2026." -> Facts: Marvell Forms 8-K, 31 Mar and 19 Aug 2026; Marvell's keynote video, 2 Jun 2026. (the 8-K of 2 Dec 2024 is not used) | rows c01 marvell-2026-03-31-8k-nvidia-preferred.txt; c60 marvell-2026-08-19-8k-google-warrant.txt [rows: c60 -> c01 c60]
- mv_p43_03 (cz2b.1) PASS "Part-owner, partner and competitor" | c01 marvell-2026-03-31-8k-nvidia-preferred.txt; c10 marvell-2026-03-31-8k-nvidia-preferred.txt; c23 nvidia-2026-02-25-10k-excerpt.txt
- mv_p43_04 (cz2b.2) FAIL "Education only. Not investment advice." | SOURCE LINE: "Facts: Marvell Forms 8-K, 2 Dec 2024, 31 Mar and 19 Aug 2026; Marvell's keynote video, 2 Jun 2026." -> Facts: Marvell Form 8-K, 31 Mar 2026; Nvidia Form 10-K, 25 Feb 2026. ("competitor" is Nvidia's 10-K (c23)) | rows a question or our own words: no fact of its own
- mv_p43_05 (cz2c.1) PASS "We work with everybody" | c286 recordings-heard-2026-12-30-keynote-and-cnbc.txt
- mv_p43_06 (cz2c.2) FAIL "Can Marvell stay the Switzerland of its industry?" | SOURCE LINE: "Facts: Marvell Forms 8-K, 2 Dec 2024, 31 Mar and 19 Aug 2026; Marvell's keynote video, 2 Jun 2026." -> Facts: Marvell's keynote video, 2 Jun 2026. (the 8-Ks hold nothing on this scene) | rows c286 recordings-heard-2026-12-30-keynote-and-cnbc.txt
Result: 10 screens, 4 PASS, 6 FAIL.

## Total: 259 of 259 screens; 155 PASS, 104 FAIL
- Opening (p0 to p6): 27 screens, 9 FAIL
- Chapter 1 (p7 to p11): 27 screens, 8 FAIL
- Chapter 2 (p12 to p16): 19 screens, 2 FAIL
- Chapter 3 (p17 to p21): 29 screens, 13 FAIL
- Chapter 4 (p22 to p27): 39 screens, 16 FAIL
- Chapter 5 (p28 to p30): 31 screens, 12 FAIL
- Chapter 6 (p31 to p35): 41 screens, 21 FAIL
- Chapter 7 and payoff (p36 to p41): 36 screens, 17 FAIL
- Close (p42 to p43): 10 screens, 6 FAIL

Changes by kind: {'TEXT': 33, 'HEADLINE': 15, 'GRAPHIC': 17, 'SMALL LINE': 1, 'SOURCE LINE': 61, 'ROWS': 38}. Most FAILs are source lines and labels, not figures: no figure on screen differs from its source.

## The 8 CARD-SOURCES FAILs: all 8 cleared (the tool now prints 0 FAIL)
The tool matched by value to the wrong row; each scene now owns its row through `used_in: scene <id>`. Where the line itself was also wrong, the new line is given.
1. h01 $8.19bn: row c140 (Form 10-K, 11 Mar 2026). The line is right: no change.
2. c1e $2.65bn: row c285 (Form 10-K, 28 Mar 2017). The line is right: no change.
3. c2c $2.65bn: row c285 (Form 10-K, 28 Mar 2017). The line is right: no change.
4. c2eb under 10%: row c134 (keynote, 2 Jun 2026). The line is right: no change.
5. c3c 85%: row c145 (podcast). Line gains the source of the explanation: "Facts: A Bit Personal podcast, 20 Feb 2026; BDC glossary, 17 Sep 2024."
6. c3e $10bn: row c150 (keynote); paid partly in shares: row c149 (joint release). The line is right: no change.
7. c5fb $8.19bn: row c140. New line: "Facts: Marvell Form 8-K, 19 Aug 2026; Form 10-K, 11 Mar 2026; our sums."
8. c7ab $8.19bn: row c140; the 10-K was missing. New line: "Facts: Marvell earnings call, 1 Dec 2026; Form 10-K, 11 Mar 2026; our sum."

## Carried notes
- Jury card (c1d.3, c1d.4): FAIL. The verdict of 26 Dec 2012 is in the judgment of 14 Jan 2013 (c111: $1,169,140,271); the line named only the final judgment of 7 May 2014 (c315: $1,535,889,387.60). New line names both. Neither sum is on screen; if one is ever added, the jury's is the first and never the second.
- Lumentum $52bn (c6c.3): row c196 supports it ("estimated preliminary merger consideration of $52.0 billion", at $122.28 a share, 20 Nov 2026). FAIL only for the missing "About". c195 ($115 billion, enterprise value, 28 Oct prices) is a different measure and is taken off the screen's rows.
- "AI inference accelerators" (c5bb.2): the filing (c61) names them and does not explain them. New row c316 (Nvidia's glossary) supports "run trained AI". Words stay; the source line gains the glossary.

## Limits
- Podcast rows (c129, c130, c138, c145, c146, c247, c248) are captions not checked against the sound: the screens report them as his account.
- Murphy's and Huang's spoken lines rest on the captions and on speech recognition of the recordings, not on a human ear.
- Pictures themselves do not exist yet: only words were audited.
