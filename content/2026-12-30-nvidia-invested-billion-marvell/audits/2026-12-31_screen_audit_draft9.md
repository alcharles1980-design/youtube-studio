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
- mv_p02_03 (h03.3) FAIL "The announcement gives no reason" | TEXT: "The announcement gives no reason" -> The announcement gives no reason for it (it gives reasons for the partnership; only the cash has none (c11)) | SOURCE LINE: "Facts: joint release, 31 Mar 2026." -> Facts: joint release, 31 Mar 2026; Nvidia Form 10-K, 25 Feb 2026. (screen 2 (its own report) is Nvidia's 10-K, c23) | rows c11 nvidia-2026-03-31-press-release-marvell.txt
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
