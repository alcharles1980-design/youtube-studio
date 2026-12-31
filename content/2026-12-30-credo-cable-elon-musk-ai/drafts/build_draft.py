"""One source for the script, its Sources section and the proposed says (scriptwriter, 31 Dec 2026, draft 10; draft 9's version is in git, commit a6d86e07).
usage: python3 drafts/build_draft.py   (from the video folder) writes drafts/script_draft10.md and drafts/says_proposed_draft10.yaml; with --land also script.md
Each spoken sentence carries the ledger rows it rests on; "" = narration, a question or our own opinion."""
import re, sys, yaml, pathlib
V = pathlib.Path(__file__).resolve().parents[1]
S = []
def sec(t): S.append((t, []))
def p(note, *sents): S[-1][1].append((note, sents))

NOPIC = 'No drawn person (R6).'
sec('Hook')
p('Number scene: a counter climbs to $275 MILLION, tag ONE CUSTOMER, THREE MONTHS TO 31 OCTOBER 2026, stamp OUR SUM: 51% OF $540.2M, small print ALL ITS PURCHASES, NOT ONLY CABLES (c239); tag CREDO: SELLS COPPER CABLES FOR DATA CENTRES; beside the counter, to the same scale, a slightly smaller bar, ALL OF CREDO, SAME THREE MONTHS OF 2025: $268.0M, card MORE THAN ALL OF CREDO SOLD IN THE SAME MONTHS OF 2025 (c46). Source: Credo Form 10-Q, 2 Dec 2026; our sum.',
  ("In the three months to October 2026, the cable company Credo made about 275 million dollars of sales to one customer.", 'c45'),
  ("That's about half its total.", 'c26'))
p('The filing\'s customer table, the line CUSTOMER A 51% lit, the name space blank; the name XAI? slides in beside it, stamp OUR READING, small print ARGUED IN CHAPTER 4. '+NOPIC+' Source: Credo Form 10-Q, 2 Dec 2026.',
  ("Its official report gives no name.", 'c26 c28'),
  ("We think it's xAI, Elon Musk's AI company.", ''))
p('A desk telephone in an emptying office at dusk; tag BILL BRENNAN, CHIEF EXECUTIVE OF CREDO; then two bars to scale, $54.3M, QUARTER TO JANUARY 2023 and $32.1M, QUARTER TO APRIL 2023, tag DOWN 41%, OUR SUM (c107), small print A WEAKER ECONOMY PLAYED A PART TOO, CREDO SAID (c227). '+NOPIC+' Source: Credo Forms 8-K, 14 Feb and 31 May 2023; Form 10-Q, 2 Mar 2023.',
  ("In 2023 Credo's chief, Bill Brennan, saw his largest customer cut its forecast, and sales fell by about two fifths in a quarter.", 'c101 c107'))
p('The question card over two cables on a dark floor, one glowing with light, one plain: WHY COPPER? then HOW SAFE IS THE SELLER?',
  ("So why did Musk's company swap light for Brennan's copper cable, and how safe is Credo?", 'c06'))

sec('Promise')
p('A calendar page, SPRING 2024, over a half-lit data hall; then the purple cable laid along the floor, its far end in view; tag 7 METRES, ABOUT 23 FEET, small print FEET: OUR SUM (c77); stamp BY BRENNAN\'S ACCOUNT. Hold on the end of the cable. '+NOPIC+' Source: Barclays conference transcript, 10 Dec 2025; BofA conference transcript, 4 Jun 2026.',
  ("The story starts in the spring of 2024, when xAI came to Credo very frustrated.", 'c12 c246'),
  ("What it wanted, Brennan says, was a copper cable seven metres long, about 23 feet.", 'c18 c77'),
  ("That sounds like a step backwards, because you may have heard that light has already beaten copper in AI.", ''))
p('Cutaway drawing of one plug: thin copper wire, an ordinary connector, a small chip inside; then the analogy, a runner at each end of a path, one reading a smudged note and writing it out fresh; stamp OUR PICTURE OF IT; last, an arrow turning from light to copper over a gap between two cabinets, tag UP TO 7 METRES, stamp THE SELLER\'S CLAIM. Source: Credo website, 28 Apr 2026.',
  ("The trick is in the plugs.", ''),
  ("The wire is thin copper with an ordinary plug at each end, and inside each plug is a chip that cleans up the signal.", 'c60 c61'),
  ('Picture a runner at each end, who reads a smudged note and writes it out fresh.', ''),
  ("Between racks, the tall frames that hold the machines, Credo says cables like this are now replacing light.", 'c62 c229'))

sec('Chapter 1: Eighteen racks')
p('Chapter card 1, EIGHTEEN RACKS; then a long, half-empty row of 18 cabinets joined by glowing links, tag ANOTHER DATA CENTRE, SPRING 2024, stamp BRENNAN\'S ACCOUNT. '+NOPIC+' Source: Barclays conference transcript, 10 Dec 2025; Goldman Sachs conference transcript, 10 Sep 2026.',
  ("When xAI came asking, its machines stood in a data centre that wasn't its own, in a row 18 racks long.", 'c12 c16'),
  ("That's how Brennan tells it, and he sells the cable, so weigh it that way.", ''))
p('Two older cables side by side: a short thick copper one, tag SHORT AND THICK, and one carrying light, tag COSTS MORE, USES MORE POWER, stamp AS CREDO DESCRIBES THEM; then his words along the glowing row, "THEY WERE USING ALL OPTICS PREVIOUSLY", BILL BRENNAN, CREDO\'S WEBSITE, PAGE DATED 10 DECEMBER 2025 (c22); last, two papers, WEBSITE: NO NAME and BANK CONFERENCE, 10 DECEMBER 2025: XAI, stamp SAME STORY: OUR MATCH. '+NOPIC+' Source: Credo Form 10-K, 15 Jun 2026; Credo website, 10 Dec 2025; Barclays conference transcript, 10 Dec 2025.',
  ("There were two older ways to join machines like that.", 'c65'),
  ("Plain copper cable is short and thick, as Credo describes it, while light costs more and uses more power.", 'c65'),
  ("This row ran on light.", 'c12 c22'),
  ('"They were using all optics previously", Brennan says on a page of Credo\'s website dated December 2025.', 'c22'),
  ("The page doesn't name the customer, but on stage that same month he told the same story, and there it was xAI.", 'c22 c12'))
