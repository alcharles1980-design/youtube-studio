"""One source for the script, its Sources section and the proposed says (scriptwriter, 31 Dec 2026, draft 6; draft 5's version is in git, commit 16a12121).
usage: python3 drafts/build_draft.py   (from the video folder) writes drafts/script_draft6.md and drafts/says_proposed_draft6.yaml; with --land also script.md
Each spoken sentence carries the ledger rows it rests on; "" = narration, a question or our own opinion."""
import re, sys, yaml, pathlib
V = pathlib.Path(__file__).resolve().parents[1]
S = []
def sec(t): S.append((t, []))
def p(note, *sents): S[-1][1].append((note, sents))

NOPIC = 'No drawn person (R6).'
sec('Hook')
p(f'Number scene: a counter climbs to $275 MILLION, tag ONE CUSTOMER, THREE MONTHS TO 31 OCTOBER 2026, stamp OUR SUM: 51% OF $540.2M; beside it, to the same scale, a slightly smaller bar, ALL OF CREDO, SAME THREE MONTHS OF 2025: $268.0M; MEANS line on screen: "MEANS: ONE BUYER OUTGREW THE WHOLE COMPANY OF A YEAR BEFORE". Source: Credo Form 10-Q, 2 Dec 2026; our sum.',
  ("In the three months to October 2026, one customer bought about 275 million dollars' worth of equipment from Credo, a company whose trademark is a purple copper cable.", 'c45 c63'),
  ("That's half of everything Credo sold, and more than its total in the same months a year before.", 'c26 c46'))
p('The filing\'s customer table, the line CUSTOMER A 51% lit, the name space blank; then a telephone on a long table, tag CALL WITH INVESTORS, 1 DECEMBER 2026, small print READ IN THREE THIRD-PARTY TRANSCRIPTS, NOT HEARD; the two papers slide together with the stamp OUR READING. '+NOPIC+' Source: Credo Form 10-Q, 2 Dec 2026; transcripts of the 1 Dec 2026 call.',
  ("Credo's filing says only Customer A.", 'c26 c28'),
  ("But in December 2026 its chief, Bill Brennan, said the customer that surged was xAI, Elon Musk's AI company, so we read Customer A as xAI.", 'c04'))
p('The question card over two cables on a dark floor, one glowing with light, one plain: WHY COPPER? then HOW SAFE IS THE SELLER?',
  ("So why did Musk's AI company trade links made of light for a copper cable, and how safe is the company that sells it?", ''))
p('The two cables again; the plain one is picked out, stamp TOLD BY THE SELLER; under it a small list: THE SWITCH, THE REASON.',
  ('Most of what we know about the switch comes from Brennan, who sells the cable, so weigh it that way.', ''))

sec('Promise')
p('The purple cable laid along a data-hall floor, its far end in view; tag UP TO 7 METRES, ABOUT 23 FEET, small print FEET: OUR SUM (c77); a tape measure beside it; card CABLES OF ALL LENGTHS: OVER 90% OF THE GROWTH ON A YEAR BEFORE (c137), small print NOT IN THE FILING: HOW MUCH OF THE $275 MILLION WAS THIS CABLE (c239). Hold on the end of the cable. Source: Credo Form 10-K, 15 Jun 2026; Credo Form 10-Q, 2 Dec 2026.',
  ("The cable is seven metres long at most, about 23 feet.", 'c64 c77'),
  ("Credo's filing doesn't say how much of the 275 million came from it, but cables of this kind, at every length, brought in over 90 percent of the company's growth on the year before.", 'c45 c137 c239'))
p('Cutaway drawing of one plug: thin copper wire, an ordinary connector, a small chip inside; then the analogy, a runner at each end of a path, one reading a smudged note and writing it out fresh; stamp OUR PICTURE OF IT. Source: Credo website, 28 Apr 2026.',
  ("The wire itself is thin copper with an ordinary plug at each end, and each plug holds a chip that cleans up the signal.", 'c60 c61'),
  ('Picture a runner at each end of the wire, who reads a smudged note and writes it out fresh.', ''))
p('Two older cables side by side: a short thick copper one, tag SHORT AND THICK, and one carrying light, tag COSTS MORE, USES MORE POWER, stamp IN CREDO\'S WORDS; then an arrow turning from light to copper over a gap between two cabinets, tag UP TO 7 METRES, stamp THE SELLER\'S CLAIM. Source: Credo Form 10-K, 15 Jun 2026; Credo website, 28 Apr 2026.',
  ("There are two older choices, as Credo tells it.", 'c65'),
  ("One is a plain copper cable, short and thick.", 'c65'),
  ("The other sends the signal as light, which costs more and uses more power.", 'c65'),
  ("You may have heard that light has already beaten copper in AI.", ''),
  ("But between racks, the tall frames that hold the machines, Credo says its copper is now replacing light, up to seven metres.", 'c62 c229'))
p('A bar of $540.2M, THREE MONTHS TO 31 OCTOBER 2026; 29 of 100 coins slide aside, tag NET PROFIT $157.0M (c132); card WHO MAKES THE CABLES: BIZLINK, CABLES; TSMC, CHIPS (c161, c162); MEANS line on screen: "MEANS: MORE THAN A QUARTER OF SALES IS LEFT AS PROFIT". Two cards only. Source: Credo results, 1 Dec 2026; Form 10-Q, 2 Dec 2026; Form 10-K, 15 Jun 2026.',
  ("In all, Credo sold 540 million dollars' worth in the three months to October 2026, and about 29 of every 100 dollars was left as profit.", 'c37 c133'),
  ('The seven-metre cable, Brennan says, began with a customer who came to Credo very frustrated.', 'c12 c18'))

sec('Chapter 1: Eighteen racks')
p('Chapter card 1, EIGHTEEN RACKS; then a long, half-empty row of 18 cabinets joined by glowing links; his words written across it, "THEY WERE USING ALL OPTICS PREVIOUSLY", BILL BRENNAN, CREDO\'S WEBSITE, PAGE DATED 10 DECEMBER 2025 (c22). '+NOPIC+' Source: Credo website, 10 Dec 2025.',
  ('"They were using all optics previously", Brennan says of that customer, on a page of Credo\'s website dated December 2025.', 'c22'),
  ("In plain words, every one of its links ran on light.", 'c22'),
  ("The page leaves the customer's name out.", 'c22'))
