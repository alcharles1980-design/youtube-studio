"""One source for the script, its Sources section and the proposed says (scriptwriter, 30 Dec 2026).
usage: python3 drafts/build_draft.py   (from the video folder) writes script.md, drafts/script_draft1.md, drafts/says_proposed_draft1.yaml
Each spoken sentence carries the ledger rows it rests on; "" = narration, a question or our own opinion."""
import yaml, pathlib, textwrap
V = pathlib.Path(__file__).resolve().parents[1]
S = []
def sec(t): S.append((t, []))
def p(note, *sents): S[-1][1].append((note, sents))

NOPIC = 'No drawn person (R6).'
sec('Hook')
p(f'Number scene: a counter climbs to $275 MILLION, tag ONE CUSTOMER, THREE MONTHS TO 31 OCTOBER 2026, stamp OUR SUM: 51% OF $540.2M; beside it, to the same scale, a slightly smaller bar, ALL OF CREDO, SAME THREE MONTHS OF 2025: $268.0M; MEANS line on screen: "MEANS: ONE BUYER OUTGREW THE WHOLE COMPANY OF A YEAR BEFORE". Source: Credo Form 10-Q, 2 Dec 2026; our sum.',
  ("One customer bought about 275 million dollars' worth from a company called Credo in the three months to October 2026, by our sum.", 'c45'),
  ("That's half of everything Credo sold, and more than the whole company had sold in the same months a year before.", 'c26 c46'))
p('The filing\'s customer table, the line CUSTOMER A 51% lit, the name space blank; then a telephone on a long table, tag CALL WITH INVESTORS, 1 DECEMBER 2026, small print READ IN THREE THIRD-PARTY TRANSCRIPTS, NOT HEARD; the two papers slide together with the stamp OUR READING. '+NOPIC+' Source: Credo Form 10-Q, 2 Dec 2026; transcripts of the 1 Dec 2026 call.',
  ('Its filing calls the buyer only Customer A.', 'c26 c28'),
  ("But by transcripts of its 1 December 2026 call, Credo's chief, Bill Brennan, said the customer that surged was xAI, Elon Musk's AI company.", 'c04'),
  ('Putting those two together is our reading.', ''))
p('Question card over two cables on a dark floor, one glowing with light, one plain; WHY COPPER? then HOW SAFE IS THE SELLER?; small tag TOLD BY THE SELLER.',
  ("So why did Musk's AI company trade links made of light for a copper cable, and how safe is the company that sells it?", ''),
  ('Most of that story, the switch and the reason for it, comes from the man who sells the cable, so weigh it that way.', ''))
p('The purple cable laid along a data-hall floor, its far end in view; tag UP TO 7 METRES, small print ABOUT 23 FEET, OUR SUM (c77); a tape measure beside it; card NOT IN THE FILING: HOW MUCH OF THE $275 MILLION WAS THIS CABLE. Hold on the end of the cable. Source: Credo Form 10-K, 15 Jun 2026; Barclays conference transcript, 10 Dec 2025.',
  ("The cable is purple, and it's seven metres long at most.", 'c63 c64'),
  ("As Brennan tells it, xAI said that if Credo could build one that long, xAI could build a group of machines whose links don't drop.", 'c14'),
  ("Credo's filing doesn't say how much of the 275 million was this cable.", 'c45 c137'))

sec('Promise')
p('Cutaway drawing of one plug: thin copper wire, an ordinary connector, a small chip inside; then the analogy, a runner at each end of a path, one reading a smudged note and writing it out fresh; stamp OUR PICTURE OF IT. Source: Credo Form 10-K, 15 Jun 2026.',
  ("It's thin copper with an ordinary plug at each end, and inside each plug sits a chip that cleans up the signal.", 'c60 c61'),
  ('Picture a runner at each end of the wire, who reads a smudged note and writes it out fresh.', ''))
p('Two older cables side by side: a short thick copper one, tag SHORT AND THICK, and one carrying light, tag COSTS MORE, USES MORE POWER, stamp IN CREDO\'S WORDS; then an arrow turning from light to copper over a gap between two cabinets, tag UP TO 7 METRES, stamp THE SELLER\'S CLAIM. Source: Credo Form 10-K, 15 Jun 2026.',
  ('The older choices, in Credo\'s words, are plain copper, short and thick, and light, which costs more and uses more power.', 'c65'),
  ("You may have heard that light has already beaten copper in AI.", ''),
  ("Between racks, the tall frames that hold the machines, Credo says it's going the other way.", 'c62 c229'))
p('A bar of $540.2M, THREE MONTHS TO 31 OCTOBER 2026; 29 of 100 coins slide aside, tag NET PROFIT $157.0M (c132); card CABLES OF ALL LENGTHS: OVER 90% OF THE GROWTH ON A YEAR BEFORE (c137); card WHO MAKES THEM: BIZLINK, CABLES; TSMC, CHIPS (c161, c162); MEANS line on screen: "MEANS: NEARLY A THIRD OF SALES IS LEFT AS PROFIT". Three cards only. Source: Credo results, 1 Dec 2026; Form 10-Q, 2 Dec 2026; Form 10-K, 15 Jun 2026.',
  ('In those three months to October 2026, Credo sold 540 million dollars\' worth in all.', 'c37'),
  ('Out of every 100 dollars of that, about 29 was left as profit.', 'c133'),
  ('And the seven-metre cable, Brennan says, began with a customer whose links kept dropping.', 'c18 c21'))