p('One link in the row blinks off and on, tag A FLAP; every machine in the row goes dark, then a marker slides back along a line to LAST SAVED POINT; card UP TO 30 MINUTES AND UP TO $200,000 EACH TIME, small print AN OUTSIDE ANALYST\'S ESTIMATE, 650 GROUP, IN CREDO\'S RELEASE, 10 OCTOBER 2024 (c71). '+NOPIC+' Source: Barclays conference transcript, 10 Dec 2025; Goldman Sachs conference transcript, 10 Sep 2026; Credo release, 10 Oct 2024.',
  ('Again and again a link would let go for a moment and come straight back, which engineers call a flap.', 'c17 c21'),
  ("That sounds harmless, but training an AI takes thousands of chips, all working together as one big computer.", 'c228'),
  ("The first link out of each chip has no spare, so a single drop can send the whole job back to its last saved point.", 'c69 c70'))
p('His words across the dark row, "FIGHTING LINK FLAPS CONSTANTLY", BILL BRENNAN, CREDO\'S WEBSITE, PAGE DATED 10 DECEMBER 2025 (c21); then a clock face of 100 hours with 30 shaded, MEANS line on screen: "MEANS: UP TO 30 OF EVERY 100 HOURS LOST". '+NOPIC+' Source: Credo website, 10 Dec 2025.',
  ('On Credo\'s page, Brennan puts a figure on it. His customer was losing "about 20 to 30% of their productivity" because it was "fighting link flaps constantly".', 'c21'),
  ('At worst, that\'s 30 hours of every 100 gone.', 'c21'))
p('Credo\'s page, card MANY CAUSES: HEAT, FAULTY PARTS, DAMAGE WHEN FITTED, SOFTWARE (c240), small print LINKS OF LIGHT IN GENERAL, NOT XAI\'S SITE; then the back of a data hall, plain buckets full of small metal plug-in parts, no shop logo; his words across it: "THEY\'RE FULL OF OPTICS", STEVE MANLEY, ORACLE, ON CREDO\'S WEBSITE (c73); small card NO PROBLEM AT 2,000 MACHINES, A BIG ONE AT 20,000, HIS POINT (c72, c247, c248). '+NOPIC+' Source: Credo website, 10 Dec 2025.',
  ('Links of light can drop for many reasons.', 'c240'),
  ("Their lasers are among the most heat-sensitive electronics made, Credo's page says, and parts can be faulty or get damaged during fitting.", 'c240'),
  ("xAI wasn't the only one fighting them.", 'c72'),
  ("On the same page, Steve Manley, a network engineer at Oracle, says what wasn't a problem in one system becomes a very big one at ten times the size.", 'c256 c72 c235'),
  ('At the back of a data hall he sees buckets of the plug-in parts that send and receive the light.', 'c73'),
  ('"They\'re full of optics", he says, and nobody can tell him what\'s wrong with any of them.', 'c73 c226'))
p('The long row folds up: 18 RACKS becomes 6 RACKS, pipes of coolant running through them, tag XAI\'S OWN DATA CENTRE; a floor scale under the row: OLDER LAYOUTS: SOME LINKS OVER 7 METRES, HE SAYS OF CUSTOMERS (c259), then SIX RACKS: EVERY LINK WITHIN 7 METRES (c15); last, a purple cable that ends at 3 METRES, short of the far cabinet; stamp BRENNAN\'S ACCOUNT. Source: Credo website, 10 Dec 2025; Goldman Sachs conference transcript, 10 Sep 2026; BofA conference transcript, 4 Jun 2026.',
  ('Back at xAI, the row itself was about to change.', 'c13'),
  ('It was moving into a data centre of its own.', 'c16'),
  ('Liquid cooling there would let it pack the machines much tighter, so 18 racks would become 6.', 'c13 c16 c23'),
  ("That changed how far the links had to run.", ''),
  ("Some of Credo's customers had links longer than seven metres, Brennan says, and that was too far for his copper.", 'c259 c74'),
  ("But in xAI's new row of just six racks, seven metres would reach every link.", 'c15 c23'),
  ('The trouble was that the cable Credo was offering reached only three.', 'c15'))
p('The purple cable stretches from 3 METRES to 7 METRES and touches the last of the six cabinets, stamp WHAT XAI ASKED FOR, BY BRENNAN\'S ACCOUNT; then two purple cables of the same length on a bench: OLDER, 400G and NEW, 800G, small print 7 METRES BOTH TIMES (c220, c01); a dial turns from 400 to 800 and a plain copper wire beside it shrinks, small print FASTER TENDS TO MEAN SHORTER: BRENNAN\'S POINT, SEPTEMBER 2025 (c75). Source: Goldman Sachs conference transcripts, 10 Sep 2025 and 10 Sep 2026; Barclays conference transcript, 10 Dec 2025; Credo Form 10-K, 23 Jun 2023; Credo release, 10 Oct 2024.',
  ('So xAI asked him to stretch it from three metres to seven.', 'c15 c18'),
  ("If Credo could do that, xAI told him, it could build a group of machines whose links don't drop.", 'c14'),
  ('Credo had reached seven metres before, but only at half the speed.', 'c220 c225'),
  ("Copper tends to lose reach as the signal speeds up, so this cable had to be fast and long at once.", 'c75'))
p('A release on a desk, CREDO, 10 OCTOBER 2024, THE 7-METRE FAMILY; then a quiet row of six racks on purple cables, three tags in turn, BRENNAN, 1 JUNE 2026: THE ONLY ONE HE CAN CALL FULLY DEPLOYED (c09); 1 DECEMBER 2026: CHANGED WHOLESALE (c06); 10 SEPTEMBER 2026: 99.9% UPTIME, XAI TOLD HIM (c20), the last one held and large, MEANS line on screen: "MEANS: ALMOST NO TIME LOST"; stamp THE SELLER SAYS SO. '+NOPIC+' Source: Credo release, 10 Oct 2024; transcripts of the 1 Jun and 1 Dec 2026 calls; Goldman Sachs conference transcript, 10 Sep 2026.',
  ('On 10 October 2024, Credo launched its new family of seven-metre cables.', 'c01 c236'),
  ('xAI changed over wholesale, Brennan says, from light to copper.', 'c06'),
  ('And in September 2026 he gave the result: xAI was telling him it had reached 99.9 percent uptime.', 'c20'),
  ('On that figure, the customer that had come to him very frustrated was now losing almost no time.', 'c20 c12'))
p('A card with three blank lines, ORDER SIZE / WHERE THEY WENT / A FIGURE FOR HOW MUCH OF XAI RUNS ON THEM, stamp NOT FOUND, small print BRENNAN\'S WORDS: "FULLY DEPLOYED", NO FIGURE (c09); then one purple cable spanning six racks end to end; the words written along it, "THE STABLE TRANSPORT PLATFORM WE NEED TO BUILD SUCH MASSIVE SYSTEMS", MASSINE MERZOUK, NETWORK ENGINEER AT X, ASSISTING XAI, CREDO\'S RELEASE, 10 OCTOBER 2024 (c02). '+NOPIC+' Source: Credo release, 10 Oct 2024.',
  ("We found no figure for how much of xAI runs on these cables, and no words from Musk about them.", 'c09'),
  ("What we did find from xAI's side comes from one engineer, in Credo's own launch release.", 'c02'),
  ('Massine Merzouk, who was assisting xAI from X, Musk\'s social network, said the cables "offer the stable transport platform we need to build such massive systems".', 'c02 c262'))