p('Two papers side by side, WEBSITE: NO NAME and BANK CONFERENCE, 10 DECEMBER 2025: XAI, stamp SAME STORY: OUR MATCH; small print READ IN A TRANSCRIPT, NOT HEARD; then a calendar turning back to SPRING 2024 and a borrowed hall, tag ANOTHER DATA CENTRE, BY HIS ACCOUNT. '+NOPIC+' Source: Credo website, 10 Dec 2025; Barclays conference transcript, 10 Dec 2025; Goldman Sachs conference transcript, 10 Sep 2026.',
  ("But that same month, on stage at the Barclays technology conference, he told the story again, and there the customer was xAI.", 'c12'),
  ('By his account, xAI had come to Credo about 18 to 20 months before that, so around the spring of 2024.', 'c12 c246'),
  ("At the time, its row of machines stood in another data centre, before xAI moved into its own.", 'c16'))
p('The same row; one link blinks off and on, tag A FLAP; every machine in the row goes dark, then a marker slides back along a line to LAST SAVED POINT; card UP TO 30 MINUTES AND UP TO $200,000 EACH TIME, small print AN OUTSIDE ANALYST\'S ESTIMATE, 650 GROUP, IN CREDO\'S RELEASE, 10 OCTOBER 2024 (c71). '+NOPIC+' Source: Barclays conference transcript, 10 Dec 2025; Goldman Sachs conference transcript, 10 Sep 2026; Credo release, 10 Oct 2024.',
  ('The row was 18 racks long, tied together by light.', 'c12'),
  ('Again and again a link would let go for a moment and come straight back, which engineers call a flap.', 'c17'),
  ("That sounds harmless, but training an AI takes thousands of chips, all working together as one big computer.", 'c228'),
  ("The first link out of each chip has no spare, Brennan says, and losing one can send the whole job back to its last saved point.", 'c69 c70'))
p('His words across the dark row, "FIGHTING LINK FLAPS CONSTANTLY", BILL BRENNAN, CREDO\'S WEBSITE, PAGE DATED 10 DECEMBER 2025 (c21); then a clock face of 100 hours with 30 shaded, MEANS line on screen: "MEANS: UP TO 30 OF EVERY 100 HOURS LOST". '+NOPIC+' Source: Credo website, 10 Dec 2025.',
  ('He says the customer was losing "about 20 to 30% of their productivity" because it was "fighting link flaps constantly".', 'c21'),
  ('At worst, that\'s 30 hours of every 100 gone.', 'c21'))
p('A page headed WHY DO THEY DROP?, stamp NO EXPLANATION FOUND FROM XAI; beside it Credo\'s page, card MANY CAUSES: HEAT, FAULTY PARTS, DAMAGE WHEN FITTED, SOFTWARE (c240), small print LINKS OF LIGHT IN GENERAL, NOT XAI\'S SITE. Source: Credo website, 10 Dec 2025.',
  ("A link of light can drop for many reasons, and Credo's own site lists heat, faulty parts, damage during fitting and even software.", 'c240'))
p('The back of a data hall, plain buckets full of small metal plug-in parts, no shop logo; his words across it, no drawn person (R6): "THEY\'RE FULL OF OPTICS", STEVE MANLEY, ORACLE, ON CREDO\'S WEBSITE (c73); small card NO PROBLEM AT 2,000 MACHINES, A BIG ONE AT 20,000, HIS POINT (c72, c247, c248). Source: Credo website, 10 Dec 2025.',
  ("And xAI wasn't alone.", 'c72'),
  ("The same site quotes a network engineer from Oracle, Steve Manley, who has much the same trouble.", 'c72 c73'),
  ("What wasn't a problem in a smaller system, he says, becomes a very big one when it's ten times the size.", 'c72 c235'),
  ('At the back of a data hall he sees buckets of the plug-in parts that send and receive the light.', 'c73'),
  ('"They\'re full of optics", he says, and nobody can tell him what\'s wrong with any of them.', 'c73 c226'))
p('The long row folds up: 18 RACKS becomes 6 RACKS, pipes of coolant running through them; one purple cable stretches from 3 METRES to 7 METRES and touches the last cabinet; stamp BRENNAN\'S ACCOUNT; MEANS line on screen: "MEANS: A SHORTER ROW NEEDS A SHORTER WIRE". Source: Credo website, 10 Dec 2025; Barclays conference transcript, 10 Dec 2025; Goldman Sachs conference transcript, 10 Sep 2026; BofA conference transcript, 4 Jun 2026.',
  ('Then xAI changed the shape of its row.', 'c13'),
  ('With liquid cooling it could pack the machines much tighter, and 18 racks became 6.', 'c23 c13'),
  ('A shorter row needs a shorter wire, and that put copper back in the running.', ''),
  ('So, as Brennan tells it, xAI asked Credo to stretch its cable from three metres to seven, because seven would reach every link in the row.', 'c15 c18'),
  ("With cables that long, xAI told him, it could build a group of machines whose links don't drop.", 'c14'))
p('Two purple cables of the same length on a bench: 2018, 400G and 2024, 800G, small print 7 METRES BOTH TIMES; a dial turns from 400 to 800 and a plain copper wire beside it shrinks; stamp HIS ESTIMATE. Source: Credo Form 10-K, 23 Jun 2023; Credo release, 10 Oct 2024; Goldman Sachs conference transcript, 10 Sep 2025.',
  ('Back in 2018, Credo had already developed cables that reached seven metres, but they ran at half the speed.', 'c220 c225 c237'),
  ("A faster signal means a shorter copper cable, going by what Brennan says of the next step up, so this one had to be fast and long at once.", 'c75'))
p('A release on a desk, CREDO, 10 OCTOBER 2024, THE 7-METRE FAMILY; then a quiet row of six racks on purple cables, three tags in turn, BRENNAN, 1 JUNE 2026: THE ONLY ONE FULLY DEPLOYED (c09); 10 SEPTEMBER 2026: 99.9% UPTIME, XAI TOLD HIM (c20); 1 DECEMBER 2026: CHANGED WHOLESALE (c06); stamp THE SELLER SAYS SO. Source: Credo release, 10 Oct 2024; transcripts of the 1 Jun and 1 Dec 2026 calls; Goldman Sachs conference transcript, 10 Sep 2026.',
  ('On 10 October 2024, Credo launched its new family of seven-metre cables.', 'c01 c236'),
  ("By Brennan's account, they did the job.", ''),
  ('In June 2026 he said xAI was the only customer he could call fully deployed.', 'c09'),
  ("Later that year he said xAI had told him its machines were up nearly all the time, and that it had changed over wholesale, from light to copper.", 'c20 c06'))