sec('Chapter 1: Eighteen racks')
p('Chapter card 1, EIGHTEEN RACKS; then a long, half-empty row of 18 cabinets joined by glowing links, tag AN EARLIER SITE, NOT COLOSSUS; his words written across it, "THEY WERE USING ALL OPTICS PREVIOUSLY", BILL BRENNAN, CREDO\'S WEBSITE, PAGE DATED 10 DECEMBER 2025 (c22); then two papers, WEBSITE: NO NAME and BANK CONFERENCE, 10 DECEMBER 2025: XAI, stamp SAME STORY: OUR MATCH. '+NOPIC+' Source: Credo website, 10 Dec 2025; Barclays conference transcript, 10 Dec 2025; Goldman Sachs conference transcript, 10 Sep 2026.',
  ('"They were using all optics previously", Brennan says on Credo\'s own website, about a customer he doesn\'t name.', 'c22'),
  ("In plain words, every one of its links ran on light.", 'c22'),
  ('But at a bank\'s conference in December 2025, a transcript has him telling the same story, and there the customer is xAI.', 'c12'),
  ('By his account, xAI had come to Credo about 18 to 20 months earlier, so around the spring of 2024.', 'c12'),
  ("This wasn't Colossus, xAI's giant data centre in Memphis, but an earlier site.", 'c16 c172'))
p('The same row; one link blinks off and on, tag A FLAP; every machine in the row goes dark, then a marker slides back along a line to LAST SAVED POINT; card UP TO 30 MINUTES AND UP TO $200,000 EACH TIME, small print AN OUTSIDE ANALYST\'S ESTIMATE, 650 GROUP, IN CREDO\'S RELEASE, 10 OCTOBER 2024 (c71); then his words across the dark row, "FIGHTING LINK FLAPS CONSTANTLY", BILL BRENNAN, CREDO\'S WEBSITE, PAGE DATED 10 DECEMBER 2025 (c21); MEANS line on screen: "MEANS: UP TO A THIRD OF THE WORKING TIME GONE". '+NOPIC+' Source: Credo website, 10 Dec 2025; Barclays conference transcript, 10 Dec 2025; Credo release, 10 Oct 2024.',
  ('The machines there stood in a row of 18 racks, tied together by light.', 'c12'),
  ('Again and again a link would let go for a moment and come straight back, which engineers call a flap.', 'c17'),
  ("Training an AI takes thousands of chips, all working together as one big computer.", 'c228'),
  ("So a flap sounds harmless, but Brennan says the first link out of each chip has no spare, and losing one can send the whole job back to its last saved point.", 'c69 c70'),
  ('He says the customer was losing "about 20 to 30% of their productivity" because it was "fighting link flaps constantly".', 'c21'))
p('An empty page headed WHY DO THEY DROP?, stamp NO EXPLANATION FOUND FROM XAI OR CREDO; then the back of a data hall, plain buckets full of small metal plug-in parts, no shop logo; her or his words not drawn as a face: "THEY\'RE FULL OF OPTICS", STEVE MANLEY, ORACLE, ON CREDO\'S WEBSITE (c73); small card NO PROBLEM AT 2,000 MACHINES, A BIG ONE AT 20,000, HIS POINT (c72). Source: Credo website, 10 Dec 2025.'.replace("her or his words not drawn as a face:", "his words across it, no drawn person (R6):"),
  ("We found nothing from xAI that explains why those links dropped, and nothing in the Credo papers we read.", ''),
  ("On Credo's own site, though, a network engineer from Oracle, Steve Manley, describes much the same trouble.", 'c72 c73'),
  ("What wasn't a problem in a smaller system, he says, becomes a very big one when it's ten times the size.", 'c72 c235'),
  ('At the back of a data hall he finds buckets of the plug-in parts that send and receive the light.', 'c73'),
  ('"They\'re full of optics", he says, and nobody can tell him what\'s wrong with any of them.', 'c73 c226'))
p('The long row folds up: 18 RACKS becomes 6 RACKS, pipes of coolant running through them; one purple cable stretches from 3 METRES to 7 METRES and touches the last cabinet; stamp BRENNAN\'S ACCOUNT; MEANS line on screen: "MEANS: A SHORTER ROW NEEDS A SHORTER WIRE". Source: Credo website, 10 Dec 2025; Goldman Sachs conference transcript, 10 Sep 2026; BofA conference transcript, 4 Jun 2026.',
  ('Then the customer changed the shape of the row.', ''),
  ('With liquid cooling it could pack its machines much tighter, and 18 racks became 6.', 'c23 c13'),
  ('A shorter row needs a shorter wire, and that put copper back in the running.', ''),
  ('So xAI asked Credo to stretch its cable from three metres to seven, Brennan told another conference in September 2026, because seven would reach every link in the row.', 'c15 c18'))
p('Two purple cables of the same length on a bench: 2018, 400G and 2024, 800G, small print 7 METRES BOTH TIMES; a dial turns from 400 to 800 and a plain copper wire beside it shrinks; stamp HIS RULE OF THUMB. Source: Credo Form 10-K, 23 Jun 2023; Credo release, 10 Oct 2024; Goldman Sachs conference transcript, 10 Sep 2025.',
  ('Credo had made cables up to seven metres long before, back in 2018, but they ran at half the speed.', 'c220 c225 c237'),
  ("That matters because, by Brennan's rule of thumb, the faster the signal, the shorter the copper that can carry it.", 'c75'),
  ('This time the cable had to reach just as far at double the speed.', 'c225'))
p('A release on a desk, CREDO, 10 OCTOBER 2024, THE 7-METRE FAMILY; then a quiet row of six racks on purple cables, tag BRENNAN, 1 DECEMBER 2026: XAI CHANGED WHOLESALE; stamp THE SELLER SAYS SO; then a card with three blank lines, ORDER SIZE / WHERE THEY WENT / HOW MUCH OF XAI RUNS ON THEM, stamp NOT FOUND. Source: Credo release, 10 Oct 2024; transcript of the 1 Dec 2026 call; Goldman Sachs conference transcript, 10 Sep 2026.',
  ('On 10 October 2024, Credo launched its new family of seven-metre cables.', 'c01 c236'),
  ('Whether they worked, we know mostly from Brennan.', ''),
  ('On his December 2026 call he said xAI had changed over wholesale, from light to copper, and in an earlier talk he\'d said its machines are now up nearly all the time.', 'c06 c20'),
  ("That's the seller talking.", ''),
  ("We found no source that says how much of xAI's computing runs on these cables, and no words from Musk about them at all.", ''))