sec('Chapter 2: Laughed at')
p('Chapter card 2, LAUGHED AT; a workbench with a cut-open cable and a chip lying apart from it, stamp FIRST TRY: DID NOT WORK; then small cards FOUNDED 2008; JOB LAM AND LAWRENCE CHENG: LEFT MARVELL, AUGUST 2008 (c79 to c81) and BILL BRENNAN: MARVELL, 2000 TO 2011; CHIEF EXECUTIVE OF CREDO SINCE DECEMBER 2013 (c83, c84); small print FIRST PRODUCT CONTRACT AND FIRST DESIGN LICENCE: 2014 (c218); DESIGNS STILL 17% OF SALES, YEAR TO APRIL 2023 (c219). '+NOPIC+' Source: Barclays conference transcript, 10 Dec 2025; Credo proxy statement, 25 Aug 2026; Forms 10-K, 23 Jun 2023 and 15 Jun 2026.',
  ("The company that engineer was praising had failed the first time it tried to make a cable like this.", 'c90'),
  ('Job Lam and Lawrence Cheng both left the chip company Marvell in August 2008, and both helped found Credo that year.', 'c79 c80 c81'),
  ("Brennan was still at Marvell then, where he spent 11 years, and he took over at Credo in December 2013.", 'c83 c84'),
  ("Credo's first approach to the cable didn't work because, as Brennan tells it, it wasn't thinking about taking charge of the whole product.", 'c90'))
p('The chip and the cable on the bench are joined into one, tag THE WHOLE CABLE; then an empty meeting room, chairs pushed back, tag LAUGHED AT, BY HIS OWN ACCOUNT, LOOKING BACK ON 9 DECEMBER 2026. '+NOPIC+' Source: Barclays conference transcripts, 10 Dec 2025 and 9 Dec 2026.',
  ('So Brennan and his team made a bet.', 'c91'),
  ('Credo was a chip company, and now it would answer for the complete cable, and not only the chip inside it.', 'c91 c217'),
  ("They'd realised that otherwise the product might never exist.", 'c91'),
  ('People laughed at them, and even friendly rivals suggested it might not be the smartest move.', 'c92 c234'),
  ("Looking back in December 2026, Brennan said it had played out just the way they'd thought.", 'c93'))
p('A line from 2018 to 2024, tag SIX YEARS, OUR SUM; then a trading screen, NASDAQ: CRDO, 27 JANUARY 2022, 10 DOLLARS A SHARE (c97, never beside a later price); two bars to scale, WHOLE YEAR TO APRIL 2022: $106.5M and THREE MONTHS TO OCTOBER 2026: $540.2M, stamp OUR SUM: ABOUT A FIFTH; then the company\'s sign with the word AI missing from it, small print BRENNAN, 11 DECEMBER 2024. '+NOPIC+' Source: Credo Form 10-K, 23 Jun 2023; prospectus, 27 Jan 2022; Barclays conference transcript, 11 Dec 2024; our sums.',
  ('The first of these cables came in 2018, so by the time xAI asked, Credo had been working on them for about six years.', 'c220 c222 c237'),
  ('In between, in January 2022, its shares started trading on the Nasdaq stock market.', 'c96'),
  ("Credo's sales for that whole financial year were 106 million dollars, about a fifth of what it now sells in three months.", 'c98 c223'),
  ('The thing that would later change those numbers was AI.', 'c210'),
  ('Yet when Credo listed its shares, Brennan said in December 2024, they were hardly talking about it.', 'c99'))

sec('Chapter 3: Fifty-two percent')
p('Chapter card 3, FIFTY-TWO PERCENT; his words over a bright warehouse of boxed cables, "WE CONTINUE TO EXPECT WE WILL ACHIEVE AT LEAST $200 MILLION IN REVENUE", BILL BRENNAN, RESULTS RELEASE, 30 NOVEMBER 2022, FOR THE FULL FISCAL YEAR TO APRIL 2023 (c208); then one box grows until it fills half the floor, tag ONE CUSTOMER: 52%, THREE MONTHS TO 28 JANUARY 2023, small print CREDO DID NOT SAY WHO. '+NOPIC+' Source: Credo release, 30 Nov 2022; Form 10-Q, 2 Mar 2023.',
  ('What Brennan did have to talk about, that first year on the stock market, was a big number.', 'c208'),
  ('In November 2022 he wrote that "we continue to expect we will achieve at least $200 million in revenue" for the full financial year.', 'c208'),
  ("But a lot was resting on one buyer, because in the three months to January 2023 a single customer made up 52 percent of Credo's sales.", 'c104'),
  ("Credo didn't say who it was, so we won't guess.", 'c101'))
p('A single sheet of paper on a desk, FORM 8-K, 14 FEBRUARY 2023, the line "FOR REASONS CREDO UNDERSTANDS ARE UNRELATED TO CREDO\'S PERFORMANCE" lit, small card THE CUT: "ITS DEMAND FORECAST FOR CERTAIN CREDO PRODUCTS" (c101); a red line drawn under the forecast below it. No results on screen yet. Source: Credo Form 8-K, 14 Feb 2023.',
  ('Then that buyer pulled back.', 'c101'),
  ('On 14 February 2023, Credo put out a short filing, an official notice to investors.', 'c101'),
  ('Its largest customer had cut its forecast for some Credo products, "for reasons Credo understands are unrelated to Credo\'s performance".', 'c101'),
  ('That cut, and a weaker economy, made Credo lower its own forecast too.', 'c227'))
p('An empty chair at a long table, a telephone off the hook and a sheet headed FORECAST, its edge curling; tag CALL WITH ANALYSTS, 1 MARCH 2023, small print READ IN A TRANSCRIPT, NOT HEARD. '+NOPIC+' Source: transcript of the 1 Mar 2023 call.',
  ('About two weeks later, Brennan had to face analysts on a call, and he told them he was disappointed.', 'c111'),
  ("The orders and the forecast he'd had in his hand had made him more confident, he said, and now they were learning that things can change.", 'c110 c109'))