p('A card with three blank lines, ORDER SIZE / WHERE THEY WENT / A FIGURE FOR HOW MUCH OF XAI RUNS ON THEM, stamp NOT FOUND, small print BRENNAN\'S WORDS: "FULLY DEPLOYED", NO FIGURE (c09); then one purple cable spanning six racks end to end; the words written along it, "THE STABLE TRANSPORT PLATFORM WE NEED TO BUILD SUCH MASSIVE SYSTEMS", MASSINE MERZOUK, NETWORK ENGINEER AT X, ASSISTING XAI, CREDO\'S RELEASE, 10 OCTOBER 2024 (c02). '+NOPIC+' Source: Credo release, 10 Oct 2024.',
  ("We found no figure for how much of xAI runs on these cables, and no words from Musk about them at all.", 'c09'),
  ("What we did find from xAI's side is one engineer, in Credo's own launch release.", 'c02'),
  ('Massine Merzouk, who worked at X and was assisting xAI, said the cables "offer the stable transport platform we need to build such massive systems".', 'c02'))

sec('Chapter 2: Laughed at')
p('Chapter card 2, LAUGHED AT; a workbench with a cut-open cable and a chip lying apart from it, stamp FIRST TRY: DID NOT WORK; then small cards FOUNDED 2008: JOB LAM, LAWRENCE CHENG, BOTH FROM MARVELL (c79 to c82) and BILL BRENNAN TAKES OVER, DECEMBER 2013, 11 YEARS AT MARVELL (c83, c84); small print FIRST PRODUCT CONTRACT AND FIRST DESIGN LICENCE: 2014 (c218); DESIGNS STILL 17% OF SALES, YEAR TO APRIL 2023 (c219). '+NOPIC+' Source: Barclays conference transcript, 10 Dec 2025; Credo proxy statement, 25 Aug 2026; Forms 10-K, 23 Jun 2023 and 15 Jun 2026.',
  ("The company that engineer was praising had failed the first time it tried to make a cable like this.", 'c90'),
  ('Two engineers from the chip company Marvell had founded Credo in 2008.', 'c79 c80 c81'),
  ("Brennan isn't one of them, but he'd spent 11 years at Marvell too, and he took over in December 2013.", 'c83 c84'),
  ("Credo's first approach to the cable didn't work, he says, because it wasn't thinking about taking charge of the whole product.", 'c90'))
p('The chip and the cable on the bench are joined into one, tag THE WHOLE CABLE; a calendar page 2018; then an empty meeting room, chairs pushed back, tag LAUGHED AT, BY HIS OWN ACCOUNT, LOOKING BACK ON 9 DECEMBER 2026. '+NOPIC+' Source: Barclays conference transcripts, 10 Dec 2025 and 9 Dec 2026.',
  ('So Brennan and his team made a bet.', 'c91'),
  ('Credo was a chip company, and now it would answer for the complete cable, and not only the chip inside it.', 'c91 c217'),
  ("Without that, he says, the product might never have existed, which would have left xAI with no cable to ask for.", 'c91'),
  ("Looking back in December 2026, he said that sure, they were laughed at, and even friendly rivals suggested it might not be the smartest move.", 'c92 c234'),
  ("But it played out, he said, just the way they'd thought.", 'c93'))
p('A line from 2018 to 2024, tag SIX YEARS, OUR SUM; then a trading screen, NASDAQ: CRDO, 27 JANUARY 2022, 10 DOLLARS A SHARE (c97, never beside a later price); two bars to scale, WHOLE YEAR TO APRIL 2022: $106.5M and THREE MONTHS TO OCTOBER 2026: $540.2M, stamp OUR SUM: ABOUT A FIFTH; then the company\'s sign with the word AI missing from it, small print BRENNAN, 11 DECEMBER 2024. '+NOPIC+' Source: Credo Form 10-K, 23 Jun 2023; prospectus, 27 Jan 2022; Barclays conference transcript, 11 Dec 2024; our sums.',
  ('The first of these cables came in 2018, so by the time xAI asked, Credo had been working on them for about six years.', 'c220 c222 c237'),
  ('In between, on 27 January 2022, its shares started trading on the Nasdaq stock market.', 'c96'),
  ("Credo's sales for that whole financial year were 106 million dollars, about a fifth of what it now sells in three months.", 'c98 c223'),
  ("And the thing that would change those numbers barely came up.", ''),
  ("When Credo listed its shares, Brennan said in December 2024, they weren't really talking about AI.", 'c99'))

sec('Chapter 3: Fifty-two percent')
p('Chapter card 3, FIFTY-TWO PERCENT; his words over a bright warehouse of boxed cables, "WE CONTINUE TO EXPECT WE WILL ACHIEVE AT LEAST $200 MILLION IN REVENUE", BILL BRENNAN, RESULTS RELEASE, 30 NOVEMBER 2022 (c208); then one box grows until it fills half the floor, tag ONE CUSTOMER: 52%, THREE MONTHS TO 28 JANUARY 2023, small print CREDO DID NOT SAY WHO. '+NOPIC+' Source: Credo release, 30 Nov 2022; Form 10-Q, 2 Mar 2023.',
  ('What Brennan did have to talk about, that first year on the stock market, was a big number.', 'c208'),
  ('In November 2022, he wrote that for the financial year "we continue to expect we will achieve at least $200 million in revenue".', 'c208'),
  ("But a lot was resting on one buyer.", ''),
  ("In the three months to 28 January 2023, a single customer made up 52 percent of Credo's sales.", 'c104'),
  ("Credo didn't say who it was, so we won't guess.", 'c101'))