p('One purple cable spanning six racks end to end; the words written along it, "THE STABLE TRANSPORT PLATFORM WE NEED TO BUILD SUCH MASSIVE SYSTEMS", MASSINE MERZOUK, NETWORK ENGINEER AT X, ASSISTING XAI, CREDO\'S RELEASE, 10 OCTOBER 2024 (c02). '+NOPIC+' Source: Credo release, 10 Oct 2024.',
  ("What we do have from xAI's side is one engineer, in Credo's own launch release.", 'c02'),
  ('Massine Merzouk, who worked at X and was assisting xAI, said the cables "offer the stable transport platform we need to build such massive systems".', 'c02'))

sec('Chapter 2: Laughed at')
p('Chapter card 2, LAUGHED AT; a workbench with a cut-open cable and a chip lying apart from it, stamp FIRST TRY: DID NOT WORK; then small cards FOUNDED 2008: JOB LAM, LAWRENCE CHENG, BOTH FROM MARVELL (c79 to c82) and BILL BRENNAN TAKES OVER, DECEMBER 2013, 11 YEARS AT MARVELL (c83, c84); small print FIRST PRODUCT CONTRACT AND FIRST DESIGN LICENCE: 2014 (c218); DESIGNS STILL 17% OF SALES, YEAR TO APRIL 2023 (c219). '+NOPIC+' Source: Barclays conference transcript, 10 Dec 2025; Credo prospectus, 27 Jan 2022; Forms 10-K, 23 Jun 2023 and 15 Jun 2026.',
  ("To see what Credo had by then, go back to its first try at a cable like this, which didn't work.", 'c90'),
  ('Two engineers from the chip company Marvell had founded Credo in 2008.', 'c79 c80 c81'),
  ("Brennan isn't one of them, but he'd spent 11 years at Marvell too, and he took over in December 2013.", 'c83 c84'),
  ("The first approach failed, he says, because they weren't thinking of owning the whole system.", 'c90'))
p('The chip and the cable on the bench are joined into one, tag THE WHOLE CABLE; a calendar page 2018; then an empty meeting room, chairs pushed back, tag LAUGHED AT, BY HIS OWN ACCOUNT, LOOKING BACK ON 9 DECEMBER 2026; then 2018 to 2024, SIX YEARS, OUR SUM. '+NOPIC+' Source: Barclays conference transcripts, 10 Dec 2025 and 9 Dec 2026; Credo Form 10-K, 23 Jun 2023.',
  ('So Credo decided to answer for the complete cable, and not only the chip inside it.', 'c91'),
  ("Otherwise, he says, the product might never have existed.", 'c91'),
  ("Looking back in December 2026, he told a conference that sure, they were laughed at, and that friendly rivals suggested it might not be the smartest move.", 'c92 c234'),
  ("By his account, it then played out just the way they'd thought.", 'c93'),
  ('The first of these cables came in 2018, so by the time xAI asked, Credo had been making them for about six years.', 'c220 c222 c237'))
p('A trading screen, NASDAQ: CRDO, 27 JANUARY 2022, 10 DOLLARS A SHARE (c97, never beside a later price); two bars to scale, WHOLE YEAR TO APRIL 2022: $106.5M and THREE MONTHS TO OCTOBER 2026: $540.2M, stamp OUR SUM: ABOUT A FIFTH; then the company\'s sign with the word AI missing from it, small print BRENNAN, 11 DECEMBER 2024. '+NOPIC+' Source: Credo Form 10-K, 23 Jun 2023; prospectus, 27 Jan 2022; Barclays conference transcript, 11 Dec 2024; our sum.',
  ('On 27 January 2022, its shares started trading on the Nasdaq stock market.', 'c96'),
  ("Credo's sales for that whole financial year were 106 million dollars, about a fifth of what it now sells in three months.", 'c98 c223'),
  ("And the thing that would change all that hardly came up, because, as Brennan told a conference later, they'd hardly been talking about AI.", 'c99'))

sec('Chapter 3: Fifty-two percent')
p('Chapter card 3, FIFTY-TWO PERCENT; his words over a bright warehouse of boxed cables, "WE WILL ACHIEVE AT LEAST $200 MILLION IN REVENUE", BILL BRENNAN, RESULTS RELEASE, 30 NOVEMBER 2022 (c208); then one box grows until it fills half the floor, tag ONE CUSTOMER: 52%, THREE MONTHS TO 28 JANUARY 2023, small print CREDO DID NOT SAY WHO. '+NOPIC+' Source: Credo release, 30 Nov 2022; Form 10-Q, 2 Mar 2023.',
  ('What Credo did have, about a year after that debut, was one very big customer.', 'c104'),
  ('In November 2022, Brennan wrote that for the financial year "we continue to expect we will achieve at least $200 million in revenue".', 'c208'),
  ("Then, in the three months to 28 January 2023, a single buyer made up 52 percent of its sales.", 'c104'),
  ("Credo didn't say who it was, so we won't guess.", 'c101'))
p('A single sheet of paper on a desk, FORM 8-K, 14 FEBRUARY 2023, the line "FOR REASONS CREDO UNDERSTANDS ARE UNRELATED TO CREDO\'S PERFORMANCE" lit; then two bars to scale, $54.3M, QUARTER TO JANUARY 2023 and $32.1M, QUARTER TO APRIL 2023, tag DOWN 41%, OUR SUM (c107); then a year bar stopping short of a dashed line, $184.2M under $200M; small card LOSS THAT QUARTER: $15.9M (c108); MEANS line on screen: "MEANS: ONE BUYER CUT BACK AND SALES FELL BY ABOUT TWO FIFTHS". Source: Credo Forms 8-K, 14 Feb and 31 May 2023.',
  ('On 14 February 2023, Credo put out a short filing.', 'c101'),
  ('Its largest customer had cut its forecast, "for reasons Credo understands are unrelated to Credo\'s performance".', 'c101'),
  ('Credo blamed that and a weak economy for what it now expected, and its sales went from 54 million dollars in one quarter to 32 million in the next.', 'c227 c105 c106'),
  ('The year that was meant to bring in at least 200 million dollars fell short, at 184 million.', 'c208 c213'))