p('Two bars to scale, $54.3M, QUARTER TO JANUARY 2023 and $32.1M, QUARTER TO APRIL 2023; then a year bar stopping short of a dashed line, $184.2M under $200M; small card LOSS THAT QUARTER: $15.9M (c108); MEANS line on screen: "MEANS: ONE BUYER\'S CUT REACHED THE WHOLE YEAR". Source: Credo Form 8-K, 31 May 2023; Form 10-Q, 2 Mar 2023.',
  ("Then the numbers came in.", ''),
  ('Sales had gone from 54 million dollars in one quarter to 32 million in the next.', 'c105 c106'),
  ('The year Brennan had expected to bring in at least 200 million dollars ended at 184 million.', 'c208 c213'))
p('A dark data hall, one far row of lights coming on; his words across it, "COMPUTE IS NOW FACING A NEW HORIZON – GENERATIVE AI", BILL BRENNAN, RESULTS RELEASE, 31 MAY 2023 (c113). '+NOPIC+' Source: Credo Form 8-K, 31 May 2023.',
  ("On the day he had to report that, in May 2023, Brennan was already writing about where computing was heading.", 'c113'),
  ('"Compute is now facing a new horizon – generative AI", he told investors.', 'c113'))
p('Many small doors opening along a corridor; his words across them, "WE BELIEVE OUR GROWTH WILL BE LED BY MULTIPLE CUSTOMERS", BILL BRENNAN, RESULTS RELEASE, 24 AUGUST 2023 (c209). '+NOPIC+' Source: Credo release, 24 Aug 2023.',
  ('And after a year that had turned on one buyer, he described a different kind of growth.', 'c209'),
  ('Later that summer he wrote: "We believe our growth will be led by multiple customers".', 'c209'))
p('Two whole-year bars, almost level, $184.2M and $193.0M, YEARS TO APRIL 2023 AND APRIL 2024, small card LOSS IN THE SECOND: $28.4M (c249), the dark data hall still waiting behind it. Source: Credo Forms 8-K, 31 May 2023 and 1 Jun 2026.',
  ('But he had to wait for it.', ''),
  ('The whole year to April 2024 came in hardly higher than the one before, and Credo lost money.', 'c112 c134'))

sec('Chapter 4: One buyer')
p('Chapter card 4, ONE BUYER; a results release, 2 DECEMBER 2024, his words lifted off it, "EVEN GREATER DEMAND THAN INITIALLY PROJECTED", BILL BRENNAN (c210); then the yearly sales chart from our SEC pull, YEARS TO THE END OF APRIL OR START OF MAY: 2020 $53.8M, 2021 $58.7M, 2022 $106.5M, 2023 $184.2M, 2024 $193.0M, 2025 $436.8M, 2026 $1,335.1M; tag 6.9 TIMES IN TWO YEARS, OUR SUM (c215); MEANS line on screen: "MEANS: NEARLY SEVEN TIMES THE SALES IN TWO YEARS". '+NOPIC+' Source: Credo release, 2 Dec 2024; SEC EDGAR company facts, CRDO; our sum.',
  ('When the growth did come, it came fast.', ''),
  ('The turning point had arrived, Brennan wrote in December 2024, and "we are experiencing even greater demand than initially projected".', 'c210'),
  ('He put that down to AI, and to deeper ties with customers.', 'c210'),
  ('Credo sold 193 million dollars\' worth in the year to April 2024, and 1.3 billion in the year to May 2026.', 'c112 c44'),
  ("That's nearly seven times as much in two years, and along the way its loss turned into a profit.", 'c215 c134'))
p('The yearly chart leaves; two bars, $268.0M, AUGUST TO OCTOBER 2025 and $540.2M, AUGUST TO OCTOBER 2026; 29 of 100 coins slide aside, tag 29 OF EVERY 100 DOLLARS LEFT AS PROFIT, $157.0M (c133, c132); card CABLES OF ALL LENGTHS: OVER 90% OF THE GROWTH (c137), small print NOT IN THE FILING: HOW MUCH WAS THE 7-METRE CABLE (c239); small card WHO MAKES THEM: BIZLINK, CABLES; TSMC, CHIPS (c161, c162). Source: Credo Form 10-Q, 2 Dec 2026; Credo results, 1 Dec 2026; Form 10-K, 15 Jun 2026.',
  ("And it was still going in the latest quarter, to October 2026, when Credo's sales doubled on the same quarter a year before.", 'c39 c239'),
  ("Cables like the one xAI asked for, at every length, brought in over 90 percent of that growth.", 'c137'),
  ("Credo's filing for the quarter doesn't say how much came from the seven-metre one.", 'c239'))
p('A telephone and the tag CALL, 1 DECEMBER 2026: ONE CUSTOMER, "APPROXIMATELY 50%" (c05); then, later on the same line, THE CUSTOMER THAT SURGED: XAI (c04), small print READ IN THREE THIRD-PARTY TRANSCRIPTS, NOT HEARD; the filing\'s table, CUSTOMER A 51%, CUSTOMER D 12%, CUSTOMER E 12% (c26, c36, c186); the call and the table slide together, stamp OUR READING: CUSTOMER A IS XAI. '+NOPIC+' Source: transcripts of the 1 Dec 2026 call; Credo Form 10-Q, 2 Dec 2026.',
  ("One buyer was far bigger than the rest that quarter.", 'c26'),
  ("On the December 2026 call, Brennan told investors that a single customer had come to about half of the quarter's sales.", 'c05 c04'),
  ("He didn't name it there, and the filing says only Customer A.", 'c26 c28'),
  ("But later on that call he named xAI as the customer that had surged.", 'c04'),
  ("The next two in the filing's table were about 12 percent each, so no other buyer came close.", 'c36 c186'),
  ("That's why we take Customer A to be xAI.", ''),
  ("If a filing ever puts another name there, we're wrong.", ''))
p('Three bars that add up to the whole rise of $272M: CUSTOMER A, WHO WE TAKE TO BE XAI, +$233M, EVERYONE ELSE +$87M, CUSTOMER D -$48M, stamp OUR SUM, HOW: SHARE OF SALES TIMES SALES, EACH YEAR, THEN THE DIFFERENCE; tag 233 OF 272 = ABOUT 85%. The dollar parts stay up while the line is said. Source: Credo Form 10-Q, 2 Dec 2026; our sums.',
  ("So we worked out how much of the growth came from that one buyer.", ''),
  ("We took each customer's share from the filing, turned it into dollars and compared the quarter with the same one a year earlier.", 'c199 c200 c201'),
  ("Credo's sales had gone up by about 272 million dollars, and that buyer alone bought about 233 million more than before.", 'c198 c199'),
  ("That extra 233 million is about 85 percent of the whole rise.", 'c202 c199'),
  ("So most of that growth hung on what one customer decided to buy.", 'c202'),
  ("One other big buyer shrank, and everyone else, taken together, grew.", 'c200 c201'))
