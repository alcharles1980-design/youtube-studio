# Visual spec for the Buffett pilot, draft 2, from the Promise onward (the hook is the rendered hook2 clip).
# One entry per script paragraph, in order. Each: bg, cam (z0,z1,fx,fy), and a list of overlay steps;
# step i appears with sentence i (extra sentences reuse the last step's camera drift). Overlays persist
# within the paragraph. Sources go in 'src'.
P = 'paper'
SPEC = [
 # --- Promise
 dict(bg='desk_overhead', cam=(1.05,1.2,0,0), steps=[
   [dict(k='kin', t='THREE PARTS')],
   [dict(k='chap', n=1, t='WHAT FLOAT IS')],
   [dict(k='chap', n=2, t='HOW HE COLLECTED IT')],
   [dict(k='chap', n=3, t="WHAT IT WAS WORTH")],
   [dict(k='stamp', t='SOURCES IN THE CORNER', c='ink', x=1100, y=820, r=-4)]]),
 # --- Chapter 1
 dict(bg='stall', cam=(1.0,1.15,-0.3,0.1), chapter=(1,'MONEY THAT ARRIVES BEFORE THE BILL'), steps=[
   [dict(k='kin', t='A VILLAGE INSURANCE STALL')],
   [dict(k='card', kick='EVERY JANUARY', big='100 FAMILIES × 1 COIN', x=110, y=640)]]),
 dict(bg='coins_box', cam=(1.1,1.3,-0.2,0.1), rain=True, steps=[
   [dict(k='card', kick='PREMIUMS', big='PAID UP FRONT', x=1120, y=150)],
   [dict(k='stamp', t='STORMS COME LATER', c='red', x=1150, y=620, r=-6)]]),
 dict(bg='storm_village', cam=(1.0,1.2,0.2,0), steps=[
   [dict(k='card', kick='DURING THE YEAR', big='A FEW CLAIMS', x=110, y=120)],
   [dict(k='kin', t='MONTHS...')],
   [dict(k='kin', t='...SOMETIMES YEARS')]]),
 dict(bg='coins_box', cam=(1.3,1.45,-0.3,0.2), steps=[
   [dict(k='kin', t='COINS STILL IN THE BOX')],
   [dict(k='stamp', t='FLOAT', c='red', x=1200, y=420, r=-8, big=True)],
   []]),
 dict(bg='car_letter', cam=(1.0,1.18,-0.3,0), steps=[
   [dict(k='kin', t='YOU ADD TO IT TOO')],
   [dict(k='card', kick='CAR INSURANCE', big='PAID 6 MONTHS AHEAD', x=1060, y=620)],
   [dict(k='card', kick='× MILLIONS OF DRIVERS', big='A VERY BIG BOX', x=110, y=640)]]),
 dict(bg=P, steps=[
   [dict(k='kin', t='THE CLEVER PART')],
   [dict(k='scale', l='PREMIUMS IN', r='CLAIMS + COSTS OUT', tip=-1)],
   [dict(k='stamp', t='UNDERWRITING PROFIT', c='red', x=600, y=820, r=-3)]]),
 dict(bg='insurer_office', cam=(1.05,1.2,0.2,0), steps=[
   [dict(k='ruler')],
   [dict(k='rulerv', v=96)],
   [dict(k='rulerv', v=104)]]),
 dict(bg='old_factory', cam=(1.0,1.18,-0.2,0), steps=[
   [dict(k='kin', t='SOME MONEY STAYS FOR DECADES')],
   [dict(k='card', kick='CLAIMS THAT SHOW UP', big='YEARS LATER', x=1080, y=560)],
   [dict(k='card', kick='REINSURERS', big='50 YEARS OR MORE', x=110, y=640)]]),
 dict(bg=P, steps=[
   [dict(k='face', f='money'), dict(k='kin', t='PAID TO HOLD IT')],
   [dict(k='card', kick='A LOAN WHERE', big='THE LENDER PAYS YOU', x=110, y=360)],
   []]),
 dict(bg='bank_lobby', cam=(1.0,1.15,0,0), steps=[
   [dict(k='kin', t='PUT NUMBERS ON IT')],
   [dict(k='card', kick='BANK LOAN AT 5%', big='$100 → OWE $105', x=110, y=600)],
   [dict(k='card', kick='WELL-PRICED FLOAT', big='$100 → +$1 PROFIT', x=1000, y=600)],
   [],
   [dict(k='stamp', t='COSTS YOU $5', c='ink', x=200, y=380, r=-5)],
   [dict(k='stamp', t='PAYS YOU $1', c='red', x=1100, y=380, r=4), dict(k='note', t='Illustration')]]),
 dict(bg='letter_desk', cam=(1.0,1.15,-0.2,0), steps=[
   [dict(k='kin', t='IN ONE LINE')],
   [dict(k='quote', q='"Float is wonderful, if it doesn\'t come at a high price."', s='Warren Buffett, 2004 shareholder letter')]]),
 dict(bg='flood', cam=(1.0,1.15,0.2,0), steps=[
   [dict(k='stamp', t='"IF"', c='red', x=1250, y=200, r=-6, big=True)],
   [dict(k='kin', t='PRICED TOO LOW')],
   [dict(k='card', kick='THEN FLOAT IS', big='EXPENSIVE MONEY', x=110, y=640)]]),
 dict(bg=P, steps=[
   [dict(k='kin', t='NOT EVERY YEAR')],
   [dict(k='years', n=38, good=19), dict(k='src', t='Source: Berkshire 2004 shareholder letter')],
   [dict(k='note', t='About half of 38 years: illustration of the share, not the actual years')]]),
 dict(bg='industry', cam=(1.0,1.15,0.3,0), steps=[
   [dict(k='kin', t='THE BIG DIFFERENCE')],
   [dict(k='card', kick='TYPICAL INSURER', big='SAFE BONDS', x=110, y=600, tone='grey')],
   [dict(k='card', kick='BUFFETT', big='SHARES + WHOLE BUSINESSES', x=900, y=600)]]),
 dict(bg='coins_klein4', cam=(1.2,1.05,-0.2,0.2), steps=[
   [dict(k='face', f='thinking'), dict(k='kin', t='A BOX THAT KEPT REFILLING')],
   [],
   [dict(k='stamp', t='HOW DID HE GET IT?', c='red', x=150, y=760, r=-3)]]),
 # --- Chapter 2
 dict(bg='dc_1951', cam=(1.0,1.2,0.1,0.05), chapter=(2,'HOW A DYING MILL GOT AN ENGINE'), steps=[
   [dict(k='kin', t='YEARS BEFORE BERKSHIRE')],
   [dict(k='card', kick='WASHINGTON DC', big='SATURDAY, JAN 1951', x=1050, y=140), dict(k='src', t='Source: Berkshire 1995 shareholder letter')]]),
 dict(bg='lobby_1951', cam=(1.0,1.2,-0.2,0), steps=[
   [dict(k='kin', t='THE OFFICE WAS CLOSED')],
   [dict(k='name', n='Lorimer Davidson', r='GEICO executive, later CEO')],
   [dict(k='card', kick='HE STAYED', big='ABOUT 4 HOURS', x=1080, y=140)],
   [dict(k='stamp', t='GEICO', c='ink', x=1150, y=520, r=-4, big=True)],
   [dict(k='stamp', t='STUDENT: WARREN BUFFETT, 20', c='red', x=200, y=820, r=-2)]]),
 dict(bg='office_1951', cam=(1.05,1.2,0,0), steps=[
   [dict(k='kin', t='WHAT HE LEARNED')],
   [dict(k='card', kick='SELLS DIRECT', big='NO AGENTS = CHEAPER', x=110, y=600)],
   [dict(k='card', kick='AND', big='PREMIUMS BEFORE CLAIMS', x=1000, y=600)],
   []]),
 dict(bg='student_room', cam=(1.0,1.15,0.2,0), steps=[
   [dict(k='pie', pct=55, a='GEICO SHARES', b='EVERYTHING ELSE', title='HIS ~$10,000 OF SAVINGS'), dict(k='src', t='Source: GEICO 1995 proxy statement')],
   [dict(k='stamp', t='SOLD IN 1952', c='red', x=1250, y=760, r=-5)]]),
 dict(bg='train_leave', cam=(1.0,1.15,-0.1,0), steps=[
   [dict(k='face', f='sad'), dict(k='quote', q='Lesson: don\'t sell a stake in a company you can see is wonderful.', s='Paraphrase, Berkshire 1995 letter')],
   [dict(k='kin', t='45 YEARS TO BUY IT BACK')]]),
 dict(bg='mill', cam=(1.0,1.2,0.1,0), steps=[
   [dict(k='card', kick='1960s · NEW ENGLAND', big='BERKSHIRE HATHAWAY', x=1000, y=130)],
   [dict(k='stamp', t='TEXTILES', c='ink', x=1200, y=440, r=-4)]]),
 dict(bg='office_1964', cam=(1.0,1.15,-0.1,0), steps=[
   [dict(k='name', n='Seabury Stanton', r='Berkshire Hathaway boss, 1964')],
   [dict(k='tag', a='AGREED', v='$11.50', x=1000, y=200)],
   [dict(k='tag', a='OFFERED', v='$11.375', x=1350, y=420, red=True)],
   [dict(k='stamp', t='1/8 OF A DOLLAR LESS', c='red', x=950, y=760, r=-4), dict(k='src', t='Source: Berkshire 2014 shareholder letter')]]),
 dict(bg='mill_inside', cam=(1.05,1.25,0.2,0), steps=[
   [dict(k='face', f='angry')],
   [dict(k='kin', t='HE KEPT BUYING')],
   [dict(k='quote', q='"monumentally stupid"', s='Buffett on that decision, 2014 shareholder letter')]]),
 dict(bg='mill', cam=(1.25,1.05,-0.3,0.1), drip=True, steps=[
   [dict(k='kin', t='WHY STUPID?')],
   [dict(k='card', kick='A DYING MILL', big='CASH LEAKS OUT', x=1050, y=560)],
   [dict(k='stamp', t='CHEAPER FOREIGN MILLS', c='red', x=150, y=760, r=-3)]]),
 dict(bg='omaha_street', cam=(1.0,1.15,-0.35,0.05), steps=[
   [dict(k='kin', t='1967: A NEW ENGINE')],
   [dict(k='name', n='Jack Ringwalt', r='Founder, National Indemnity'), dict(k='card', kick='OMAHA · 1967', big='$8.6 MILLION', x=1080, y=130), dict(k='src', t='Source: Berkshire 2004 shareholder letter')]]),
 dict(bg='vault_room', cam=(1.0,1.15,0.05,-0.05), rain=True, steps=[
   [dict(k='card', kick='FLOAT THAT CAME WITH IT', big='≈ $20 MILLION', x=100, y=100)],
   [dict(k='stamp', t='MONEY BEFORE THE BILLS', c='red', x=160, y=480, r=-4)]]),
 dict(bg='crossroads', cam=(1.0,1.2,0,0), steps=[
   [dict(k='kin', t='EVEN THIS HAD A FLAW')],
   [dict(k='split2', a='HIS OWN PARTNERSHIP', b='BERKSHIRE (61% OWNED)')],
   [dict(k='card', kick='HIS ESTIMATE OF THE COST', big='≈ $100 BILLION', x=560, y=640), dict(k='src', t='Source: Berkshire 2014 shareholder letter')]]),
 dict(bg=P, steps=[
   [dict(k='timeline', show=['1951','1967'])]]),
 dict(bg='reinsure', cam=(1.0,1.15,-0.2,0), steps=[
   [dict(k='name', n='Ajit Jain', r='Joined Berkshire 1986'), dict(k='kin', t='NO INSURANCE BACKGROUND')],
   [dict(k='card', kick='BUILT', big='HUGE, UNUSUAL RISKS', x=1000, y=130)]]),
 dict(bg='big_risks', cam=(1.0,1.15,0.2,0), steps=[
   [dict(k='card', kick='HIS DIVISION, 2008', big='31 PEOPLE', x=110, y=120), dict(k='src', t='Source: Berkshire 2008 shareholder letter')],
   [dict(k='stamp', t='BIG PREMIUMS, PAID UP FRONT', c='red', x=900, y=780, r=-3)]]),
 dict(bg='newsroom_1976', cam=(1.0,1.15,0.1,0), steps=[
   [dict(k='kin', t='1976: GEICO IS IN TROUBLE')],
   [dict(k='stamp', t='CLOSE TO COLLAPSE', c='red', x=1150, y=200, r=-6)],
   [dict(k='name', n='Jack Byrne', r='New GEICO boss, 1976'), dict(k='src', t='Source: GEICO 1995 proxy statement')]]),
 dict(bg=P, steps=[
   [dict(k='bars', title='BERKSHIRE\'S SHARE OF GEICO', items=[['1976','START',8],['1980','≈ 1/3 (≈$46M IN)',33],['1996','100%',100]]), dict(k='src', t='Sources: Motley Fool 2019; GEICO 1995 proxy')]]),
 dict(bg='highway', cam=(1.0,1.2,0,0.1), steps=[
   [dict(k='card', kick='1996', big='ALL OF GEICO', x=110, y=120)],
   [dict(k='kin', t='EVERY POLICY FILLS THE BOX')]]),
 dict(bg='tower_city', cam=(1.0,1.2,0,-0.1), steps=[
   [dict(k='card', kick='1998', big='GENERAL RE', x=110, y=120)],
   [dict(k='card', kick='FLOAT, END 1998', big='≈ $22.8 BILLION', x=1060, y=560), dict(k='stamp', t='~2/3 FROM GENERAL RE', c='red', x=1080, y=860, r=-3), dict(k='src', t='Source: Business Insurance, May 1999')]]),
 dict(bg=P, steps=[
   [dict(k='face', f='confused'), dict(k='kin', t="BUT HERE'S WHAT MOST PEOPLE MISS")],
   [dict(k='face', f='shocked'), dict(k='card', kick='FLOAT', big='DOESN\'T SIT STILL', x=110, y=360)],
   [dict(k='card', kick='OLD POLICY PAYS OUT', big='NEW ONE REPLACES IT', x=110, y=640)]]),
 dict(bg=P, steps=[
   [dict(k='float', show=1)], [dict(k='float', show=2)], [dict(k='float', show=3)], [dict(k='float', show=4)], [dict(k='float', show=5)]]),
 dict(bg='coins_klein4', cam=(1.05,1.25,-0.3,0.2), steps=[
   [dict(k='kin', t='THE REAL TRICK')],
   [dict(k='card', kick='CHEAP MONEY', big='NEVER DUE ALL AT ONCE', x=1000, y=560)],
   [dict(k='stamp', t='WAIT', c='red', x=1250, y=240, r=-6, big=True)]]),
 # --- What the money bought
 dict(bg='freight_plains', cam=(1.0,1.2,-0.2,0), chapter=(0,'WHAT THE MONEY BOUGHT'), steps=[
   [dict(k='kin', t='WHAT DO YOU DO WITH IT?')],
   [dict(k='card', kick='FEB 2010 · BNSF RAILWAY', big='≈ $26 BILLION', x=110, y=120), dict(k='src', t='Source: Berkshire 2010 annual report')],
   [dict(k='card', kick='WITH ITS STAKE AND DEBT', big='≈ $44 BILLION', x=1060, y=560), dict(k='src', t='Source: FreightWaves, Dec 2026')]]),
 dict(bg='railyard', cam=(1.05,1.2,0.2,0), steps=[
   [dict(k='card', kick='FLOAT, END 2010', big='≈ $66 BILLION', x=110, y=120), dict(k='src', t='Source: Berkshire 2010 10-K')],
   [dict(k='stamp', t='UNDERWRITING PROFIT: 3RD YEAR RUNNING', c='ink', x=200, y=820, r=-2)],
   [dict(k='stamp', t='COST: BELOW ZERO', c='red', x=1150, y=500, r=-5)]]),
 dict(bg='freight_plains', cam=(1.2,1.35,0.3,0), rain=True, steps=[
   [dict(k='kin', t='PAYING IT BACK')],
   [dict(k='card', kick='BNSF DIVIDENDS TO BERKSHIRE, 2025', big='$4.4 BILLION', x=110, y=600), dict(k='src', t='Source: FreightWaves, Dec 2026')]]),
 dict(bg='industry', cam=(1.1,1.0,-0.2,0), steps=[
   [dict(k='kin', t='THE DIFFERENCE FLOAT MADE')],
   [dict(k='card', kick='MOST INSURERS', big='LEND AT BOND RATES', x=110, y=600, tone='grey')],
   [dict(k='card', kick='BERKSHIRE', big='BUYS WHOLE BUSINESSES', x=1000, y=600)]]),
 # --- Chapter 3
 dict(bg='study', cam=(1.0,1.2,-0.3,-0.2), chapter=(3,'WHAT THE RESEARCHERS FOUND'), steps=[
   [dict(k='paper')],
   [dict(k='kin', t='WHERE DID THE EXTRA RETURN COME FROM?')]]),
 dict(bg='quant_office', cam=(1.0,1.15,0,0), steps=[
   [dict(k='note', t='Disclosure: the authors are principals at AQR, an investment firm', big=True)],
   [dict(k='face', f='skeptical')]]),
 dict(bg='lecture', cam=(1.0,1.15,0,0), steps=[
   [dict(k='kin', t='HOW UNUSUAL WAS BERKSHIRE?')],
   [dict(k='card', kick='1976-2017 · ABOVE T-BILLS', big='+18.6% A YEAR', x=1000, y=560), dict(k='src', t='Source: Frazzini, Kabiller & Pedersen, FAJ 2018')]]),
 dict(bg=P, steps=[
   [dict(k='bars', title='SHARPE RATIO (RETURN PER UNIT OF RISK), 1976-2017', items=[['BERKSHIRE','0.79',79],['US MARKET','0.49',49]]), dict(k='src', t='Source: FAJ 2018')],
   [],
   [dict(k='stamp', t='BEST OF ANY 40-YEAR US STOCK OR FUND', c='red', x=200, y=820, r=-2)]]),
 dict(bg='playground', cam=(1.0,1.15,0,0), steps=[
   [dict(k='kin', t='THE BALANCE SHEET')],
   [dict(k='card', kick='INVESTED PER $1 OF ITS OWN', big='≈ $1.70', x=1000, y=560), dict(k='src', t='Source: FAJ 2018')],
   [dict(k='stamp', t='LEVERAGE', c='red', x=200, y=200, r=-5, big=True)]]),
 dict(bg=P, steps=[
   [dict(k='pie', pct=35, a='INSURANCE FLOAT', b='OTHER LIABILITIES', title="BERKSHIRE'S LIABILITIES, AVERAGE"), dict(k='src', t='Source: CFA Institute summary of FAJ 2018')],
   []]),
 dict(bg='gov_building', cam=(1.0,1.15,0,-0.1), steps=[
   [dict(k='kin', t='THE PRICE OF THAT MONEY?')],
   [dict(k='card', kick='COST OF FLOAT', big='≈ 3 POINTS BELOW T-BILLS', x=110, y=600), dict(k='src', t='Source: CFA Institute summary of FAJ 2018')],
   [dict(k='stamp', t='CHEAPER THAN THE US GOVERNMENT', c='red', x=900, y=200, r=-4)]]),
 dict(bg=P, steps=[
   [dict(k='kin', t='TWO PARTS')],
   [dict(k='pie', pct=65, a='COMPANIES OWNED OUTRIGHT', b='PUBLIC SHARES', title='BERKSHIRE, 1980-2017 AVERAGE'), dict(k='src', t='Source: CFA Institute summary of FAJ 2018')]]),
 dict(bg='steady_biz', cam=(1.0,1.15,0,0), steps=[
   [dict(k='kin', t='THE SURPRISING PART')],
   [],
   [dict(k='blocks', items=['CHEAP','SAFE','QUALITY'])],
   []]),
 dict(bg=P, steps=[
   [dict(k='kin', t='TWO PATTERNS ACADEMICS FOUND')],
   [dict(k='jar', a='CALM, BORING STOCKS', b='PAY MORE THAN THEIR RISK', x=110)],
   [dict(k='jar', a='PROFITABLE, STEADY, WELL RUN', b='TEND TO BEAT THE MARKET', x=980)]]),
 dict(bg='engine', cam=(1.3,1.45,-0.5,0.05), steps=[
   [dict(k='formula')],
   [dict(k='stamp', t='EXTRA RETURN: NO LONGER SIGNIFICANT', c='ink', x=150, y=820, r=-2)],
   [dict(k='quote', q='"neither luck nor magic"', s='Frazzini, Kabiller & Pedersen, FAJ 2018')]]),
 dict(bg=P, steps=[
   [dict(k='kin', t='ONE FINDING CUTS THE OTHER WAY')],
   [dict(k='bars', title='WHICH PART DID BETTER (RISK-ADJUSTED)', items=[['PUBLIC SHARES','BETTER',80],['OWNED OUTRIGHT','',60]]), dict(k='note', t='Bars show the direction only; Source: FAJ 2018')],
   [dict(k='stamp', t='STOCK PICKING WAS REAL', c='red', x=200, y=820, r=-3)],
   []]),
 dict(bg=P, steps=[
   [dict(k='face', f='smug'), dict(k='kin', t='JUST A FORMULA?')],
   [dict(k='face', f='thinking')],
   [dict(k='card', kick='1', big='FOUND IT FIRST', x=110, y=330)],
   [dict(k='card', kick='2', big='BUILT THE MONEY MACHINE', x=110, y=560)],
   [dict(k='card', kick='3', big='STUCK TO IT', x=110, y=790)]]),
 # --- The other side
 dict(bg=P, chapter=(0,'THE OTHER SIDE'), steps=[
   [dict(k='face', f='skeptical'), dict(k='kin', t='SO ANYONE COULD DO IT?')]]),
 dict(bg='hurricane_coast', cam=(1.0,1.15,0.2,0), steps=[
   [dict(k='card', kick='1', big='PRICE RISK WELL, EVERY YEAR', x=110, y=120)],
   [dict(k='stamp', t='BERKSHIRE HAD BAD YEARS TOO', c='red', x=1000, y=760, r=-3), dict(k='src', t='Source: Berkshire 2004 shareholder letter')],
   [dict(k='kin', t='MANY INSURERS PAY DEARLY')]]),
 dict(bg='cliff_ladder', cam=(1.0,1.2,-0.3,0.1), steps=[
   [dict(k='card', kick='2', big='LEVERAGE CUTS BOTH WAYS', x=1000, y=120)],
   [dict(k='stamp', t='FORCED TO SELL', c='red', x=1100, y=500, r=-5)],
   [dict(k='card', kick='BUFFETT\'S FLOAT', big='NO MARGIN CALL', x=1000, y=700)],
   []]),
 dict(bg='rollercoaster', cam=(1.0,1.2,0,0), steps=[
   [dict(k='kin', t='A BUMPY RIDE')],
   [dict(k='bars', title='HOW MUCH THE SHARES SWUNG A YEAR, 1976-2017', items=[['BERKSHIRE','23.5%',94],['MARKET','15.3%',61]]), dict(k='src', t='Source: FAJ 2018')],
   [],
   [dict(k='face', f='worried')]]),
 dict(bg='vault_door', cam=(1.0,1.15,-0.2,0), steps=[
   [dict(k='card', kick='3', big='TRUST', x=1000, y=120)],
   [dict(k='card', kick='CREDIT RATING 1989-2008', big='AAA', x=1000, y=520), dict(k='src', t='Source: CFA Institute summary of FAJ 2018')],
   []]),
 dict(bg='calendar_wall', cam=(1.0,1.15,0,0), steps=[
   [dict(k='card', kick='4', big='TIME', x=110, y=120)],
   [dict(k='card', kick='1967 → 2025', big='$20M → $176B', x=110, y=560)],
   [dict(k='kin', t="YOU CAN'T START AT THE END")],
   []]),
 dict(bg='balance', cam=(1.0,1.15,0,0), steps=[
   [dict(k='kin', t='OR DOES IT UNDERSELL HIM?')],
   [dict(k='card', kick='SPOTTING IT FIRST', big='IS SKILL', x=1000, y=560)],
   [dict(k='stamp', t='BOTH CAN BE TRUE', c='red', x=200, y=780, r=-3)],
   []]),
 # --- Payoff
 dict(bg='omaha_street', cam=(1.15,1.0,-0.3,0.05), chapter=(0,'THE REAL ENGINE'), steps=[
   [dict(k='kin', t='THE REAL ENGINE?')],
   [dict(k='stamp', t='NOT A SECRET TIP', c='ink', x=1100, y=200, r=-4)],
   [dict(k='card', kick='A MACHINE THAT', big='COLLECTED MONEY FIRST', x=1000, y=560)]]),
 dict(bg=P, steps=[
   [dict(k='kin', t='NOT A TRADE TO COPY')],
   [dict(k='blocks', items=['TIME','COST OF MONEY','NEVER FORCED TO SELL'])]]),
 dict(bg='coins_klein4', cam=(1.0,1.15,-0.3,0.2), steps=[
   [dict(k='card', kick='1967', big='$8.6M INSURER', x=1000, y=120)],
   [dict(k='card', kick='LEVERAGE', big='≈ 1.7 TO 1', x=1000, y=360)],
   [dict(k='card', kick='FLOAT, 2025', big='$176 BILLION', x=1000, y=600)],
   [dict(k='face', f='thinking')],
   [dict(k='stamp', t='THE MONEY HE PICKED THEM WITH', c='red', x=120, y=820, r=-2)]]),
 # --- Close
 dict(bg='omaha_modern', cam=(1.0,1.15,0,0), chapter=(0,'TWO THINGS TO WATCH'), steps=[
   [dict(k='kin', t='TWO THINGS TO WATCH')],
   [dict(k='card', kick='FLOAT, 30 SEP 2026', big='≈ $178.5 BILLION', x=110, y=560), dict(k='src', t='Source: Berkshire Q3 2026 results')],
   [dict(k='name', n='Greg Abel', r='CEO since 1 January 2026'), dict(k='stamp', t='Q3 UNDERWRITING PROFIT FELL', c='red', x=1000, y=200, r=-3)]]),
 dict(bg='highway', cam=(1.1,1.25,0.2,0), steps=[
   [dict(k='quote', q='GEICO\'s price rises restored margins, at the cost of losing customers; rivals\' price cuts could keep pressure on into 2026.', s='Paraphrase, Greg Abel, 2025 shareholder letter')]]),
 dict(bg='calendar_wall', cam=(1.15,1.3,-0.2,-0.1), steps=[
   [dict(k='card', kick='NEXT ANNUAL REPORT', big='LATE FEB 2027', x=1000, y=560), dict(k='stamp', t='FIRST FULL YEAR WITHOUT BUFFETT', c='red', x=150, y=200, r=-3)]]),
 dict(bg=P, steps=[
   [dict(k='face', f='calm'), dict(k='kin', t='WHAT MATTERED MORE?'), dict(k='split2', a='THE STOCKS HE PICKED', b='THE MONEY HE PICKED THEM WITH')],
   [dict(k='stamp', t='TELL ME BELOW', c='red', x=700, y=840, r=-2)]]),
 dict(bg=P, end=True, steps=[[dict(k='endcard')]]),
]