p('A single sheet of paper on a desk, FORM 8-K, 14 FEBRUARY 2023, the line "FOR REASONS CREDO UNDERSTANDS ARE UNRELATED TO CREDO\'S PERFORMANCE" lit; then two bars to scale, $54.3M, QUARTER TO JANUARY 2023 and $32.1M, QUARTER TO APRIL 2023, tag DOWN 41%, OUR SUM (c107); then a year bar stopping short of a dashed line, $184.2M under $200M; small card LOSS THAT QUARTER: $15.9M (c108); MEANS line on screen: "MEANS: SALES FELL BY ABOUT TWO FIFTHS IN ONE QUARTER". Source: Credo Forms 8-K, 14 Feb and 31 May 2023.',
  ('Then, on 14 February 2023, Credo put out a short filing.', 'c101'),
  ('Its largest customer had cut its forecast, "for reasons Credo understands are unrelated to Credo\'s performance".', 'c101'),
  ("That cut, and a weaker economy, made Credo lower its own forecast too.", 'c227'),
  ('Its sales fell by about two fifths, from 54 million dollars in one quarter to 32 million in the next.', 'c105 c106 c107'),
  ('The year that was meant to bring in at least 200 million dollars ended at 184 million.', 'c208 c213'))
p('An empty chair at a long table, a telephone off the hook and a sheet headed FORECAST, its edge curling; tag CALL WITH ANALYSTS, 1 MARCH 2023, small print READ IN A TRANSCRIPT, NOT HEARD. '+NOPIC+' Source: transcript of the 1 Mar 2023 call.',
  ('On 1 March 2023, Brennan had to face analysts about it on a call.', 'c111'),
  ('He told them he was disappointed.', 'c111'),
  ("The orders and the forecast he'd had in his hand had made him more confident, he said, and now they were learning that things can change.", 'c110 c109'))
p('A flat line across a year, $184.2M TO $193.0M, YEARS TO APRIL 2023 AND APRIL 2024, small card LOSS IN THE SECOND: $28.4M (c249); then, over the start of that line, his words, "THE HYPERSCALE LANDSCAPE HAS SHIFTED SWIFTLY AND DRAMATICALLY", BILL BRENNAN, RESULTS RELEASE, 31 MAY 2023 (c207). '+NOPIC+' Source: Credo Forms 8-K, 31 May 2023 and 1 Jun 2026.',
  ('Sales for the whole next year, to April 2024, came in hardly higher, and Credo lost money.', 'c112 c134'),
  ('But early in that year, on 31 May 2023, Brennan had written to investors about the companies that run the biggest data centres.', 'c207 c230'),
  ('"Most recently", he wrote, "the hyperscale landscape has shifted swiftly and dramatically".', 'c207'))
p('The short sales bar in front, and behind it a vast data hall lighting up row by row; his words across it, "COMPUTE IS NOW FACING A NEW HORIZON – GENERATIVE AI", BILL BRENNAN, RESULTS RELEASE, 31 MAY 2023 (c113). '+NOPIC+' Source: Credo Form 8-K, 31 May 2023.',
  ('And in his next line he said what he saw coming: "Compute is now facing a new horizon – generative AI."', 'c113'))

sec('Chapter 4: One buyer')
p('Chapter card 4, ONE BUYER; his words, "WE BELIEVE OUR GROWTH WILL BE LED BY MULTIPLE CUSTOMERS", BILL BRENNAN, RESULTS RELEASE, 24 AUGUST 2023 (c209), over many small doors opening. '+NOPIC+' Source: Credo release, 24 Aug 2023.',
  ('Generative AI did arrive, and Brennan had put in writing how he thought Credo would grow.', 'c209'),
  ('In August 2023, the summer after his biggest customer cut back, he wrote: "We believe our growth will be led by multiple customers".', 'c209 c101'))
p('A results release, 2 DECEMBER 2024, his words lifted off it, "EVEN GREATER DEMAND THAN INITIALLY PROJECTED", BILL BRENNAN (c210); then the yearly sales chart from our SEC pull, YEARS TO THE END OF APRIL OR START OF MAY: 2020 $53.8M, 2021 $58.7M, 2022 $106.5M, 2023 $184.2M, 2024 $193.0M, 2025 $436.8M, 2026 $1,335.1M; tag 6.9 TIMES IN TWO YEARS, OUR SUM (c215); MEANS line on screen: "MEANS: NEARLY SEVEN TIMES THE SALES IN TWO YEARS". '+NOPIC+' Source: Credo release, 2 Dec 2024; SEC EDGAR company facts, CRDO; our sum.',
  ('By December 2024 he could write that "we are experiencing even greater demand than initially projected".', 'c210'),
  ('Credo sold 193 million dollars\' worth in the year to April 2024, and 1.3 billion in the year to May 2026.', 'c112 c44'),
  ("That's nearly seven times as much in two years.", 'c215'),
  ('Along the way, its loss turned into a profit.', 'c134'))
p('The yearly chart leaves; a telephone and the tag CALL, 1 DECEMBER 2026: ONE CUSTOMER, "APPROXIMATELY 50%" (c05), small print READ IN TRANSCRIPTS, NOT HEARD; then two bars, $268.0M, AUGUST TO OCTOBER 2025 and $540.2M, AUGUST TO OCTOBER 2026; half of the later one fills, CUSTOMER A, small print READ BY US AS XAI. '+NOPIC+' Source: transcripts of the 1 Dec 2026 call; Credo Form 10-Q, 2 Dec 2026.',
  ("But on the December 2026 call, Brennan told investors that a single customer had come to about half of the quarter's sales.", 'c05 c04'),
  ("That's the buyer the filing calls Customer A, and we wanted to know how much of Credo's growth it was.", 'c26 c28'))
p('Three bars that add up to the whole rise of $272M: CUSTOMER A +$233M, EVERYONE ELSE +$87M, CUSTOMER D -$48M, stamp OUR SUM, HOW: SHARE OF SALES TIMES SALES, EACH YEAR, THEN THE DIFFERENCE; tag 233 OF 272 = ABOUT 85%. The dollar parts stay up while the line is said. Source: Credo Form 10-Q, 2 Dec 2026; our sums.',
  ("So we took each customer's share from the filing, turned it into dollars and compared the quarter with the same one a year earlier.", 'c199 c200 c201'),
  ("Credo's sales had doubled, up by about 272 million dollars, and Customer A alone bought about 233 million more than before.", 'c39 c198 c199'),
  ("That extra 233 million is about 85 percent of the whole rise.", 'c202 c199'),
  ("Customer D, the biggest buyer of a year earlier, shrank, and cancelled out part of the rise.", 'c200 c185'),
  ("Everyone else, taken together, grew.", 'c201'))