p('An empty chair at a long table, a telephone off the hook and a sheet headed FORECAST, its edge curling; tag CALL WITH ANALYSTS, 1 MARCH 2023, small print READ IN A TRANSCRIPT, NOT HEARD. '+NOPIC+' Source: transcript of the 1 Mar 2023 call.',
  ('On 1 March 2023, Brennan had to talk about it on a call with analysts, and he said he was disappointed.', 'c111'),
  ("What had made him more confident, according to a transcript, was the orders and the forecast he had in his hand.", 'c110'),
  ('Clearly, he said, they were learning that things can change.', 'c109'))
p('A flat line across a year, $184.2M TO $193.0M, YEARS TO APRIL 2023 AND APRIL 2024, small card LOSS IN THE SECOND: $28.4M (c134 quote); then, over the start of that line, his words, "THE HYPERSCALE LANDSCAPE HAS SHIFTED SWIFTLY AND DRAMATICALLY", BILL BRENNAN, RESULTS RELEASE, 31 MAY 2023 (c207). '+NOPIC+' Source: Credo Forms 8-K, 31 May 2023 and 1 Jun 2026.',
  ('Sales then hardly grew for a whole year, to April 2024, and Credo lost money.', 'c112 c134'),
  ('But near the start of that year, on 31 May 2023, Brennan had written to investors about the companies that own the biggest data centres.', 'c207 c230'),
  ('"Most recently", he wrote, "the hyperscale landscape has shifted swiftly and dramatically".', 'c207'))
p('The short sales bar in front, and behind it a vast data hall lighting up row by row; his words across it, "COMPUTE IS NOW FACING A NEW HORIZON – GENERATIVE AI", BILL BRENNAN, RESULTS RELEASE, 31 MAY 2023 (c113). '+NOPIC+' Source: Credo Form 8-K, 31 May 2023.',
  ('And he went straight on to say where he thought it was going: "Compute is now facing a new horizon – generative AI."', 'c113'))

sec('Chapter 4: One buyer')
p('Chapter card 4, ONE BUYER; his words, "OUR GROWTH WILL BE LED BY MULTIPLE CUSTOMERS", BILL BRENNAN, RESULTS RELEASE, 24 AUGUST 2023 (c209), over many small doors opening; then the yearly sales chart from our SEC pull, YEARS TO THE END OF APRIL OR START OF MAY: 2020 $53.8M, 2021 $58.7M, 2022 $106.5M, 2023 $184.2M, 2024 $193.0M, 2025 $436.8M, 2026 $1,335.1M; tag 6.9 TIMES IN TWO YEARS, OUR SUM (c215); MEANS line on screen: "MEANS: NEARLY SEVEN TIMES THE SALES IN TWO YEARS". '+NOPIC+' Source: Credo release, 24 Aug 2023; SEC EDGAR company facts, CRDO; our sum.',
  ('That wave came, and Brennan believed it would bring Credo many customers.', 'c209'),
  ('"We believe our growth will be led by multiple customers", he wrote in August 2023.', 'c209'),
  ('Credo sold 193 million dollars\' worth in the year to April 2024, and 1.3 billion in the year to May 2026.', 'c112 c44'),
  ("That's nearly seven times as much in two years.", 'c215'),
  ('Along the way, its loss turned into a profit.', 'c134'))
p('The yearly chart leaves; two bars replace it, $268.0M, AUGUST TO OCTOBER 2025 and $540.2M, AUGUST TO OCTOBER 2026; half of the later one fills, CUSTOMER A, small print READ BY US AS XAI; then three bars that add up to the whole rise of $272M: CUSTOMER A +$233M, EVERYONE ELSE +$87M, CUSTOMER D -$48M, stamp OUR SUM, HOW: SHARE OF SALES TIMES SALES, EACH YEAR, THEN THE DIFFERENCE; tag 233 OF 272 = ABOUT 85%. The dollar parts stay up while the line is said. Source: Credo Form 10-Q, 2 Dec 2026; our sums.',
  ('Now look at only the latest three months, those to October 2026, against the same three a year earlier.', 'c28'),
  ('Sales had doubled, and half of the new total was Customer A, the one we read as xAI.', 'c39 c26'),
  ("We took each customer's share from the filing, turned it into dollars and compared the two years.", 'c199 c200 c201'),
  ('In all, sales rose by about 272 million dollars, and Customer A alone bought about 233 million more than before.', 'c198 c199'),
  ("So its extra orders come to about 85 percent of the whole rise.", 'c202'),
  ('The rest of the buyers, taken together, grew too, but Customer D, the biggest one of that earlier quarter, shrank and cancelled out part of it.', 'c200 c201 c185'))
p('One buyer\'s six quarters as bars: $78M, $43M (marked THE YEAR-AGO QUARTER: ITS SMALLEST OF THE SIX), $159M, $148M, $134M, $275M, QUARTERS TO AUGUST 2025 THROUGH OCTOBER 2026, stamp OUR SUMS, OUR MATCHING OF THE LETTERS; then one card, held: WITHOUT A, UP ABOUT 18%; WITHOUT A AND D, UP ABOUT 78%; NEITHER IS THE REAL NUMBER: IT DEPENDS WHO YOU LEAVE OUT (c49, c191, always together); MEANS line on screen: "MEANS: THIS BUYER\'S ORDERS SWING". Source: Credo Forms 10-Q, 2025 and 2026; Form 10-K, 15 Jun 2026; our sums.',
  ("That jump looks as big as it could, though, because the quarter it starts from was Customer A's smallest of the six we can trace, at about 43 million dollars.", 'c55'),
  ("Credo's filings change the letters each time, so the matching is ours.", 'c28'),
  ('By that matching, its orders nearly halved, then nearly quadrupled, then drifted down for two quarters, and then doubled.', 'c54 c55 c56 c57 c58 c45'))