p('One buyer\'s latest six quarters as bars: $78M, $43M (marked THE YEAR-AGO QUARTER: SMALLEST OF ITS LATEST SIX), $159M, $148M, $134M, $275M, QUARTERS TO AUGUST 2025 THROUGH OCTOBER 2026, stamp OUR SUMS, OUR MATCHING OF THE LETTERS; then one card, held: WITHOUT THIS BUYER, UP ABOUT 18%; WITHOUT IT AND CUSTOMER D, UP ABOUT 78%; NEITHER IS THE REAL NUMBER: IT DEPENDS WHO YOU LEAVE OUT (c49, c191, always together); MEANS line on screen: "MEANS: SALES TO THIS BUYER SWING". Source: Credo Forms 10-Q, 2025 and 2026; Form 10-K, 15 Jun 2026; our sums.',
  ("That jump begins at a low point, though.", 'c55'),
  ("We followed the buyer back through six quarters of filings.", 'c54 c55 c58 c45'),
  ("Credo doesn't always give a customer the same letter, so the matching is ours.", 'c29 c32 c185'),
  ("The quarter the jump starts from was the smallest of the six, at about 43 million dollars.", 'c55'),
  ('Sales to that buyer had nearly halved to get there, and later they doubled in a single quarter.', 'c54 c55 c58 c45'),
  ('What swings up this fast can swing down again.', ''))
p('A year bar, YEAR TO MAY 2025, with 63% filled; a name plate slides under it, CUSTOMER D, OUR MATCHING; beside it an empty plate, THE CUSTOMER OF 2023?, stamp THE FILINGS WE READ DO NOT SAY IF IT WAS D; small card TOP TEN CUSTOMERS: ABOUT 90% OF SALES, YEAR TO MAY 2026 (c169). Source: Credo Forms 10-K for the years to 3 May 2025 and 2 May 2026; Forms 10-Q for the quarters to 2 Nov 2024, 1 Nov 2025 and 31 Oct 2026; our matching.',
  ('Credo has leaned on one buyer even harder than this.', ''),
  ('In the year to May 2025, a different customer made up 63 percent of its sales, nearly two dollars in every three.', 'c231 c242'),
  ("It's the big buyer whose purchases fell in the comparison just now.", 'c231 c243 c244 c200'))
p('A loading bay with one lorry leaving in a hurry and others waiting, a wall clock; tag CALL, 1 DECEMBER 2026, small print READ IN TRANSCRIPTS, NOT HEARD; card FINANCE CHIEF DAN FLEMING EXPECTS THREE TO FIVE CUSTOMERS ABOVE 10% (c124). '+NOPIC+' Source: transcripts of the 1 Dec 2026 call.',
  ("Brennan has an answer for swings like these.", ''),
  ("On the December 2026 call he said they're nothing new, and that they come when a customer is racing to switch on a big batch of machines.", 'c123'),
  ('His finance chief said to expect three to five customers, each worth more than a tenth of sales, in the coming quarters.', 'c124'))
p('Two quarters side by side, 52%, TO JANUARY 2023 and 51%, TO OCTOBER 2026; then the annual report open at one lit line, "WE GENERALLY DO NOT OBTAIN LONG-TERM COMMITMENTS WITH OUR CUSTOMERS" (c166), small card IN SOME CASES, ORDERS CAN BE CANCELLED AT RELATIVELY SHORT NOTICE, WITHOUT PENALTY (c168). Source: Credo Form 10-K, 15 Jun 2026; Forms 10-Q, 2 Mar 2023 and 2 Dec 2026.',
  ('But Brennan was talking about customers who speed up, and in February 2023 one had slowed down.', 'c123 c101'),
  ("And customers like these aren't tied down by much.", 'c166 c168'),
  ('"We generally do not obtain long-term commitments with our customers", says Credo\'s annual report from June 2026.', 'c166'))

sec('Chapter 5: The eighth metre')
p('Chapter card 5, THE EIGHTH METRE; a tape measure beside the purple cable, 7 M marked MAXIMUM, HIS VIEW, SEPTEMBER 2025; a dial turns one notch to AT THE NEXT SPEED and two marks appear, PROBABLY 5 M, SEPTEMBER 2025 and 7 M OR 6 M, DECEMBER 2026, stamp HIS ESTIMATES (c75, c241); small card ABOUT A MILLION CABLES SHIPPED, THREE MONTHS TO OCTOBER 2026, HE SAYS (c76). Source: Goldman Sachs conference transcript, 10 Sep 2025; Barclays conference transcript, 9 Dec 2026; transcript of the 1 Dec 2026 call.',
  ("One thing that could slow a buyer is the cable's reach, because copper only wins while the distance stays short.", 'c62 c74'),
  ('In September 2025, Brennan thought seven metres would be the maximum, and that at the next speed up it would probably drop to five.', 'c74 c75'),
  ('By December 2026 he was speaking of seven metres or six for that next speed.', 'c241'),
  ("Neither is further than today.", 'c64 c241'))
p('A long row of racks, plain buckets at its far end; the purple cable stops short of the last racks; tag ORACLE\'S ROWS, AS BRENNAN TELLS IT; then the card SOME OF THE NAMES CREDO GIVES: ORACLE, LIGHT LINKS (c148); MICROSOFT, A SWITCH CABLE (c95); TENSORWAVE, CABLES AND LIGHT (c149); REBELLIONS, AI SYSTEMS (c150); AMAZON, A RIGHT TO BUY SHARES EARNED BY BUYING, ALL USED BY MAY 2026 (c151 to c153); last line CREDO HAS NOT SAID WHO CUSTOMER A OR CUSTOMER D IS. Source: Goldman Sachs conference transcript, 10 Sep 2026; Credo Form 10-K, 15 Jun 2026; Credo releases, 25 Feb and 20 May 2026.',
  ('For some, seven is already too short.', 'c216'),
  ("Oracle, the company with the buckets, came to Credo wanting its own dropping links cured, Brennan says.", 'c216 c73'),
  ("But its links were longer than seven metres, and it couldn't redesign.", 'c216'),
  ('So the two companies went to work on a steadier link of light instead.', 'c148'))
