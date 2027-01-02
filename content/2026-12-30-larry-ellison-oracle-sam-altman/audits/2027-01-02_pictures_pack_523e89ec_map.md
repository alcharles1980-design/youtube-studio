# MAP: every sentence and the overlays that appear with it (overlays stay up to the end of the paragraph)
PACE PASS (body, the page as filmed, 32.2 changes a minute, longest still stretch 5.0 s): 0 stretches over 5 s MARGIN: longest stretch 5.0 s is within 0.5 s of the 5 s limit: a small shift of a crossfade can flip it
INFO PASS (scene file: every picture of the scene file has words to read)
FRAME NOTE (5 finding(s), not binding for scene films, Albert 29 Dec 2026: of 103 stills; full list pictures_cloud_2026-12-30-larry-ellison-oracle-sam-altman/frame_fill.txt)
VARIETY FAIL (5 problems: MOTION: h00.0 pushes in 1.5 times (at most 1.25: a gentle move) | MOTION: h00.1 pushes in 1.3 times (at most 1.25: a gentle move) | MOTION: h00.2 pushes in 1.45 times (at most 1.25: a gentle move) | MOTION: h01.0 pushes in 1.9 times (at most 1.25: a gentle move) | MOTION: h04.0 pushes in 1.35 times ; python3 pipeline/qa/variety_check.py content/<folder>)
UNIQUE FAIL (7 finding(s); R18 strict): UNIQUE: h00.1 is replaced after 2.00 s (at least 2.5 s a picture)  Fix BEFORE the full render (art-director; python3 pipeline/qa/unique_images.py content/<folder>).
ARCHIVE PASS (0 finding(s); R18 strict): ARCHIVE: 0 archive item(s), 0 file(s), 0 chapter(s) with a real subject
MOTION NOTE (8 finding(s), not binding for scene films, Albert 29 Dec 2026: MOTION: a region of the picture holds still 2.2 s at 2.2 s (the most allowed is 2 s))
LAYOUT PASS (0 finding(s); R18 strict): LAYOUT: not applied to a scene video (the limits Albert accepted, 28 Dec 2026: no limit on full-screen pictures); UNIQUE holds its limits
TEXTFIT PASS (0 finding(s); R18 strict): TEXTFIT: 496 step(s) measured, 2307 text boxes
COUNT PASS (0 finding(s); R19 strict): COUNT: replaced for a scene video by UNIQUE (at least 3 pictures a paragraph on average; the limits Albert accepted, 28 Dec 2026)
NEARCOPY PASS (0 finding(s); R19 strict): NEARCOPY: 259 pictures fingerprinted, 0 near-copy pair(s) (limit 10 / 10 of 64)
SCENES PASS (0 finding(s); R19 strict): SCENES: 259 pictures, 164 scene types (biggest 6%), 0 same-scene pair(s) within 30 s, 36 pair(s) anywhere look alike (advice)
SHOTS FAIL (2 finding(s) that block, P28): v5: number steps with no number_style of T|C|B|P|U|M|L|S|O|G: 2, e.g. P1 step 0 (None); P1 step 1 (None)  Also NOTE: 3 finding(s), not binding for scene films, Albert 29 Dec 2026.  Fix BEFORE the full render (art-director; python3 pipeline/qa/shot_kind.py content/<folder>).
OCR PASS (0 finding(s), full list ocr_report.md): no unasked lettering read in 259 pictures
NOTEMATCH WARN (1 finding(s), full list note_match.md): 1 more pictures are doubtful against their note, for the art-director (e.g. or_p19_01)
LEGIBILITY WARN (1 finding(s), full list legibility.md): 43 screens put up words faster than they can be read; worst at 11:07 body time: 47 new words for 4.56 s (needs 14.1 s, 10.3 words a second)

Timings: the RECORDED body voice (voice/sentences.json from the voice round).

HOOK P0: In September 2025, ChatGPT's maker, OpenAI, said its partnership with Larry Ellison's Oracle was worth more than 300 billion dollars over five years.
HOOK P0: By our sum, an average year of it nearly matches Oracle's last full year of sales.
HOOK P1: Ellison told a 2007 conference how he'd nearly lost Oracle, when he "drove the company into a brick wall at 150 miles per hour".
HOOK P2: Now OpenAI is the customer, and Oracle builds first.
HOOK P2: Is Ellison heading for the same wall?
P3 S0: In that partnership, Ellison's Oracle builds the data centres, great halls of computers, and OpenAI, which Sam Altman runs, is the customer that pays to use them.
    -> bgm | head Who builds, who pays | label Oracle builds the data centres | bgm | label Data centre: a hall of computers | bgm | label Sam Altman, chief executive of OpenAI | bgm | label OpenAI pays to use them | src Facts: OpenAI, 23 September 2025; Oracle release, 1 February 2026.  HOLD? 10.1 s with all its overlays at the start: add a mid-sentence reveal (frac) (P20)