p('A year bar, YEAR TO MAY 2025, with 63% filled, tag ONE CUSTOMER, NOT TODAY\'S CUSTOMER A, BY OUR MATCHING; two empty name plates, CUSTOMER D? and THE CUSTOMER OF 2023?, stamp THE FILINGS WE READ DO NOT SAY; small card TOP TEN CUSTOMERS: ABOUT 90% OF SALES, YEAR TO MAY 2026 (c169). Source: Credo Form 10-K, 15 Jun 2026.',
  ('And Credo has leaned harder than this.', ''),
  ('In the year to May 2025, one customer made up 63 percent of its sales, nearly two dollars in every three.', 'c231'),
  ("By our matching, that wasn't today's Customer A.", 'c231'),
  ("The filings we read don't say whether it was Customer D, or the customer that cut back in 2023.", 'c101'))
p('A loading bay with one lorry leaving in a hurry and others waiting, a wall clock; tag CALL, 1 DECEMBER 2026, small print READ IN TRANSCRIPTS, NOT HEARD; card FINANCE CHIEF DAN FLEMING: THREE TO FIVE CUSTOMERS ABOVE 10% (c124). '+NOPIC+' Source: transcripts of the 1 Dec 2026 call.',
  ("Brennan doesn't sound alarmed.", ''),
  ("On the December 2026 call, by the transcripts, he said such swings aren't new, because customers speed up when they're racing to switch on a big batch of machines.", 'c123'),
  ('His finance chief said to expect several big customers in the coming quarters.', 'c124'))
p('The annual report open at one lit line, "WE GENERALLY DO NOT OBTAIN LONG-TERM COMMITMENTS WITH OUR CUSTOMERS" (c166), small card ORDERS CAN BE CANCELLED AT SHORT NOTICE, WITHOUT PENALTY (c168); last, two quarters side by side, 52%, TO JANUARY 2023 and 51%, TO OCTOBER 2026. Source: Credo Form 10-K, 15 Jun 2026; Forms 10-Q, 2 Mar 2023 and 2 Dec 2026.',
  ('Still, nothing ties those customers down.', ''),
  ('"We generally do not obtain long-term commitments with our customers", says Credo\'s annual report from June 2026.', 'c166'),
  ('Brennan was talking about customers who speed up, and in February 2023, one had slowed down.', 'c123 c101'))

sec('Chapter 5: The eighth metre')
p('Chapter card 5, THE EIGHTH METRE; a tape measure beside the purple cable, 7 M marked MAXIMUM, HIS VIEW, SEPTEMBER 2025; a dial turns one notch and the mark slides back to 5 M, tag AT THE NEXT SPEED, "PROBABLY"; small card ABOUT A MILLION CABLES SHIPPED, THREE MONTHS TO OCTOBER 2026, HE SAYS (c76). Source: Goldman Sachs conference transcript, 10 Sep 2025; transcript of the 1 Dec 2026 call.',
  ("What could make a buyer like Customer A slow down?", ''),
  ('One place to look is the cable itself, because it only wins while the distance stays short.', 'c62 c74'),
  ('Going by the transcript of a bank\'s conference in September 2025, Brennan thought seven metres would be the maximum.', 'c74'),
  ('At the next speed up, he said, it probably goes from seven down to five.', 'c75'))
p('A long row of racks; the purple cable stops short of the last ones; tag ORACLE\'S ROWS, AS BRENNAN TELLS IT; then the card WHO CREDO NAMES: ORACLE, LIGHT LINKS (c148); MICROSOFT, A SWITCH CABLE (c95); TENSORWAVE, CABLES AND LIGHT (c149); REBELLIONS, AI SYSTEMS (c150); AMAZON, A RIGHT TO BUY SHARES EARNED BY BUYING, ALL USED BY MAY 2026 (c151 to c153); last line CREDO HAS NOT SAID WHO CUSTOMER A OR CUSTOMER D IS. Source: Goldman Sachs conference transcript, 10 Sep 2026; Credo Form 10-K, 15 Jun 2026; Credo releases, 25 Feb and 20 May 2026.',
  ('For some, seven is already too short.', ''),
  ("Oracle wanted the same cure for its dropping links, Brennan said at the same event a year later, but its links were longer than seven metres and it couldn't redesign.", 'c216'),
  ('With Oracle, Credo went to work on a steadier link of light instead.', 'c148'))
p('Two racks a few steps apart, a thin beam of light crossing between them; tag BROADCOM, NAMED BY CREDO AS A COMPETITOR (c130); tag BETWEEN RACKS: FINE WITH LIGHT, 4 MARCH 2026, small print READ IN A TRANSCRIPT; then one card headed INSIDE THE RACK: A DIFFERENT LINK: NVIDIA\'S JENSEN HUANG, 16 MARCH 2026, COPPER STILL IMPORTANT, AND LIGHT TOO (c114, c115); MARVELL\'S MATT MURPHY, 1 DECEMBER 2026, THE MOVE TO LIGHT "IS HAPPENING NOW" (c118); BROADCOM, COPPER AS LONG AS YOU CAN (c116). '+NOPIC+' Source: transcript of Broadcom\'s 4 Mar 2026 call; Credo Form 10-K, 15 Jun 2026; NVIDIA transcript, 16 Mar 2026; Marvell transcript filed with the SEC, 2 Dec 2026.',
  ("Broadcom, a rival by Credo's own list, has no quarrel with light.", 'c130'),
  ("On its call in March 2026, by a transcript, its chief executive, Hock Tan, said they're fine with light for linking one rack to another, which is the job Credo's cable does up to seven metres.", 'c117 c62'))
