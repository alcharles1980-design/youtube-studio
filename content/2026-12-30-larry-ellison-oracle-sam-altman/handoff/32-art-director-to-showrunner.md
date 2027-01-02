# Handoff: art-director to showrunner (2 Jan 2027, after pictures review r2)

1. **Done:** all 10 REAL of audits/2027-01-02_pictures_review_draft13_r2.md fixed (P29 now opens on two sharp pictures and the 1990-94 chart is gone); cosmetic 11-16, 18, 20-22 in part; each kind hunted over the whole body. 31 pictures redrawn or new ($0.28), one building painted out of or_p31_05, or_p16_04 cropped, chart names raised (visuals/v5/build_scenes.py, body only). Opening unchanged.
2. **Checks run:** cloud pictures pack of 523e89ec (WORK/pictures_cloud_2026-12-30-larry-ellison-oracle-sam-altman_523e89ec; audits/2027-01-02_pictures_pack_523e89ec_map.md): PACE, INFO, TEXTFIT, NEARCOPY, SCENES, OCR PASS; VARIETY, UNIQUE, SHOTS FAIL. After the pack, one change: the quote of or_p48_04 now lands on 'translated into', mending a 4.9 s hold into the chapter break that precheck found with the built page (plan_holds now 0 FAIL, info_check 0 FAIL). That commit has NO pack: the pass's $0.30 cap was already passed (about $0.31). Local: near_copy PASS. No text box below pixel 994 outside source lines.
3. **Open doubts:** the FAILs left are the approved opening's (push-ins h00-h04, h short holds, P1 number_style; card_sources h00/h02 too): the pack job stays RED for them. Left: or_p13_05 shows a small cassette and or_p17_03 two pencils, both only blurred behind charts; or_p16_04 has a prominent grey-haired trader (no person named on that screen); line 10 read as "no text-only cards in a row" (every picture here carries a label by design).
4. **For the next stage:** screen words changed (about 30 labels, 2 chart labels, 1 chart removed), so a fresh fact review and picture review come next. First run `python3 pipeline/cloud_checks.py pictures <folder> --commit HEAD --wait 300` (about $0.01, needs the caller's OK over the cap).
5. **Definition of done met:** no: the opening's FAILs above; no box ticked in status.md.
6. **Suggestion:** NEW: shot_kind counts "office" and "conference" inside a picture prompt, so a reword can fail or pass it without the picture changing.

## Self-check table (channel/FIRST_CUT.md, sixteen lines), 247 body pictures
"yes" = passes; "no, fixed" = failed and was mended; "NO" = still fails; "-" = does not apply (line 16: no one product to keep alike).
Counts: 1 src: 1 fixed, 2 who: 27 fixed, 3 num: 2 fixed, 7 letters: 6 fixed, 8 people: 1 fixed, 10 cards: 1 fixed, 11 year: 8 fixed, 12 object: 10 fixed, 2 left, 13 edges: 3 fixed, 15 dates: 2 fixed.

| id | time | words spoken | 1 src | 2 who | 3 num | 4 period | 5 mark | 6 hands | 7 letters | 8 people | 9 twice | 10 cards | 11 year | 12 object | 13 edges | 14 fill | 15 dates | 16 product |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| or_p03_01 | 0:32.4 | In that partnership, Ellison's Oracle builds the data centres, | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | - |
| or_p03_02 | 0:36.2 | great halls of computers, | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | - |
| or_p03_03 | 0:37.6 | and OpenAI, which Sam Altman runs, | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | - |
| or_p03_04 | 0:40.2 | is the customer that pays to use them. | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | - |
| or_p03_05 | 0:42.6 | The terms aren't public, so we can't say who pays how much, or when. | yes | no, fixed | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | - |
| or_p04_01 | 0:47.1 | Much of what Oracle sells is still support for software its customers  | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | no, fixed | yes | yes | - |
| or_p04_02 | 0:52.3 | What OpenAI uses is a newer part of the business, renting out computin | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | - |
| or_p05_01 | 0:57.9 | At 82, Ellison is still Oracle's executive chair | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | - |
| or_p05_02 | 1:01.8 | and technology chief. | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | - |
| or_p05_03 | 1:03.8 | In September 2026 he held 38.2 percent of the company, more than a thi | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | - |
| or_p05_04 | 1:09.3 | so what happens to Oracle happens to him. | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | - |
| or_p06_01 | 1:12.4 | His story starts with a young man giving up on what everyone wanted hi | yes | no, fixed | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | - |
| or_p07_01 | 1:17.3 | Larry Ellison was born in New York City in 1944. | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | - |
| or_p07_02 | 1:21.5 | His mother was 19 and unmarried, | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | - |
| or_p07_03 | 1:23.8 | and at nine months old he went to relatives in Chicago, who adopted hi | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | no, fixed | yes | yes | yes | yes | - |
| or_p07_04 | 1:27.9 | "I believed until I was twelve years old that I was not adopted," | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | - |
| or_p07_05 | 1:31.0 | he said in an interview in 1997. | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | - |
| or_p08_01 | 1:33.6 | Almost everyone who mattered to him wanted him to be a doctor, | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | - |
| or_p08_02 | 1:37.0 | and he couldn't turn himself into that person. | yes | no, fixed | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | - |
| or_p08_03 | 1:39.7 | In 2016, speaking to a crowd of graduates, he told them what he did ab | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | - |
| or_p08_04 | 1:44.1 | "So I decided to stop trying." | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | - |
| or_p08_05 | 1:46.5 | He was 21 when he left college, | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | - |
| or_p08_06 | 1:48.9 | packed everything he owned into his car and drove to California. | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | - |
| or_p09_01 | 1:53.0 | His marriage didn't last either. "She told me I lacked ambition," | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | - |
| or_p09_02 | 1:57.1 | he told the graduates, about the wife who divorced him. | yes | no, fixed | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | - |
| or_p10_01 | 1:59.8 | What he could do was write programs. As a teenager, he said, he'd foun | yes | no, fixed | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | - |
| or_p10_02 | 2:05.0 | tenured professor was making. | yes | no, fixed | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | - |
| or_p11_01 | 2:07.1 | In 1977, he found something worth trying. | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | - |
| or_p11_02 | 2:10.9 | IBM had published the idea for a new kind of database, | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | - |
| or_p11_03 | 2:14.1 | a better way for computers to store facts and find them again. | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | - |
| or_p11_04 | 2:17.8 | Ellison and three other men set out to build one. | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | - |
| or_p11_05 | 2:20.2 | He put in 1,200 dollars, all the money in his pocket. | yes | no, fixed | yes | yes | yes | yes | no, fixed | yes | yes | yes | no, fixed | yes | yes | yes | yes | - |
| or_p12_01 | 2:24.2 | The experts said that such a database could be built, | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | - |
| or_p12_02 | 2:27.4 | but that it would never be fast enough to be useful. | yes | no, fixed | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | - |
| or_p12_03 | 2:30.1 | "I thought all those so-called | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | - |
| or_p12_04 | 2:31.5 | computer experts were wrong," Ellison said. | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | - |
| or_p13_01 | 2:34.8 | The experts weren't the only ones to beat. | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | - |
| or_p13_02 | 2:37.1 | The four men wanted to reach the market before IBM, | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | - |
| or_p13_03 | 2:40.1 | with IBM's own idea. | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | - |
| or_p13_04 | 2:42.5 | Years later, Ellison could say, "And in fact we did." | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | - |
| or_p13_05 | 2:45.6 | Oracle brought out its database in June 1979, | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | NO | yes | yes | yes | - |
| or_p13_06 | 2:49.0 | and IBM's first one didn't follow until February 1982. | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | - |
| or_p14_01 | 2:53.6 | Being first didn't pay the bills, though. | yes | yes | yes | yes | yes | yes | no, fixed | yes | yes | yes | yes | yes | yes | yes | yes | - |
| or_p14_02 | 2:56.2 | The first customer, in 1979, was the CIA, the US spy agency. | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | no, fixed | yes | yes | yes | - |
| or_p14_03 | 3:01.2 | The first copy sold for 48,000 dollars, | yes | no, fixed | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | - |
| or_p14_04 | 3:03.8 | and Ellison said the money took nine months to arrive. | yes | no, fixed | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | - |
| or_p15_01 | 3:06.5 | Then the company grew. | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | no, fixed | yes | yes | yes | - |
| or_p15_02 | 3:08.7 | "I never expected the company to grow beyond 50 people," Ellison told  | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | - |
| or_p15_03 | 3:13.8 | Yet Mike Humphries, who worked there in the 1980s, | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | - |
| or_p15_04 | 3:16.9 | remembered Ellison's goal, which was to double sales every year. | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | no, fixed | yes | yes | yes | - |
| or_p16_01 | 3:21.0 | Ellison remembered running a company with thousands of people, | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | - |
| or_p16_02 | 3:24.3 | "growing so fast that it was impossible for anyone to control". | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | - |
| or_p16_03 | 3:27.8 | "It was like sailing in a hurricane," he said. | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | - |
| or_p16_04 | 3:30.4 | Then, in 1986, Oracle sold its shares | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | no, fixed | yes | yes | yes | yes | - |
| or_p16_05 | 3:33.5 | to the public for the first time. | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | - |
| or_p17_01 | 3:35.9 | Four years later, in 1990, Oracle's numbers stopped adding up. | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | - |
| or_p17_02 | 3:41.1 | It had first reported a profit of 117.4 million dollars for the year t | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | - |
| or_p17_03 | 3:48.3 | Almost a third of that profit was later taken back out, | yes | no, fixed | yes | yes | yes | yes | yes | yes | yes | yes | yes | NO | yes | yes | yes | - |
| or_p17_04 | 3:51.7 | along with sales it had already counted. | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | - |
| or_p18_01 | 3:54.9 | Then the cash ran short. | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | no, fixed | yes | yes | yes | - |
| or_p18_02 | 3:57.2 | In the year to May 1991, the debt Oracle had to repay soon went from | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | - |
| or_p18_03 | 4:02.0 | 42.5 million dollars to 180.1 million. | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | - |
| or_p18_04 | 4:06.9 | That January, its banks cut its line of credit, the most they would le | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | - |
| or_p18_05 | 4:12.5 | Ken Jacobs, an early employee, later said the company had | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | - |
| or_p18_06 | 4:16.0 | "a near death experience because of its aggressive accounting", | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | - |
| or_p18_07 | 4:18.8 | and that it needed cash just to meet payroll. | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | - |
| or_p19_01 | 4:21.6 | It got so close that Ellison's own finance chief told him the company | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | no, fixed | yes | yes | yes | yes | - |
| or_p19_02 | 4:25.7 | was teetering on bankruptcy. That's how one reporter heard him tell it | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | - |
| or_p19_03 | 4:30.0 | at that 2007 conference. | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | - |
| or_p20_01 | 4:32.7 | He took the blame, too, as the man who had driven it into that wall. | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | - |
| or_p20_02 | 4:36.9 | And in 1997, he said what had gone wrong. | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | - |
| or_p20_03 | 4:39.8 | "We were having serious management problems all over the place." | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | - |
| or_p20_04 | 4:43.0 | The managers were still the people who had built Oracle with him when  | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | - |
| or_p20_05 | 4:48.6 | "I had to ask people who I had worked with for a decade to leave. I ha | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | - |
| or_p21_01 | 4:54.0 | "I had no choice," he said, because otherwise there wouldn't be any Or | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | no, fixed | yes | yes | yes | yes | - |
| or_p21_02 | 4:59.0 | "And if I couldn't make that decision, then I had to go." | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | no, fixed | yes | yes | yes | yes | - |
| or_p22_01 | 5:02.0 | Oracle ended the year to May 1991 with a loss of 12.4 million dollars, | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | - |
| or_p22_03 | 5:09.1 | That year, Ellison gave Forbes his own verdict. | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | - |
| or_p22_04 | 5:11.7 | "You pay a price for growing too rapidly." | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | - |
| or_p23_01 | 5:14.7 | But Oracle lived. In December 1991, | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | - |
| or_p23_02 | 5:18.3 | a Japanese steel maker, Nippon Steel, lent it money, | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | - |
| or_p23_03 | 5:22.1 | and in 1992 came the new version of its database | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | - |
| or_p23_04 | 5:25.4 | that Jacobs says saved the company. | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | no, fixed | yes | yes | yes | yes | - |
| or_p24_01 | 5:28.1 | The trouble over its books lasted longer. | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | - |
| or_p24_02 | 5:30.8 | In 1993, Oracle settled with the SEC, the US markets regulator, | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | - |
| or_p24_03 | 5:35.4 | without admitting any wrongdoing. | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | - |
| or_p24_04 | 5:37.2 | The SEC had alleged that weak accounting controls made Oracle's report | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | - |
| or_p24_05 | 5:41.7 | but it alleged no fraud, Oracle said. | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | - |
| or_p25_01 | 5:44.6 | By then, Oracle was making money again, | yes | no, fixed | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | - |
| or_p25_02 | 5:47.0 | with a profit of 283.7 million dollars in the year to May 1994. | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | - |
| or_p25_03 | 5:53.6 | Ellison wanted the top spot too, and in 1997 he said his job was | yes | no, fixed | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | - |
| or_p25_04 | 5:58.2 | "to become the number one software company in the world. | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | - |
| or_p25_05 | 6:01.3 | That's my job, that's what I'm paid for." | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | - |
| or_p26_01 | 6:03.8 | Then another new idea came along, | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | - |
| or_p26_02 | 6:06.3 | cloud computing, which means renting computers over the internet. | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | - |
| or_p26_03 | 6:10.3 | In September 2008, Ellison said what he made of all the talk. | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | - |
| or_p26_04 | 6:14.8 | "It's really complete gibberish." | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | - |
| or_p27_01 | 6:17.2 | The man who had made his name by ignoring the experts | yes | no, fixed | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | - |
| or_p27_02 | 6:20.0 | was now the expert himself. | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | - |
| or_p27_03 | 6:22.3 | In fairness, by 2012 he had stopped fighting the word cloud. | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | no, fixed | yes | yes | yes | - |
| or_p28_01 | 6:26.7 | In September 2014, after 37 years, Ellison gave up the chief executive | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | - |
| or_p28_02 | 6:32.1 | and became chairman and technology chief. | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | - |
| or_p28_03 | 6:34.8 | That summer, renting out computing power, the business OpenAI now uses | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | - |
| or_p28_04 | 6:39.5 | brought in less than 2 cents of every dollar Oracle sold. | yes | no, fixed | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | - |
| or_p29_01 | 6:43.6 | To see how Oracle had done since the wall, | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | - |
| or_p29_06 | 6:45.9 | we pulled its yearly sales out of its filings. | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | - |
| or_p29_02 | 6:48.7 | From about 1 billion dollars in the year to May 1991, they had grown t | yes | no, fixed | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | - |
| or_p29_03 | 6:57.2 | But the next four years added only 7 percent. | yes | no, fixed | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | - |
| or_p29_04 | 7:00.2 | Our reading is that Oracle was paying for coming late to the cloud, | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | - |
| or_p29_05 | 7:03.7 | though the figures alone can't show why. | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | - |
| or_p30_01 | 7:06.5 | Then, in June 2024, Ellison put his name to a statement that began, | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | - |
| or_p30_02 | 7:10.7 | "The race to build the world's | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | - |
| or_p30_03 | 7:12.7 | greatest large language model is on". | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | - |
| or_p30_04 | 7:15.7 | That's the kind of software behind ChatGPT, | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | - |
| or_p30_05 | 7:18.1 | and the race, he said, was "fueling unlimited demand" for Oracle's mac | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | - |
| or_p30_06 | 7:23.2 | OpenAI turned to them that month, but only by a side door, as extra ro | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | - |
| or_p31_01 | 7:28.1 | Seven months later, Oracle came in by the front door. | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | - |
| or_p31_02 | 7:31.4 | On 21 January 2025, Ellison stood at the White House | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | - |
| or_p31_03 | 7:35.3 | with Sam Altman to launch Stargate, a new company | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | - |
| or_p31_04 | 7:38.2 | that would build data centres for OpenAI. Oracle was one of its first  | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | - |
| or_p31_05 | 7:43.0 | There were already 10 buildings going up in Texas, | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | no, fixed | yes | yes | yes | - |
| or_p31_06 | 7:46.4 | Ellison said, "but that will expand to 20". | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | - |
| or_p32_01 | 7:49.5 | And Texas was only the start. That July, OpenAI and Oracle made the ag | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | - |
| or_p32_02 | 7:55.8 | to build much more for Stargate. | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | - |
| or_p32_03 | 7:58.5 | Ellison, at 80, was still Oracle's chairman and technology chief. | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | - |
| or_p32_04 | 8:03.0 | In September, Oracle told investors that its signed orders had jumped  | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | - |
| or_p32_05 | 8:07.4 | 455 billion dollars, | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | - |
| or_p32_06 | 8:10.0 | more than four times what they were a year before. | yes | no, fixed | yes | yes | yes | yes | yes | yes | yes | yes | yes | no, fixed | yes | yes | yes | - |
| or_p32_07 | 8:13.0 | "People are running out of inferencing capacity," Ellison told them on | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | - |
| or_p32_08 | 8:17.5 | meaning computers to run AI once it has been trained. | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | - |
| or_p32_09 | 8:20.7 | The man who had called the talk of the cloud gibberish was now telling | no, fixed | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | - |
| or_p32_10 | 8:24.9 | enough computers to go round. | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | no, fixed | yes | yes | yes | - |
| or_p33_01 | 8:27.0 | On 22 September 2025, Oracle | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | - |
| or_p33_02 | 8:30.3 | named two new chief executives, and Ellison stayed on. | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | - |
| or_p33_03 | 8:34.6 | "Humanity is investing enormous resources | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | - |
| or_p33_04 | 8:37.0 | in the race to advance Artificial Intelligence," he wrote that day. | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | - |
| or_p33_05 | 8:40.7 | "Oracle Cloud Infrastructure is playing a major part in that effort." | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | - |
| or_p34_01 | 8:44.3 | The next day, OpenAI made public its own number for July's agreement,  | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | no, fixed | - |
| or_p34_02 | 8:50.1 | That's the size of a partnership between the two companies, and not th | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | - |
| or_p34_03 | 8:55.6 | Over five years, by our sum, it averages 60 billion a year. | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | - |
| or_p34_04 | 8:59.8 | OpenAI, by its own count, ended 2025 | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | - |
| or_p34_05 | 9:03.0 | selling at a pace of more than 20 billion dollars a year. | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | - |
| or_p34_06 | 9:07.1 | So one average year of this partnership is about three times what Open | yes | no, fixed | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | - |
| or_p35_01 | 9:15.8 | We haven't found Ellison saying why, in his eighties, he would build o | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | - |
| or_p35_02 | 9:20.7 | what happens if a customer can't pay. | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | - |
| or_p35_03 | 9:23.1 | But back in 1997, he did say what keeps him working. | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | - |
| or_p35_04 | 9:26.7 | "Whenever I feel even remotely close to being at risk of failure, | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | - |
| or_p35_05 | 9:30.0 | I can't stop working." | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | - |
| or_p36_01 | 9:32.0 | The 300 billion is announced, but it isn't in the Oracle filings we se | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | - |
| or_p36_02 | 9:37.0 | Oracle's report of December 2026 never mentions OpenAI and speaks only | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | - |
| or_p36_03 | 9:44.6 | That month, Oracle's finance chief, Hilary Maxson, | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | - |
| or_p36_04 | 9:47.6 | said OpenAI is counted in the orders, but gave no figure. | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | - |
| or_p37_01 | 9:51.4 | What the filings do show is growth. | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | - |
| or_p37_02 | 9:54.4 | In the year to May 2026, sales from renting out computing power | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | no, fixed | yes | yes | yes | - |
| or_p37_03 | 9:58.7 | rose 77 percent. | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | - |
| or_p37_04 | 10:00.8 | But Oracle has to build before it can sell, | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | - |
| or_p37_05 | 10:03.4 | and the bill was growing. | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | - |
| or_p38_01 | 10:05.6 | Against that bill stood a pile of signed orders, | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | - |
| or_p38_02 | 10:08.8 | work that customers have agreed to buy and Oracle hasn't delivered yet | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | - |
| or_p38_03 | 10:12.5 | By 30 November 2026, the pile stood at 638 billion dollars, | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | - |
| or_p38_04 | 10:17.7 | from all its customers and not just OpenAI. | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | - |
| or_p38_05 | 10:21.3 | Oracle itself expects most of it to become sales only after more than  | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | - |
| or_p39_01 | 10:26.5 | In 1991, Ellison had said " | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | - |
| or_p39_02 | 10:29.1 | you pay a price for growing too rapidly", | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | - |
| or_p39_03 | 10:31.7 | and this time Oracle is paying up front. | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | - |
| or_p39_04 | 10:34.2 | From June to November 2026, for every 100 dollars of sales, | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | - |
| or_p39_05 | 10:39.0 | Oracle spent 143 dollars on equipment and buildings. | yes | no, fixed | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | - |
| or_p39_06 | 10:43.0 | Even with some customers paying in advance, the building took far more | yes | no, fixed | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | - |
| or_p40_01 | 10:49.8 | So Oracle turned to investors. | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | - |
| or_p40_02 | 10:52.3 | After years of buying back its own shares, it was now selling new ones | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | no, fixed | yes | yes | - |
| or_p40_03 | 10:56.4 | and borrowing more through bonds, which are loans from investors that  | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | - |
| or_p41_01 | 11:01.7 | To see how heavy that load is, we divided what Oracle owed by a year o | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | - |
| or_p41_02 | 11:07.2 | At the end of May 1991, with Ellison as chief executive, Oracle owed | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | - |
| or_p41_03 | 11:11.1 | 19 cents for every dollar it sold in a year. | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | - |
| or_p41_04 | 11:14.1 | At the end of November 2026, with Ellison still at the top, it owed 1  | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | - |
| or_p41_05 | 11:20.1 | Back then, a year of sales would have covered the debt several times o | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | - |
| or_p41_06 | 11:24.2 | Now it wouldn't cover it once, and that leaves out today's leases. | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | - |
| or_p42_01 | 11:28.3 | That debt isn't the cost of one deal, though. | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | - |
| or_p42_02 | 11:30.9 | It's the whole company's, and it was already well over half that size  | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | - |
| or_p42_03 | 11:37.1 | And there's one big difference from 1991. | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | - |
| or_p42_04 | 11:40.4 | Oracle is making money now, with a profit of 9.7 billion dollars | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | - |
| or_p42_05 | 11:44.5 | in the six months to November 2026. | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | - |
| or_p42_06 | 11:48.1 | It can do that while the building takes all that cash, because a build | yes | no, fixed | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | - |
| or_p42_07 | 11:54.0 | over the years it's in use. | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | - |
| or_p43_01 | 11:56.3 | A profit like that depends on customers paying, | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | - |
| or_p43_02 | 11:59.4 | and Oracle's yearly report says what happens if a big one can't. | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | - |
| or_p43_03 | 12:03.7 | Oracle, it says, "could be locked into multi-year commitments for exce | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | - |
| or_p43_04 | 12:09.0 | So it could be stuck paying for buildings it doesn't need. | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | - |
| or_p44_01 | 12:12.1 | As well as building data centres, Oracle rents them from others. | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | - |
| or_p44_02 | 12:15.6 | Think of a man who rents a whole building for many years | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | - |
| or_p44_03 | 12:18.3 | and lets it out to guests who have signed for fewer. | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | - |
| or_p44_04 | 12:21.2 | If they leave, he still owes the rent. | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | - |
| or_p44_05 | 12:23.6 | By 30 November 2026, Oracle had signed 263 billion dollars | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | - |
| or_p44_06 | 12:28.8 | of leases that hadn't started yet, nearly all for data centres. | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | - |
| or_p44_07 | 12:33.2 | That's nearly three times what it expects to sell in its year to May 2 | yes | no, fixed | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | no, fixed | yes | yes | - |
| or_p44_08 | 12:38.4 | The leases run for 15 to 19 years, while the partnership OpenAI announ | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | - |
| or_p44_09 | 12:43.4 | Oracle itself says its leases and customers' contracts typically don't | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | - |
| or_p45_01 | 12:48.0 | Oracle has answers. Its yearly report says no customer made up a tenth | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | - |
| or_p45_02 | 12:57.0 | But that says nothing about the years ahead. | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | - |
| or_p45_03 | 12:59.4 | And when Microsoft gave back a group of chips, | yes | yes | yes | yes | yes | yes | yes | no, fixed | yes | yes | yes | yes | yes | yes | yes | - |
| or_p45_04 | 13:02.0 | Oracle says it resold them at a higher price before they had even been | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | - |
| or_p46_01 | 13:08.0 | Demand hasn't stopped. In the three months to November 2026, | yes | yes | no, fixed | yes | yes | yes | no, fixed | yes | yes | no, fixed | yes | yes | yes | yes | yes | - |
| or_p46_02 | 13:12.9 | Oracle signed 42 billion dollars of new cloud contracts, | yes | yes | no, fixed | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | - |
| or_p46_03 | 13:16.6 | with Google, Meta and others. | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | - |
| or_p46_04 | 13:19.0 | Even so, more orders left the pile than came in, and it shrank by abou | yes | no, fixed | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | - |
| or_p46_05 | 13:25.2 | Oracle gives two reasons. Some orders turned into sales, as it says ha | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | - |
| or_p46_06 | 13:31.2 | And it took some contracts out, because a US rule of November 2026 res | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | - |
| or_p46_07 | 13:38.5 | for customers based in certain places. | yes | yes | yes | yes | yes | yes | no, fixed | yes | yes | yes | yes | no, fixed | yes | yes | yes | - |
| or_p46_08 | 13:40.9 | Its finance chief said new contracts replaced most of their value by t | yes | no, fixed | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | - |
| or_p46_09 | 13:49.2 | So an order can leave the pile without becoming a sale. | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | - |
| or_p47_01 | 13:52.3 | Ellison has his own fortune riding on this. | yes | no, fixed | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | - |
| or_p47_02 | 13:55.5 | In September 2026, about 36 of every 100 of his Oracle shares | yes | no, fixed | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | - |
| or_p47_03 | 14:00.2 | were pledged as security for his personal loans. | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | - |
| or_p47_04 | 14:03.5 | Some shareholders have told Oracle that worries them, | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | - |
| or_p47_05 | 14:06.3 | while a committee of its board sees no material risk, | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | - |
| or_p47_06 | 14:09.5 | so none big enough to matter. | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | - |
| or_p48_01 | 14:11.5 | And Ellison has said what has to happen. | yes | yes | yes | yes | yes | yes | no, fixed | yes | yes | yes | yes | yes | yes | yes | yes | - |
| or_p48_02 | 14:13.8 | On that same call in September 2025, he told investors that in the end | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | - |
| or_p48_03 | 14:18.3 | all the money being spent on training artificial intelligence " | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | - |
| or_p48_04 | 14:21.0 | is going to have to be translated into products that are sold". | yes | yes | yes | yes | yes | yes | no, fixed | yes | yes | yes | yes | yes | yes | yes | yes | - |
| or_p49_01 | 14:24.8 | Nobody knows yet whether that will happen. | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | - |
| or_p49_02 | 14:27.5 | Back in 2016, talking about his first big idea, Ellison gave those gra | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | no, fixed | - |
| or_p49_03 | 14:32.8 | a warning. | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | - |
| or_p49_04 | 14:33.9 | "When people start telling you that you're crazy, | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | - |
| or_p49_05 | 14:36.3 | you just might be on to the most important innovation in your life. | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | no, fixed | yes | yes | yes | yes | - |
| or_p49_06 | 14:39.8 | Of course, the other possibility is you're crazy." | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | - |
| or_p50_01 | 14:43.7 | So is Larry Ellison heading for the same wall? On this record, our ans | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | - |
| or_p50_02 | 14:48.4 | What's the same is that his company is growing fast and needs other pe | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | - |
| or_p50_03 | 14:52.7 | What's different is where the danger lies. | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | - |
| or_p50_04 | 14:55.9 | Last time, sales it had already reported came back out, it was | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | - |
| or_p50_05 | 14:59.3 | losing money, and its banks were pulling back. | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | - |
| or_p50_06 | 15:02.1 | This time it's making money, and from June to November 2026 | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | - |
| or_p50_07 | 15:05.8 | investors put more in, at a price. | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | - |
| or_p50_08 | 15:08.7 | But it owes far more for each dollar it sells, and | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | - |
| or_p50_09 | 15:12.2 | the danger is still ahead, in sales that may never come after the buil | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | - |
| or_p51_01 | 15:16.9 | Three things could change that answer. | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | - |
| or_p51_02 | 15:19.4 | Oracle expects that in the second half of its year to May 2028, | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | - |
| or_p51_03 | 15:23.4 | its business will bring in more cash than its building takes. | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | - |
| or_p51_04 | 15:26.8 | Its next results, expected on 11 March 2027, | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | - |
| or_p51_05 | 15:30.8 | could show whether orders are leaving because customers can't pay. | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | - |
| or_p51_06 | 15:34.7 | And OpenAI has filed papers to sell its shares, still confidential, | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | - |
| or_p51_07 | 15:39.2 | which could show the real terms of the deal. | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | - |
| or_p52_01 | 15:41.8 | In that 2016 speech, Ellison looked back on his own years in Silicon V | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | - |
| or_p52_02 | 15:46.9 | "Like any ongoing adventure, I have no idea how it ends," he said. | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | - |
| or_p52_03 | 15:50.8 | Every figure here comes from a source named on screen, or is our own s | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | - |
| or_p52_04 | 15:55.7 | This video is for education only, not investment advice. | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | - |
| or_p52_05 | 16:00.6 | Do you think Oracle will get paid in time? | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | - |
