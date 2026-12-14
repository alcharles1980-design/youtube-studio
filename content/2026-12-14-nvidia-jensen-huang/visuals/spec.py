# Picture plan for the BODY of "Jensen Huang's Three Bets: How NVIDIA Grew 31 Times" (script draft 4, 14 Dec 2026).
# The hook has its own page: hook_page.py. One entry per script paragraph after the hook, in order; step i appears with sentence i.
# Charts are drawn from research/data/edgar_NVDA.csv (NVIDIA's 10-Ks through SEC EDGAR, pulled 14 Dec 2026) with the engine's
# 'float' bar chart; the middle bars carry no number (only numbers in the script or ledger may be drawn), the ends carry theirs.
import csv, pathlib
HOOK_PARAGRAPHS = 5   # script paragraphs 0-4 are the hook (bar, 31x, NV1, quote, question): must equal the voice's hook count

_rows = list(csv.DictReader(open(pathlib.Path(__file__).resolve().parents[1] / 'research/data/edgar_NVDA.csv')))
def fy(label, year):
    """Billions of dollars for a fiscal year (the year the fiscal year ends in) from NVIDIA's filings via EDGAR."""
    return next(int(r['value']) / 1e9 for r in _rows if r['label'] == label and r['period_end'][:4] == str(year))
def bars(label, years, first, last, title, src, mx, note=None, **kw):
    items = [[f'FY{y}', round(fy(label, y), 3), first if i == 0 else last if i == len(years) - 1 else '', 0] for i, y in enumerate(years)]
    d = {'k': 'float', 'title': title, 'src': src, 'max': mx, 'items': items}
    if note: d['note'] = note
    d.update(kw); return d
YRS = [2017, 2019, 2021, 2023, 2025, 2026]
SRC = "Our chart from NVIDIA's 10-Ks (SEC EDGAR, pulled 14 Dec 2026)"
SALES = lambda **kw: bars('Revenue', YRS, '$6.9B', '$215.9B', "NVIDIA'S SALES BY FISCAL YEAR", SRC, 216, **kw)
PROFIT = lambda **kw: bars('Net income', YRS, '', '', "NVIDIA'S PROFIT BY FISCAL YEAR (SAME SCALE AS SALES)", SRC, 216, **kw)
P = 'paper'
SPEC = [
 # ---------------- Promise
 dict(bg='three_cards_v3', cam=(1.0, 1.1, 0, 0), steps=[       # P5
   [{'k': 'card', 'kick': 'BET ONE', 'big': 'GAMES', 'x': 60, 'y': 780}, {'k': 'src', 't': 'Sources: NVIDIA filings, releases and blog, 1999-2026; the 2012 AlexNet paper'}],
   [{'k': 'card', 'kick': 'BET TWO', 'big': 'CUDA', 'x': 700, 'y': 780}, {'k': 'stamp', 't': 'A WAY TO PROGRAM THE CHIP', 'c': 'ink', 'x': 560, 'y': 330, 'r': -3, 'frac': 0.55}],
   [{'k': 'card', 'kick': 'BET THREE', 'big': 'DATA CENTRES', 'x': 1180, 'y': 780}, {'k': 'stamp', 't': 'A BUILDING FULL OF COMPUTERS', 'c': 'red', 'x': 700, 'y': 200, 'r': -3, 'frac': 0.5}],
 ]),
 dict(bg=P, cam=(1.0, 1.08, 0, 0), steps=[                       # P6
   [{'k': 'card', 'kick': 'BET ONE', 'big': 'GAMES', 'x': 110, 'y': 230}, {'k': 'card', 'kick': 'BET TWO', 'big': 'CUDA', 'x': 700, 'y': 230, 'frac': 0.1},
    {'k': 'card', 'kick': 'BET THREE', 'big': 'DATA CENTRES', 'x': 1180, 'y': 230, 'frac': 0.2},
    {'k': 'tag', 'a': 'OUR SUMS', 'v': "FROM NVIDIA'S FILINGS", 'x': 330, 'y': 640, 'frac': 0.45}],
 ]),
 # ---------------- Chapter 1: Bet one, a chip for games
 dict(bg='diner_1993_v4', cam=(1.0, 1.12, 0, 0), chapter=(1, 'BET ONE, A CHIP FOR GAMES'), steps=[   # P7
   [{'k': 'kin', 't': 'A DENNY\'S BOOTH, 1993', 'frac': 0.15}, {'k': 'src', 't': 'Source: NVIDIA blog, 26 Sep 2023', 'frac': 0.15},
    {'k': 'tag', 'a': 'JENSEN', 'v': 'HUANG', 'x': 60, 'y': 790, 'frac': 0.5},
    {'k': 'tag', 'a': 'CHRIS', 'v': 'MALACHOWSKY', 'x': 640, 'y': 800, 'frac': 0.62, 'red': True},
    {'k': 'tag', 'a': 'CURTIS', 'v': 'PRIEM', 'x': 1380, 'y': 790, 'frac': 0.74}],
 ]),
 dict(bg='diner_exterior_house_v2', cam=(1.0, 1.15, -0.3, 0), steps=[                      # P8
   [{'k': 'blocks', 'items': ['JENSEN HUANG', 'CHRIS MALACHOWSKY', 'CURTIS PRIEM']}],
   [{'k': 'card', 'kick': 'HUANG', 'big': 'LIVED NEARBY, WITH HIS WIFE AND CHILDREN', 'x': 980, 'y': 120}, {'k': 'src', 't': 'Source: NVIDIA blog, 26 Sep 2023'}],
 ]),
 dict(bg='busboy_1978_v3', cam=(1.0, 1.15, 0.2, 0), steps=[                                  # P9
   [{'k': 'kin', 't': 'PORTLAND, AGE 15'}, {'k': 'name', 'n': 'Jensen Huang', 'r': 'First job, a Denny\'s busboy', 'x': 1130, 'frac': 0.45}, {'k': 'src', 't': 'Source: NVIDIA blog, 26 Sep 2023'}],
   [{'k': 'card', 'kick': 'JENSEN HUANG, NVIDIA BLOG, 26 SEP 2023', 'big': '"I WAS A DISHWASHER, I WAS A BUSBOY, I WAITED TABLES"', 'x': 60, 'y': 330}],
   [{'k': 'card', 'kick': 'AND, HE ADDED', 'big': '"NO ONE CAN CARRY MORE COFFEE CUPS THAN I CAN"', 'x': 60, 'y': 330}],
 ]),
 dict(bg='coffee_booth', cam=(1.05, 1.2, 0.2, 0), steps=[                                    # P10
   [{'k': 'kin', 't': 'THE PLACE SUITED THEM'}, {'k': 'src', 't': 'Source: NVIDIA blog, 26 Sep 2023'},
    {'k': 'quote', 'q': '"It had all the coffee you could drink and no one could chase you out"', 's': 'Jensen Huang, NVIDIA blog, 26 Sep 2023', 'frac': 0.4}],
 ]),
 dict(bg='amd_sun_offices_v2', cam=(1.0, 1.12, 0, 0), steps=[                                 # P11
   [{'k': 'card', 'kick': 'HUANG, AT AMD', 'big': 'MICROPROCESSORS', 'x': 60, 'y': 770}, {'k': 'src', 't': 'Source: NVIDIA IPO prospectus, 22 Jan 1999'},
    {'k': 'card', 'kick': 'THE OTHER TWO, AT SUN MICROSYSTEMS', 'big': 'GRAPHICS SYSTEMS', 'x': 1000, 'y': 770, 'frac': 0.5}],
   [{'k': 'kin', 't': 'HUANG, CEO FROM DAY ONE'}],
 ]),
 dict(bg='nv1_box_1995_v3', cam=(1.05, 1.2, -0.2, 0.1), steps=[                              # P12
   [{'k': 'card', 'kick': 'THE FIRST CHIP', 'big': 'NV1 · MAY 1995', 'x': 1050, 'y': 640}, {'k': 'src', 't': 'Source: NVIDIA IPO prospectus, 22 Jan 1999'}],
   [{'k': 'kin', 't': 'NVIDIA\'S OWN STANDARD'}, {'k': 'stamp', 't': 'THE GOAL: THE INDUSTRY\'S STANDARD', 'c': 'red', 'x': 110, 'y': 900, 'r': -3, 'frac': 0.6}],
 ]),
 dict(bg='standards_flag', cam=(1.0, 1.12, -0.2, 0), steps=[                                  # P13
   [{'k': 'card', 'kick': 'A STANDARD =', 'big': 'THE SOFTWARE INSTRUCTIONS GAMES ARE WRITTEN FOR', 'x': 110, 'y': 560},
    {'k': 'stamp', 't': 'OUR PLAIN WORDS', 'c': 'ink', 'x': 1080, 'y': 880, 'r': -3, 'frac': 0.55}, {'k': 'src', 't': 'Source: NVIDIA IPO prospectus, 22 Jan 1999'}],
 ]),
 dict(bg='standards_flag', cam=(1.0, 1.15, 0.3, 0), steps=[                                    # P14
   [{'k': 'kin', 't': 'IT DIDN\'T WORK OUT THAT WAY'}],
   [{'k': 'card', 'kick': 'MICROSOFT', 'big': 'DIRECT3D', 'x': 110, 'y': 400, 'frac': 0.3}, {'k': 'card', 'kick': 'SGI', 'big': 'OPENGL', 'x': 1000, 'y': 400, 'frac': 0.5},
    {'k': 'stamp', 't': 'NV1 SALES FELL AWAY', 'c': 'red', 'x': 560, 'y': 800, 'r': -3, 'frac': 0.75}, {'k': 'src', 't': 'Source: NVIDIA IPO prospectus, 22 Jan 1999'}],
 ]),
 dict(bg='contract_torn_v2', cam=(1.0, 1.12, 0, 0), steps=[                                    # P15
   [{'k': 'card', 'kick': 'AN EARLY CONTRACT', 'big': 'SEGA GAMES CONSOLE', 'x': 960, 'y': 700}, {'k': 'src', 't': 'Source: NVIDIA blog, 26 May 2023'}],
   [{'k': 'stamp', 't': 'CLOSE TO BANKRUPTCY', 'c': 'red', 'x': 100, 'y': 820, 'r': -4},
    {'k': 'card', 'kick': 'SEGA\'S LEADERS', 'big': 'HELPED IT AVOID IT', 'x': 960, 'y': 100, 'frac': 0.55}],
 ]),
 dict(bg='taipei_hall', cam=(1.0, 1.12, 0, 0), steps=[                                          # P16
   [{'k': 'kin', 't': 'TAIPEI, 2023'}, {'k': 'src', 't': 'Source: NVIDIA blog, 26 May 2023'},
    {'k': 'quote', 'q': '"Confronting our mistake and, with humility, asking for help saved NVIDIA"', 's': 'Jensen Huang, National Taiwan University speech, 2023', 'frac': 0.4}],
 ]),
 dict(bg='riva_desk', cam=(1.0, 1.15, 0.1, 0), steps=[                                          # P17
   [{'k': 'kin', 't': 'BACK TO THE STANDARD THAT BEAT IT'}],
   [{'k': 'card', 'kick': 'RIVA 128 · SHIPPING FROM AUGUST 1997', 'big': 'DESIGNED FOR DIRECT3D', 'x': 960, 'y': 470}, {'k': 'src', 't': 'Source: NVIDIA IPO prospectus, 22 Jan 1999'},
    {'k': 'stamp', 't': 'MICROSOFT\'S STANDARD', 'c': 'ink', 'x': 120, 'y': 820, 'r': -3, 'frac': 0.6}],
 ]),
 dict(bg='losses_office_v2', cam=(1.0, 1.1, 0, 0), steps=[                                      # P18
   [{'k': 'kin', 't': 'LOSSES FROM DAY ONE'}, {'k': 'stamp', 't': 'A LOSS EVERY YEAR, 1993 TO 1997', 'c': 'ink', 'x': 560, 'y': 400, 'r': -3, 'frac': 0.4},
    {'k': 'stamp', 't': 'LOSSES ENDED IN THE LAST MONTHS OF 1997', 'c': 'red', 'x': 330, 'y': 820, 'r': -2, 'frac': 0.75}, {'k': 'src', 't': 'Source: NVIDIA IPO prospectus, 22 Jan 1999'}],
 ]),
 dict(bg='two_buyers_dock', cam=(1.0, 1.12, 0.2, 0), steps=[                                      # P19
   [{'k': 'kin', 't': 'TWO BOARD MAKERS'}, {'k': 'bars', 'title': 'SHARE OF NVIDIA\'S 1997 SALES', 'items': [['STB', '63%', 63], ['DIAMOND', '31%', 31], ['THE REST', '6%', 6]], 'frac': 0.4},
    {'k': 'src', 't': 'Source: NVIDIA IPO prospectus, Risk Factors'}],
 ]),
 dict(bg='geforce_1999_v2', cam=(1.0, 1.12, 0.1, 0), steps=[                                      # P20
   [{'k': 'card', 'kick': 'FIRST DAY OF TRADING', 'big': 'NVDA · 22 JAN 1999', 'x': 980, 'y': 100}],
   [{'k': 'card', 'kick': 'AUGUST 1999 · NVIDIA\'S OWN WORDS', 'big': '"THE WORLD\'S FIRST GPU"', 'x': 980, 'y': 100}, {'k': 'src', 't': 'Source: NVIDIA 10-K, fiscal 2000'},
    {'k': 'stamp', 't': 'GPU = GRAPHICS PROCESSING UNIT', 'c': 'red', 'x': 130, 'y': 880, 'r': -3, 'frac': 0.6}],
 ]),
 dict(bg='xbox_handshake', cam=(1.0, 1.12, 0, 0), steps=[                                         # P21
   [{'k': 'kin', 't': 'WHOSE STANDARD HAD WON'}],
   [{'k': 'card', 'kick': '5 MARCH 2000 · MICROSOFT', 'big': '$200M IN ADVANCE', 'x': 980, 'y': 400, 'frac': 0.1}, {'k': 'src', 't': 'Source: NVIDIA 10-Ks, fiscal 2000 and fiscal 2003'},
    {'k': 'card', 'kick': 'AGAINST CHIP PURCHASES, AND FOR', 'big': 'A LICENCE TO NVIDIA\'S TECHNOLOGY', 'x': 980, 'y': 660, 'frac': 0.55}],
   [{'k': 'stamp', 't': 'THE XBOX GAMES CONSOLE', 'c': 'red', 'x': 100, 'y': 780, 'r': -4}],
 ]),
 dict(bg=P, cam=(1.0, 1.08, 0, 0), steps=[                                                         # P22 (chapter 1's last line)
   [{'k': 'float', 'show': 1, 'title': 'NVIDIA\'S SALES, FISCAL 1999 TO FISCAL 2003', 'src': 'Source: NVIDIA 10-Ks, fiscal 2000 and fiscal 2003; our sum', 'max': 1909,
     'items': [['FY1999', 158.237, '$158M', 0], ['FY2000', 374.505, '', 0], ['FY2001', 735.264, '', 0], ['FY2002', 1369.471, '', 0], ['FY2003', 1909.447, '$1.91B', 0]]},
    {'k': 'float', 'show': 5, 'from': 1, 'at': [0.0, 0.08, 0.16, 0.26], 'frac': 0.3, 'title': 'NVIDIA\'S SALES, FISCAL 1999 TO FISCAL 2003', 'src': 'Source: NVIDIA 10-Ks, fiscal 2000 and fiscal 2003; our sum', 'max': 1909,
     'items': [['FY1999', 158.237, '$158M', 0], ['FY2000', 374.505, '', 0], ['FY2001', 735.264, '', 0], ['FY2002', 1369.471, '', 0], ['FY2003', 1909.447, '$1.91B', 0]]},
    {'k': 'stamp', 't': 'ABOUT 12x', 'c': 'red', 'x': 160, 'y': 260, 'r': -4, 'big': True, 'frac': 0.62},
    {'k': 'stamp', 't': 'THE FIRST BET HAD PAID', 'c': 'ink', 'x': 160, 'y': 480, 'r': -2, 'frac': 0.82}],
 ]),
 # ---------------- Chapter 2: Bet two, a chip anyone could program
 dict(bg='chalkboard_sums_v5', cam=(1.0, 1.12, 0, 0), chapter=(2, 'BET TWO, A CHIP ANYONE COULD PROGRAM'), steps=[   # P23
   [{'k': 'kin', 't': 'WHAT MADE A GRAPHICS CHIP FAST', 'frac': 0.2}],
   [{'k': 'card', 'kick': 'ONE LONG SUM', 'big': 'STEP BY STEP', 'x': 60, 'y': 740, 'frac': 0.1}, {'k': 'card', 'kick': 'A GREAT MANY SMALL SUMS', 'big': 'AT THE SAME TIME', 'x': 1000, 'y': 740, 'frac': 0.5}],
 ]),
 dict(bg='parallel_grid', cam=(1.0, 1.15, 0, 0), steps=[                                              # P24
   [{'k': 'kin', 't': 'PARALLEL PROCESSING'}, {'k': 'src', 't': 'Source: NVIDIA 10-K, fiscal 2026'}],
   [{'k': 'card', 'kick': 'PLENTY OF JOBS BESIDES GAMES', 'big': 'CAN BE SPLIT UP THE SAME WAY', 'x': 960, 'y': 700}, {'k': 'stamp', 't': 'IF PROGRAMMERS CAN GET AT THE CHIP', 'c': 'red', 'x': 100, 'y': 860, 'r': -3, 'frac': 0.55}],
 ]),
 dict(bg='geforce8_box_v5', cam=(1.0, 1.12, -0.2, 0), steps=[                                          # P25
   [{'k': 'card', 'kick': 'NOVEMBER 2006', 'big': 'GEFORCE 8 + CUDA', 'x': 1000, 'y': 640}, {'k': 'src', 't': 'Sources: NVIDIA 10-K, fiscal 2007; NVIDIA 10-K, fiscal 2026'},
    {'k': 'card', 'kick': 'STILL ITS CEO', 'big': 'JENSEN HUANG', 'x': 60, 'y': 790, 'frac': 0.55}],
   [{'k': 'kin', 't': 'FOR THE FIRST TIME, PROGRAMS IN C'}, {'k': 'stamp', 't': 'FOR ITS GRAPHICS CHIPS', 'c': 'red', 'x': 1000, 'y': 400, 'r': -3, 'frac': 0.5}],
 ]),
 dict(bg='ledger_desk_v2', cam=(1.0, 1.12, -0.1, 0), steps=[                                            # P26
   [{'k': 'kin', 't': 'RESEARCH RAN AHEAD OF PROFIT'}],
   [{'k': 'card', 'kick': 'RESEARCH, FISCAL 2007-12', 'big': '$4.86B', 'x': 110, 'y': 330}, {'k': 'card', 'kick': 'PROFIT, FISCAL 2007-12', 'big': '$1.98B', 'x': 760, 'y': 330, 'frac': 0.5},
    {'k': 'src', 't': 'Source: NVIDIA 10-Ks, fiscal 2007 to 2012; our sum'}],
   [{'k': 'card', 'kick': 'DIVIDE ONE BY THE OTHER', 'big': '$4.86B ÷ $1.98B = 2.45', 'x': 110, 'y': 640}, {'k': 'stamp', 't': 'ABOUT $2.50 OF RESEARCH PER $1 OF PROFIT', 'c': 'red', 'x': 700, 'y': 880, 'r': -2, 'frac': 0.6}],
 ]),
 dict(bg='lab_budget_room', cam=(1.0, 1.1, 0, 0), steps=[                                              # P27
   [{'k': 'card', 'kick': 'SMALL PRINT', 'big': 'ALL RESEARCH, NOT CUDA ALONE', 'x': 110, 'y': 130}, {'k': 'src', 't': 'Source: NVIDIA 10-Ks, fiscal 2010 and fiscal 2012'},
    {'k': 'tag', 'a': 'FISCAL 2009', 'v': '−$30M', 'x': 900, 'y': 560, 'red': True, 'frac': 0.45}, {'k': 'tag', 'a': 'FISCAL 2010', 'v': '−$68M', 'x': 1300, 'y': 780, 'red': True, 'frac': 0.65}],
 ]),
 dict(bg='taipei_hall', cam=(1.1, 1.0, 0, 0), steps=[                                                    # P28
   [{'k': 'kin', 't': 'THE SAME TAIPEI SPEECH'}, {'k': 'src', 't': 'Source: NVIDIA blog, 26 May 2023'}],
   [{'k': 'quote', 'q': '"We suffered many years of poor performance."', 's': 'Jensen Huang, National Taiwan University speech, 2023'}],
   [{'k': 'quote', 'q': '"Our shareholders were skeptical of CUDA and preferred we improve profitability"', 's': 'Jensen Huang, National Taiwan University speech, 2023'}],
 ]),
 dict(bg='neural_net_photos_v2', cam=(1.0, 1.15, -0.2, 0), steps=[                                       # P29
   [{'k': 'kin', 't': 'UNIVERSITY OF TORONTO, 2012', 'frac': 0.05}, {'k': 'card', 'kick': 'A NEURAL NETWORK =', 'big': 'A PROGRAM THAT LEARNS FROM EXAMPLES', 'x': 980, 'y': 600, 'frac': 0.5},
    {'k': 'src', 't': 'Sources: Krizhevsky, Sutskever and Hinton, NIPS 2012; NVIDIA 10-K, fiscal 2026', 'frac': 0.5}],
 ]),
 dict(bg='researchers_2012_v2', cam=(1.0, 1.08, 0, 0), steps=[                                           # P30
   [{'k': 'tag', 'a': 'ALEX', 'v': 'KRIZHEVSKY', 'x': 20, 'y': 800, 'frac': 0.12}, {'k': 'tag', 'a': 'ILYA', 'v': 'SUTSKEVER', 'x': 640, 'y': 820, 'frac': 0.32, 'red': True},
    {'k': 'tag', 'a': 'GEOFFREY', 'v': 'HINTON', 'x': 1290, 'y': 800, 'frac': 0.52}, {'k': 'kin', 't': 'THEIR NETWORK: ALEXNET', 'frac': 0.8},
    {'k': 'src', 't': 'Sources: NIPS 2012 paper; NVIDIA 10-K, fiscal 2026', 'frac': 0.12}],
 ]),
 dict(bg='network_split_v2', cam=(1.0, 1.15, 0, 0), steps=[                                               # P31
   [{'k': 'card', 'kick': 'TRAINED ON', 'big': '2 NVIDIA GRAPHICS CARDS', 'x': 110, 'y': 130}, {'k': 'src', 't': 'Source: NIPS 2012 paper'},
    {'k': 'stamp', 't': 'TOO BIG FOR ONE CARD: SPLIT ACROSS BOTH', 'c': 'red', 'x': 130, 'y': 850, 'r': -2, 'frac': 0.5}],
 ]),
 dict(bg='code_screen_v3', cam=(1.0, 1.15, -0.2, 0), steps=[                                                 # P32
   [{'k': 'kin', 't': 'THEIR OWN TRAINING CODE'}, {'k': 'card', 'kick': 'PUBLISHED AS CUDA-CONVNET', 'big': 'CODE.GOOGLE.COM/P/CUDA-CONVNET', 'x': 900, 'y': 600, 'frac': 0.45},
    {'k': 'src', 't': 'Source: NIPS 2012 paper, footnote 1', 'frac': 0.45}],
 ]),
 dict(bg='toronto_lab_2012_v2', cam=(1.0, 1.1, 0, 0), steps=[                                                 # P33
   [{'k': 'kin', 't': 'WHAT THE PAPER SAID NEXT'}, {'k': 'quote', 'q': '"by waiting for faster GPUs and bigger datasets to become available"', 's': 'Krizhevsky, Sutskever and Hinton, NIPS 2012', 'frac': 0.35}],
 ]),
 dict(bg='imagenet_race', cam=(1.0, 1.12, 0.2, 0), steps=[                                                   # P34
   [{'k': 'kin', 't': 'ALEXNET WON IMAGENET'}],
   [{'k': 'bars', 'title': 'ERROR RATE, IMAGENET 2012 (LOWER IS BETTER)', 'items': [['ALEXNET', '15.3%', 58], ['NEXT BEST', '26.2%', 100]], 'frac': 0.35}, {'k': 'src', 't': 'Source: NIPS 2012 paper'}],
 ]),
 dict(bg='toronto_lab_2012_v2', cam=(1.0, 1.25, -0.3, 0.1), steps=[                                            # P35 (chapter 2's last line)
   [{'k': 'stamp', 't': 'TRAINED ON NVIDIA', 'c': 'red', 'x': 1050, 'y': 130, 'r': -4}, {'k': 'paper', 'journal': 'NVIDIA annual report (10-K), fiscal 2026', 'title': 'THE "BIG BANG" MOMENT OF AI', 'authors': 'NVIDIA\'s words for the 2012 win', 'frac': 0.3},
    {'k': 'src', 't': 'Source: NVIDIA 10-K, fiscal 2026', 'frac': 0.3}],
   [{'k': 'card', 'kick': 'CUDA, LAUNCHED IN 2006, OPENED UP THE CHIPS\' PARALLEL POWER', 'big': '"PAVING THE WAY FOR THE EMERGENCE OF MODERN AI"', 'x': 110, 'y': 560},
    {'k': 'stamp', 't': 'CUDA, 2006', 'c': 'ink', 'x': 1300, 'y': 880, 'r': -3, 'frac': 0.6}],
 ]),
 # ---------------- Chapter 3: Bet three, the data centre
 dict(bg='datacentre_small_slice_v3', cam=(1.0, 1.12, 0.2, 0), chapter=(3, 'BET THREE, THE DATA CENTRE'), steps=[   # P36
   [{'k': 'kin', 't': 'AT FIRST, IT BARELY SHOWED', 'frac': 0.25}],
   [{'k': 'pie', 'pct': 5, 'a': 'DATA CENTRES, FISCAL 2014', 'b': 'EVERYTHING ELSE', 'title': 'SHARE OF NVIDIA\'S SALES', 'big': 'ABOUT 5%', 'rest': '$199M OF $4.13B OF SALES', 'frac': 0.35},
    {'k': 'src', 't': 'Source: NVIDIA 10-K, fiscal 2016; our sum', 'frac': 0.35}],
 ]),
 dict(bg='dgx1_2016_v2', cam=(1.0, 1.12, 0.2, 0), steps=[                                                   # P37
   [{'k': 'card', 'kick': '5 APRIL 2016', 'big': 'THE DGX-1', 'x': 1000, 'y': 110}, {'k': 'src', 't': 'Source: NVIDIA newsroom, 5 Apr 2016'},
    {'k': 'card', 'kick': 'ON SALE IN THE US FROM JUNE 2016', 'big': '(FISCAL 2017)', 'x': 960, 'y': 660, 'frac': 0.55}],
   [{'k': 'quote', 'q': '"the world\'s first deep learning supercomputer"', 's': 'NVIDIA, 5 Apr 2016'}],
 ]),
 dict(bg='huang_2016_keynote', cam=(1.0, 1.1, -0.3, 0), steps=[                                              # P38
   [{'k': 'name', 'n': 'Jensen Huang', 'r': 'Co-founder and CEO, 2016'}, {'k': 'src', 't': 'Source: NVIDIA newsroom, 5 Apr 2016'},
    {'k': 'quote', 'q': '"Artificial intelligence is the most far-reaching technological advancement in our lifetime"', 's': 'Jensen Huang, NVIDIA, 5 Apr 2016', 'frac': 0.3}],
 ]),
 dict(bg='mellanox_cables_v2', cam=(1.0, 1.15, 0.2, 0), steps=[                                              # P39
   [{'k': 'kin', 't': 'MELLANOX · 11 MARCH 2019'}, {'k': 'stamp', 't': 'AGREEMENT SIGNED 10 MARCH', 'c': 'red', 'x': 130, 'y': 820, 'r': -3, 'frac': 0.5},
    {'k': 'src', 't': 'Source: NVIDIA release and 8-K, March 2019'}],
   [{'k': 'card', 'kick': 'MELLANOX MADE', 'big': 'THE NETWORKING THAT LINKS COMPUTERS IN A DATA CENTRE', 'x': 960, 'y': 330}],
 ]),
 dict(bg='cash_pile', cam=(1.0, 1.12, -0.2, 0), steps=[                                                    # P40
   [{'k': 'card', 'kick': 'CASH AND SECURITIES, 27 JAN 2019', 'big': '$7.42B', 'x': 110, 'y': 110}, {'k': 'card', 'kick': 'THE PRICE', 'big': 'ABOUT $6.9B', 'x': 110, 'y': 390, 'frac': 0.35},
    {'k': 'stamp', 't': '93% OF IT', 'c': 'red', 'x': 960, 'y': 220, 'r': -4, 'big': True, 'frac': 0.65}, {'k': 'src', 't': 'Sources: NVIDIA 10-K, fiscal 2019; Mellanox release; our sum'}],
   [{'k': 'card', 'kick': 'THE PRICE WAS ALSO', 'big': '59% OF A YEAR\'S SALES', 'x': 110, 'y': 700}, {'k': 'tag', 'a': 'THE YEAR OF THE DEAL', 'v': 'SALES FELL 7%', 'x': 960, 'y': 700, 'red': True, 'frac': 0.3},
    {'k': 'note', 't': 'SALES FELL 7% IN FISCAL 2020, THE YEAR OF THE DEAL', 'frac': 0.3}],
 ]),
 dict(bg='racks_cables', cam=(1.0, 1.12, 0, 0), steps=[                                                    # P41
   [{'k': 'kin', 't': 'HUANG\'S REASON'}],
   [{'k': 'quote', 'q': '"fueling skyrocketing demand on the world\'s datacenters"', 's': 'Jensen Huang, NVIDIA release, 11 Mar 2019'}, {'k': 'tag', 'a': 'COMPLETED 27 APR 2020', 'v': '$7.13B', 'x': 1100, 'y': 740, 'frac': 0.5},
    {'k': 'src', 't': 'Source: NVIDIA release, 11 Mar 2019', 'frac': 0.5}],
 ]),
 dict(bg='datahall_nodes_v2', cam=(1.0, 1.12, 0, 0), steps=[                                                 # P42
   [{'k': 'kin', 't': 'MEETING THAT DEMAND'}, {'k': 'quote', 'q': '"connect vast numbers of fast computing nodes over intelligent networking fabrics"', 's': 'Jensen Huang, NVIDIA release, 11 Mar 2019', 'frac': 0.3}, {'k': 'src', 't': 'Source: NVIDIA release, 11 Mar 2019', 'frac': 0.3}],
   [{'k': 'card', 'kick': 'NODES =', 'big': 'COMPUTERS', 'x': 110, 'y': 700}, {'k': 'card', 'kick': 'FABRICS =', 'big': 'NETWORKS', 'x': 900, 'y': 700, 'frac': 0.4}, {'k': 'stamp', 't': 'OUR PLAIN WORDS', 'c': 'ink', 'x': 1350, 'y': 880, 'r': -3, 'frac': 0.7}],
 ]),
 dict(bg='network_split_v2', cam=(1.2, 1.0, 0.2, 0), steps=[                                                  # P43
   [{'k': 'tag', 'a': 'BACK IN', 'v': '2012', 'x': 110, 'y': 130}, {'k': 'stamp', 't': 'TOO BIG FOR ONE CARD', 'c': 'red', 'x': 130, 'y': 820, 'r': -3, 'frac': 0.35},
    {'k': 'card', 'kick': 'ITS MAKERS', 'big': 'SPLIT IT ACROSS TWO', 'x': 1000, 'y': 130, 'frac': 0.7}, {'k': 'src', 't': 'Source: NIPS 2012 paper', 'frac': 0.35}],
 ]),
 dict(bg='arm_boardroom', cam=(1.0, 1.12, 0, 0), steps=[                                                     # P44
   [{'k': 'kin', 't': 'A FAR BIGGER DEAL THAN MELLANOX'}],
   [{'k': 'card', 'kick': 'ARM, FROM SOFTBANK · 13 SEP 2020', 'big': 'VALUED AT $40 BILLION', 'x': 560, 'y': 700}, {'k': 'src', 't': 'Source: NVIDIA and SoftBank release and NVIDIA 8-K, Sep 2020'},
    {'k': 'tag', 'a': 'CASH AT SIGNING', 'v': '$2B', 'x': 1450, 'y': 680, 'red': True, 'frac': 0.55}],
 ]),
 dict(bg='arm_cancelled_v2', cam=(1.0, 1.15, -0.2, 0), steps=[                                                # P45
   [{'k': 'stamp', 't': 'TERMINATED · 8 FEB 2022', 'c': 'red', 'x': 860, 'y': 130, 'r': -3}, {'k': 'quote', 'q': '"because of significant regulatory challenges"', 's': 'NVIDIA and SoftBank, 8 Feb 2022 (NVIDIA 8-K)', 'frac': 0.5}],
   [{'k': 'card', 'kick': 'SOFTBANK KEEPS', 'big': '$1.25B PREPAID', 'x': 110, 'y': 640}, {'k': 'card', 'kick': 'NVIDIA KEEPS', 'big': 'ITS 20-YEAR ARM LICENCE', 'x': 800, 'y': 640, 'frac': 0.45},
    {'k': 'note', 't': 'OF THE $2B PAID AT SIGNING'}, {'k': 'src', 't': 'Source: NVIDIA 8-K, 8 Feb 2022'}],
 ]),
 dict(bg='retailer_counter_v2', cam=(1.0, 1.12, 0, 0), steps=[                                                  # P46
   [{'k': 'card', 'kick': 'COST OF THE ENDED ARM DEAL, FISCAL 2023', 'big': '$1.35B', 'x': 110, 'y': 110}, {'k': 'src', 't': 'Source: NVIDIA 10-K, fiscal 2023'}],
   [{'k': 'card', 'kick': 'THE OLD BUSINESS', 'big': 'GAMING SALES −27%', 'x': 1000, 'y': 110}],
   [{'k': 'card', 'kick': 'TOO MUCH STOCK: INVENTORY CHARGES', 'big': '$2.17B', 'x': 110, 'y': 400}],
   [{'k': 'stamp', 't': 'GROSS MARGIN 64.9% TO 56.9%', 'c': 'red', 'x': 560, 'y': 870, 'r': -2}],
 ]),
 dict(bg='profit_halves_v2', cam=(1.0, 1.1, 0, 0), steps=[                                                       # P47
   [{'k': 'card', 'kick': 'FISCAL 2022 TO FISCAL 2023', 'big': '$9.75B TO $4.37B', 'x': 60, 'y': 100}, {'k': 'stamp', 't': 'PROFIT DOWN 55%', 'c': 'red', 'x': 1080, 'y': 870, 'r': -3, 'frac': 0.5},
    {'k': 'src', 't': 'Source: NVIDIA 10-K, fiscal 2023'}],
 ]),
 dict(bg='bars_cross', cam=(1.0, 1.15, 0.2, 0), steps=[                                                          # P48 (chapter 3's last line)
   [{'k': 'kin', 't': 'FISCAL 2023'}, {'k': 'card', 'kick': 'FOR THE FIRST TIME', 'big': 'DATA CENTRES OUTSOLD GAMING', 'x': 110, 'y': 400, 'frac': 0.35},
    {'k': 'stamp', 't': 'MARKET FIGURES GO BACK TO FISCAL 2014', 'c': 'red', 'x': 330, 'y': 840, 'r': -2, 'frac': 0.7}, {'k': 'src', 't': 'Source: NVIDIA 10-Ks, fiscal 2016 to 2023; our check', 'frac': 0.35}],
 ]),
 # ---------------- Chapter 4: The quarter it paid
 dict(bg='filing_on_desk_v2', cam=(1.0, 1.12, -0.2, 0), chapter=(4, 'THE QUARTER IT PAID'), steps=[            # P49
   [{'k': 'paper', 'journal': 'NVIDIA results release · 22 Feb 2023', 'title': '$6.05B, DOWN 21%', 'authors': 'Sales for the last three months of fiscal 2023, against a year earlier', 'frac': 0.15},
    {'k': 'src', 't': 'Source: NVIDIA results release, 22 Feb 2023', 'frac': 0.15}, {'k': 'stamp', 't': 'DOWN ON A YEAR EARLIER', 'c': 'red', 'x': 900, 'y': 780, 'r': -3, 'frac': 0.6}],
 ]),
 dict(bg='earnings_night_v2', cam=(1.0, 1.1, 0.2, 0), steps=[                                                      # P50
   [{'k': 'name', 'n': 'Jensen Huang', 'r': 'Co-founder and CEO', 'x': 1150}, {'k': 'card', 'kick': 'SAME RELEASE', 'big': '"AI IS AT AN INFLECTION POINT"', 'x': 110, 'y': 330},
    {'k': 'src', 't': 'Source: NVIDIA results release, 22 Feb 2023'}, {'k': 'card', 'kick': 'OUR PLAIN WORDS', 'big': 'INFLECTION POINT = A TURNING POINT', 'x': 110, 'y': 650, 'frac': 0.55}],
 ]),
 dict(bg='h100_chip_v2', cam=(1.0, 1.12, -0.2, 0), steps=[                                                         # P51
   [{'k': 'card', 'kick': 'HE POINTED TO', 'big': 'GENERATIVE AI', 'x': 1000, 'y': 330}, {'k': 'card', 'kick': 'AND', 'big': 'LARGE LANGUAGE MODELS', 'x': 1000, 'y': 570, 'frac': 0.35},
    {'k': 'stamp', 't': 'AI SUPERCOMPUTER: FULL PRODUCTION', 'c': 'red', 'x': 560, 'y': 880, 'r': -3, 'frac': 0.65}, {'k': 'src', 't': 'Sources: NVIDIA results release, 22 Feb 2023; NVIDIA 10-K, fiscal 2023'}],
   [{'k': 'kin', 't': 'THE H100: THE NEW FLAGSHIP CHIP'}],
 ]),
 dict(bg='two_transitions', cam=(1.0, 1.12, 0, 0), steps=[                                                           # P52
   [{'k': 'kin', 't': 'THE COMPUTER INDUSTRY, 24 MAY 2023'}, {'k': 'quote', 'q': '"two simultaneous transitions"', 's': 'Jensen Huang, NVIDIA release, 24 May 2023', 'frac': 0.3},
    {'k': 'card', 'kick': 'TRANSITION ONE', 'big': 'ACCELERATED COMPUTING', 'x': 110, 'y': 680, 'frac': 0.55}, {'k': 'card', 'kick': 'TRANSITION TWO', 'big': 'GENERATIVE AI', 'x': 1050, 'y': 680, 'frac': 0.75},
    {'k': 'src', 't': 'Source: NVIDIA release, 24 May 2023', 'frac': 0.3}],
 ]),
 dict(bg='forecast_bar', cam=(1.0, 1.12, 0, 0), steps=[                                                               # P53
   [{'k': 'card', 'kick': 'JUST REPORTED', 'big': '$7.19B', 'x': 60, 'y': 120}, {'k': 'card', 'kick': 'FORECAST FOR THE NEXT QUARTER', 'big': '$11.00B', 'x': 1000, 'y': 120, 'frac': 0.35},
    {'k': 'tag', 'a': 'HALF AS MUCH AGAIN (OUR SUM)', 'v': '1.53x', 'x': 60, 'y': 760, 'red': True, 'frac': 0.7}, {'k': 'src', 't': 'Source: NVIDIA release, 24 May 2023; our sum'}],
 ]),
 dict(bg='forecast_bar', cam=(1.0, 1.3, 0.1, -0.3), steps=[                                                           # P54
   [{'k': 'card', 'kick': '23 AUG 2023 · THE REAL FIGURE', 'big': '$13.51B', 'x': 60, 'y': 120}, {'k': 'src', 't': 'Source: NVIDIA release, 23 Aug 2023; our sums'},
    {'k': 'stamp', 't': 'PAST THE FORECAST LINE', 'c': 'red', 'x': 1000, 'y': 800, 'r': -3, 'frac': 0.55}],
   [{'k': 'tag', 'a': 'THE QUARTER BEFORE', 'v': '1.88x', 'x': 60, 'y': 520}, {'k': 'tag', 'a': 'ABOVE THE FORECAST', 'v': '23%', 'x': 1150, 'y': 420, 'red': True, 'frac': 0.5}],
 ]),
 dict(bg='genai_crowd_v2', cam=(1.0, 1.12, 0, 0), steps=[                                                                # P55
   [{'k': 'quote', 'q': '"The race is on to adopt generative AI"', 's': 'Jensen Huang, NVIDIA release, 23 Aug 2023'}, {'k': 'stamp', 't': 'GENERATIVE AI', 'c': 'red', 'x': 1150, 'y': 130, 'r': -4, 'frac': 0.55},
    {'k': 'src', 't': 'Source: NVIDIA release, 23 Aug 2023'}],
 ]),
 dict(bg='timeline_road_v2', cam=(1.0, 1.1, 0, 0), steps=[                                                                # P56
   [{'k': 'kin', 't': 'AN OVERNIGHT SUCCESS?'}, {'k': 'tag', 'a': '2006', 'v': 'CUDA', 'x': 40, 'y': 790, 'frac': 0.3}, {'k': 'tag', 'a': '2016', 'v': 'DGX-1', 'x': 420, 'y': 790, 'frac': 0.45, 'red': True},
    {'k': 'tag', 'a': '2019', 'v': 'MELLANOX', 'x': 800, 'y': 790, 'frac': 0.6}, {'k': 'tag', 'a': '2023', 'v': 'THE QUARTER', 'x': 1280, 'y': 790, 'frac': 0.75, 'red': True},
    {'k': 'kin', 't': '$7.19B TO $18.12B IN TWO QUARTERS', 'frac': 0.88}, {'k': 'src', 't': 'Source: NVIDIA releases; our sum', 'frac': 0.88}],
 ]),
 dict(bg='chalkboard_sums_v5', cam=(1.0, 1.1, 0.3, 0), steps=[                                                              # P57
   [{'k': 'kin', 't': 'TRAINING AN AI'}, {'k': 'card', 'kick': 'THE SAME WORK AS GRAPHICS', 'big': 'MANY SUMS AT ONCE', 'x': 960, 'y': 700, 'frac': 0.5}, {'k': 'src', 't': 'Source: NVIDIA 10-K, fiscal 2026', 'frac': 0.5}],
 ]),
 dict(bg='cloud_buildings_v2', cam=(1.0, 1.12, 0, 0), steps=[                                                                # P58 (chapter 4's last line)
   [{'k': 'kin', 't': 'THE BIGGEST BUYERS: CLOUD PROVIDERS', 'frac': 0.05},
    {'k': 'pie', 'pct': 55, 'a': 'OF DATA-CENTRE SALES, LAST QUARTER OF FISCAL 2024', 'b': 'EVERYONE ELSE', 'title': ' ', 'big': 'MORE THAN HALF', 'rest': 'SLICE DRAWN FOR ILLUSTRATION', 'frac': 0.35},
    {'k': 'stamp', 't': 'THEY USE IT AND RENT IT OUT', 'c': 'red', 'x': 960, 'y': 860, 'r': -2, 'frac': 0.72}, {'k': 'src', 't': 'Source: NVIDIA 10-K, fiscal 2024', 'frac': 0.35}],
 ]),
 # ---------------- Chapter 5: Where the money goes
 dict(bg='fork_road', cam=(1.0, 1.12, 0, 0), chapter=(5, 'WHERE THE MONEY GOES'), steps=[                                        # P59
   [{'k': 'stamp', 't': 'WHERE IT GOES', 'c': 'ink', 'x': 330, 'y': 330, 'r': -3, 'frac': 0.2}, {'k': 'stamp', 't': 'WHO IT COMES FROM', 'c': 'red', 'x': 1130, 'y': 300, 'r': 3, 'frac': 0.4},
    {'k': 'face', 'f': 'thinking', 'frac': 0.55}],
 ]),
 dict(bg=P, cam=(1.0, 1.08, 0, 0), steps=[                                                                                            # P60
   [SALES(note='', show=1), SALES(show=6, **{'from': 1, 'at': [0.0, 0.1, 0.2, 0.3, 0.45], 'frac': 0.3})],
   [{'k': 'card', 'kick': 'THE 31x IN OUR TITLE', 'big': '$215.938B ÷ $6.910B = 31.25', 'x': 110, 'y': 220}, {'k': 'stamp', 't': 'ABOUT 47% A YEAR', 'c': 'red', 'x': 160, 'y': 560, 'r': -3, 'frac': 0.5}],
 ]),
 dict(bg=P, cam=(1.0, 1.08, 0, 0), steps=[                                                                                            # P61
   [PROFIT(show=6, **{'from': 0, 'at': [0.0, 0.1, 0.2, 0.3, 0.4, 0.5]}), {'k': 'card', 'kick': 'FISCAL 2026', 'big': '56¢ OF EVERY $1 OF SALES KEPT AS PROFIT', 'x': 110, 'y': 220, 'frac': 0.4},
    {'k': 'stamp', 't': '24¢ IN FISCAL 2017', 'c': 'red', 'x': 160, 'y': 640, 'r': -3, 'frac': 0.75}],
 ]),
 dict(bg=P, cam=(1.0, 1.08, 0, 0), steps=[                                                                                            # P62
   [{'k': 'kin', 't': 'TWO THINGS HELPED'}],
   [{'k': 'bars', 'title': 'GROSS MARGIN: WHAT IT KEEPS AFTER THE COST OF MAKING ITS CHIPS', 'items': [['FY2017', '58.8%', 58.8], ['FY2026', '71.1%', 71.1]]}, {'k': 'src', 't': 'Source: NVIDIA 10-Ks; our sum'}],
   [{'k': 'bars', 'title': 'RESEARCH BILL AS A SHARE OF SALES', 'items': [['FY2017', '21.2%', 21.2], ['FY2026', '8.6%', 8.6]]}, {'k': 'stamp', 't': 'GROWN MORE SLOWLY THAN SALES', 'c': 'red', 'x': 560, 'y': 840, 'r': -2, 'frac': 0.5}],
 ]),
 dict(bg=P, cam=(1.0, 1.08, 0, 0), steps=[                                                                                            # P63
   [{'k': 'float', 'show': 6, 'from': 0, 'at': [0.0, 0.08, 0.16, 0.24, 0.32, 0.42], 'title': 'DATA-CENTRE SHARE OF NVIDIA\'S SALES, BY FISCAL YEAR', 'src': SRC, 'max': 100,
     'items': [['FY2017', 12, '12%', 0], ['FY2019', 25.0, '', 0], ['FY2021', 40.2, '', 0], ['FY2023', 55.6, '', 0], ['FY2025', 88.3, '', 0], ['FY2026', 89.7, '90%', 0]]},
    {'k': 'card', 'kick': 'A SEPARATE DATED BAR, NOT ON THE LINE', 'big': '93% IN THE QUARTER TO 25 OCT 2026', 'x': 110, 'y': 220, 'frac': 0.62}, {'k': 'note', 't': 'ON NVIDIA\'S NEW GROUPING OF ITS SALES', 'frac': 0.62}],
 ]),
 dict(bg='buyback_vault', cam=(1.0, 1.12, -0.2, 0), steps=[                                                                           # P64
   [{'k': 'stamp', 't': 'BUYBACK', 'c': 'red', 'x': 1150, 'y': 130, 'r': -4, 'big': True}],
   [{'k': 'card', 'kick': 'A BUYBACK IS', 'big': 'A COMPANY BUYING ITS OWN SHARES BACK FROM INVESTORS', 'x': 960, 'y': 330}],
 ]),
 dict(bg='coin_stacks_v3', cam=(1.0, 1.12, -0.2, 0), steps=[                                                                           # P65
   [{'k': 'card', 'kick': 'BUYBACKS, FISCAL 2017 TO 2026', 'big': '$96.6B', 'x': 560, 'y': 110}, {'k': 'src', 't': 'Source: NVIDIA 10-Ks; our sum'},
    {'k': 'card', 'kick': 'RESEARCH, SAME YEARS', 'big': '$65.1B', 'x': 560, 'y': 400, 'frac': 0.6}],
 ]),
 dict(bg='coin_stacks_v3', cam=(1.1, 1.0, -0.2, 0), steps=[                                                                             # P66 (chapter 5's last line)
   [{'k': 'card', 'kick': 'FY2007-12 · THE CUDA YEARS', 'big': 'RESEARCH $4.86B = 2.45x PROFIT $1.98B', 'x': 560, 'y': 110}, {'k': 'src', 't': 'Source: NVIDIA 10-Ks; our sums'}],
   [{'k': 'stamp', 't': 'SHAREHOLDERS WERE SKEPTICAL', 'c': 'ink', 'x': 110, 'y': 900, 'r': -3}],
   [{'k': 'card', 'kick': 'FY2017-26 · THE PAYBACK YEARS', 'big': 'BUYBACKS $96.6B = 1.48x RESEARCH $65.1B', 'x': 560, 'y': 400}, {'k': 'stamp', 't': 'MORE THAN IT SPENT ON RESEARCH', 'c': 'red', 'x': 760, 'y': 710, 'r': -3, 'frac': 0.6}],
 ]),
 # ---------------- Chapter 6: Who the money comes from
 dict(bg='two_trucks_small_crowd', cam=(1.0, 1.12, 0, 0), chapter=(6, 'WHO THE MONEY COMES FROM'), steps=[                              # P67
   [{'k': 'kin', 't': 'STILL A FEW BIG BUYERS', 'frac': 0.2}, {'k': 'stamp', 't': 'BUT FAR FEWER THAN IN 1997', 'c': 'red', 'x': 900, 'y': 800, 'r': -3, 'frac': 0.6}],
   [{'k': 'bars', 'title': 'SHARE OF NVIDIA\'S SALES, 1997: TWO BOARD MAKERS', 'items': [['STB', '63%', 63], ['DIAMOND', '31%', 31]]}, {'k': 'src', 't': 'Source: NVIDIA IPO prospectus, 22 Jan 1999'}],
   [{'k': 'bars', 'title': 'SHARE OF SALES: 1997 AND FISCAL 2026', 'items': [['1997 · STB', '63%', 63], ['1997 · DIAMOND', '31%', 31], ['FY2026 · ONE', '22%', 22], ['FY2026 · ANOTHER', '14%', 14]]},
    {'k': 'note', 't': 'THE COMPARISON IS OURS'}, {'k': 'src', 't': 'Sources: IPO prospectus; NVIDIA 10-K, fiscal 2026'}],
 ]),
 dict(bg='direct_customer', cam=(1.0, 1.12, 0.2, 0), steps=[                                                                              # P68
   [{'k': 'card', 'kick': 'A DIRECT CUSTOMER =', 'big': 'ANYONE BUYING STRAIGHT FROM NVIDIA, INCLUDING MANUFACTURERS THAT BUILD FOR OTHERS', 'x': 110, 'y': 120}, {'k': 'src', 't': 'Source: NVIDIA 10-K, fiscal 2026'},
    {'k': 'stamp', 't': 'THE REPORT ALONE CAN\'T SAY WHO', 'c': 'ink', 'x': 110, 'y': 900, 'r': -2, 'frac': 0.28}, {'k': 'tag', 'a': 'NOT NAMED IN THE FILING', 'v': '?', 'x': 900, 'y': 640, 'frac': 0.5}, {'k': 'tag', 'a': 'NOT NAMED IN THE FILING', 'v': '?', 'x': 1250, 'y': 800, 'red': True, 'frac': 0.7}],
 ]),
 dict(bg='rival_chip_teams_v2', cam=(1.0, 1.1, 0, 0), steps=[                                                                               # P69
   [{'k': 'tag', 'a': 'IN-HOUSE CHIP TEAM', 'v': 'ALPHABET', 'x': 60, 'y': 700, 'frac': 0.15}, {'k': 'tag', 'a': 'IN-HOUSE CHIP TEAM', 'v': 'AMAZON', 'x': 680, 'y': 720, 'frac': 0.35, 'red': True},
    {'k': 'tag', 'a': 'IN-HOUSE CHIP TEAM', 'v': 'MICROSOFT', 'x': 1280, 'y': 700, 'frac': 0.55}, {'k': 'stamp', 't': 'AND OTHERS', 'c': 'red', 'x': 760, 'y': 130, 'r': -3, 'frac': 0.78},
    {'k': 'src', 't': 'Source: NVIDIA 10-K, fiscal 2026'}],
 ]),
 dict(bg='export_map_v2', cam=(1.0, 1.12, -0.2, 0), steps=[                                                                                  # P70
   [{'k': 'kin', 't': 'THEN THERE\'S TRADE'}],
   [{'k': 'card', 'kick': 'THREE YEARS OF', 'big': 'SHIFTING, EXPANDING EXPORT RULES', 'x': 960, 'y': 120, 'frac': 0.15}, {'k': 'stamp', 't': 'THEY LIMIT WHO IT CAN SERVE OUTSIDE THE US', 'c': 'red', 'x': 100, 'y': 870, 'r': -2, 'frac': 0.55},
    {'k': 'src', 't': 'Source: NVIDIA 10-K, fiscal 2026'}],
 ]),
 dict(bg='customs_dock', cam=(1.0, 1.12, 0.2, 0), steps=[                                                                                     # P71 (chapter 6's last line)
   [{'k': 'kin', 't': 'ALREADY HARMED ITS POSITION'}, {'k': 'src', 't': 'Source: NVIDIA 10-K, fiscal 2026, Item 1A'}],
   [{'k': 'card', 'kick': 'OVER THE LONG TERM', 'big': 'THE HARM WILL GROW IN SEVERAL CASES', 'x': 110, 'y': 640}, {'k': 'stamp', 't': 'IN ITS OWN WORDS', 'c': 'ink', 'x': 1300, 'y': 160, 'r': -3, 'frac': 0.12}, {'k': 'stamp', 't': 'IF BUYERS TURN TO COMPETITORS', 'c': 'red', 'x': 960, 'y': 880, 'r': -2, 'frac': 0.35},
    {'k': 'quote', 'q': '"if customers develop their own internal solution"', 's': 'NVIDIA 10-K, fiscal 2026, Item 1A', 'frac': 0.65}],
 ]),
 # ---------------- Chapter 7: November 2026, a dated report
 dict(bg='huang_nov_2026_v2', cam=(1.0, 1.1, -0.2, 0), chapter=(7, 'NOVEMBER 2026, A DATED REPORT'), steps=[                                         # P72
   [{'k': 'kin', 't': 'NOVEMBER 2026', 'frac': 0.2}, {'k': 'name', 'n': 'Jensen Huang', 'r': 'Co-founder and CEO', 'x': 60, 'frac': 0.2}, {'k': 'stamp', 't': 'STEPPED DOWN, THEN CAME BACK', 'c': 'ink', 'x': 900, 'y': 800, 'r': -2, 'frac': 0.6}],
 ]),
 dict(bg='boardroom_neutral_v2', cam=(1.0, 1.1, 0, 0), steps=[                                                                                        # P73
   [{'k': 'card', 'kick': '8 NOV 2026', 'big': 'BOARD INVESTIGATION BEGINS', 'x': 960, 'y': 110}, {'k': 'src', 't': 'Source: NVIDIA 10-Q, signed 9 Dec 2026'}],
   [{'k': 'card', 'kick': 'IN PLAIN WORDS', 'big': '10-Q = QUARTERLY REPORT TO THE SEC', 'x': 960, 'y': 390}],
   [{'k': 'paper', 'journal': 'NVIDIA 10-Q · quarter to 25 Oct 2026', 'title': 'A RELATIONSHIP WITH A FORMER EXECUTIVE OF A CUSTOMER', 'authors': 'The customer\'s name is blanked here', 'frac': 0.05},
    {'k': 'stamp', 't': 'BROKE U.S. LAW OR NVIDIA\'S OWN POLICIES?', 'c': 'red', 'x': 560, 'y': 880, 'r': -2, 'frac': 0.6}],
 ]),
 dict(bg='interim_desk_v2', cam=(1.0, 1.1, 0.2, 0), steps=[                                                                                                 # P74
   [{'k': 'card', 'kick': '11 NOV 2026', 'big': 'RESIGNATION ACCEPTED', 'x': 110, 'y': 330}, {'k': 'name', 'n': 'Colette Kress', 'r': 'Finance chief, interim CEO', 'x': 1150, 'frac': 0.4},
    {'k': 'note', 't': 'NVIDIA release dated 12 Nov 2026', 'frac': 0.4}, {'k': 'stamp', 't': 'INTERIM CEO', 'c': 'red', 'x': 1100, 'y': 200, 'r': -3, 'frac': 0.75}, {'k': 'src', 't': 'Sources: NVIDIA 10-Q; NVIDIA release, 12 Nov 2026'}],
 ]),
 dict(bg='board_vote', cam=(1.0, 1.1, 0, 0), steps=[                                                                                                          # P75
   [{'k': 'card', 'kick': '22 NOV 2026', 'big': 'REINSTATED', 'x': 110, 'y': 130}, {'k': 'stamp', 't': 'BOARD VOTE UNANIMOUS', 'c': 'red', 'x': 1000, 'y': 860, 'r': -3, 'frac': 0.5},
    {'k': 'src', 't': 'Sources: NVIDIA 10-Q; NVIDIA release, 23 Nov 2026'}],
 ]),
 dict(bg=P, cam=(1.0, 1.08, 0, 0), steps=[                                                                                                                     # P76
   [{'k': 'card', 'kick': '9 DEC 2026', 'big': '10-Q SIGNED', 'x': 110, 'y': 220}, {'k': 'stamp', 't': 'WEAKNESSES IN FINANCIAL CONTROLS', 'c': 'red', 'x': 400, 'y': 640, 'r': -2, 'frac': 0.45}],
   [SALES(show=6, **{'from': 0, 'at': [0, 0, 0, 0, 0, 0]}), {'k': 'stamp', 't': 'PAST FIGURES UNCHANGED', 'c': 'red', 'x': 110, 'y': 470, 'r': -3, 'frac': 0.2},
    {'k': 'note', 't': 'The 10-Q says they did not change any past figures', 'frac': 0.5}],
 ]),
 dict(bg='status_tags_desk_v2', cam=(1.0, 1.1, 0, 0), steps=[                                                                                                       # P77 (chapter 7's last line)
   [{'k': 'card', 'kick': 'STATUS', 'big': 'NOT FINISHED', 'x': 960, 'y': 110}, {'k': 'src', 't': 'Sources: NVIDIA release, 23 Nov 2026; NVIDIA 10-Q'}],
   [{'k': 'card', 'kick': 'STATUS', 'big': 'GOVERNMENT BODIES ALSO INVESTIGATING', 'x': 960, 'y': 330}, {'k': 'card', 'kick': 'STATUS', 'big': 'LAWSUITS = CLAIMS, NOT FINDINGS', 'x': 110, 'y': 640, 'frac': 0.6}],
 ]),
 # ---------------- Payoff
 dict(bg='three_cards_v3', cam=(1.0, 1.1, 0, 0), chapter=(0, 'THE PAYOFF'), steps=[                                                                                     # P78
   [{'k': 'kin', 't': 'THE THREE BETS ARE IN THE FILINGS', 'frac': 0.2}],
   [{'k': 'card', 'kick': 'THREE TIMES', 'big': 'PAID FIRST, BEFORE THE BUYER ARRIVED', 'x': 110, 'y': 700}],
   [{'k': 'stamp', 't': 'SALES BEAT ITS OWN FORECAST', 'c': 'ink', 'x': 100, 'y': 330, 'r': -3}, {'k': 'stamp', 't': '31x IN NINE YEARS', 'c': 'red', 'x': 900, 'y': 860, 'r': -3, 'big': True, 'frac': 0.6}],
 ]),
 dict(bg='nine_months_v3', cam=(1.0, 1.1, 0, 0), steps=[                                                                                                                      # P79
   [{'k': 'card', 'kick': 'NINE MONTHS TO 25 OCT 2026', 'big': '$293.7B', 'x': 110, 'y': 110}, {'k': 'card', 'kick': 'ALL OF FISCAL 2026', 'big': '$215.9B', 'x': 110, 'y': 400, 'frac': 0.5},
    {'k': 'src', 't': 'Sources: NVIDIA 10-Q; NVIDIA 10-K, fiscal 2026'}],
   [{'k': 'stamp', 't': 'ALREADY MORE THAN ALL OF FISCAL 2026', 'c': 'red', 'x': 330, 'y': 900, 'r': -2}, {'k': 'tag', 'a': 'FISCAL 2027 ENDS', 'v': '31 JAN 2027', 'x': 1150, 'y': 130, 'frac': 0.55}],
   [{'k': 'card', 'kick': 'THE FIRST THING TO WATCH', 'big': 'THE ANNUAL REPORT', 'x': 60, 'y': 640, 'frac': 0.3}, {'k': 'tag', 'a': 'FISCAL 2027 ENDS', 'v': '31 JAN 2027', 'x': 1150, 'y': 130, 'red': True}],
   [{'k': 'card', 'kick': 'THE SECOND THING TO WATCH', 'big': 'THE BOARD\'S INVESTIGATION', 'x': 960, 'y': 640}, {'k': 'tag', 'a': 'STATUS', 'v': 'NO END DATE', 'x': 1250, 'y': 420, 'red': True, 'frac': 0.4},
    {'k': 'stamp', 't': 'NOT FINISHED', 'c': 'ink', 'x': 1400, 'y': 900, 'r': -3, 'frac': 0.65}],
 ]),
 dict(bg='diner_end_1993_v3', cam=(1.0, 1.12, 0, 0), steps=[                                                                                                                        # P80
   [{'k': 'kin', 't': 'A DENNY\'S BOOTH, 1993'}, {'k': 'stamp', 't': 'THE PLAN: A GRAPHICS CHIP FOR PCS', 'c': 'ink', 'x': 100, 'y': 815, 'r': -2, 'frac': 0.45}, {'k': 'src', 't': 'Source: NVIDIA blog, 26 Sep 2023'}],
   [{'k': 'card', 'kick': 'FISCAL 2026', 'big': '90% OF SALES FROM DATA CENTRES', 'x': 1100, 'y': 50}, {'k': 'src', 't': 'Source: NVIDIA 10-K, fiscal 2026; our sum'},
    {'k': 'stamp', 't': 'FROM A GAMES CHIP TO DATA CENTRES', 'c': 'red', 'x': 100, 'y': 925, 'r': -2, 'frac': 0.6}],
 ]),
 # ---------------- Close: the end card (three sentences, held 15-20 s)
 dict(bg=P, cam=(1.0, 1.08, 0, 0), steps=[                                                                                                                                                  # P81
   [{'k': 'endcard', 'next': 'THE SPACEX IPO, EXPLAINED LIKE YOU\'RE 5', 'f': 'calm'}, {'k': 'stamp', 't': 'EVERY FIGURE HAS A DATED SOURCE', 'c': 'ink', 'x': 1100, 'y': 450, 'r': -3, 'frac': 0.55}],
   [{'k': 'card', 'kick': 'YOUR TURN', 'big': 'WHICH TOOK THE MOST NERVE?', 'x': 1010, 'y': 30}],
   [{'k': 'stamp', 't': 'FOR EDUCATION ONLY', 'c': 'red', 'x': 1130, 'y': 300, 'r': -3}],
 ]),
]