P3 S1: The terms aren't public, so we can't say who pays how much, or when.
    -> bgm | head The terms are private | label Who pays how much, and when: not public | src Facts: Oracle release, 1 February 2026.
P4 S0: Much of what Oracle sells is still support for software its customers already have.
    -> bgm | head What Oracle sells | label Year to 31 May 2026, rounded | panel What Oracle sells, year to May 2026
P4 S1: What OpenAI uses is a newer part of the business, renting out computing power.
    -> bgm | label Renting out computing power | src Facts: Oracle 10-K, 22 June 2026.
P5 S0: At 82, Ellison is still Oracle's executive chair and technology chief.
    -> bgm | head Still at the top | label Larry Ellison, 82: executive chair and technology chief | bgm | label Still in charge of the technology
P5 S1: In September 2026 he held 38.2 percent of the company, more than a third, so what happens to Oracle happens to him.
    -> bgm | label Counted with options he could soon use | panel His share of Oracle, September 2026 | bgm | label His fortune rises and falls with it | src Facts: Oracle proxy statement, 25 September 2026.
P6 S0: His story starts with a young man giving up on what everyone wanted him to be.
    -> bgm | head Where it starts | label First, what Ellison gave up | src Facts: USC Today, 13 May 2016.
P7 S0: Larry Ellison was born in New York City in 1944.
    -> bgm | head Born in 1944 | label New York City, 1944
P7 S1: His mother was 19 and unmarried, and at nine months old he went to relatives in Chicago, who adopted him.
    -> bgm | label His mother: 19 and unmarried | bgm | label At nine months: to relatives in Chicago
P7 S2: "I believed until I was twelve years old that I was not adopted," he said in an interview in 1997.
    -> bgm | quote "I believed until I was twelve years old that I was not adopted" | bgm | label Said in 1997, looking back | src Facts: Academy of Achievement, biography and interview, 22 May 1997.
P8 S0: Almost everyone who mattered to him wanted him to be a doctor, and he couldn't turn himself into that person.
    -> bgm | head Wanted: a doctor | label Family, teachers, girlfriend wanted a doctor | bgm | label Ellison could not become that person
P8 S1: In 2016, speaking to a crowd of graduates, he told them what he did about it.
    -> bgm | label USC graduation, 13 May 2016
P8 S2: "So I decided to stop trying." He was 21 when he left college, packed everything he owned into his car and drove to California.
    -> bgm | quote "So I decided to stop trying" | bgm | label Age 21: he left college | bgm | label Everything he owned, in one car | src Facts: USC Today, 13 May 2016; transcript by The Singju Post.
P9 S0: His marriage didn't last either.
    -> bgm | head The marriage | quote "She told me I lacked ambition"
P9 S1: "She told me I lacked ambition," he told the graduates, about the wife who divorced him.
    -> bgm | label Ellison's account of the divorce | src Facts: transcript of the USC speech, 13 May 2016, by The Singju Post.
P10 S0: What he could do was write programs.
    -> bgm | head What he could do | label Programs paid more than a professor earned, Ellison said
P10 S1: As a teenager, he said, he'd found that it paid him more than a tenured professor was making.
    -> bgm | label Ellison's account, from 1997 | src Facts: Academy of Achievement interview, 22 May 1997.
P11 S0: In 1977, he found something worth trying.
    -> bgm | head Worth trying | label 1977: something worth trying
P11 S1: IBM had published the idea for a new kind of database, a better way for computers to store facts and find them again.
    -> bgm | label IBM published the idea in 1970 | bgm | label Find any fact again, fast
P11 S2: Ellison and three other men set out to build one.
    -> bgm | label Four of them set out to build one
P11 S3: He put in 1,200 dollars, all the money in his pocket.
    -> bgm | label All the money in Ellison's pocket: $1,200 | src Facts: Oracle 10-K for the year to May 1994; IBM history page; Academy of Achievement interview, 22 May 1997; Philippine Star, 26 November 2007.
P12 S0: The experts said that such a database could be built, but that it would never be fast enough to be useful.
    -> bgm | head Too slow, they said | label The experts: it can be built | bgm | label They said: too slow to be useful
P12 S1: "I thought all those so-called computer experts were wrong," Ellison said.
    -> bgm | quote "I thought all those so-called computer experts were wrong" | bgm | quote "I thought all those so-called computer experts were wrong" | src Facts: transcript of the USC speech, 13 May 2016, by The Singju Post.
P13 S0: The experts weren't the only ones to beat.
    -> bgm | head A race with IBM | label A second rival
P13 S1: The four men wanted to reach the market before IBM, with IBM's own idea.
    -> bgm | label Four men against IBM | bgm | label With IBM's own idea
P13 S2: Years later, Ellison could say, "And in fact we did." Oracle brought out its database in June 1979, and IBM's first one didn't follow until February 1982.
    -> bgm | quote "And in fact we did" | bgm | label First on sale: June 1979 | panel First database on sale | bgm | label IBM came later: February 1982 | src Facts: Oracle 10-K for the year to May 1994; Academy of Achievement interview, 22 May 1997.  HOLD? 11.2 s with all its overlays at the start: add a mid-sentence reveal (frac) (P20)