p('A second cable, plain grey, unrolls beside the purple one and runs past it to 12 M, tag MARVELL, 8 DECEMBER 2026: UP TO 12 METRES, small print A MAKER\'S CLAIM, WITH AN OPTIONAL FEATURE, 800G; stamp SAMPLES ONLY; small card PATENT AGREEMENT BETWEEN THE TWO, ANNOUNCED 17 NOVEMBER 2026, TERMS CONFIDENTIAL, NO FINDING AGAINST EITHER (c129). Source: Marvell release, 8 Dec 2026; Credo release, 17 Nov 2026.',
  ('Then came a longer copper cable.', ''),
  ('On 8 December 2026, Marvell, where Brennan and both founders once worked, launched a line of its own.', 'c126 c80 c81 c84'),
  ("Marvell claims up to 12 metres, with an optional extra, at the speed where Credo's reaches seven.", 'c127'),
  ("So far it's only sending out samples, but if that length holds up, it would reach rows that Credo's cable can't.", 'c128'))
p('A stage with an empty chair and a microphone, tag BARCLAYS CONFERENCE, 9 DECEMBER 2026, small print READ IN A TRANSCRIPT, NOT HEARD; card HIS PAY AWARD: TIED TO SALES AND SHARE PRICE (c156), small print THE PLAN BEHIND IT: $5 BILLION A YEAR BY THE END OF FISCAL 2031, 3.7 TIMES THE YEAR TO MAY 2026, OUR SUM; NOT A FORECAST TO INVESTORS (c154, c155); then the tape measure running out past the end of the purple cable. '+NOPIC+' Source: Credo proxy statement, 25 Aug 2026; Barclays conference transcript, 9 Dec 2026.',
  ("Brennan has money riding on this, since a share award in his pay depends on Credo's sales and its share price.", 'c156'),
  ("The day after Marvell's launch, he was on stage at a bank's conference, and a transcript has him giving his rule.", 'c119'),
  ('Never in history, he claimed, has light replaced copper where copper could do the job.', 'c120'),
  ('If you can use copper, he said, you will use copper.', 'c119'))

sec('Chapter 6: He buys light')
p('Chapter card 6, HE BUYS LIGHT; an open crate, a fine glass-and-light chip under a lamp; his words across it, "WE ARE BUILDING A VERTICALLY INTEGRATED CONNECTIVITY PLATFORM THAT SPANS FROM COPPER TO OPTICAL", BILL BRENNAN, CREDO\'S RELEASE, 13 APRIL 2026 (c206); small cards ALSO BOUGHT: HYPERLUME $92.0M, SEPTEMBER 2025 (c144); COMIRA $35.1M, FEBRUARY 2026 (c145). '+NOPIC+' Source: Credo release, 13 Apr 2026; Form 10-Q, 2 Dec 2026.',
  ("Some links are out of copper's reach, though, and for those Brennan had already gone shopping, back in the spring of 2026.", 'c206'),
  ('On 13 April 2026, Credo announced it was buying DustPhotonics, which develops chips that work with light.', 'c206 c142'),
  ('"We are building a vertically integrated connectivity platform that spans from copper to optical", he wrote.', 'c206'),
  ('From then on, Credo would be making parts for both kinds of link.', 'c206'))
p('Two bars side by side to scale: DUSTPHOTONICS, CLOSED 28 MAY 2026: $1.3 BILLION, and ALL OF CREDO\'S SALES, YEAR TO 2 MAY 2026: $1,335.1M, stamp OUR SUM: 97%; MEANS line on screen: "MEANS: A WHOLE YEAR OF SALES, NEARLY, FOR ONE COMPANY". No cash figure beside it: the row does not say how it was paid. Source: Credo Form 10-Q, 2 Dec 2026; Form 8-K, 1 Jun 2026; our sum.',
  ('The deal closed on 28 May 2026, and it was worth 1.3 billion dollars.', 'c142'),
  ("That's nearly as much as everything Credo had sold in its whole financial year, which had ended that same month.", 'c143'))
p('A crate of glass links is set down beside a purple cable that is still plugged in and lit; tag SPACEX, OWNER OF XAI SINCE 2 FEBRUARY 2026; tag MESH OPTICAL, 6 JULY 2026: $249 MILLION; then the filing page, stamp IT DOES NOT SAY IT REPLACES ANY CABLE. Source: SpaceX Form 10-Q, 22 Oct 2026; SpaceX prospectus, 12 Jun 2026.',
  ('Less than six weeks later, another buyer of light turned up.', 'c233'),
  ("SpaceX, which already owned xAI, completed its purchase of Mesh Optical, a maker of light links for data centres, for 249 million dollars on 6 July 2026.", 'c131 c182'),
  ('So the seller of the cable and the owner of xAI had both bought makers of light.', 'c142 c131'),
  ("SpaceX's filing doesn't say that Mesh will replace a single cable.", 'c131'))
p('A dashed bar, SALES FROM LIGHT, YEAR TO ABOUT MAY 2027: OVER $600M, HIS FORECAST, beside a solid one, ALL SALES, YEAR TO MAY 2025: $436.8M; small card LIGHT: MORE THAN 10 TIMES BIGGER THIS YEAR; CABLES: UP 50% TO 60%, HIS FORECASTS (c141); small card A LIGHT CABLE AIMED AT 50 METRES, FIRST SALES EXPECTED IN THE YEAR FROM MAY 2027 (c146, c147); small print WHAT ELSE IT SELLS: MEMORY AND CHIP-TO-CHIP LINKS, RETIMERS (c139). Source: transcripts of the 1 Sep and 1 Dec 2026 calls; Credo Form 8-K, 1 Jun 2026; Credo release, 12 Oct 2026.',
  ('By the transcript of a call on 1 September 2026, Brennan said Credo was on track for more than 600 million dollars of sales from light in the year to about May 2027.', 'c140'),
  ("If he's right, light alone would bring in more than the whole company had sold two years earlier.", 'c224'),
  ("He expects his cables to keep growing too, but light to grow faster.", 'c122'))
