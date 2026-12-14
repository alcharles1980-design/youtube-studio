# Visual plan for this video's BODY (script paragraphs after the hook). The hook has its own page: hook_page.py.
HOOK_PARAGRAPHS = 9   # script paragraphs 0-8 are the hook
# One entry per script paragraph, in order. Each: bg, cam (z0,z1,fx,fy), and a list of overlay steps;
# step i appears with sentence i (extra sentences reuse the last step's camera drift). Overlays persist
# within the paragraph. Sources go in 'src'.
P = 'paper'
SPEC = [
 dict(bg='desk_overhead', cam=(1.05, 1.2, 0, 0), steps=[
   [{'k': 'kin', 't': 'THREE PARTS'}, {'k': 'chap', 'n': 1, 't': 'WHAT FLOAT IS'}, {'k': 'chap', 'n': 2, 't': 'HOW HE GOT IT'}, {'k': 'chap', 'n': 3, 't': 'WHAT THE RESEARCHERS FOUND'}],
   [{'k': 'stamp', 't': 'SOURCES ON SCREEN', 'c': 'ink', 'x': 1100, 'y': 860, 'r': -4}],
 ]),
 # --- Chapter 1: MONEY THAT ARRIVES BEFORE THE BILL
 dict(bg='stall', cam=(1.0, 1.15, -0.3, 0.1), chapter=(1, 'MONEY THAT ARRIVES BEFORE THE BILL'), steps=[
   [{'k': 'kin', 't': 'A VILLAGE INSURANCE STALL', 'frac': 0.15}],
   [{'k': 'card', 'kick': 'EVERY JANUARY', 'big': '100 FAMILIES × 1 COIN', 'x': 110, 'y': 640}],
 ]),
 dict(bg='coins_box', cam=(1.1, 1.3, -0.2, 0.1), rain=True, steps=[
   [{'k': 'card', 'kick': 'PREMIUMS', 'big': 'PAID UP FRONT', 'x': 1120, 'y': 150}, {'k': 'stamp', 't': 'STORMS COME LATER', 'c': 'red', 'x': 1150, 'y': 620, 'r': -6}],
 ]),
 dict(bg='storm_village', cam=(1.0, 1.2, 0.2, 0), steps=[
   [{'k': 'card', 'kick': 'DURING THE YEAR', 'big': 'A FEW CLAIMS', 'x': 110, 'y': 330}],
   [{'k': 'kin', 't': 'MONTHS...'}],
   [{'k': 'kin', 't': '...SOMETIMES YEARS'}],
 ]),
 dict(bg='coins_box', cam=(1.3, 1.45, -0.3, 0.2), steps=[
   [{'k': 'kin', 't': 'COINS STILL IN THE BOX'}],
   [{'k': 'stamp', 't': 'FLOAT', 'c': 'red', 'x': 1200, 'y': 420, 'r': -8, 'big': True}],
 ]),
 dict(bg='car_letter', cam=(1.0, 1.18, -0.3, 0), steps=[
   [{'k': 'kin', 't': 'YOU ADD TO IT TOO'}],
   [{'k': 'card', 'kick': 'CAR INSURANCE', 'big': 'PAID 6 MONTHS AHEAD', 'x': 1060, 'y': 620}],
   [{'k': 'card', 'kick': '× MILLIONS OF DRIVERS', 'big': 'A VERY BIG BOX', 'x': 110, 'y': 640}],
 ]),
 dict(bg='paper', steps=[
   [{'k': 'kin', 't': 'THE TRICK IS IN THE PRICING'}],
   [{'k': 'scale', 'l': 'PREMIUMS IN', 'r': 'CLAIMS + COSTS OUT', 'tip': -1}],
   [{'k': 'stamp', 't': 'UNDERWRITING PROFIT', 'c': 'red', 'x': 600, 'y': 820, 'r': -3}],
 ]),
 dict(bg='insurer_office', cam=(1.05, 1.2, 0.2, 0), steps=[
   [{'k': 'ruler', 'label': 'COMBINED RATIO = (CLAIMS + COSTS) DIVIDED BY PREMIUMS', 'lo': 80, 'hi': 120, 'mid': 100, 'good': 'PROFIT', 'bad': 'LOSS'}],
   [{'k': 'rulerv', 'v': 96}],
   [{'k': 'rulerv', 'v': 104}],
 ]),
 dict(bg='old_factory', cam=(1.0, 1.18, -0.2, 0), steps=[
   [{'k': 'kin', 't': 'SOME MONEY STAYS FOR DECADES'}],
   [{'k': 'card', 'kick': 'CLAIMS THAT SHOW UP', 'big': 'YEARS LATER', 'x': 1080, 'y': 560}],
   [{'k': 'card', 'kick': 'REINSURERS', 'big': 'FOR DECADES', 'x': 110, 'y': 640}],
 ]),
 dict(bg='lender_pays', cam=(1.0, 1.12, 0, 0), steps=[
   [{'k': 'face', 'f': 'money'}, {'k': 'kin', 't': 'PAID TO HOLD IT'}],
   [{'k': 'card', 'kick': 'A LOAN WHERE', 'big': 'THE LENDER PAYS YOU', 'x': 110, 'y': 360}],
 ]),
 dict(bg='bank_lobby', cam=(1.0, 1.15, 0, 0), steps=[
   [{'k': 'kin', 't': 'PUT NUMBERS ON IT'}],
   [{'k': 'card', 'kick': 'BANK LOAN AT 5%', 'big': '$100 → OWE $105', 'x': 110, 'y': 600}],
   [{'k': 'card', 'kick': 'WELL-PRICED FLOAT', 'big': '$100 → +$1 PROFIT', 'x': 1000, 'y': 600}],
   [{'k': 'stamp', 't': 'COSTS YOU $5', 'c': 'ink', 'x': 200, 'y': 380, 'r': -5}, {'k': 'stamp', 't': 'PAYS YOU $1', 'c': 'red', 'x': 1100, 'y': 380, 'r': 4}, {'k': 'note', 't': 'Illustration'}],
 ]),
 dict(bg='letter_desk', cam=(1.0, 1.15, -0.2, 0), steps=[
   [{'k': 'kin', 't': 'IN ONE LINE'}],
   [{'k': 'quote', 'q': '"Float is wonderful, if it doesn\'t come at a high price."', 's': 'Warren Buffett, 2004 shareholder letter'}],
 ]),
 dict(bg='flood', cam=(1.0, 1.15, 0.2, 0), steps=[
   [{'k': 'stamp', 't': '"IF"', 'c': 'red', 'x': 1250, 'y': 200, 'r': -6, 'big': True}],
   [{'k': 'kin', 't': 'PRICED TOO LOW'}],
   [{'k': 'card', 'kick': 'THEN FLOAT IS', 'big': 'EXPENSIVE MONEY', 'x': 110, 'y': 640}],
 ]),
 dict(bg='paper', steps=[
   [{'k': 'kin', 't': 'NOT EVERY YEAR'}],
   [{'k': 'years', 'n': 38, 'good': 19, 'label': '38 YEARS IN INSURANCE (TO 2004): GREEN = UNDERWRITING PROFIT'}, {'k': 'src', 't': 'Source: Berkshire 2004 shareholder letter'}, {'k': 'note', 't': 'About half of 38 years: illustration of the share, not the actual years'}],
   [{'k': 'card', 'kick': 'IN THE OTHER YEARS', 'big': 'FLOAT COST SOMETHING', 'x': 1100, 'y': 760}],
 ]),
 dict(bg='industry', cam=(1.0, 1.15, 0.3, 0), steps=[
   [{'k': 'kin', 't': 'WHERE BERKSHIRE WAS DIFFERENT'}],
   [{'k': 'card', 'kick': 'TYPICAL INSURER', 'big': 'SAFE BONDS', 'x': 110, 'y': 600, 'tone': 'grey'}],
   [{'k': 'card', 'kick': 'BUFFETT', 'big': 'SHARES + WHOLE BUSINESSES', 'x': 900, 'y': 600}],
 ]),
 dict(bg='refill_box', cam=(1.2, 1.05, -0.2, 0.2), steps=[
   [{'k': 'face', 'f': 'thinking'}, {'k': 'kin', 't': 'A BOX THAT KEPT REFILLING'}],
   [{'k': 'stamp', 't': 'IT STARTS WITH A TRAIN RIDE', 'c': 'red', 'x': 150, 'y': 760, 'r': -3}],
 ]),
 # --- Chapter 2: HOW A DYING MILL GOT AN ENGINE
 dict(bg='dc_1951_v5', cam=(1.0, 1.2, 0.1, 0.05), chapter=(2, 'HOW A DYING MILL GOT AN ENGINE'), steps=[
   [{'k': 'kin', 't': 'JANUARY 1951', 'frac': 0.15}, {'k': 'card', 'kick': 'WASHINGTON DC', 'big': 'SATURDAY, JAN 1951', 'x': 1050, 'y': 360, 'frac': 0.15}, {'k': 'src', 't': 'Source: Berkshire 1995 shareholder letter'}],
   [{'k': 'stamp', 't': 'TO SEE HOW ONE INSURER WORKED', 'c': 'red', 'x': 120, 'y': 880, 'r': -3}],
 ]),
 dict(bg='lobby_1951', cam=(1.0, 1.06, 0, 0), steps=[
   [{'k': 'kin', 't': 'THE OFFICE WAS CLOSED'}],
   [{'k': 'kin', 't': 'A JANITOR LET HIM IN'}],
   [{'k': 'name', 'n': 'Lorimer Davidson', 'r': 'GEICO executive, later CEO', 'x': 1250}, {'k': 'card', 'kick': 'HE STAYED', 'big': 'ABOUT 4 HOURS', 'x': 1080, 'y': 360, 'frac': 0.65}],
   [{'k': 'stamp', 't': 'GEICO', 'c': 'ink', 'x': 1150, 'y': 640, 'r': -4, 'big': True}, {'k': 'stamp', 't': 'STUDENT: WARREN BUFFETT, 20', 'c': 'red', 'x': 700, 'y': 860, 'r': -2}],
 ]),
 dict(bg='office_1951', cam=(1.05, 1.2, 0, 0), steps=[
   [{'k': 'kin', 't': 'EASY TO UNDERSTAND'}],
   [{'k': 'card', 'kick': 'SELLS DIRECT', 'big': 'NO AGENTS = CHEAPER', 'x': 110, 'y': 600}],
   [{'k': 'card', 'kick': 'AND', 'big': 'PREMIUMS BEFORE CLAIMS', 'x': 1000, 'y': 600}],
 ]),
 dict(bg='student_room', cam=(1.0, 1.15, 0.2, 0), steps=[
   [{'k': 'pie', 'pct': 55, 'a': '≈ $10,000 IN GEICO', 'b': 'EVERYTHING ELSE', 'title': 'HIS SAVINGS, 1951', 'big': 'OVER HALF', 'rest': 'SHARE SHOWN IS ILLUSTRATIVE'}, {'k': 'src', 't': "Source: Financial History no. 125, from Buffett's own figures"}],
   [{'k': 'stamp', 't': 'SOLD IN 1952', 'c': 'red', 'x': 1250, 'y': 760, 'r': -5}],
 ]),
 dict(bg='train_leave', cam=(1.0, 1.15, -0.1, 0), steps=[
   [{'k': 'face', 'f': 'sad'}, {'k': 'quote', 'q': 'Never sell a stake in a company you can see is wonderful.', 's': 'His later view, in our words (Berkshire 1995 letter)'}],
   [{'k': 'kin', 't': 'A MISTAKE HE SPENT DECADES PUTTING RIGHT'}],
 ]),
 dict(bg='mill', cam=(1.0, 1.2, 0.1, 0), steps=[
   [{'k': 'card', 'kick': '1960s · NEW ENGLAND', 'big': 'BERKSHIRE HATHAWAY', 'x': 1000, 'y': 130}, {'k': 'stamp', 't': 'TEXTILES', 'c': 'ink', 'x': 1200, 'y': 440, 'r': -4}],
 ]),
 dict(bg='office_1964', cam=(1.0, 1.15, -0.1, 0), steps=[
   [{'k': 'name', 'n': 'Seabury Stanton', 'r': 'Berkshire Hathaway boss, 1964'}],
   [{'k': 'tag', 'a': 'AGREED', 'v': '$11.50', 'x': 1000, 'y': 200}],
   [{'k': 'tag', 'a': 'OFFERED', 'v': '$11.375', 'x': 1350, 'y': 420, 'red': True}, {'k': 'stamp', 't': '1/8 OF A DOLLAR LESS', 'c': 'red', 'x': 950, 'y': 760, 'r': -4}, {'k': 'src', 't': 'Source: Berkshire 2014 shareholder letter'}],
 ]),
 dict(bg='mill_inside', cam=(1.05, 1.25, 0.2, 0), steps=[
   [{'k': 'face', 'f': 'angry'}, {'k': 'kin', 't': 'HE KEPT BUYING'}],
   [{'k': 'quote', 'q': '"monumentally stupid"', 's': 'Buffett on that decision, 2014 shareholder letter'}],
 ]),
 dict(bg='mill', cam=(1.25, 1.05, -0.3, 0.1), drip=True, steps=[
   [{'k': 'kin', 't': 'A TERRIBLE WAY TO GROW'}, {'k': 'card', 'kick': 'A DYING MILL', 'big': 'CASH LEAKS OUT', 'x': 1050, 'y': 560, 'frac': 0.5}],
   [{'k': 'stamp', 't': 'CHEAPER FOREIGN MILLS', 'c': 'red', 'x': 150, 'y': 760, 'r': -3}],
 ]),
 dict(bg='nico_1967', cam=(1.0, 1.12, 0.15, 0.05), steps=[
   [{'k': 'kin', 't': '1967: A NEW ENGINE'}],
   [{'k': 'name', 'n': 'Jack Ringwalt', 'r': 'Founder, National Indemnity', 'x': 1250}, {'k': 'card', 'kick': 'OMAHA · 1967', 'big': '$8.6 MILLION', 'x': 1080, 'y': 360}, {'k': 'src', 't': 'Source: Berkshire 2014 shareholder letter'}],
 ]),
 dict(bg='vault_room', cam=(1.0, 1.15, 0.05, -0.05), rain=True, steps=[
   [{'k': 'card', 'kick': 'FLOAT THAT CAME WITH IT', 'big': '≈ $20 MILLION', 'x': 100, 'y': 100}, {'k': 'stamp', 't': 'MONEY BEFORE THE BILLS', 'c': 'red', 'x': 160, 'y': 480, 'r': -4}],
 ]),
 dict(bg='crossroads', cam=(1.0, 1.2, 0, 0), steps=[
   [{'k': 'kin', 't': 'EVEN THIS HAD A FLAW'}],
   [{'k': 'split2', 'a': 'HIS OWN PARTNERSHIP', 'b': 'BERKSHIRE (61% OWNED)'}, {'k': 'stamp', 't': 'COULD HAVE BOUGHT IT DIRECTLY', 'c': 'red', 'x': 120, 'y': 960, 'r': -3, 'frac': 0.65}],
   [{'k': 'card', 'kick': 'HIS ESTIMATE OF THE COST', 'big': '≈ $100 BILLION', 'x': 560, 'y': 640}, {'k': 'src', 't': 'Source: Berkshire 2014 shareholder letter'}],
 ]),
 dict(bg='paper', steps=[
   [{'k': 'timeline', 'show': ['1951', '1967'], 'title': 'THEN HE KEPT ADDING ENGINES', 'items': [['1951', 'GEICO VISIT'], ['1967', 'NATIONAL INDEMNITY'], ['1976', 'GEICO RESCUE'], ['1986', 'AJIT JAIN'], ['1996', 'ALL OF GEICO'], ['1998', 'GENERAL RE']]}],
 ]),
 dict(bg='newsroom_1976', cam=(1.0, 1.15, 0.1, 0), steps=[
   [{'k': 'kin', 't': '1976: GEICO IS IN TROUBLE'}],
   [{'k': 'stamp', 't': 'CLOSE TO COLLAPSE', 'c': 'red', 'x': 1150, 'y': 380, 'r': -6}],
   [{'k': 'name', 'n': 'Jack Byrne', 'r': 'New GEICO boss, 1976'}, {'k': 'src', 't': 'Source: GEICO 1995 proxy statement'}],
 ]),
 dict(bg='paper', steps=[
   [{'k': 'bars', 'title': "BERKSHIRE'S SHARE OF GEICO", 'items': [['1976', 'START', 8], ['1980', '≈ 1/3 (≈$46M IN)', 33]]}, {'k': 'src', 't': 'Sources: Motley Fool 2019; GEICO 1995 proxy'}],
 ]),
 dict(bg='reinsure_v5', cam=(1.0, 1.1, -0.2, 0.1), steps=[
   [{'k': 'name', 'n': 'Ajit Jain', 'r': 'Joined Berkshire 1986', 'x': 120}, {'k': 'card', 'kick': 'IN BUFFETT\'S WORDS', 'big': 'NOT A DAY\'S EXPERIENCE', 'x': 1080, 'y': 560}, {'k': 'src', 't': 'Source: Berkshire 2016 shareholder letter'}],
   [{'k': 'card', 'kick': 'BUILT', 'big': 'RISKS FEW WILL TOUCH', 'x': 1080, 'y': 300}],
 ]),
 dict(bg='big_risks', cam=(1.0, 1.15, 0.2, 0), steps=[
   [{'k': 'card', 'kick': 'HIS DIVISION, 2008', 'big': '31 PEOPLE', 'x': 110, 'y': 120}, {'k': 'src', 't': 'Source: Berkshire 2008 shareholder letter'}],
   [{'k': 'stamp', 't': 'BIG PREMIUMS, PAID UP FRONT', 'c': 'red', 'x': 900, 'y': 780, 'r': -3}],
 ]),
 dict(bg='highway', cam=(1.0, 1.2, 0, 0.1), steps=[
   [{'k': 'card', 'kick': '1996', 'big': 'ALL OF GEICO', 'x': 110, 'y': 330}],
   [{'k': 'kin', 't': 'EVERY POLICY FILLS THE BOX'}],
 ]),
 dict(bg='tower_city', cam=(1.0, 1.2, 0, -0.1), steps=[
   [{'k': 'card', 'kick': '1998', 'big': 'GENERAL RE', 'x': 110, 'y': 120}],
   [{'k': 'card', 'kick': 'FLOAT, END 1998', 'big': '≈ $22.8 BILLION', 'x': 1060, 'y': 560}, {'k': 'stamp', 't': '~2/3 FROM GENERAL RE', 'c': 'red', 'x': 1080, 'y': 860, 'r': -3}, {'k': 'src', 't': 'Source: Business Insurance, May 1999'}],
 ]),
 dict(bg='policy_box', cam=(1.0, 1.12, 0, 0), steps=[
   [{'k': 'face', 'f': 'confused'}, {'k': 'kin', 't': 'A LOAN THAT GROWS ON ITS OWN'}],
   [{'k': 'face', 'f': 'shocked'}, {'k': 'card', 'kick': 'OLD POLICY PAYS OUT', 'big': 'NEW ONE REPLACES IT', 'x': 110, 'y': 420}],
   [{'k': 'stamp', 't': 'MORE POLICIES, BIGGER PILE', 'c': 'red', 'x': 640, 'y': 760, 'r': -3}],
 ]),
 dict(bg='paper', steps=[
   [{'k': 'float', 'show': 1, 'title': "BERKSHIRE'S FLOAT, $ BILLIONS (TO SCALE)", 'src': 'Sources: Berkshire letters 2004, 2012; 2010 10-K; annual report 2025; Business Insurance 1999', 'max': 176, 'note': 'too small to see', 'items': [['1967', 0.02, '$20M', 0], ['1998', 22.8, '$22.8B', 1.0], ['2004', 46.1, '$46.1B', 3.0], ['2010', 66, '$66B', 5.0], ['2012', 73, '$73B', 6.5], ['2025', 176, '$176B', 0.3]]}],
   [{'k': 'float', 'show': 5, 'from': 1, 'at': [0.3, 0.45, 0.62, 0.85]}],
   [{'k': 'stamp', 't': '2012: 10TH UNDERWRITING PROFIT IN A ROW', 'c': 'ink', 'x': 560, 'y': 330, 'r': -2}],
   [{'k': 'float', 'show': 6, 'from': 5, 'at': [0.55]}],
   [{'k': 'stamp', 't': 'OUR MATH: ≈17% A YEAR FOR 58 YEARS', 'c': 'red', 'x': 160, 'y': 200, 'r': -2}],
 ]),
 dict(bg='patient_bench', cam=(1.05, 1.25, -0.3, 0.2), steps=[
   [{'k': 'kin', 't': 'THE HARDEST THING FOR INVESTORS'}, {'k': 'card', 'kick': 'CHEAP MONEY', 'big': 'THAT KEPT GROWING', 'x': 1000, 'y': 560}, {'k': 'stamp', 't': 'WAIT', 'c': 'red', 'x': 1250, 'y': 380, 'r': -6, 'big': True}],
 ]),
 # --- Chapter 0: WHAT THE MONEY BOUGHT
 dict(bg='freight_plains', cam=(1.0, 1.2, -0.2, 0), chapter=(0, 'WHAT THE MONEY BOUGHT'), steps=[
   [{'k': 'kin', 't': 'BIG ENOUGH FOR A RAILWAY COMPANY', 'frac': 0.15}],
   [{'k': 'card', 'kick': 'FEB 2010 · BNSF RAILWAY', 'big': '≈ $26 BILLION', 'x': 110, 'y': 330}, {'k': 'src', 't': 'Sources: Berkshire 2010 10-K; Berkshire announcement, 3 Nov 2009'}],
   [{'k': 'card', 'kick': 'WITH ITS STAKE AND DEBT', 'big': '≈ $44 BILLION', 'x': 1060, 'y': 560}, {'k': 'src', 't': 'Sources: Berkshire 2010 10-K; Berkshire announcement, 3 Nov 2009'}],
 ]),
 dict(bg='railyard', cam=(1.05, 1.2, 0.2, 0), steps=[
   [{'k': 'card', 'kick': 'FLOAT, END 2010', 'big': '≈ $66 BILLION', 'x': 110, 'y': 120}, {'k': 'src', 't': 'Source: Berkshire 2010 10-K'}, {'k': 'stamp', 't': 'UNDERWRITING PROFIT AGAIN', 'c': 'ink', 'x': 200, 'y': 820, 'r': -2}],
   [{'k': 'stamp', 't': 'COST: BELOW ZERO', 'c': 'red', 'x': 1150, 'y': 500, 'r': -5}],
 ]),
 dict(bg='freight_plains', cam=(1.2, 1.35, 0.3, 0), rain=True, steps=[
   [{'k': 'kin', 't': 'IT HAS PAID OFF'}, {'k': 'card', 'kick': 'BNSF DIVIDENDS TO BERKSHIRE, 2025', 'big': '$4.4 BILLION', 'x': 110, 'y': 600}, {'k': 'src', 't': 'Source: FreightWaves, Dec 2026'}],
 ]),
 dict(bg='cash_machine', cam=(1.1, 1.0, -0.2, 0), steps=[
   [{'k': 'kin', 't': 'THE DIFFERENCE FLOAT MADE'}],
   [{'k': 'stamp', 't': 'MOST INSURERS: BOND RATES', 'c': 'ink', 'x': 1150, 'y': 250, 'r': -3}],
   [{'k': 'blocks', 'items': ['FLOAT BUYS BUSINESSES', 'THEY THROW OFF CASH', 'CASH BUYS MORE']},
    {'k': 'stamp', 't': 'A MACHINE THAT FEEDS ITSELF', 'c': 'red', 'x': 1000, 'y': 880, 'r': -3, 'frac': 0.6}],   # chapter's last line gets a late step (P20)
 ]),
 # --- Chapter 3: WHAT THE RESEARCHERS FOUND
 dict(bg='study', cam=(1.0, 1.2, -0.3, -0.2), chapter=(3, 'WHAT THE RESEARCHERS FOUND'), steps=[
   [{'k': 'stamp', 't': 'HIS PICKS, OR THE MONEY?', 'c': 'ink', 'x': 760, 'y': 560, 'r': -3, 'frac': 0.55}],   # bridge line (M19); chapter title alone first (P21); no headline strip: it would cover the paper card
   [],
   [{'k': 'paper', 'journal': 'Financial Analysts Journal · 2018', 'title': "Buffett's Alpha", 'authors': 'Andrea Frazzini, David Kabiller &amp; Lasse Heje Pedersen'}],
   [{'k': 'stamp', 't': 'WHERE DID THE EXTRA RETURN COME FROM?', 'c': 'red', 'x': 780, 'y': 820, 'r': -2}],
 ]),
 dict(bg='quant_office', cam=(1.0, 1.15, 0, 0), steps=[
   [{'k': 'note', 't': 'Disclosure: the authors were at AQR, an investment firm, when they wrote it', 'big': True}, {'k': 'face', 'f': 'skeptical'}],
 ]),
 dict(bg='lecture', cam=(1.0, 1.15, 0, 0), steps=[
   [{'k': 'kin', 't': 'HOW UNUSUAL WAS BERKSHIRE?'}],
   [{'k': 'card', 'kick': '1976-2017 · ABOVE T-BILLS', 'big': '+18.6% A YEAR', 'x': 1000, 'y': 560}, {'k': 'src', 't': 'Source: Frazzini, Kabiller & Pedersen, FAJ 2018'}],
 ]),
 dict(bg='paper', steps=[
   [{'k': 'bars', 'title': 'SHARPE RATIO (RETURN PER UNIT OF RISK), 1976-2017', 'items': [['BERKSHIRE', '0.79', 79], ['US MARKET', '0.49', 49]]}, {'k': 'src', 't': 'Source: FAJ 2018'}],
   [{'k': 'stamp', 't': 'BEST OF ANY 40-YEAR US STOCK OR FUND', 'c': 'red', 'x': 200, 'y': 820, 'r': -2}],
 ]),
 dict(bg='playground', cam=(1.0, 1.15, 0, 0), steps=[
   [{'k': 'kin', 't': 'THE BALANCE SHEET'}],
   [{'k': 'card', 'kick': 'INVESTED PER $1 OF ITS OWN', 'big': '≈ $1.70', 'x': 1000, 'y': 560}, {'k': 'src', 't': 'Source: FAJ 2018'}, {'k': 'stamp', 't': 'LEVERAGE', 'c': 'red', 'x': 200, 'y': 380, 'r': -5, 'big': True}],
 ]),
 dict(bg='paper', steps=[
   [{'k': 'pie', 'pct': 35, 'a': 'INSURANCE FLOAT', 'b': 'OTHER LIABILITIES', 'title': "BERKSHIRE'S LIABILITIES, AVERAGE"}, {'k': 'src', 't': 'Source: CFA Institute summary of FAJ 2018'}],
 ]),
 dict(bg='gov_building', cam=(1.0, 1.12, 0, 0), steps=[
   [{'k': 'kin', 't': 'CHEAP MONEY'}],
   [{'k': 'card', 'kick': 'COST OF FLOAT', 'big': '≈ 3 POINTS BELOW T-BILLS', 'x': 110, 'y': 600}, {'k': 'src', 't': 'Source: CFA Institute summary of FAJ 2018'}],
   [{'k': 'stamp', 't': 'CHEAPER THAN THE US GOVERNMENT', 'c': 'red', 'x': 900, 'y': 380, 'r': -4}],
 ]),
 dict(bg='paper', steps=[
   [{'k': 'split2', 'a': 'PUBLIC SHARES', 'b': 'OWNED OUTRIGHT, E.G. BNSF'}],
   [{'k': 'pie', 'pct': 67, 'a': 'COMPANIES OWNED OUTRIGHT', 'b': 'PUBLIC SHARES', 'title': 'BERKSHIRE, 1980-2017 AVERAGE', 'big': '≈ 2/3', 'rest': '≈ 1/3: PUBLIC SHARES'}, {'k': 'src', 't': 'Source: CFA Institute summary of FAJ 2018'}],
 ]),
 dict(bg='steady_biz', cam=(1.0, 1.15, 0, 0), steps=[
   [{'k': 'kin', 't': 'THE SURPRISING PART'}],
   [{'k': 'blocks', 'items': ['CHEAP', 'SAFE', 'QUALITY']}],
 ]),
 dict(bg='paper', steps=[
   [{'k': 'kin', 't': 'TWO PATTERNS ALREADY KNOWN'}],
   [{'k': 'jar', 'a': 'CALM, BORING STOCKS', 'b': 'PAY MORE THAN THEIR RISK', 'x': 110}],
   [{'k': 'jar', 'a': 'PROFITABLE, STEADY, WELL RUN', 'b': 'TEND TO BEAT THE MARKET', 'x': 980}],
 ]),
 dict(bg='engine', cam=(1.3, 1.45, -0.5, 0.05), steps=[
   [{'k': 'formula', 'src': 'SOURCE: FAJ 2018', 'a': 'CHEAP + SAFE + QUALITY', 'b': '× ≈1.7 LEVERAGE'}],
   [{'k': 'stamp', 't': 'EXTRA RETURN: NO LONGER SIGNIFICANT', 'c': 'ink', 'x': 150, 'y': 820, 'r': -2}],
   [{'k': 'stamp', 't': '"NEITHER LUCK NOR MAGIC"', 'c': 'red', 'x': 1060, 'y': 720, 'r': -3}],
 ]),
 dict(bg='paper', steps=[
   [{'k': 'kin', 't': 'ONE FINDING CUTS THE OTHER WAY'}],
   [{'k': 'bars', 'title': 'WHICH PART DID BETTER (RISK-ADJUSTED)', 'items': [['PUBLIC SHARES', 'BETTER', 80], ['OWNED OUTRIGHT', '', 60]]}, {'k': 'note', 't': 'Bars show the direction only; Source: FAJ 2018'}],
   [{'k': 'stamp', 't': 'STOCK PICKING ADDED SOMETHING', 'c': 'red', 'x': 200, 'y': 820, 'r': -3}],
 ]),
 dict(bg='blueprint_desk', cam=(1.0, 1.1, 0, 0.1), steps=[
   [{'k': 'face', 'f': 'thinking'}, {'k': 'stamp', 't': 'NOT JUST A FORMULA', 'c': 'red', 'x': 1100, 'y': 200, 'r': -4}],
   [{'k': 'card', 'kick': '1', 'big': 'DID IT FIRST', 'x': 110, 'y': 380}, {'k': 'card', 'kick': '2', 'big': 'BUILT THE MONEY MACHINE', 'x': 110, 'y': 640},
    {'k': 'stamp', 't': 'HIS OWN CREATION', 'c': 'red', 'x': 1060, 'y': 360, 'r': -4, 'frac': 0.6}],   # late step before the chapter cut (P20; v5 13:07 hold)
 ]),
 # --- Chapter 0: THE OTHER SIDE
 dict(bg='locked_door', chapter=(0, 'THE OTHER SIDE'), cam=(1.0, 1.12, 0, 0), steps=[
   [{'k': 'face', 'f': 'skeptical', 'frac': 0.15}, {'k': 'kin', 't': "WHY DOESN'T EVERYONE COPY IT?", 'frac': 0.15}],
 ]),
 dict(bg='hurricane_coast', cam=(1.0, 1.15, 0.2, 0), steps=[
   [{'k': 'card', 'kick': '1', 'big': 'PRICE RISK WELL, EVERY YEAR', 'x': 110, 'y': 330}],
   [{'k': 'stamp', 't': 'BERKSHIRE HAD BAD YEARS TOO', 'c': 'red', 'x': 1000, 'y': 760, 'r': -3}, {'k': 'src', 't': 'Source: Berkshire 2004 shareholder letter'}, {'k': 'kin', 't': 'MANY INSURERS PAY DEARLY'}],
 ]),
 dict(bg='cliff_ladder', cam=(1.0, 1.2, -0.3, 0.1), steps=[
   [{'k': 'card', 'kick': '2', 'big': 'LEVERAGE CUTS BOTH WAYS', 'x': 1000, 'y': 120}],
   [{'k': 'stamp', 't': 'FORCED TO SELL', 'c': 'red', 'x': 1100, 'y': 500, 'r': -5}],
   [{'k': 'card', 'kick': "BUFFETT'S FLOAT", 'big': 'NO MARGIN CALL', 'x': 1000, 'y': 700}],
   [{'k': 'stamp', 't': "CAN'T COPY THIS WITH A BROKER", 'c': 'red', 'x': 200, 'y': 380, 'r': -3}],
 ]),
 dict(bg='rollercoaster', cam=(1.0, 1.2, 0, 0), steps=[
   [{'k': 'stamp', 't': 'A BUMPY RIDE', 'c': 'red', 'x': 1150, 'y': 250, 'r': -3}],
   [{'k': 'bars', 'title': 'HOW MUCH THE SHARES SWUNG A YEAR, 1976-2017', 'items': [['BERKSHIRE', '23.5%', 94], ['MARKET', '15.3%', 61]]}, {'k': 'src', 't': 'Source: FAJ 2018'}],
   [{'k': 'stamp', 't': 'LEVERAGE: BIGGER UPS AND DOWNS', 'c': 'red', 'x': 200, 'y': 880, 'r': -2}],
   [{'k': 'face', 'f': 'worried'}],
 ]),
 dict(bg='vault_door', cam=(1.0, 1.15, -0.2, 0), steps=[
   [{'k': 'card', 'kick': '3', 'big': 'TRUST', 'x': 1000, 'y': 120}],
   [{'k': 'card', 'kick': 'CREDIT RATING 1989-2008', 'big': 'AAA', 'x': 1000, 'y': 520}, {'k': 'src', 't': 'Source: CFA Institute summary of FAJ 2018'}],
   [{'k': 'stamp', 't': 'DECADES TO EARN', 'c': 'red', 'x': 1100, 'y': 880, 'r': -3}],
 ]),
 dict(bg='calendar_wall', cam=(1.0, 1.15, 0, 0), steps=[
   [{'k': 'card', 'kick': 'ABOVE ALL', 'big': 'TIME', 'x': 110, 'y': 330}],
   [{'k': 'card', 'kick': '1967 → 2025', 'big': '$20M → $176B', 'x': 110, 'y': 560}],
   [{'k': 'kin', 't': "YOU CAN'T START AT THE END"}],
 ]),
 dict(bg='balance', cam=(1.0, 1.15, 0, 0), steps=[
   [{'k': 'kin', 't': 'OUR VIEW'}],
   [{'k': 'stamp', 't': 'NO FORMULA SUPPLIES THAT', 'c': 'red', 'x': 200, 'y': 780, 'r': -3}, {'k': 'card', 'kick': 'CHEAP FLOAT FOR DECADES', 'big': 'TAKES JUDGEMENT', 'x': 1000, 'y': 560}],
 ]),
 # --- Chapter 0: THE REAL ENGINE
 dict(bg='legend_machine', cam=(1.15, 1.0, -0.3, 0.05), chapter=(0, 'THE REAL ENGINE'), steps=[
   [{'k': 'kin', 't': 'STRIP AWAY THE LEGEND', 'frac': 0.15}, {'k': 'card', 'kick': 'A MACHINE,', 'big': 'NOT A LEGEND', 'x': 1000, 'y': 300, 'frac': 0.15}],
   [{'k': 'blocks', 'items': ['COLLECT FIRST', 'BUY STEADY BUSINESSES', 'HOLD THROUGH STORMS']}],
 ]),
 dict(bg='saver_table', cam=(1.0, 1.1, 0, 0.1), steps=[
   [{'k': 'kin', 't': "YOU CAN'T COPY THE INSURER"}],
   [{'k': 'blocks', 'items': ['COST OF MONEY', 'NO FORCED SALES']}],
 ]),
 dict(bg='coins_klein4', cam=(1.0, 1.15, -0.3, 0.2), steps=[
   [{'k': 'face', 'f': 'thinking'}, {'k': 'stamp', 't': 'PICKING STOCKS MATTERED', 'c': 'ink', 'x': 120, 'y': 160, 'r': -3}],
   [{'k': 'card', 'kick': 'FLOAT, 2025', 'big': '$176 BILLION', 'x': 1000, 'y': 560}, {'k': 'stamp', 't': 'THE MONEY HE PICKED THEM WITH', 'c': 'red', 'x': 120, 'y': 820, 'r': -2}],
 ]),
 # --- Chapter 0: TWO THINGS TO WATCH
 dict(bg='abel_hq_v5', cam=(1.0, 1.1, 0, 0), chapter=(0, 'TWO THINGS TO WATCH'), steps=[
   [{'k': 'kin', 't': 'TWO THINGS TO WATCH', 'frac': 0.15}],
   [{'k': 'card', 'kick': 'FLOAT, 30 SEP 2026', 'big': '≈ $178.5 BILLION', 'x': 1060, 'y': 520}, {'k': 'src', 't': 'Source: Berkshire Q3 2026 results'}],
   [{'k': 'stamp', 't': 'Q3 UNDERWRITING PROFIT: DOWN OVER 40%', 'c': 'red', 'x': 820, 'y': 400, 'r': -3}],
   [{'k': 'name', 'n': 'Greg Abel', 'r': 'CEO since 1 January 2026', 'x': 700}, {'k': 'kin', 't': 'HE HAD WARNED ABOUT GEICO'}],
 ]),
 dict(bg='highway', cam=(1.1, 1.25, 0.2, 0), steps=[
   [{'k': 'quote', 'q': "Price rises restored GEICO's margins, at the cost of losing customers.", 's': 'Paraphrase, Greg Abel, 2025 shareholder letter'}],
   [{'k': 'stamp', 't': 'RIVALS CUTTING PRICES', 'c': 'red', 'x': 1100, 'y': 860, 'r': -3}],
 ]),
 dict(bg='calendar_wall', cam=(1.15, 1.3, -0.2, -0.1), steps=[
   [{'k': 'card', 'kick': 'NEXT ANNUAL REPORT', 'big': 'LATE FEB 2027', 'x': 1000, 'y': 560}, {'k': 'stamp', 't': "ABEL'S FIRST FULL YEAR", 'c': 'red', 'x': 150, 'y': 760, 'r': -3}],
   [{'k': 'kin', 't': 'SAME ENGINE, NEW HANDS?'}],
 ]),
 dict(bg='paper', steps=[
   [{'k': 'kin', 't': 'WHAT MATTERED MORE?'}, {'k': 'split2', 'a': 'THE STOCKS HE PICKED', 'b': 'THE MONEY BEHIND THEM'}],
   [{'k': 'stamp', 't': 'TELL US BELOW', 'c': 'red', 'x': 700, 'y': 840, 'r': -2}],
 ]),
 dict(bg='paper', end=True, steps=[
   [{'k': 'endcard', 'next': 'WHAT HAPPENS TO BERKSHIRE HATHAWAY NOW BUFFETT IS GONE?', 'f': 'calm'}],
 ]),
]