p('One buyer\'s latest six quarters as bars: $78M, $43M (marked THE YEAR-AGO QUARTER: SMALLEST OF ITS LATEST SIX), $159M, $148M, $134M, $275M, QUARTERS TO AUGUST 2025 THROUGH OCTOBER 2026, stamp OUR SUMS, OUR MATCHING OF THE LETTERS; then one card, held: WITHOUT A, UP ABOUT 18%; WITHOUT A AND D, UP ABOUT 78%; NEITHER IS THE REAL NUMBER: IT DEPENDS WHO YOU LEAVE OUT (c49, c191, always together); MEANS line on screen: "MEANS: THIS BUYER\'S ORDERS SWING". Source: Credo Forms 10-Q, 2025 and 2026; Form 10-K, 15 Jun 2026; our sums.',
  ("Customer A's jump begins at a low point, though.", 'c55'),
  ("The quarter it starts from was the smallest of that buyer's latest six, at about 43 million dollars.", 'c55'),
  ("Credo's filings don't always use the same letter for the same customer, so the matching is ours.", 'c29 c32 c185'),
  ('Over those six quarters, that buyer\'s orders nearly halved, and later they doubled in a single quarter.', 'c54 c55 c58 c45'),
  ('So part of that 85 percent is a buyer bouncing back from a weak quarter, and a buyer that swings up this fast can swing down again.', 'c202 c55'))
p('A year bar, YEAR TO MAY 2025, with 63% filled; a name plate slides under it, CUSTOMER D, OUR MATCHING; beside it an empty plate, THE CUSTOMER OF 2023?, stamp THE FILINGS WE READ DO NOT SAY IF IT WAS D; small card TOP TEN CUSTOMERS: ABOUT 90% OF SALES, YEAR TO MAY 2026 (c169). Source: Credo Forms 10-K for the years to 3 May 2025 and 2 May 2026; Forms 10-Q for the quarters to 2 Nov 2024, 1 Nov 2025 and 31 Oct 2026; our matching.',
  ('And Credo has leaned on one buyer even harder than this.', ''),
  ('In the year to May 2025, a single customer made up 63 percent of its sales, nearly two dollars in every three.', 'c231 c242'),
  ("It was Customer D, the same one that shrank in our comparison.", 'c231 c243 c244'),
  ("When D shrank, Customer A more than made up for it.", 'c199 c200'))
p('A loading bay with one lorry leaving in a hurry and others waiting, a wall clock; tag CALL, 1 DECEMBER 2026, small print READ IN TRANSCRIPTS, NOT HEARD; card FINANCE CHIEF DAN FLEMING: THREE TO FIVE CUSTOMERS ABOVE 10% (c124). '+NOPIC+' Source: transcripts of the 1 Dec 2026 call.',
  ("Brennan has an answer for swings like these.", ''),
  ("On that same call he said they aren't new, because customers speed up when they're racing to switch on a big batch of machines.", 'c123'),
  ('His finance chief said to expect three to five customers, each worth more than a tenth of sales, in the coming quarters.', 'c124'))
p('The annual report open at one lit line, "WE GENERALLY DO NOT OBTAIN LONG-TERM COMMITMENTS WITH OUR CUSTOMERS" (c166), small card ORDERS MAY BE CANCELLED AT FAIRLY SHORT NOTICE, WITHOUT PENALTY (c168); last, two quarters side by side, 52%, TO JANUARY 2023 and 51%, TO OCTOBER 2026. Source: Credo Form 10-K, 15 Jun 2026; Forms 10-Q, 2 Mar 2023 and 2 Dec 2026.',
  ("Still, those customers aren't tied down by much.", 'c166 c168'),
  ('"We generally do not obtain long-term commitments with our customers", says Credo\'s annual report from June 2026.', 'c166'),
  ('Brennan was talking about customers who speed up, and in February 2023, one had slowed down.', 'c123 c101'))

sec('Chapter 5: The eighth metre')
p('Chapter card 5, THE EIGHTH METRE; a tape measure beside the purple cable, 7 M marked MAXIMUM, HIS VIEW, SEPTEMBER 2025; a dial turns one notch to AT THE NEXT SPEED and two marks appear, 5 M, SEPTEMBER 2025 and ABOUT 6 M, DECEMBER 2026, AS WE READ IT, stamp HIS ESTIMATES (c75, c241); small card ABOUT A MILLION CABLES SHIPPED, THREE MONTHS TO OCTOBER 2026, HE SAYS (c76). Source: Goldman Sachs conference transcript, 10 Sep 2025; Barclays conference transcript, 9 Dec 2026; transcript of the 1 Dec 2026 call.',
  ("One thing that could slow a buyer is the cable's reach, because copper only wins while the distance stays short.", 'c62 c74'),
  ('In September 2025, Brennan thought seven metres would be the maximum, and that at the next speed up it would probably drop to five.', 'c74 c75'),
  ('By December 2026 his figure for that next speed was about six.', 'c241'))
p('A long row of racks; the purple cable stops short of the last ones; tag ORACLE\'S ROWS, AS BRENNAN TELLS IT; then the card SOME OF THE NAMES CREDO GIVES: ORACLE, LIGHT LINKS (c148); MICROSOFT, A SWITCH CABLE (c95); TENSORWAVE, CABLES AND LIGHT (c149); REBELLIONS, AI SYSTEMS (c150); AMAZON, A RIGHT TO BUY SHARES EARNED BY BUYING, ALL USED BY MAY 2026 (c151 to c153); last line CREDO HAS NOT SAID WHO CUSTOMER A OR CUSTOMER D IS. Source: Goldman Sachs conference transcript, 10 Sep 2026; Credo Form 10-K, 15 Jun 2026; Credo releases, 25 Feb and 20 May 2026.',
  ('For some, seven is already too short.', ''),
  ("Brennan also tells of Oracle, which came to Credo wanting its own dropping links cured.", 'c216'),
  ("But Oracle's links were longer than seven metres, and it couldn't redesign.", 'c216'),
  ('So the two companies went to work on a steadier link of light instead.', 'c148'))