p('A row of racks running on and on past the end of the purple cable; tag CALL, 1 DECEMBER 2026, small print READ IN TRANSCRIPTS, NOT HEARD. '+NOPIC+' Source: transcripts of the 1 Dec 2026 call.',
  ("That brings us back to the December 2026 call, where an analyst asked whether customers might move to light.", 'c121'),
  ("By the transcripts, Brennan said he wasn't concerned, and pointed to xAI, which had gone the other way because it needed a network it could rely on.", 'c06 c07'),
  ('But he also said that designs can change, and connections can become longer.', 'c121'))

sec('Payoff')
p('The six racks of chapter 1 with one purple cable across them; tag HIS RULE: IF YOU CAN USE COPPER, YOU WILL; two papers beside it, THE SELLER\'S ACCOUNT and ONE ENGINEER\'S PRAISE, and an empty third, A STATEMENT FROM XAI OR MUSK, stamp NOT FOUND. '+NOPIC+' Source: Barclays conference transcript, 9 Dec 2026; Credo release, 10 Oct 2024; Credo website, 10 Dec 2025.',
  ("If you can use copper, you will: that's Brennan's rule, and it's the first half of our answer.", 'c119'),
  ("By his account, xAI traded light for copper because its links kept dropping, and because its row of machines had shrunk until copper could reach across it.", 'c06 c07 c15 c18'),
  ("One engineer praised the cables in public, but xAI itself hasn't told that story anywhere we could find.", 'c02'),
  ('So the distance that won Credo this business is also the thing that could take it away.', ''))
p('The 2023 bars return, 52% and the flat year, then the 63% year and today\'s 51%; two dials, ONE BUYER SLOWS and THE DISTANCE GROWS, neither pointing anywhere; stamp OUR READING; small print NO LONG-TERM COMMITMENTS, CREDO FORM 10-K. No verdict on screen. Source: Credo Forms 10-Q, 2 Mar 2023 and 2 Dec 2026; Form 10-K, 15 Jun 2026.',
  ("How safe Credo is depends on two things that are mostly out of Brennan's hands.", ''),
  ('One is that single buyer, which we read as xAI, though no filing names it, slowing down.', 'c26 c04'),
  ("He's been there before.", ''),
  ('When his largest customer cut its forecast in 2023, sales were flat for a year, and then they grew, again with one very large buyer.', 'c101 c112 c231'),
  ('By Credo\'s own report, its customers have generally made no long-term promise to buy.', 'c166'),
  ('The other is the distance growing, and by our reading, that\'s the day a copper man would need a light company.', 'c121 c142'))
p('Two calendar pages: MARVELL\'S CABLES, GENERAL SALE EXPECTED JANUARY TO MARCH 2027, and CREDO\'S NEXT RESULTS, DAY NOT ANNOUNCED AS OF 30 DECEMBER 2026, small print FORECAST: SALES OF $645M TO $655M (c136); under them, IS ONE BUYER STILL HALF? Re-check both on upload day. Source: Marvell release, 8 Dec 2026; Credo Form 8-K, 1 Dec 2026.',
  ('Two things should tell us more.', ''),
  ('Marvell expects its cables to be on general sale in the first three months of 2027.', 'c128'),
  ("And Credo's next results, which had no date as of 30 December 2026, will show whether one buyer is still half of its sales.", 'c136 c238'))

sec('Close')
p('First picture, for the first two sentences: the hook\'s purple cable on the floor again, the camera travelling along it to its end; tag 7 METRES, SIX RACKS. Then, for the last two sentences, the end card with the question and the education-only line; held 15-20 s; no next video is named. Source: Credo Form 10-K, 15 Jun 2026; Credo website, 10 Dec 2025.',
  ("What xAI asked Brennan for was a purple copper cable, seven metres long.", 'c18 c63'),
  ('For one row of six racks, by his account, that was enough.', 'c23 c15'),
  ("If you ran those machines, what would worry you more, one buyer or one more metre?", ''),
  ('This video is for education only, not investment advice.', ''))

NEW = [
 dict(id='c222', fact='OUR SUM: from the first cables (2018) to xAI\'s request (about spring 2024) is about six years.', value=6, unit='years', as_of='2024-12-31', kind='own', calc='2024 - 2018', note='2018 from c220; spring 2024 from c12 (18 to 20 months before 10 Dec 2025).'),
 dict(id='c223', fact='OUR SUM: sales of the whole year to 30 April 2022 were about a fifth of the three months to 31 October 2026.', value=0.1971, unit='of the quarter', as_of='2026-10-31', kind='own', calc='c98 / c37'),
 dict(id='c224', fact='OUR SUM: the light sales he expects (over 600 million) would be about 1.4 times all of Credo\'s sales in the year to May 2025.', value=1.374, unit='times', as_of='2026-09-01', kind='own', calc='c140 / c214', note='A forecast against a filed figure: say "if he\'s right".'),
 dict(id='c225', fact='OUR SUM: the 2024 family runs at 800G, the 2018 cables at 400G: twice the speed.', value=2, unit='times', as_of='2024-10-10', kind='own', calc='800 / 400', note='400G from c220, 800G from c01.'),
 dict(id='c226', copy='c73', fact='The Oracle engineer: nobody can tell him what is wrong with the parts in the bucket.', quote='And the universal standard with the bucket of optics is that no one can tell me what’s wrong with any of the optics.'),
 dict(id='c227', copy='c101', fact='Credo gave two reasons for its lower forecast: the customer\'s cut and the wider economy.', quote='As a result of this reduction and macroeconomic headwinds, Credo now expects fiscal fourth quarter revenue, ending April 29, 2023, in the range of $30 million to $32 million.'),
 dict(id='c228', copy='c69', fact='PLAIN WORDS for "cluster": very many AI chips connected and working as one computer.', quote='the nature of the cluster is 100,000 GPUs, million GPUs, all connected together, all acting in unison as one big supercomputer.'),
 dict(id='c234', copy='c92', fact='Rivals he was friendly with suggested it might not be the smartest move.', quote='so even with our competition, friendly conversation about how that might not be the smartest move.'),
 dict(id='c235', fact='OUR SUM: the Oracle engineer compares 2,000 with 20,000 machines: ten times the size.', value=10, unit='times', as_of='2025-12-10', kind='own', calc='20000 / 2000', note='Both figures are in c72.'),
 dict(id='c236', copy='c01', fact='The DATE of the launch: 10 October 2024 (a date gets its own row with no value).'),
 dict(id='c237', copy='c220', fact='The YEAR of the first cables: 2018 (a date gets its own row with no value).'),
 dict(id='c238', copy='c136', fact='As of 30 December 2026 Credo had announced no day for its next results.', note='Rests on the note of c136. OWED: the event page read on 30 Dec 2026 as its own source line; re-check on upload day.'),
 dict(id='c231', copy='c33', fact='One customer was 63% of sales in the year to 3 May 2025; today\'s Customer A (called B there) was under 10% that year.', value=63, unit='percent of revenue', as_of='2025-05-03', quote='Customer B 32 % * Customer D 33 % 63 % Customer E 19 % *', note='The star means under 10%. Matching the letters across filings is OURS.', counterparty_checked='not a deal: a customer share printed in the annual report'),
 dict(id='c233', fact='OUR SUM: from 28 May to 6 July 2026 is 39 days, under six weeks.', value=5.571, unit='weeks', as_of='2026-07-06', kind='own', calc='39 / 7', note='Dates from c142 and c131. 3 days left of May, 30 of June, 6 of July.'),
]
WANTED = {'c229': 'gloss: a rack is the tall frame that holds the machines', 'c230': 'gloss: "hyperscale" = the companies that own the biggest data centres'}