p('Two racks a few steps apart, a thin beam of light crossing between them; tag BROADCOM, NAMED BY CREDO AS A COMPETITOR (c130); tag BETWEEN RACKS: FINE WITH LIGHT, 4 MARCH 2026, small print READ IN A TRANSCRIPT; then one card headed INSIDE THE RACK: A DIFFERENT LINK: NVIDIA\'S JENSEN HUANG, 16 MARCH 2026, COPPER STILL IMPORTANT, AND LIGHT TOO (c114, c115); MARVELL\'S MATT MURPHY, 1 DECEMBER 2026, THE MOVE TO LIGHT "IS HAPPENING NOW" (c118); BROADCOM, COPPER AS LONG AS YOU CAN (c116). '+NOPIC+' Source: transcript of Broadcom\'s 4 Mar 2026 call; Credo Form 10-K, 15 Jun 2026; NVIDIA transcript, 16 Mar 2026; Marvell transcript filed with the SEC, 2 Dec 2026.',
  ("Not everyone insists on copper between racks, either.", 'c117'),
  ("Broadcom is on Credo's own list of rivals.", 'c130'),
  ("In March 2026 its chief, Hock Tan, said Broadcom was fine with light for linking one rack to another.", 'c117'),
  ("Linking racks is the very job Credo's cable does, up to seven metres.", 'c62'))
p('A second cable, plain grey, unrolls beside the purple one and runs past it to 12 M, tag MARVELL, 8 DECEMBER 2026: UP TO 12 METRES, second tag UP TO 9 METRES AT THE NEXT SPEED, small print A MAKER\'S CLAIMS, BOTH WITH AN OPTIONAL FEATURE, 800G AND 1.6T (c127); stamp SAMPLES ONLY; small card PATENT AGREEMENT BETWEEN THE TWO, ANNOUNCED 17 NOVEMBER 2026, TERMS CONFIDENTIAL (c129). Source: Marvell release, 8 Dec 2026; Credo release, 17 Nov 2026.',
  ('Then came a longer copper cable, from a company Brennan knows well.', ''),
  ("Marvell, where he'd spent those 11 years, launched its own line on 8 December 2026.", 'c126 c84'),
  ("With an optional extra, Marvell claims up to 12 metres at the speed where Credo's cable reaches seven, and up to nine at the next speed up.", 'c127'),
  ("So far it's only sending out samples, but if those lengths hold up, Marvell's cable would reach rows that Credo's can't.", 'c128'))
p('A stage with an empty chair and a microphone, tag BARCLAYS CONFERENCE, 9 DECEMBER 2026, small print READ IN A TRANSCRIPT, NOT HEARD; card HIS PAY AWARD: TIED TO SALES AND SHARE PRICE (c156), small print THE PLAN BEHIND IT: $5 BILLION A YEAR BY THE END OF FISCAL 2031, 3.7 TIMES THE YEAR TO MAY 2026, OUR SUM; NOT A FORECAST TO INVESTORS (c154, c155); then the tape measure running out past the end of the purple cable. '+NOPIC+' Source: Credo proxy statement, 25 Aug 2026; Barclays conference transcript, 9 Dec 2026.',
  ("The next day, Brennan was back on stage at the Barclays conference.", 'c119'),
  ("Part of his pay rides on Credo's sales and its share price.", 'c156'),
  ("On that stage he gave his rule.", 'c119'),
  ('If you can use copper, he said, you will use copper.', 'c119'),
  ('Never in history, he claimed, has light replaced copper where copper could do the job.', 'c120'))

sec('Chapter 6: He buys light')
p('Chapter card 6, HE BUYS LIGHT; an open crate, a fine glass-and-light chip under a lamp; his words across it, "THE TWO CONSTRAINTS THAT MATTER MOST AT SCALE: RELIABILITY AND POWER EFFICIENCY", BILL BRENNAN, CREDO\'S RELEASE, 13 APRIL 2026 (c258), small print WHAT THE COPPER-TO-LIGHT PLATFORM IS FOR (c206); small cards ALSO BOUGHT: HYPERLUME $92.0M, SEPTEMBER 2025 (c144); COMIRA $35.1M, FEBRUARY 2026 (c145). '+NOPIC+' Source: Credo release, 13 Apr 2026; Form 10-Q, 2 Dec 2026.',
  ("Yet the man who gave that rule had already made a second bet, and this one was on light.", 'c142 c119'),
  ('On 13 April 2026, months before that day on stage, Credo announced it was buying DustPhotonics, which develops chips for links made of light.', 'c206 c142'),
  ('Credo was building a platform that runs from copper to light, Brennan wrote that day.', 'c206'),
  ('It was there to solve "the two constraints that matter most at scale: reliability and power efficiency".', 'c258'),
  ("In plain words, he was after links that don't drop, on less power.", 'c258'),
  ('Credo already sold some parts for light, and now it would own the maker of the chips too.', 'c245 c142'))
p('Two bars side by side to scale: DUSTPHOTONICS, CLOSED 28 MAY 2026: $1.3 BILLION, and ALL OF CREDO\'S SALES, YEAR TO 2 MAY 2026: $1,335.1M, stamp OUR SUM: ABOUT 97%; MEANS line on screen: "MEANS: ABOUT A WHOLE YEAR OF SALES, FOR ONE COMPANY". No cash figure beside it: the row does not say how it was paid. Source: Credo Form 10-Q, 2 Dec 2026; Form 8-K, 1 Jun 2026; our sum.',
  ('The deal closed on 28 May 2026, and it was worth 1.3 billion dollars.', 'c142'),
  ("That's about as much as everything Credo had sold in its whole financial year, which had ended that same month.", 'c143'))
p('A crate of glass links is set down beside a purple cable that is still plugged in and lit; tag SPACEX, OWNER OF XAI SINCE 2 FEBRUARY 2026; tag MESH OPTICAL, 6 JULY 2026: $249 MILLION, IN SPACEX SHARES; then the filing page, stamp IT DOES NOT SAY IT REPLACES ANY CABLE. Source: SpaceX Form 10-Q, 22 Oct 2026; SpaceX prospectus, 12 Jun 2026.',
  ('Less than six weeks later, the other side of this story bought into light as well.', 'c233'),
  ("SpaceX already owned xAI.", 'c182'),
  ("On 6 July 2026 it took over Mesh Optical, which makes links of light for data centres, for 249 million dollars in its own shares.", 'c131'),
  ("SpaceX's filing doesn't say that Mesh will replace a single cable.", 'c131'))
p('His words down a long corridor that runs from a single chip to a far building, "OUR PORTFOLIO NOW SPANS CONNECTIVITY FROM MILLIMETERS TO KILOMETERS", BILL BRENNAN, RESULTS RELEASE, 1 SEPTEMBER 2026 (c205); then a dashed bar, SALES FROM LIGHT, YEAR TO ABOUT MAY 2027: OVER $600M, HIS FORECAST, beside a solid one, ALL SALES, YEAR TO MAY 2025: $436.8M; small card LIGHT: MORE THAN 10 TIMES BIGGER THIS YEAR; CABLES: UP 50% TO 60%, HIS FORECASTS (c141); small card A LIGHT CABLE AIMED AT UP TO 50 METRES, FIRST SALES TARGETED FOR THE YEAR FROM MAY 2027 (c146, c147); small print WHAT ELSE IT SELLS: MEMORY AND CHIP-TO-CHIP LINKS, RETIMERS (c139). '+NOPIC+' Source: Credo release, 1 Sep 2026; transcripts of the 1 Sep and 1 Dec 2026 calls; Credo Form 8-K, 1 Jun 2026; Credo release, 12 Oct 2026.',
  ('"Our portfolio now spans connectivity from millimeters to kilometers", Brennan wrote on 1 September 2026.', 'c205'),
  ('On a call that day, he said Credo was on track for more than 600 million dollars of sales from light in the year to about May 2027.', 'c140'),
  ("If he's right, light alone would bring in more than the whole company had sold two years earlier.", 'c224'),
  ("He expects his cables to keep growing too, but light to grow faster.", 'c122'))