P14 S0: Being first didn't pay the bills, though.
    -> bgm | head The first sale | label First, but short of money
P14 S1: The first customer, in 1979, was the CIA, the US spy agency.
    -> bgm | label First customer, 1979: the CIA
P14 S2: The first copy sold for 48,000 dollars, and Ellison said the money took nine months to arrive.
    -> bgm | label First copy: $48,000, Ellison said in 2007 | bgm | label The payment took nine months, Ellison said | src Facts: Computer History Museum, 12 June 2007; Philippine Star, 26 November 2007.
P15 S0: Then the company grew.
    -> bgm | head Growing | label Then Oracle grew
P15 S1: "I never expected the company to grow beyond 50 people," Ellison told the graduates.
    -> bgm | quote "I never expected the company to grow beyond 50 people"
P15 S2: Yet Mike Humphries, who worked there in the 1980s, remembered Ellison's goal, which was to double sales every year.
    -> bgm | label Mike Humphries, at Oracle in the 1980s | bgm | label The goal: double sales every year | src Facts: transcript of the USC speech, 13 May 2016; Computer History Museum, 12 June 2007.
P16 S0: Ellison remembered running a company with thousands of people, "growing so fast that it was impossible for anyone to control".
    -> bgm | head Growing fast | label Thousands of people | bgm | quote "impossible for anyone to control"
P16 S1: "It was like sailing in a hurricane," he said.
    -> bgm | quote "It was like sailing in a hurricane"
P16 S2: Then, in 1986, Oracle sold its shares to the public for the first time.
    -> bgm | label Public company, 1986 | bgm | label The public could now buy shares | src Facts: transcript of the USC speech, 13 May 2016; Oracle 10-K for the year to May 1994.
P17 S0: Four years later, in 1990, Oracle's numbers stopped adding up.
    -> bgm | head The numbers | label 1990: the numbers stop adding up
P17 S1: It had first reported a profit of 117.4 million dollars for the year to May 1990.
    -> bgm | label First reported profit | panel Profit, year to May 1990
P17 S2: Almost a third of that profit was later taken back out, along with sales it had already counted.
    -> bgm | label Almost a third of the profit, taken back: our sum | panel Of the profit first reported | bgm | label Sales came back out too | src Facts: International Directory of Company Histories; Oracle 10-K for the year to May 1994; our sum.
P18 S0: Then the cash ran short.
    -> bgm | head The cash | label Then cash ran short
P18 S1: In the year to May 1991, the debt Oracle had to repay soon went from 42.5 million dollars to 180.1 million.
    -> bgm | label Oracle's debt due soon | panel Debt due soon, at 31 May | bgm | label Debt due soon, May 1991: $180.1m  HOLD? 9.6 s with all its overlays at the start: add a mid-sentence reveal (frac) (P20)
P18 S2: That January, its banks cut its line of credit, the most they would lend it, by more than half.
    -> bgm | label January 1991: the banks step back | panel Line of credit, January 1991
P18 S3: Ken Jacobs, an early employee, later said the company had "a near death experience because of its aggressive accounting", and that it needed cash just to meet payroll.
    -> bgm | label Ken Jacobs, early Oracle employee | bgm | quote "a near death experience because of its aggressive accounting" | bgm | label Cash needed just to meet payroll | src Facts: Oracle 10-K for the year to May 1994; International Directory of Company Histories; Computer History Museum.  HOLD? 9.1 s with all its overlays at the start: add a mid-sentence reveal (frac) (P20)
P19 S0: It got so close that Ellison's own finance chief told him the company was teetering on bankruptcy.
    -> bgm | head Close to the edge | label Ellison's finance chief warned him | bgm | label Teetering on bankruptcy, as a reporter heard it
P19 S1: That's how one reporter heard him tell it, at that 2007 conference.
    -> bgm | label No Oracle filing we've seen uses the word | src Facts: Network World, November 2007.
P20 S0: He took the blame, too, as the man who had driven it into that wall.
    -> bgm | head He took the blame | label "I drove the company into a brick wall"
P20 S1: And in 1997, he said what had gone wrong.
    -> bgm | label In 1997, what had gone wrong
P20 S2: "We were having serious management problems all over the place." The managers were still the people who had built Oracle with him when it was small, and it had outgrown them.
    -> bgm | quote "serious management problems all over the place" | bgm | label The company had outgrown its managers
P20 S3: "I had to ask people who I had worked with for a decade to leave.
    -> bgm | label "I had to fire people" | src Facts: Network World, November 2007; Academy of Achievement interview, 22 May 1997.
P20 S4: I had to fire people."
    -> 
P21 S0: "I had no choice," he said, because otherwise there wouldn't be any Oracle left.
    -> bgm | head No choice | quote "I had no choice"