def sources(says_rows, led):
    out = ['## Sources', 'Each spoken sentence with the ledger rows behind it, each row\'s source and a piece of its quote; our own sums show their working. "Ours or narration" = no figure, date, name or quote that needs a row. Rows c222 to c238 are proposed in drafts/says_proposed_draft1.yaml.', '']
    for t, ps in S:
        out.append(f'- **{t}**')
        for _, ss in ps:
            for s, r in ss:
                bits = []
                for i in r.split():
                    if i in WANTED: bits.append(f'{i} (ROW WANTED: {WANTED[i]})'); continue
                    c = led[i]
                    if c['kind'] == 'own': bits.append(f"{i} (our own sum, {c['calc']} = {c['value']})")
                    else: bits.append(f"{i} ({c['source']}, as of {c['as_of']}: \"{' '.join(str(c.get('quote') or 'reported value ' + str(c.get('value'))).split())[:170]}\")")
                out.append(f'  - {s} <- ' + ('; '.join(bits) if bits else 'ours or narration'))
        out.append('')
    return '\n'.join(out)

if __name__ == '__main__':
    led = {c['id']: c for c in yaml.safe_load(open(V/'claims.yaml'))['claims']}
    new = []
    for n in NEW:
        n = dict(n)
        if 'copy' in n:
            b = dict(led[n.pop('copy')]); [b.pop(k, None) for k in ('says', 'used_in', 'note', 'value', 'unit')]; b.update(n); n = b
        else: n['source'] = 'Our own sum, from the rows in calc and note'
        n['note'] = ('Proposed by the scriptwriter, 30 Dec 2026. ' + n.get('note', '')).strip()
        new.append(n); led[n['id']] = n
    says = {}
    for _, ps in S:
        for _, ss in ps:
            for s, r in ss:
                for i in r.split(): says.setdefault(i, []).append(s.rstrip('.'))
    import sys, re; sys.path.insert(0, str(V.parents[1]/'pipeline/qa'))
    from contract_check import spoken_values
    for i, ss in says.items():      # a row whose value is not spoken, in a sentence with another number: only the words that hold no number
        v = led.get(i, {}).get('value')
        if v is None: continue
        ok = lambda x: any(abs(y - v) <= .06 * abs(v) for y in spoken_values(x))
        if any(ok(x) for x in ss) or not any(spoken_values(x) for x in ss): continue
        cut = lambda x: max(re.split(r'[^,.;"]*\d[^,.;"]*(?:[,.;"]|$)', x), key=lambda y: len(y.split())).strip(' ,.;"') if spoken_values(x) else x
        says[i] = [c for c in map(cut, ss) if len(c.split()) > 2]
        print('no number spoken for', i, '->', says[i])
    says = {i: x for i, x in says.items() if x}
    for n in new: n['says'] = says.pop(n['id'], []); n['used_in'] = ['script']
    for w in WANTED: says.pop(w, None)
    head = '''# Proposed "says" for claims.yaml, script draft 1 (30 Dec 2026), from the scriptwriter. NOT applied by the scriptwriter: the source-researcher applies them.
# Each list is that row's says (used_in: [outline] becomes [script]). Test: python3 pipeline/qa/contract_check.py content/<folder> --stage script --says <this file>
# new_rows: own sums, and quotes already in our saved sources. STILL WANTED, no source held: c229 (what a rack is), c230 (hyperscale = owners of the biggest data centres).
'''
    (V/'drafts/says_proposed_draft1.yaml').write_text(head + yaml.safe_dump({'says': dict(sorted(says.items(), key=lambda x: int(x[0][1:]))), 'new_rows': new}, sort_keys=False, allow_unicode=True, width=1000))
    body = ["# The 7-Meter Cable Behind Elon Musk's AI: script draft 1 (30 Dec 2026)", '', 'One paragraph per line: `[visual note for the picture plan] spoken words`. Title B: "One Buyer, Half of Credo\'s Quarter: Is It Elon Musk\'s AI?". Told through Bill Brennan. Words from calls and conferences are reported speech, not quotes: no recording has been heard.', '']
    n = 0
    for t, ps in S:
        body.append('## ' + t); w = 0
        for note, ss in ps:
            sp = ' '.join(s for s, _ in ss); w += len(sp.split()); body.append(f'[{note}] {sp}')
        body.append(''); n += w; print(f'{w:5} {n:5}  {t}')
    txt = '\n'.join(body) + '\n' + sources(says, led) + '\n'
    (V/'script.md').write_text(txt); (V/'drafts/script_draft1.md').write_text(txt)
