# Part 2: Chapter 3 (THE DISH PAYS) and Chapter 4 (A THIRD BUSINESS, AND A SHARE SALE); script paragraphs 22-36 = body indexes 18-32.
# p22 (idx 18) "A rocket that can fly that often still needs something to carry." (chapter 3 opens)
# p23 (idx 19) "Service for customers was switched on in 2020."
# p24 (idx 20) "Starlink went on to win millions of subscribers, and unlike a launch..."
# p25 (idx 21) "Starlink grew into a big business fast."
# p26 (idx 22) "Its profit grew even faster than its sales..."
# p27 (idx 23) "Launches kept coming too, and by SpaceX's own count..."
# p28 (idx 24) "Yet for all those launches, the rocket business's sales grew slowly."
# p29 (idx 25) "It's easy to think of SpaceX as a rocket company."
# p30 (idx 26) "Then, in June 2026, SpaceX published its prospectus..." (chapter 4 opens)
# p31 (idx 27) "On 2 February 2026, SpaceX had bought xAI..."
# p32 (idx 28) "Because the companies were under common control..."
# p33 (idx 29) "Counted that way, by our arithmetic, the group's sales grew..."
# p34 (idx 30) "What made the difference was the AI business."
# p35 (idx 31) "Days after publishing that prospectus, SpaceX sold shares to the public..."
# p36 (idx 32) "As for the money, the prospectus said it would fund the company's growth."
RANGE = (18, 32)
_p02_424 = 'Source: SpaceX 424B4'
ENTRIES = [
 # 18 / p22: chapter 3; flat satellites spill from a fairing
 dict(bg='satellites_deploy', cam=SLOW, chapter=(3, CH_TITLES[3]), steps=[
   [kin('WHAT DOES IT CARRY?', 0.15), src(_p02_424, 0.15)],
   [tag('FIRST STARLINK LAUNCH', '2019', 1250, 230, frac=0.1), stamp('BEAMS INTERNET DOWN', 'red', x=1150, y=640, r=-3, frac=0.6)]]),
 # 19 / p23: sky filling with satellites
 dict(bg='sky_satellites', cam=SLOW, steps=[
   [tag('CUSTOMER SERVICE ON', '2020', 110, 700), src('Source: SpaceX 424B4, Business')],
   [quote('"the largest LEO constellation in existence"', "SpaceX's own words, 424B4, Business", 0.1), stamp('WITHIN 3 YEARS OF FIRST LAUNCH', 'ink', x=620, y=800, r=-3, frac=0.62)]]),
 # 20 / p24: dish on a farmhouse roof; subscribers; four customer kinds
 dict(bg='dish_rooftops_v2', cam=SLOW, steps=[
   [tag('SUBSCRIBERS, 31 MAR 2026', 'ABOUT 10.3 MILLION', 110, 90, frac=0.05), note('ABOUT 9,600 SATELLITES, 164 COUNTRIES AND MARKETS', big=False, frac=0.3),
    stamp('A SUBSCRIPTION PAYS EVERY MONTH', 'red', x=110, y=790, r=-2, frac=0.6), src('Source: SpaceX 424B4, Business, Connectivity')],
   [tag('STARLINK SELLS TO', 'HOMES', 110, 330), tag('E.G. UNITED AIRLINES, CARNIVAL, MAERSK', 'AIRLINES, SHIPS', 650, 330, frac=0.25),
    tag('ALSO', 'GOVERNMENTS', 110, 560, frac=0.5), tag('THROUGH CARRIERS SUCH AS T-MOBILE', 'PHONES', 800, 560, frac=0.75)]]),
 # 21 / p25: the growth chart begins
 dict(bg=CH('starlink_sales', 0), cam=NOCAM, steps=[
   [stamp('GROWING FAST', 'ink', x=110, y=300, r=-3), src('Source: SpaceX 424B4; our sum')],
   [CV('starlink_sales', 1, 0.3), stamp('2.9x, OUR ARITHMETIC', 'red', x=110, y=430, r=-3, frac=0.7)]]),
 # 22 / p26: profit bars, then the rocket business's sales beside them
 dict(bg=CH('starlink_profit', 0), cam=NOCAM, steps=[
   [stamp('FASTER THAN SALES', 'ink', x=1180, y=250, r=-3, frac=0.05), card('STARLINK, 2025', 'MADE $4.4 BILLION', 420, 700, frac=0.55), src(_p02_424)],
   [CV('starlink_profit', 1, 0.1), stamp('MORE THAN ALL ROCKET SALES', 'red', x=1000, y=860, r=-2, frac=0.5)]]),
 # 23 / p27: world map, launch arcs
 dict(bg='world_map_arcs', cam=SLOW, steps=[
   [tag("SPACEX'S OWN COUNT, 2025", '170 MISSIONS', 110, 330, frac=0.12), kin('MEASURED BY WEIGHT', 0.45),
    stamp("OVER 80% OF THE WORLD'S MASS TO ORBIT", 'red', x=600, y=800, r=-3, frac=0.7), src('Source: SpaceX 424B4, Business')]]),
 # 24 / p28: rocket sales grew slowly; Starship research
 dict(bg=CH('rocket_sales', 0), cam=NOCAM, steps=[
   [stamp('GROWING SLOWLY', 'ink', x=1180, y=548, r=-3, frac=0.1), src(_p02_424)],
   [card('STARSHIP RESEARCH, 2025', '$3 BILLION', 1180, 215)],
   [CV('rocket_sales', 1), card('STARSHIP RESEARCH, 2025', '$3 BILLION', 1180, 215, frac=0.12), stamp('NO REVENUE MISSION YET', 'red', x=150, y=770, r=-2, frac=0.6)]]),
 # 25 / p29: Starlink against the rockets in 2025
 dict(bg=CH('two2025', 0), cam=NOCAM, steps=[
   [stamp('A ROCKET COMPANY?', 'ink', x=900, y=400, r=-3, frac=0.1), src(_p02_424)],
   [card('OUR READING', 'SATELLITE INTERNET', 900, 180, frac=0.1)],
   [CV('two2025', 1), card('OUR READING', 'SATELLITE INTERNET', 900, 180, frac=0.12), stamp('THE ROCKETS LOSE MONEY', 'red', x=900, y=520, r=-2, frac=0.45)]]),
 # 26 / p30: chapter 4; the prospectus lands; a third block
 dict(bg='open_book_desk', cam=SLOW, chapter=(4, CH_TITLES[4]), steps=[
   [card('PUBLISHED, JUNE 2026', 'PROSPECTUS', 1050, 180, frac=0.15), src(SRC_424, 0.15), stamp('FILED BEFORE SELLING SHARES', 'ink', x=900, y=470, r=-3, frac=0.5),
    blocks(['ROCKETS', 'STARLINK'], 0.78)],
   [blocks(['ROCKETS', 'STARLINK', 'AI']), stamp('A THIRD BUSINESS', 'red', x=500, y=860, r=-3, frac=0.3)]]),
 # 27 / p31: the merger
 dict(bg='exchange_hall', cam=SLOW, steps=[
   [tag('MERGER', '2 FEB 2026', 110, 170, frac=0.05), split2('SPACEX', 'XAI', 0.3), stamp('ALSO OWNED THE SOCIAL NETWORK X', 'red', x=420, y=720, r=-3, frac=0.68),
    src('Source: SpaceX 424B4, Note 1')]]),
 # 28 / p32: the past years are redrawn
 dict(bg=P, cam=NOCAM, steps=[
   [quote('"retrospectively recast for all periods presented"', 'SpaceX 424B4, Basis of Presentation', 0.2), src('Source: SpaceX 424B4, Basis of Presentation')],
   [card('THEN', 'SPACEX ALONE', 110, 660, frac=0.05), card('NOW', 'WITH XAI AND X', 1000, 660, frac=0.45)],
   [stamp('EVERY FIGURE FROM HERE INCLUDES XAI AND X', 'red', x=110, y=900, r=-2, frac=0.15, big=False)]]),
 # 29 / p33: the group line joins the chart
 dict(bg=CH('group_sales', 0), cam=NOCAM, steps=[
   [tag('IN TWO YEARS, OUR ARITHMETIC', '1.8x', 1300, 250, frac=0.1), tag('ABOUT, OUR ARITHMETIC', '34% A YEAR', 1300, 520, red=True, frac=0.55), src('Source: SpaceX 424B4; our sums')],
   [CV('group_sales', 1, 0.05), stamp('THE GROUP LOST MONEY', 'red', x=110, y=250, r=-3, frac=0.5)]]),
 # 30 / p34: the AI business
 dict(bg=CH('ai_vs_starlink', 0), cam=NOCAM, steps=[
   [stamp('THE AI BUSINESS', 'red', x=1250, y=470, r=-3, frac=0.1), src(_p02_424)],
   [card('SALES CAME FROM', 'ADS ON X', 110, 430, frac=0.05), card('AND FROM', 'SUBSCRIPTIONS', 110, 650, frac=0.35), card('AND FROM', 'DATA DEALS, GROK', 800, 540, frac=0.65)],
   [CV('ai_vs_starlink', 1, 0.1), CV('ai_vs_starlink', 2, 0.55), stamp("MORE THAN STARLINK'S WHOLE PROFIT", 'red', x=700, y=800, r=-2, frac=0.62),
    note('AI BUILDING SPEND 2025: $12.7B OF $20.7B', big=False, frac=0.85)]]),
 # 31 / p35: the share sale
 dict(bg='exchange_hall', cam=SLOW, steps=[
   [tag('SOLD DAYS AFTER THE PROSPECTUS', '$135 A SHARE', 1000, 620, frac=0.2), CV('ipo', 0, 0.7), src('Source: SpaceX 424B4 cover; 8-K of 15 Jun 2026; Q3 2026 release; our sums')],
   [CV('ipo', 1, 0.05)],
   [card('CLOSED', '15 JUNE 2026', 1180, 400, frac=0.05), CV('ipo', 2, 0.55)]]),
 # 32 / p36: what the money is for
 dict(bg='vault_door', cam=SLOW, steps=[
   [kin('WHAT THE MONEY IS FOR', 0.1), tag('NO AMOUNT GIVEN', 'FOR EACH USE', 1150, 200, frac=0.55), src('Source: SpaceX 424B4, Use of Proceeds')],
   [card('FIRST IN ITS LIST', 'AI COMPUTING', 60, 330), card('THEN', 'LAUNCH', 60, 550, frac=0.35), card('THEN', 'SATELLITES', 60, 770, frac=0.65),
    stamp('AND GENERAL PURPOSES', 'ink', x=900, y=830, r=-3, frac=0.85)]]),
]