P21 S1: "And if I couldn't make that decision, then I had to go."
    -> bgm | quote "then I had to go" | src Facts: Academy of Achievement interview, 22 May 1997.
P22 S0: Oracle ended the year to May 1991 with a loss of 12.4 million dollars, its first losing year.
    -> bgm | head The first loss | label Year to May 1991: a loss | panel
P22 S1: That year, Ellison gave Forbes his own verdict.
    -> bgm | label 1991: his own verdict
P22 S2: "You pay a price for growing too rapidly."
    -> bgm | quote "You pay a price for growing too rapidly" | src Facts: Oracle 10-K for the year to May 1994; International Directory of Company Histories.
P23 S0: But Oracle lived.
    -> bgm | head Rescue | label December 1991: Nippon Steel
P23 S1: In December 1991, a Japanese steel maker, Nippon Steel, lent it money, and in 1992 came the new version of its database that Jacobs says saved the company.
    -> bgm | label Nippon Steel, Japan | bgm | label 1992: a new version of the database | bgm | label The new database saved Oracle, Jacobs says | src Facts: Oracle 10-K for the year to May 1994; Computer History Museum, 12 June 2007.  HOLD? 11.8 s with all its overlays at the start: add a mid-sentence reveal (frac) (P20)
P24 S0: The trouble over its books lasted longer.
    -> bgm | head The books | label The books: a longer trouble
P24 S1: In 1993, Oracle settled with the SEC, the US markets regulator, without admitting any wrongdoing.
    -> bgm | label 1993: Oracle settles with the SEC | bgm | label No wrongdoing admitted
P24 S2: The SEC had alleged that weak accounting controls made Oracle's reports inaccurate, but it alleged no fraud, Oracle said.
    -> bgm | label What the SEC alleged, Oracle said | panel | bgm | label No fraud alleged, Oracle said | src Facts: Oracle 10-Q for the quarter to 30 November 1993.  HOLD? 7.5 s with all its overlays at the start: add a mid-sentence reveal (frac) (P20)
P25 S0: By then, Oracle was making money again, with a profit of 283.7 million dollars in the year to May 1994.
    -> bgm | head Winning again | label Oracle making money again | bgm | label Year to May 1994 | panel Profit, year to May 1994
P25 S1: Ellison wanted the top spot too, and in 1997 he said his job was "to become the number one software company in the world.
    -> bgm | label Ellison wanted the top spot | bgm | quote "to become the number one software company in the world"
P25 S2: That's my job, that's what I'm paid for."
    -> bgm | quote "That's what I'm paid for" | src Facts: Oracle 10-K for the year to May 1994; Academy of Achievement interview, 22 May 1997.
P26 S0: Then another new idea came along, cloud computing, which means renting computers over the internet.
    -> bgm | head The cloud | label Another new idea | bgm | label Cloud computing: renting computers over the internet
P26 S1: In September 2008, Ellison said what he made of all the talk.
    -> bgm | label September 2008
P26 S2: "It's really complete gibberish."
    -> bgm | quote "It's really complete gibberish" | src Facts: InformationWeek, 27 May 2010.
P27 S0: The man who had made his name by ignoring the experts was now the expert himself.
    -> bgm | head Now the expert | label Once Ellison ignored the experts | bgm | label Now Ellison was the expert: our reading
P27 S1: In fairness, by 2012 he had stopped fighting the word cloud.
    -> bgm | label 2012: "I'm no longer resisting the name" | src Facts: TechCrunch, 30 May 2012. Our reading.
P28 S0: In September 2014, after 37 years, Ellison gave up the chief executive's job and became chairman and technology chief.
    -> bgm | head 2014 | label September 2014, after 37 years | bgm | label Now chairman and technology chief
P28 S1: That summer, renting out computing power, the business OpenAI now uses, brought in less than 2 cents of every dollar Oracle sold.
    -> bgm | label Summer 2014: still tiny | panel Renting out computing power, three months | bgm | label 2014: under 2 cents of each sales dollar, our sum | src Facts: Oracle 8-K, 18 September 2014; Oracle 10-Q, 15 December 2026; Oracle proxy statement, 25 September 2026.
P29 S0: To see how Oracle had done since the wall, we pulled its yearly sales out of its filings.
    -> bgm | head Since the wall | label How Oracle has done since 1991 | bgm | label Yearly sales, years to 31 May, from its filings
P29 S1: From about 1 billion dollars in the year to May 1991, they had grown to 37.8 billion by the year to May 2017.
    -> bgm | label The years in between: not shown | panel Sales by year, to 31 May
P29 S2: But the next four years added only 7 percent.
    -> bgm | label Four years: sales up only 7%, our sum | panel Sales, years to 31 May
P29 S3: Our reading is that Oracle was paying for coming late to the cloud, though the figures alone can't show why.
    -> bgm | label Our reading: late to the cloud | bgm | label The figures alone can't show why | src Facts: Oracle 10-K filings, years to May 1994 and 2019 to 2026; our sums.