p('A row of racks running on and on past the end of the purple cable, and a thin line of light carrying on from where it stops; tag CALL, 1 DECEMBER 2026, small print READ IN TRANSCRIPTS, NOT HEARD. '+NOPIC+' Source: transcripts of the 1 Dec 2026 call.',
  ("On the December 2026 call, an analyst asked him whether customers might move to light.", 'c121 c257'),
  ("Brennan said he wasn't concerned, and he pointed to xAI, which had gone the other way because it needed a network it could rely on.", 'c121 c06 c07'),
  ('But he also said that designs can change and connections can become longer.', 'c121'),
  ('That, he said, was why he was so upbeat about the range of products Credo had put together.', 'c121'))

sec('Payoff')
p('The six racks of chapter 1 with one purple cable across them; two papers beside it, THE SELLER\'S ACCOUNT and ONE ENGINEER\'S PRAISE, and an empty third, A STATEMENT FROM XAI OR MUSK, stamp NOT FOUND. '+NOPIC+' Source: transcripts of the 1 Dec 2026 call; Credo release, 10 Oct 2024; Credo website, 10 Dec 2025.',
  ("So why did Musk's AI company trade light for copper?", ''),
  ("By Brennan's account, because its links kept dropping, and because its row of machines folded up until copper could reach across it.", 'c06 c07 c16 c15 c18'),
  ("One engineer praised the cables in public, but xAI itself hasn't told that story anywhere we could find.", 'c02'))
p('A row of buyers as blocks to scale, one far bigger than the rest, tag ONE CUSTOMER: 51% OF SALES, THREE MONTHS TO 31 OCTOBER 2026 (c26), then TOP TEN: ABOUT 90%, YEAR TO 2 MAY 2026 (c169); small print GENERALLY NO LONG-TERM COMMITMENTS, CREDO FORM 10-K (c166); card AS SAFE AS THE NEXT ORDERS FROM A FEW VERY LARGE BUYERS, stamp OUR READING. Source: Credo Form 10-Q, 2 Dec 2026; Form 10-K, 15 Jun 2026; our reading.',
  ("As for how safe Credo is, it's growing fast and it makes a profit, but our reading is that it's about as safe as the next orders from a few very large buyers.", 'c39 c134'),
  ('One customer made up about half of Credo\'s sales in the latest quarter, and ten made up about 90 percent in its last full year.', 'c26 c169'),
  ('They generally make no long-term commitments, Credo says, and in some cases they can cancel orders at relatively short notice, without penalty.', 'c166 c168'))
p('The 2023 bars return, $54.3M falling to $32.1M, DOWN 41% IN ONE QUARTER, small print A WEAKER ECONOMY PLAYED A PART TOO, CREDO SAID (c227); then two dials, MORE LARGE BUYERS and THE DISTANCE GROWS, neither pointing anywhere, stamp OUR READING; under the second dial a crate of light parts, DUSTPHOTONICS, OWNED SINCE 28 MAY 2026. Source: Credo Forms 8-K, 14 Feb and 31 May 2023; Form 10-Q, 2 Dec 2026; our reading.',
  ('When Credo\'s largest customer cut its forecast in 2023, in a weaker economy too, sales fell by about two fifths in a quarter.', 'c101 c107 c227'),
  ('More large buyers would make Credo safer, and links growing past what copper can reach would make it less safe.', 'c121'),
  ('But if that day comes, the man with the copper cable already has a light company.', 'c142'))
p('Two calendar pages: MARVELL\'S CABLES, GENERAL SALE EXPECTED JANUARY TO MARCH 2027, and CREDO\'S NEXT RESULTS, DAY NOT ANNOUNCED AS OF 30 DECEMBER 2026, small print FORECAST: SALES OF $645M TO $655M (c136); under them, IS ONE BUYER STILL HALF? Re-check both on upload day. Source: Marvell release, 8 Dec 2026; Credo Form 8-K, 1 Dec 2026; Credo events page, read 30 Dec 2026.',
  ('Two things should tell us more.', ''),
  ('Marvell expects its cables to be on general sale in the first three months of 2027, and that should show how far copper can reach.', 'c128'),
  ("And Credo's next results, which had no date as of 30 December 2026, will show whether one buyer is still half of its sales.", 'c136 c238'))

sec('Close')
p('First picture, for the first sentence: the Promise\'s purple cable on the floor again, the camera travelling along it to its end; tag 7 METRES, SIX RACKS. Then the end card with the sources line, the education-only line and the question; held 15-20 s; no next video is named. Source: Credo Form 10-K, 15 Jun 2026; Goldman Sachs conference transcript, 10 Sep 2026; Credo website, 10 Dec 2025.',
  ("What xAI asked for, Brennan says, was a copper cable, seven metres long, and for a row of six racks that was enough.", 'c18 c23 c15'),
  ("The sales figures come from Credo's own filings, the sums are ours, and what Brennan said on calls and on stage we read in transcripts.", ''),
  ('This video is for education only, not investment advice.', ''),
  ("If you ran Credo, what would worry you more, one buyer or one more metre?", ''))