p('Two racks a few steps apart, a thin beam of light crossing between them; tag BROADCOM, NAMED BY CREDO AS A COMPETITOR (c130); tag BETWEEN RACKS: FINE WITH LIGHT, 4 MARCH 2026, small print READ IN A TRANSCRIPT; then one card headed INSIDE THE RACK: A DIFFERENT LINK: NVIDIA\'S JENSEN HUANG, 16 MARCH 2026, COPPER STILL IMPORTANT, AND LIGHT TOO (c114, c115); MARVELL\'S MATT MURPHY, 1 DECEMBER 2026, THE MOVE TO LIGHT "IS HAPPENING NOW" (c118); BROADCOM, COPPER AS LONG AS YOU CAN (c116). '+NOPIC+' Source: transcript of Broadcom\'s 4 Mar 2026 call; Credo Form 10-K, 15 Jun 2026; NVIDIA transcript, 16 Mar 2026; Marvell transcript filed with the SEC, 2 Dec 2026.',
  ("And between racks, not everyone insists on copper.", 'c117'),
  ("Broadcom is on Credo's own list of rivals, and in March 2026 its chief, Hock Tan, said they're fine with light for linking one rack to another.", 'c117 c130'),
  ("Linking racks is the very job Credo's cable does, up to seven metres.", 'c62'))
p('A second cable, plain grey, unrolls beside the purple one and runs past it to 12 M, tag MARVELL, 8 DECEMBER 2026: UP TO 12 METRES, second tag UP TO 9 METRES AT THE NEXT SPEED, small print A MAKER\'S CLAIMS, WITH AN OPTIONAL FEATURE, 800G AND 1.6T (c127); stamp SAMPLES ONLY; small card PATENT AGREEMENT BETWEEN THE TWO, ANNOUNCED 17 NOVEMBER 2026, TERMS CONFIDENTIAL (c129). Source: Marvell release, 8 Dec 2026; Credo release, 17 Nov 2026.',
  ('Then came a longer copper cable, from a company Brennan knows well.', ''),
  ("Marvell, where he and both of Credo's founders once worked, launched its own line on 8 December 2026.", 'c126 c80 c81 c84'),
  ("Marvell claims up to 12 metres, with an optional extra, at the speed where Credo's cable reaches seven, and up to nine at the next speed up.", 'c127'),
  ("So far Marvell is only sending out samples, but if those lengths hold up, its cable would reach rows that Credo's can't.", 'c128'))
p('A stage with an empty chair and a microphone, tag BARCLAYS CONFERENCE, 9 DECEMBER 2026, small print READ IN A TRANSCRIPT, NOT HEARD; card HIS PAY AWARD: TIED TO SALES AND SHARE PRICE (c156), small print THE PLAN BEHIND IT: $5 BILLION A YEAR BY THE END OF FISCAL 2031, 3.7 TIMES THE YEAR TO MAY 2026, OUR SUM; NOT A FORECAST TO INVESTORS (c154, c155); then the tape measure running out past the end of the purple cable. '+NOPIC+' Source: Credo proxy statement, 25 Aug 2026; Barclays conference transcript, 9 Dec 2026.',
  ("The next day, Brennan was back on stage at the Barclays conference, with part of his pay riding on Credo's sales and its share price.", 'c156 c119'),
  ("And there he gave his rule.", 'c119'),
  ('Never in history, he claimed, has light replaced copper where copper could do the job.', 'c120'),
  ('If you can use copper, he said, you will use copper.', 'c119'))

sec('Chapter 6: He buys light')
p('Chapter card 6, HE BUYS LIGHT; an open crate, a fine glass-and-light chip under a lamp; his words across it, "WE ARE BUILDING A VERTICALLY INTEGRATED CONNECTIVITY PLATFORM THAT SPANS FROM COPPER TO OPTICAL", BILL BRENNAN, CREDO\'S RELEASE, 13 APRIL 2026 (c206); small cards ALSO BOUGHT: HYPERLUME $92.0M, SEPTEMBER 2025 (c144); COMIRA $35.1M, FEBRUARY 2026 (c145); small print CREDO ALREADY SOLD SOME PARTS FOR LIGHT (c245). '+NOPIC+' Source: Credo release, 13 Apr 2026; Form 10-Q, 2 Dec 2026.',
  ("Yet the man who gave that rule had already made a second bet, and this one was on light.", 'c142 c119'),
  ('On 13 April 2026, months before that day on stage, Credo announced it was buying DustPhotonics, which develops chips for links made of light.', 'c206 c142'),
  ('"We are building a vertically integrated connectivity platform that spans from copper to optical", he wrote.', 'c206'),
  ('Credo already sold some parts for such links, and now it would own the maker of the chips too.', 'c206 c245'))
p('Two bars side by side to scale: DUSTPHOTONICS, CLOSED 28 MAY 2026: $1.3 BILLION, and ALL OF CREDO\'S SALES, YEAR TO 2 MAY 2026: $1,335.1M, stamp OUR SUM: ABOUT 97%; MEANS line on screen: "MEANS: ABOUT A WHOLE YEAR OF SALES, FOR ONE COMPANY". No cash figure beside it: the row does not say how it was paid. Source: Credo Form 10-Q, 2 Dec 2026; Form 8-K, 1 Jun 2026; our sum.',
  ('The deal closed on 28 May 2026, and it was worth 1.3 billion dollars.', 'c142'),
  ("That's about as much as everything Credo had sold in its whole financial year, which had ended that same month.", 'c143'))
p('A crate of glass links is set down beside a purple cable that is still plugged in and lit; tag SPACEX, OWNER OF XAI SINCE 2 FEBRUARY 2026; tag MESH OPTICAL, 6 JULY 2026: $249 MILLION, IN SPACEX SHARES; then the filing page, stamp IT DOES NOT SAY IT REPLACES ANY CABLE. Source: SpaceX Form 10-Q, 22 Oct 2026; SpaceX prospectus, 12 Jun 2026.',
  ('Less than six weeks later, the other side of this story bought into light as well.', 'c233'),
  ("SpaceX already owned xAI, and on 6 July 2026 it took over Mesh Optical, a company that makes links of light for data centres, for 249 million dollars in its own shares.", 'c131 c182'),
  ('So the seller of the cable and the owner of xAI had both bought into light.', 'c142 c131'),
  ("SpaceX's filing doesn't say that Mesh will replace a single cable.", 'c131'))