P30 S0: Then, in June 2024, Ellison put his name to a statement that began, "The race to build the world's greatest large language model is on".
    -> bgm | head A new race | label June 2024 | bgm | quote "The race to build the world's greatest large language model is on" | bgm | quote "The race to build the world's greatest large language model is on"  HOLD? 9.0 s with all its overlays at the start: add a mid-sentence reveal (frac) (P20)
P30 S1: That's the kind of software behind ChatGPT, and the race, he said, was "fueling unlimited demand" for Oracle's machines.
    -> bgm | label The kind of software behind ChatGPT | bgm | quote "fueling unlimited demand"
P30 S2: OpenAI turned to them that month, but only by a side door, as extra room for Microsoft's.
    -> bgm | label OpenAI came to Oracle through Microsoft | src Facts: Oracle release, 11 June 2024; UK National Cyber Security Centre, March 2023.
P31 S0: Seven months later, Oracle came in by the front door.
    -> bgm | head The front door | label Seven months later
P31 S1: On 21 January 2025, Ellison stood at the White House with Sam Altman to launch Stargate, a new company that would build data centres for OpenAI.
    -> bgm | label 21 January 2025, the White House | bgm | label Ellison and Altman, side by side | bgm | label Data centres for OpenAI; Oracle a first funder  HOLD? 9.3 s with all its overlays at the start: add a mid-sentence reveal (frac) (P20)
P31 S2: Oracle was one of its first funders.
    -> 
P31 S3: There were already 10 buildings going up in Texas, Ellison said, "but that will expand to 20".
    -> bgm | label Texas: 10 buildings going up | bgm | quote "but that will expand to 20" | src Facts: US government transcript, 21 January 2025; OpenAI, 21 January 2025.
P32 S0: And Texas was only the start.
    -> bgm | head Only the start | label July 2025: up to 4.5 gigawatts of power more
P32 S1: That July, OpenAI and Oracle made the agreement behind the 300 billion, to build much more for Stargate.
    -> bgm | label Much more building for Stargate
P32 S2: Ellison, at 80, was still Oracle's chairman and technology chief.
    -> bgm | label Ellison, 80: chairman and technology chief
P32 S3: In September, Oracle told investors that its signed orders had jumped to 455 billion dollars, more than four times what they were a year before.
    -> bgm | label Told to investors in September | panel Signed orders, August 2025 | bgm | label Signed, not yet delivered: $455bn | bgm | label Signed orders: over four times a year before  HOLD? 9.6 s with all its overlays at the start: add a mid-sentence reveal (frac) (P20)
P32 S4: "People are running out of inferencing capacity," Ellison told them on a call that day, meaning computers to run AI once it has been trained.
    -> bgm | quote "People are running out of inferencing capacity" | bgm | label Inferencing: running an AI once it is trained
P32 S5: The man who had called the talk of the cloud gibberish was now telling investors there weren't enough computers to go round.
    -> bgm | label 2008: "gibberish" | bgm | label Not enough computers to go round | src Facts: OpenAI, 22 July and 23 September 2025; Oracle 8-K, 9 September 2025; CRN Asia, 9 September 2025; InformationWeek, 27 May 2010.
P33 S0: On 22 September 2025, Oracle named two new chief executives, and Ellison stayed on.
    -> bgm | head New chiefs | label 22 September 2025 | bgm | label Two new chief executives
P33 S1: "Humanity is investing enormous resources in the race to advance Artificial Intelligence," he wrote that day.
    -> bgm | quote "Humanity is investing enormous resources in the race" | bgm | quote "Humanity is investing enormous resources in the race"
P33 S2: "Oracle Cloud Infrastructure is playing a major part in that effort."
    -> bgm | quote "playing a major part in that effort" | src Facts: Oracle release, 22 September 2025.
P34 S0: The next day, OpenAI made public its own number for July's agreement, more than 300 billion dollars.
    -> bgm | head The figure | label OpenAI's number, not a filing | panel Agreed July 2025, announced 23 September
P34 S1: That's the size of a partnership between the two companies, and not the money Stargate intends to invest.
    -> bgm | label A partnership, not Stargate's $500bn
P34 S2: Over five years, by our sum, it averages 60 billion a year.
    -> bgm | label Five years, spread evenly: our sum | panel Spread evenly over five years
P34 S3: OpenAI, by its own count, ended 2025 selling at a pace of more than 20 billion dollars a year.
    -> bgm | label OpenAI's own count, end of 2025 | bgm | label More than $20bn a year
P34 S4: So one average year of this partnership is about three times what OpenAI was selling in a year, at that pace.
    -> bgm | label About 3 times OpenAI's sales pace: our sum | src Facts: OpenAI, 21 January 2025, 23 September 2025 and January 2026; our sums. | panel One year, side by side
P34 S5: That's why we call it a bet.
    -> 