SAYS_PART = {   # (row, start of sentence): the piece of the sentence that row holds
 ('c01', 'On 10 October'): "Credo launched its new family of seven-metre cables",
 ('c05', 'On the December 2026 call, Brennan'): "Brennan told investors that a single customer had come to about half of the quarter's sales",
 ('c39', 'And it was still'): "Credo's sales doubled",
 ('c239', 'And it was still'): "in the latest quarter, to October 2026",
 ('c04', 'On the December 2026 call, Brennan'): "On the December 2026 call",
 ('c75', 'In September 2025'): "at the next speed up it would probably drop to five",
 ('c107', 'In 2023 Credo'): "sales fell by about two fifths in a quarter",
 ('c107', "When Credo's largest"): "sales fell by about two fifths in a quarter",
 ('c101', "When Credo's largest"): "When Credo's largest customer cut its forecast in 2023",
 ('c227', "When Credo's largest"): "in a weaker economy too",
 ('c134', 'The whole year'): "and Credo lost money",
 ('c39', 'As for how'): "it's growing fast",
 ('c134', 'As for how'): "it makes a profit",
 ('c26', 'One customer made'): "One customer made up about half of Credo's sales in the latest quarter",
 ('c169', 'One customer made'): "ten made up about 90 percent in its last full year",
 ('c166', 'They generally'): "They generally make no long-term commitments, Credo says",
 ('c168', 'They generally'): "in some cases they can cancel orders at relatively short notice, without penalty",
 ('c262', 'Massine'): "X, Musk's social network",
 ('c02', 'Massine'): "said the cables \"offer the stable transport platform we need to build such massive systems\"",
 ('c12', 'On that figure'): "the customer that had come to him very frustrated",
 ('c256', 'On the same page'): "Steve Manley, a network engineer at Oracle",
}
OURS = {        # what a sentence adds beyond its rows, and is spoken as ours
 "We think it's xAI": 'our reading; the evidence is in chapter 4 (c26, c04, c05, c36, c186)',
 "That's why we take": 'our reading, from the rows of the three sentences before it',
 'What we did find': 'that it is all we found is our own search',
 'We found no figure': 'that we found no figure and no words from Musk is our own search',
}
LOG_ROWS = {   # sentences that need no row of their own: the rows whose source lines they lean on, for changes_log.md (fix_quotes)
 "We think it's xAI": 'c04 c26', 'That sounds like a step': 'c62', 'The trick is': 'c61', 'Picture a runner': 'c61', "That's how Brennan": 'c12',
 'That changed how far': 'c259 c15', 'Then the numbers came': 'c106', 'But he had to wait': 'c209 c112', 'When the growth did': 'c210', "That's why we take": 'c04 c05 c26',
 'If a filing ever': 'c28', 'So we worked out': 'c26', 'What swings up': 'c54 c45', '"They were using': 'c21', 'As for how safe': 'c101 c121', 'Credo has leaned': 'c231',
}
MOVED = []   # sentences unchanged since draft 8 that now name one more row
NEW_ROWS = [{   # proposed to the source-researcher; every word of the quote is in the saved file
 'id': 'c262', 'fact': "PLAIN WORDS for X: the social network once called Twitter, controlled by Elon Musk when the engineer spoke (October 2024).",
 'says': [], 'used_in': ['script'], 'as_of': '2026-06-12',
 'source': 'Space Exploration Technologies Corp., IPO prospectus (424B4), 12 Jun 2026 (copy read for our SpaceX film)',
 'url': 'https://www.sec.gov/Archives/edgar/data/1181412/000162828026042639/spaceexplorationtechnologi.htm', 'kind': 'primary',
 'quote': 'was acquired by Mr. Elon Musk in October 2022', 'retrieved': '2026-12-30', 'saved': 'research/sources/spacex-2026-06-12-424b4-colossus-excerpt.txt',
 'note': 'Proposed by the scriptwriter, 31 Dec 2026. The sentence is about Twitter, Inc.; the same passage says Mr. Musk had a controlling financial interest in X. "Social network" is our plain word for it; the saved passage does not use it.'}]
def part(i, s):
    for (row, start), piece in SAYS_PART.items():
        if row == i and s.startswith(start):
            assert piece in s, (row, piece)
            return piece
    return s.rstrip('.')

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
                src = [f"{i} ({led[i]['saved']}): \"{max(re.split('[“”\"]', ' '.join(led[i]['quote'].split())), key=len).strip()}\"" for i in dict.fromkeys(x for i in rows for x in leaves(i, led)) if led[i].get('quote') and led[i].get('saved')]
                out.append(f'- {s} <- ' + '; '.join(own + src))
    return out

def sources(says_rows, led):
    out = ['## Sources', 'Each spoken sentence with the ledger rows behind it, each row\'s source and a piece of its quote; our own sums show their working. "Ours or narration" = no figure, date, name or quote that needs a row. The says of this draft are proposed in drafts/says_proposed_draft10.yaml.', '']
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
    led = {c['id']: c for c in yaml.safe_load(open(V/'claims.yaml'))['claims'] + NEW_ROWS}
    old = {i: c.get('says') or [] for i, c in led.items()}
    script = ' '.join(s for _, ps in S for _, ss in ps for s, _ in ss)
    prev = (V/'drafts/script_draft8.md').read_text().split('## Sources')[0]
    says = {}       # only rows a changed sentence touches: the ledger's says that are still spoken, plus the new sentences
    for i, c in led.items():
        keep = [x for x in c.get('says') or [] if x in script]
        new = [part(i, s) for _, ps in S for _, ss in ps for s, r in ss if i in r.split() and (s not in prev or any(i == m and s.startswith(b) for m, b in MOVED))]
        keep = [x for x in keep if not any(x in n for n in new)]
        if new or len(keep) != len(c.get('says') or []): says[i] = keep + new
    head = '''# Proposed "says" for claims.yaml, script draft 10 (31 Dec 2026), from the scriptwriter. NOT applied by the scriptwriter: the source-researcher applies them.
# ONE FILE FOR DRAFTS 9 AND 10: it replaces says_proposed_draft9.yaml, which was never applied; do not apply that one.
# Only the rows that a sentence changed since draft 8 touches. Each list REPLACES that row's says. One new row is proposed: c262 (what X is).
# Test: python3 pipeline/qa/contract_check.py content/<folder> --stage script --says <this file>
'''
    (V/'drafts/says_proposed_draft10.yaml').write_text(head + yaml.safe_dump({'says': dict(sorted(says.items(), key=lambda x: int(x[0][1:]))), 'new_rows': [dict(NEW_ROWS[0], says=says['c262'])]}, sort_keys=False, allow_unicode=True, width=1000))
    body = ["# The 7-Meter Cable Behind Elon Musk's AI: script draft 10 (31 Dec 2026)", '', 'One paragraph per line: `[visual note for the picture plan] spoken words`. Title B: "One Buyer, Half of Credo\'s Quarter: Is It Elon Musk\'s AI?". Told through Bill Brennan. Words from calls and conferences are reported speech, not quotes: no recording has been heard.', '']
    n = 0
    for t, ps in S:
        body.append('## ' + t); w = 0
        for note, ss in ps:
            sp = ' '.join(s for s, _ in ss); w += len(sp.split()); body.append(f'[{note}] {sp}')
        body.append(''); n += w; print(f'{w:5} {n:5}  {t}')
    txt = '\n'.join(body) + '\n' + sources(says, led) + '\n'
    (V/'drafts/script_draft10.md').write_text(txt)
    if '--land' in sys.argv: (V/'script.md').write_text(txt)