p('His words down a long corridor that runs from a single chip to a far building, "OUR PORTFOLIO NOW SPANS CONNECTIVITY FROM MILLIMETERS TO KILOMETERS", BILL BRENNAN, RESULTS RELEASE, 1 SEPTEMBER 2026 (c205); then a dashed bar, SALES FROM LIGHT, YEAR TO ABOUT MAY 2027: OVER $600M, HIS FORECAST, beside a solid one, ALL SALES, YEAR TO MAY 2025: $436.8M; small card LIGHT: MORE THAN 10 TIMES BIGGER THIS YEAR; CABLES: UP 50% TO 60%, HIS FORECASTS (c141); small card A LIGHT CABLE AIMED AT 50 METRES, FIRST SALES EXPECTED IN THE YEAR FROM MAY 2027 (c146, c147); small print WHAT ELSE IT SELLS: MEMORY AND CHIP-TO-CHIP LINKS, RETIMERS (c139). '+NOPIC+' Source: Credo release, 1 Sep 2026; transcripts of the 1 Sep and 1 Dec 2026 calls; Credo Form 8-K, 1 Jun 2026; Credo release, 12 Oct 2026.',
  ('"Our portfolio now spans connectivity from millimeters to kilometers", Brennan wrote on 1 September 2026.', 'c205'),
  ('On a call that day, he said Credo was on track for more than 600 million dollars of sales from light in the year to about May 2027.', 'c140'),
  ("If he's right, light alone would bring in more than the whole company had sold two years earlier.", 'c224'),
  ("He expects his cables to keep growing too, but light to grow faster.", 'c122'))
p('A row of racks running on and on past the end of the purple cable; tag CALL, 1 DECEMBER 2026, small print READ IN TRANSCRIPTS, NOT HEARD. '+NOPIC+' Source: transcripts of the 1 Dec 2026 call.',
  ("On the December 2026 call, an analyst asked him whether customers might move to light.", 'c121'),
  ("Brennan said he wasn't concerned, and he pointed to xAI, which had gone the other way because it needed a network it could rely on.", 'c121 c06 c07'),
  ('But he also said that designs can change, and connections can become longer.', 'c121'))

sec('Payoff')
p('The six racks of chapter 1 with one purple cable across them; tag HIS RULE: IF YOU CAN USE COPPER, YOU WILL; two papers beside it, THE SELLER\'S ACCOUNT and ONE ENGINEER\'S PRAISE, and an empty third, A STATEMENT FROM XAI OR MUSK, stamp NOT FOUND. '+NOPIC+' Source: Barclays conference transcript, 9 Dec 2026; Credo release, 10 Oct 2024; Credo website, 10 Dec 2025.',
  ("So why did Musk's AI company trade light for copper?", ''),
  ("By Brennan's account, because its links kept dropping, and because its row of machines had shrunk until copper could reach across it.", 'c06 c07 c15 c18'),
  ("One engineer praised the cables in public, but xAI itself hasn't told that story anywhere we could find.", 'c02'),
  ("If Brennan is right, the distance that won Credo this business is also the thing that could take it away.", ''))
p('The 2023 bars return, $54.3M falling to $32.1M, DOWN 41% IN ONE QUARTER, and the flat year after, then the largest buyers\' shares, 63%, YEAR TO MAY 2025, then 33% AND 32%, YEAR TO MAY 2026, then 51%, THREE MONTHS TO OCTOBER 2026; two dials, ONE BUYER SLOWS and THE DISTANCE GROWS, neither pointing anywhere; stamp OUR READING; small print NO LONG-TERM COMMITMENTS, CREDO FORM 10-K (c166). No verdict on screen. Source: Credo Forms 10-Q, 2 Mar 2023 and 2 Dec 2026; Forms 8-K, 31 May 2023; Form 10-K, 15 Jun 2026.',
  ("As for how safe Credo is, that depends on two things that are mostly out of Brennan's hands.", ''),
  ("One is Credo's biggest buyer slowing down, and he's been there before.", 'c26'),
  ('When his largest customer cut its forecast in 2023, sales fell by about two fifths in a single quarter, and sales for the whole next year came in hardly higher than the year before.', 'c101 c107 c112'),
  ('Then sales grew nearly sevenfold in two years, but Credo was still leaning on a few very large buyers.', 'c215 c231'),
  ("The other is the distance growing, and that's the day a copper man would need a light company.", 'c121 c142'))
p('Two calendar pages: MARVELL\'S CABLES, GENERAL SALE EXPECTED JANUARY TO MARCH 2027, and CREDO\'S NEXT RESULTS, DAY NOT ANNOUNCED AS OF 30 DECEMBER 2026, small print FORECAST: SALES OF $645M TO $655M (c136); under them, IS ONE BUYER STILL HALF? Re-check both on upload day. Source: Marvell release, 8 Dec 2026; Credo Form 8-K, 1 Dec 2026; Credo events page, read 30 Dec 2026.',
  ('Two things should tell us more.', ''),
  ('Marvell expects its cables to be on general sale in the first three months of 2027.', 'c128'),
  ("And Credo's next results, which had no date as of 30 December 2026, will show whether one buyer is still half of its sales.", 'c136 c238'))

sec('Close')
p('First picture, for the first two sentences: the hook\'s purple cable on the floor again, the camera travelling along it to its end; tag 7 METRES, SIX RACKS. Then the end card with the sources line, the education-only line and the question; held 15-20 s; no next video is named. Source: Credo Form 10-K, 15 Jun 2026; Goldman Sachs conference transcript, 10 Sep 2026; Credo website, 10 Dec 2025.',
  ("What xAI asked Brennan for was a copper cable, seven metres long.", 'c18'),
  ('For a row of six racks, he says, that was enough.', 'c23 c15'),
  ("The sales figures come from Credo's own filings, the sums are ours, and what Brennan said on calls and on stage we read in transcripts.", ''),
  ('This video is for education only, not investment advice.', ''),
  ("If you ran Credo, what would worry you more, one buyer or one more metre?", ''))