P35 S0: We haven't found Ellison saying why, in his eighties, he would build on this scale, or what happens if a customer can't pay.
    -> bgm | head Why? | label Why now? We found no answer | bgm | label And if a customer can't pay?
P35 S1: But back in 1997, he did say what keeps him working.
    -> bgm | label 1997: what keeps him working
P35 S2: "Whenever I feel even remotely close to being at risk of failure, I can't stop working."
    -> bgm | quote "at risk of failure, I can't stop working" | bgm | quote "at risk of failure, I can't stop working" | src Facts: Academy of Achievement interview, 22 May 1997.
P36 S0: The 300 billion is announced, but it isn't in the Oracle filings we searched.
    -> bgm | head In the filings? | label Announced, but not in the filings we searched
P36 S1: Oracle's report of December 2026 never mentions OpenAI and speaks only of "certain significant cloud contracts".
    -> bgm | label December 2026: no mention of OpenAI | panel
P36 S2: That month, Oracle's finance chief, Hilary Maxson, said OpenAI is counted in the orders, but gave no figure.
    -> bgm | label Hilary Maxson, Oracle's finance chief | bgm | label OpenAI counted in the orders, no figure given | src Facts: Oracle 10-Q, 15 December 2026; Oracle call transcript, 14 December 2026.
P37 S0: What the filings do show is growth.
    -> bgm | head Growth | label What the filings show
P37 S1: In the year to May 2026, sales from renting out computing power rose 77 percent.
    -> bgm | label Up 77%, to $18.1bn, year to May 2026 | bgm | label Renting out computing power: up 77%
P37 S2: But Oracle has to build before it can sell, and the bill was growing.
    -> bgm | label Build first, sell later | bgm | label And the bill was growing | src Facts: Oracle 10-K, 22 June 2026; Oracle 10-Q, 15 December 2026.
P38 S0: Against that bill stood a pile of signed orders, work that customers have agreed to buy and Oracle hasn't delivered yet.
    -> bgm | head Signed orders | label Against the bill: signed orders | bgm | label Agreed to be bought, not yet delivered
P38 S1: By 30 November 2026, the pile stood at 638 billion dollars, from all its customers and not just OpenAI.
    -> bgm | label 30 November 2026 | panel Signed orders, 30 November 2026 | bgm | label Not only OpenAI's orders
P38 S2: Oracle itself expects most of it to become sales only after more than a year.
    -> bgm | label Most is more than a year away | src Facts: Oracle 10-Q, 15 December 2026. | panel When it becomes sales
P39 S0: In 1991, Ellison had said "you pay a price for growing too rapidly", and this time Oracle is paying up front.
    -> bgm | head This time | label 1991: what Ellison said | bgm | quote "a price for growing too rapidly" | bgm | label This time, paid up front
P39 S1: From June to November 2026, for every 100 dollars of sales, Oracle spent 143 dollars on equipment and buildings.
    -> bgm | label June to November 2026 | panel Six months to 30 November 2026 | bgm | label $143 spent on building per $100 of sales: our sum
P39 S2: Even with some customers paying in advance, the building took far more cash than the business brought in.
    -> bgm | label More cash out than in | src Facts: Oracle 10-Q, 15 December 2026; company history quoting Forbes, 1991; our sums. | panel Cash, six months to 30 November 2026
P40 S0: So Oracle turned to investors.
    -> bgm | head Turning to investors | label Then: investors
P40 S1: After years of buying back its own shares, it was now selling new ones, and borrowing more through bonds, which are loans from investors that it pays interest on.
    -> bgm | label Years of buying back its own shares | panel Four years to May 2022 | bgm | label And borrowing more | src Facts: Oracle 10-K, 22 June 2026 and earlier; Oracle 10-Q, 15 December 2026; our sums. | panel From investors, six months to November 2026  HOLD? 9.5 s with all its overlays at the start: add a mid-sentence reveal (frac) (P20)
P41 S0: To see how heavy that load is, we divided what Oracle owed by a year of its sales, then and now.
    -> bgm | head Then and now | label The same sum, then and now
P41 S1: At the end of May 1991, with Ellison as chief executive, Oracle owed 19 cents for every dollar it sold in a year.
    -> bgm | label May 1991, Ellison chief executive | panel Owed per $1 of yearly sales | bgm | label Owed: 19 cents per $1 of yearly sales | bgm | label November 2026, Ellison still at the top | panel Owed per $1 of yearly sales (our sums)
P41 S2: At the end of November 2026, with Ellison still at the top, it owed 1 dollar and 73 cents.
    -> 
P41 S3: Back then, a year of sales would have covered the debt several times over.
    -> bgm | label 1991: a year's sales covered it several times
P41 S4: Now it wouldn't cover it once, and that leaves out today's leases.
    -> bgm | label 2026: not even once | src Facts: Oracle 10-K for the year to May 1994; Oracle 10-Q, 15 December 2026; our sums. | panel 30 November 2026, our sum
P42 S0: That debt isn't the cost of one deal, though.
    -> bgm | head The whole company | label The whole company's debt
P42 S1: It's the whole company's, and it was already well over half that size before OpenAI used its computers.
    -> bgm | label All notes and loans | panel All notes and loans (our sums)
P42 S2: And there's one big difference from 1991.
    -> bgm | label One big difference from 1991
P42 S3: Oracle is making money now, with a profit of 9.7 billion dollars in the six months to November 2026.
    -> bgm | label Making money now | panel | bgm | label Six months to November 2026
P42 S4: It can do that while the building takes all that cash, because a building's cost is counted against profit bit by bit, over the years it's in use.
    -> bgm | label A building's cost is charged bit by bit | panel One building, paid now, counted over years | bgm | label Counted while the building is used | src Facts: Oracle 10-K, 20 June 2024 and 22 June 2026; Oracle 10-Q, 15 December 2026; our sums.  HOLD? 8.2 s with all its overlays at the start: add a mid-sentence reveal (frac) (P20)
P43 S0: A profit like that depends on customers paying, and Oracle's yearly report says what happens if a big one can't.
    -> bgm | head If they can't pay | label That profit depends on customers paying | bgm | label What the yearly report warns
P43 S1: Oracle, it says, "could be locked into multi-year commitments for excess data center space".
    -> bgm | label Oracle's own words, June 2026 | panel
P43 S2: So it could be stuck paying for buildings it doesn't need.
    -> bgm | label Oracle could pay for unneeded buildings | src Facts: Oracle 10-K, 22 June 2026.
P44 S0: As well as building data centres, Oracle rents them from others.
    -> bgm | head The leases | label Oracle also rents data centres
P44 S1: Think of a man who rents a whole building for many years and lets it out to guests who have signed for fewer.
    -> bgm | label A man rents a whole building | bgm | label Guests sign for fewer
P44 S2: If they leave, he still owes the rent.
    -> bgm | label Guests leave, the man still owes
P44 S3: By 30 November 2026, Oracle had signed 263 billion dollars of leases that hadn't started yet, nearly all for data centres.
    -> bgm | label 30 November 2026: not started yet | panel Leases signed, not yet started | bgm | label Leases not yet started  HOLD? 9.4 s with all its overlays at the start: add a mid-sentence reveal (frac) (P20)
P44 S4: That's nearly three times what it expects to sell in its year to May 2027.
    -> bgm | label Leases against one year's expected sales | panel Leases against sales
P44 S5: The leases run for 15 to 19 years, while the partnership OpenAI announced covers five.
    -> bgm | label Leases against the OpenAI deal | panel Length, in years
P44 S6: Oracle itself says its leases and customers' contracts typically don't line up.
    -> bgm | label Leases and contracts typically don't line up | src Facts: Oracle 10-Qs, 11 September and 15 December 2026; Oracle 10-K, 22 June 2026; OpenAI, 23 September 2025; Oracle results release, 14 December 2026; our sum.
P45 S0: Oracle has answers.
    -> bgm | head Oracle's answer | label No customer a tenth of sales | panel No customer was a tenth of sales
P45 S1: Its yearly report says no customer made up a tenth of its sales in any of the three years to May 2026.
    -> 
P45 S2: But that says nothing about the years ahead.
    -> bgm | label Nothing about the years ahead
P45 S3: And when Microsoft gave back a group of chips, Oracle says it resold them at a higher price before they had even been returned.
    -> bgm | label Microsoft gave a group of chips back | bgm | label Chips resold for 12 percent more, Oracle says | src Facts: Oracle 10-K, 22 June 2026; Oracle call transcript, 14 December 2026. | panel One cluster of chips, Oracle's account
P45 S4: That was one group of chips, though.
    -> 
P46 S0: Demand hasn't stopped.
    -> bgm | head The order pile | label Demand hasn't stopped
P46 S1: In the three months to November 2026, Oracle signed 42 billion dollars of new cloud contracts, with Google, Meta and others.
    -> bgm | label $42bn of new cloud contracts, September to November 2026 | bgm | label New contracts: Google, Meta and others
P46 S2: Even so, more orders left the pile than came in, and it shrank by about 26 billion dollars.
    -> bgm | label More orders left than came in | panel Signed orders
P46 S3: Oracle gives two reasons.
    -> bgm | label First: orders became sales
P46 S4: Some orders turned into sales, as it says happens every quarter.
    -> 
P46 S5: And it took some contracts out, because a US rule of November 2026 restricts some advanced computing services for customers based in certain places.
    -> bgm | label A US rule, November 2026 | panel | bgm | label Customers headquartered in certain places  HOLD? 9.9 s with all its overlays at the start: add a mid-sentence reveal (frac) (P20)
P46 S6: Its finance chief said new contracts replaced most of their value by the end of November, and the rest in early December, too late for this count.
    -> bgm | label Replaced: most by the end of November, the rest in December | panel Value of the removed contracts, Oracle says