SAYS_PART = {   # (row, start of sentence): the piece of the sentence that row holds
 ('c215', 'Then sales grew'): "Then sales grew nearly sevenfold in two years",
 ('c231', 'Then sales grew'): "Credo was still leaning on a few very large buyers",
 ('c05', 'But on the December'): "Brennan told investors that a single customer had come to about half of the quarter's sales",
 ('c39', "Credo's sales had doubled"): "Credo's sales had doubled",
 ('c64', 'The cable is seven'): "The cable is seven metres long at most",
 ('c75', 'In September 2025'): "at the next speed up it would probably drop to five",
 ('c107', 'Its sales fell'): "Its sales fell by about two fifths",
 ('c107', 'When his largest'): "sales fell by about two fifths in a single quarter",
 ('c112', 'When his largest'): "sales for the whole next year came in hardly higher than the year before",
 ('c134', 'Sales for the whole'): "came in hardly higher, and Credo lost money",
 ('c220', 'Back in 2018'): "Credo had already developed cables that reached seven metres, but they ran at half the speed",
 ('c225', 'Back in 2018'): "Credo had already developed cables that reached seven metres, but they ran at half the speed",
}
OURS = {        # what a sentence adds beyond its rows, and is spoken as ours
 'But in December 2026 its chief': 'the reading of Customer A as xAI is ours',
 'We found no figure': 'that we found no figure and no words from Musk is our own search',
}
def part(i, s):
    for (row, start), piece in SAYS_PART.items():
        if row == i and s.startswith(start):
            assert piece in s, (row, piece)
            return piece
    return s.rstrip('.')

LOG_ROWS = {   # sentences that need no row of their own: the rows whose source lines they lean on, for changes_log.md (fix_quotes)
 'Most of what we know': 'c06 c07', "By Brennan's account, they did": 'c09 c06', 'And the thing that would': 'c99', 'And in his next line': 'c207',
 'And Credo has leaned': 'c231 c26', 'Brennan has an answer': 'c123', 'If Brennan is right': 'c121', 'The sales figures come': 'c28', 'Less than six weeks': 'c131 c142',
}
def leaves(i, led):
    c = led[i]
    if c['kind'] != 'own': return [i]
    return [x for j in re.findall(r'c\d+', str(c.get('calc'))) for x in leaves(j, led)]
def log(led, prev):
    """The changes_log.md entry lines: each new sentence with the saved source lines under it."""
    out = []
    for _, ps in S:
        for _, ss in ps:
            for s, r in ss:
                if s in prev: continue
                rows = r.split() + next((v.split() for k, v in LOG_ROWS.items() if s.startswith(k)), [])
                own = [f"{i}: our own sum, {led[i]['calc']}" for i in rows if led[i]['kind'] == 'own']
                src = [f"{i} ({led[i]['saved']}): \"{' '.join(led[i]['quote'].split())}\"" for i in dict.fromkeys(x for i in rows for x in leaves(i, led)) if led[i].get('quote') and led[i].get('saved')]
                out.append(f'- {s} <- ' + '; '.join(own + src))
    return out

def sources(says_rows, led):
    out = ['## Sources', 'Each spoken sentence with the ledger rows behind it, each row\'s source and a piece of its quote; our own sums show their working. "Ours or narration" = no figure, date, name or quote that needs a row. The says of this draft are proposed in drafts/says_proposed_draft6.yaml.', '']
    for t, ps in S:
        out.append(f'- **{t}**')
        for _, ss in ps:
            for s, r in ss:
                bits = []
                for i in r.split():
                    c = led[i]
                    if c['kind'] == 'own': bits.append(f"{i} (our own sum, {c['calc']} = {c['value']})")
                    else: bits.append(f"{i} ({c['source']}, as of {c['as_of']}: \"{' '.join(str(c.get('quote') or 'reported value ' + str(c.get('value'))).split())[:170]}\")")
                bits += [v for k, v in OURS.items() if s.startswith(k)]
                out.append(f'  - {s} <- ' + ('; '.join(bits) if bits else 'ours or narration'))
        out.append('')
    return '\n'.join(out)

if __name__ == '__main__':
    led = {c['id']: c for c in yaml.safe_load(open(V/'claims.yaml'))['claims']}
    old = {i: c.get('says') or [] for i, c in led.items()}
    script = ' '.join(s for _, ps in S for _, ss in ps for s, _ in ss)
    prev = (V/'drafts/script_draft5.md').read_text().split('## Sources')[0]
    says = {}       # only rows a changed sentence touches: the ledger's says that are still spoken, plus the new sentences
    for i, c in led.items():
        keep = [x for x in c.get('says') or [] if x in script]
        new = [part(i, s) for _, ps in S for _, ss in ps for s, r in ss if i in r.split() and s not in prev]
        keep = [x for x in keep if not any(x in n for n in new)]
        if new or len(keep) != len(c.get('says') or []): says[i] = keep + new
    head = '''# Proposed "says" for claims.yaml, script draft 6 (31 Dec 2026), from the scriptwriter. NOT applied by the scriptwriter: the source-researcher applies them.
# Only the rows that a changed sentence touches. Each list REPLACES that row's says. No new rows are proposed.
# Test: python3 pipeline/qa/contract_check.py content/<folder> --stage script --says <this file>
'''
    (V/'drafts/says_proposed_draft6.yaml').write_text(head + yaml.safe_dump({'says': dict(sorted(says.items(), key=lambda x: int(x[0][1:])))}, sort_keys=False, allow_unicode=True, width=1000))
    body = ["# The 7-Meter Cable Behind Elon Musk's AI: script draft 6 (31 Dec 2026)", '', 'One paragraph per line: `[visual note for the picture plan] spoken words`. Title B: "One Buyer, Half of Credo\'s Quarter: Is It Elon Musk\'s AI?". Told through Bill Brennan. Words from calls and conferences are reported speech, not quotes: no recording has been heard.', '']
    n = 0
    for t, ps in S:
        body.append('## ' + t); w = 0
        for note, ss in ps:
            sp = ' '.join(s for s, _ in ss); w += len(sp.split()); body.append(f'[{note}] {sp}')
        body.append(''); n += w; print(f'{w:5} {n:5}  {t}')
    txt = '\n'.join(body) + '\n' + sources(says, led) + '\n'
    (V/'drafts/script_draft6.md').write_text(txt)
    if '--land' in sys.argv: (V/'script.md').write_text(txt)