P46 S7: So an order can leave the pile without becoming a sale.
    -> bgm | label An order can leave without becoming a sale | src Facts: Oracle 10-Qs, 11 September and 15 December 2026; Oracle results release and call, 14 December 2026; our sums.
P47 S0: Ellison has his own fortune riding on this.
    -> bgm | head His own fortune | label Ellison's own fortune rides on Oracle
P47 S1: In September 2026, about 36 of every 100 of his Oracle shares were pledged as security for his personal loans.
    -> bgm | label Oracle shares pledged for Ellison's loans | panel His Oracle shares, September 2026 (our sum) | bgm | label Shares pledged as security
P47 S2: Some shareholders have told Oracle that worries them, while a committee of its board sees no material risk, so none big enough to matter.
    -> bgm | label Some shareholders: worried | bgm | label Board committee: no material risk | bgm | label "Material": big enough to matter | src Facts: Oracle proxy statement, 25 September 2026; our sum.
P48 S0: And Ellison has said what has to happen.
    -> bgm | head What has to happen | label What has to happen, in Ellison's words
P48 S1: On that same call in September 2025, he told investors that in the end, all the money being spent on training artificial intelligence "is going to have to be translated into products that are sold".
    -> bgm | label The call of September 2025 | bgm | label Money spent training AI | bgm | quote "translated into products that are sold" | src Facts: CRN Asia, September 2025.  HOLD? 10.9 s with all its overlays at the start: add a mid-sentence reveal (frac) (P20)
P49 S0: Nobody knows yet whether that will happen.
    -> bgm | head A 2016 warning | label Nobody knows yet
P49 S1: Back in 2016, talking about his first big idea, Ellison gave those graduates a warning.
    -> bgm | label 2016: Ellison looks back on his first big idea | bgm | label A warning to graduates. Not about AI
P49 S2: "When people start telling you that you're crazy, you just might be on to the most important innovation in your life.
    -> bgm | quote "When people start telling you that you're crazy" | bgm | quote "you just might be on to the most important innovation"
P49 S3: Of course, the other possibility is you're crazy."
    -> bgm | quote "the other possibility is you're crazy" | src Facts: transcript of the USC speech, 13 May 2016, by The Singju Post.
P50 S0: So is Larry Ellison heading for the same wall?
    -> bgm | head The same wall? | label Heading for the same wall?
P50 S1: On this record, our answer is no.
    -> 
P50 S2: What's the same is that his company is growing fast and needs other people's money to do it.
    -> bgm | label Same: fast growth, other people's money
P50 S3: What's different is where the danger lies.
    -> bgm | label Different: where the danger lies
P50 S4: Last time, sales it had already reported came back out, it was losing money, and its banks were pulling back.
    -> bgm | label 1991 | panel | bgm | label Losing money, banks pulling back
P50 S5: This time it's making money, and from June to November 2026 investors put more in, at a price.
    -> bgm | label Now: $9.7bn profit, $39.7bn from investors | bgm | label Investors put more in, at a price
P50 S6: But it owes far more for each dollar it sells, and the danger is still ahead, in sales that may never come after the buildings are paid for.
    -> bgm | label Heavier debt, danger still ahead: our reading | panel | bgm | label The danger is still ahead | src Facts: Oracle 10-K filings; 10-Q, 15 December 2026; company history; our sums.
P51 S0: Three things could change that answer.
    -> bgm | head What could change it | label Three things to watch
P51 S1: Oracle expects that in the second half of its year to May 2028, its business will bring in more cash than its building takes.
    -> bgm | label Second half of the year to May 2028 | panel 1. Cash in beats building, Oracle expects | bgm | label More cash in than building takes
P51 S2: Its next results, expected on 11 March 2027, could show whether orders are leaving because customers can't pay.
    -> bgm | label 11 March 2027, expected | panel 2. Next results | bgm | label Could orders be leaving?
P51 S3: And OpenAI has filed papers to sell its shares, still confidential, which could show the real terms of the deal.
    -> bgm | label 3. OpenAI's share sale papers | bgm | label OpenAI's papers could show the terms | src Facts: Oracle results release and call transcript, 14 December 2026; OpenAI, June 2026.  HOLD? 6.9 s with all its overlays at the start: add a mid-sentence reveal (frac) (P20)
P52 S0: In that 2016 speech, Ellison looked back on his own years in Silicon Valley.
    -> bgm | head How it ends | label Looking back, 13 May 2016
P52 S1: "Like any ongoing adventure, I have no idea how it ends," he said.
    -> bgm | quote "I have no idea how it ends"
P52 S2: Every figure here comes from a source named on screen, or is our own sum.
    -> bgm | label A named source, or our own sum
P52 S3: This video is for education only, not investment advice.
    -> bgm | label Educational only. Not investment advice.
P52 S4: Do you think Oracle will get paid in time?
    -> bgm | label Your turn: will Oracle get paid in time? | src Facts: transcript of the USC speech, 13 May 2016, by The Singju Post.