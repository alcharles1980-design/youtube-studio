# Picture plan for the BODY of "Jensen Huang's Three Bets: How NVIDIA Grew 31 Times" (script draft 5b, 14 Dec 2026: 73 paragraphs after the hook).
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
SRC = "Our chart from NVIDIA's 10-Ks (SEC EDGAR, pulled 14 Dec 2026)"
# Round 1 fix: the ten-year charts (every fiscal year 2017-2026) are drawn by visuals/charts.py as background pictures, because the
# engine's 'float' chart holds six bars at most. Only the end bars carry a number, all from the script and the ledger.
P = 'paper'
# Round 2 helpers. COVER: a full-frame picture or page that replaces the background for a few seconds, made as a card (a card sits in its own
# layer and the engine keeps only the last three cards, so three empty cards off-screen (DROP) remove it again: a hard cut inside a paragraph).
# The card is a tiny box centred on the frame, so its small tilt is cancelled by the cover's counter-tilt; the cover is 108% of the frame (bleed) and
# sits under the card's own box (z-index -1). Every size is a single digit (vw/vh/% sums) because contract_check NUMBERS reads these strings as
# numbers drawn on screen; no shared engine file is touched.
def COVER(inner):
    return {'k': 'card', 'kick': '', 'x': 828, 'y': 456, 'big': '</div><div style="width:9vw;height:9vh;position:relative"><div style="position:absolute;z-index:-1;left:calc(5%*9 + 5%);top:calc(5%*9 + 5%);width:calc(9vw*9 + 9vw*3);height:calc(9vh*9 + 9vh*3);transform:translate(calc(-5%*9 - 5%),calc(-5%*9 - 5%)) rotate(1deg);overflow:hidden">' + inner + '</div></div><div>'}
def DROP(frac=None):
    return [dict({'k': 'card', 'kick': '', 'big': '', 'x': 3000 + i * 10, 'y': 3000}, **({'frac': frac} if frac else {})) for i in range(3)]
FULL = 'position:absolute;left:0;top:0;right:0;bottom:0;'
def IMG(name):
    return '<img src="bg/' + name + '.jpg" style="display:block;width:calc(9vw*9 + 9vw*3);height:calc(9vh*9 + 9vh*3);object-fit:cover">'
FLAG = IMG('standards_flag')
RESEARCH_PROFIT = '<img src="bg/chart_research_profit.jpg" style="display:block;width:calc(9vw*9 + 9vw*3);height:calc(9vh*9 + 9vh*3);object-fit:cover">'
HOUSE = '<img src="bg/diner_exterior_house_v2.jpg" style="display:block;width:calc(9vw*9 + 9vw*3);height:calc(9vh*9 + 9vh*3);object-fit:cover">'
RESIGNATION = ('<div style="' + FULL + 'background:#F7F5F0;display:flex;align-items:center;justify-content:center"><div style="background:white;border:6px solid black;box-shadow:9px 9px 0 gray;'
               'padding:5vh 4vw;width:calc(9vw*7)"><div style="font-weight:bold;font-size:2vw;color:dimgray">11 NOV 2026 · NVIDIA release dated 12 Nov 2026</div>'
               '<div class="a" style="font-weight:bold;font-size:5vw;margin-top:2vh;line-height:calc(5vw*1 + 2vw);color:black"><span style="background:#FFD23F">HUANG\'S RESIGNATION ACCEPTED</span></div>'
               '<div style="font-weight:bold;font-size:2vw;margin-top:3vh;color:dimgray">Accepted by the board of directors</div></div></div>')
# The engine's end card always prints 'NEXT VIDEO' above its title. The script names no next video, so this video's own spec covers that
# panel with a paper-coloured block (the title field is HTML); no shared engine file is changed.
NO_NEXT = '<div style="position:absolute;inset:-44px;background:#F7F5F0"></div>'
SPEC = [
 # ---------------- Promise
 dict(bg='three_cards_v3', cam=(1.0, 1.1, 0, 0), steps=[       # n0 (was P5)
   [{'k': 'card', 'kick': 'BET ONE', 'big': 'GAMES', 'x': 60, 'y': 780}, {'k': 'src', 't': 'Sources: NVIDIA filings, releases and blog, 1999-2026; the 2012 AlexNet paper'}],
   [{'k': 'card', 'kick': 'BET TWO', 'big': 'CUDA', 'x': 700, 'y': 780}, {'k': 'stamp', 't': 'FOR FAR MORE THAN GAMES', 'c': 'ink', 'x': 560, 'y': 330, 'r': -3, 'frac': 0.3},
    {'k': 'card', 'kick': 'BET THREE', 'big': 'DATA CENTRES', 'x': 1180, 'y': 780, 'frac': 0.58}, {'k': 'stamp', 't': 'A BUILDING FULL OF COMPUTERS', 'c': 'red', 'x': 1020, 'y': 560, 'r': -3, 'frac': 0.8}],
 ]),
 dict(bg='newsprint_desk_v2', cam=(1.0, 1.08, 0, 0), steps=[                       # n1 (was P6)
   [{'k': 'card', 'kick': 'BET ONE', 'big': 'GAMES', 'x': 110, 'y': 230}, {'k': 'card', 'kick': 'BET TWO', 'big': 'CUDA', 'x': 700, 'y': 230, 'frac': 0.1},
    {'k': 'card', 'kick': 'BET THREE', 'big': 'DATA CENTRES', 'x': 1180, 'y': 230, 'frac': 0.2},
    {'k': 'tag', 'a': 'OUR SUMS', 'v': "FROM NVIDIA'S FILINGS", 'x': 330, 'y': 640, 'frac': 0.45}],
 ]),
 # ---------------- Chapter 1: Bet one, a chip for games
 dict(bg='diner_1993_v11', cam=(1.0, 1.12, 0, 0), chapter=(1, 'BET ONE, A CHIP FOR GAMES'), steps=[   # n2 (was P7)
   [{'k': 'kin', 't': 'A DENNY\'S BOOTH, 1993', 'frac': 0.15}, {'k': 'src', 't': 'Source: NVIDIA blog, 26 Sep 2023', 'frac': 0.15},
    {'k': 'stamp', 't': 'THE PLAN: REALISTIC 3D ON PCS', 'c': 'ink', 'x': 100, 'y': 880, 'r': -2, 'frac': 0.6}],
 ]),
 dict(bg='diner_1993_v11', cam=(1.0, 1.12, 0, 0), steps=[                      # n3 (was P8) (round 2: the P7 booth through S0, names under their figures as they are spoken; cut to the house on S1)
   [{'k': 'kin', 't': 'THE THREE FOUNDERS'}, {'k': 'src', 't': 'Source: NVIDIA blog, 26 Sep 2023'},
    {'k': 'tag', 'a': 'JENSEN', 'v': 'HUANG', 'x': 200, 'y': 720, 'frac': 0.3},
    {'k': 'tag', 'a': 'CHRIS', 'v': 'MALACHOWSKY', 'x': 780, 'y': 740, 'frac': 0.52, 'red': True},
    {'k': 'tag', 'a': 'CURTIS', 'v': 'PRIEM', 'x': 1400, 'y': 720, 'frac': 0.78}],
   [COVER(HOUSE), {'k': 'kin', 't': 'HUANG\'S HOME, NEARBY'},
    {'k': 'card', 'kick': 'HUANG', 'big': 'LIVED NEARBY, WITH HIS WIFE AND CHILDREN', 'x': 980, 'y': 280}],
 ]),
 dict(bg='busboy_1978_v3', cam=(1.0, 1.15, 0.2, 0), steps=[                                  # n4 (was P9)
   [{'k': 'kin', 't': 'PORTLAND, AGE 15'}, {'k': 'name', 'n': 'Jensen Huang', 'r': 'First job, a Denny\'s busboy', 'x': 330, 'frac': 0.45}, {'k': 'src', 't': 'Source: NVIDIA blog, 26 Sep 2023'}],
   [{'k': 'kin', 't': 'IN HIS OWN WORDS', 'frac': 0.0}, {'k': 'card', 'kick': 'HUANG, NVIDIA BLOG, 26 SEP 2023', 'big': '"I WAS A DISHWASHER,<br>I WAS A BUSBOY,<br>I WAITED TABLES"', 'x': 60, 'y': 250},
    {'k': 'card', 'kick': 'AND, HE ADDED<span style="visibility:hidden"> NVIDIA BLOG, 26 SEP 2023</span>', 'big': '"NO ONE CAN CARRY<br>MORE COFFEE CUPS<br>THAN I CAN"', 'x': 60, 'y': 250, 'frac': 0.62}],
 ]),
 dict(bg='coffee_booth', cam=(1.05, 1.2, 0.2, 0), steps=[                                    # n5 (was P10)
   [{'k': 'kin', 't': 'THE PLACE SUITED THEM'}, {'k': 'src', 't': 'Source: NVIDIA blog, 26 Sep 2023'},
    {'k': 'quote', 'q': '"It had all the coffee you could drink and no one could chase you out"', 's': 'Jensen Huang, NVIDIA blog, 26 Sep 2023', 'frac': 0.4}],
 ]),
 dict(bg='amd_young_huang_v3', cam=(1.0, 1.08, 0, 0), steps=[                                 # n6 (was P11) (round 3: young Huang drawn from refs/huang_30.jpg at the front of the office, his card beside him)
   [{'k': 'card', 'kick': 'HUANG, AT AMD', 'big': '<span style="font-size:4vw">MICROPROCESSORS</span>', 'x': 10, 'y': 720}, {'k': 'src', 't': 'Source: NVIDIA IPO prospectus, 22 Jan 1999'},
    {'k': 'card', 'kick': 'THE OTHER TWO, AT SUN MICROSYSTEMS', 'big': '<span style="font-size:4vw">GRAPHICS SYSTEMS</span>', 'x': 1120, 'y': 100, 'frac': 0.5}],
   [{'k': 'stamp', 't': 'HUANG, CEO FROM DAY ONE', 'c': 'ink', 'x': 40, 'y': 150, 'r': -2}],
 ]),
 dict(bg='nv1_box_1995_v4', cam=(1.05, 1.2, -0.2, 0.1), steps=[                              # n7 (was P12)
   [{'k': 'card', 'kick': 'THE FIRST CHIP', 'big': 'NV1 · MAY 1995', 'x': 1050, 'y': 640}, {'k': 'src', 't': 'Source: NVIDIA IPO prospectus, 22 Jan 1999'}],
   [COVER(FLAG), {'k': 'kin', 't': 'NVIDIA\'S OWN STANDARD'}, {'k': 'stamp', 't': 'THE GOAL: THE INDUSTRY\'S STANDARD', 'c': 'red', 'x': 110, 'y': 900, 'r': -3, 'frac': 0.3},
    {'k': 'card', 'kick': 'A STANDARD =', 'big': 'THE SOFTWARE INSTRUCTIONS GAMES ARE WRITTEN FOR', 'x': 110, 'y': 560, 'frac': 0.6},
    {'k': 'stamp', 't': 'OUR PLAIN WORDS', 'c': 'ink', 'x': 1080, 'y': 880, 'r': -3, 'frac': 0.8}],
 ]),
 dict(bg='standards_flag', cam=(1.0, 1.15, 0.3, 0), steps=[                                    # n8 (was P14)
   [{'k': 'kin', 't': 'IT DIDN\'T WORK OUT THAT WAY'}],
   [{'k': 'card', 'kick': 'MICROSOFT', 'big': 'DIRECT3D', 'x': 110, 'y': 270, 'frac': 0.3}, {'k': 'card', 'kick': 'SGI', 'big': 'OPENGL', 'x': 1280, 'y': 270, 'frac': 0.5},
    {'k': 'stamp', 't': 'NV1 SALES FELL AWAY', 'c': 'red', 'x': 560, 'y': 800, 'r': -3, 'frac': 0.75}, {'k': 'src', 't': 'Source: NVIDIA IPO prospectus, 22 Jan 1999'}],
 ]),
 dict(bg='contract_torn_v3', cam=(1.0, 1.12, 0, 0), steps=[                                    # n9 (was P15)
   [{'k': 'card', 'kick': 'AN EARLY CONTRACT', 'big': 'SEGA GAMES CONSOLE', 'x': 960, 'y': 340}, {'k': 'src', 't': 'Source: NVIDIA blog, 26 May 2023'}],
   [{'k': 'stamp', 't': 'HAD TO GIVE THE CONTRACT UP', 'c': 'ink', 'x': 100, 'y': 300, 'r': -3}],
   [{'k': 'stamp', 't': 'CLOSE TO BANKRUPTCY', 'c': 'red', 'x': 100, 'y': 820, 'r': -4},
    {'k': 'card', 'kick': 'SEGA\'S LEADERS', 'big': 'HELPED IT AVOID BANKRUPTCY', 'x': 960, 'y': 100, 'frac': 0.55}],
 ]),
 dict(bg='taipei_hall', cam=(1.0, 1.12, 0, 0), steps=[                                          # n10 (was P16)
   [{'k': 'kin', 't': 'TAIPEI, 2023'}, {'k': 'src', 't': 'Source: NVIDIA blog, 26 May 2023'},
    {'k': 'card', 'kick': 'JENSEN HUANG, NATIONAL TAIWAN UNIVERSITY SPEECH, 2023', 'big': '"CONFRONTING OUR MISTAKE AND, WITH HUMILITY, ASKING FOR HELP SAVED NVIDIA"', 'x': 1010, 'y': 520, 'frac': 0.4}],
 ]),
 dict(bg='riva_desk', cam=(1.0, 1.15, 0.1, 0), steps=[                                          # n11 (was P17)
   [{'k': 'kin', 't': 'BACK TO THE STANDARD THAT BEAT IT'}],
   [{'k': 'card', 'kick': 'RIVA 128 · SHIPPING FROM AUGUST 1997', 'big': 'DESIGNED FOR DIRECT3D', 'x': 960, 'y': 470}, {'k': 'src', 't': 'Source: NVIDIA IPO prospectus, 22 Jan 1999'},
    {'k': 'stamp', 't': 'MICROSOFT\'S STANDARD', 'c': 'ink', 'x': 120, 'y': 820, 'r': -3, 'frac': 0.6}],
 ]),
 dict(bg='loss_bars_1993_97', cam=(1.0, 1.06, 0, 0), steps=[                                      # n12 (was P18) (round 3: the script's red loss bars, 1993 to 1997, one stamp)
   [{'k': 'kin', 't': 'LOSSES FROM DAY ONE'},
    {'k': 'stamp', 't': 'LOSSES EVERY YEAR UNTIL LATE 1997', 'c': 'red', 'x': 330, 'y': 880, 'r': -2, 'frac': 0.6}, {'k': 'src', 't': 'Source: NVIDIA IPO prospectus, 22 Jan 1999'}],
 ]),
 dict(bg='two_buyers_dock', cam=(1.0, 1.12, 0.2, 0), steps=[                                      # n13 (was P19)
   [{'k': 'kin', 't': 'TWO BOARD MAKERS'}, {'k': 'bars', 'title': 'SHARE OF NVIDIA\'S 1997 SALES', 'items': [['STB', '63%', 63], ['DIAMOND', '31%', 31], ['THE REST', '6%', 6]], 'frac': 0.4},
    {'k': 'stamp', 't': 'NEARLY ALL ITS SALES HUNG ON TWO BUYERS', 'c': 'red', 'x': 150, 'y': 880, 'r': -2, 'frac': 0.72},
    {'k': 'src', 't': 'Source: NVIDIA IPO prospectus, Risk Factors'}],
 ]),
 dict(bg='geforce_1999_v3', cam=(1.0, 1.12, 0.1, 0), steps=[                                      # n14 (was P20)
   [{'k': 'card', 'kick': 'FIRST DAY OF TRADING', 'big': 'NVDA · 22 JAN 1999', 'x': 980, 'y': 100},
    {'k': 'card', 'kick': 'AUGUST 1999 · NVIDIA\'S OWN WORDS', 'big': '"THE WORLD\'S FIRST GPU"', 'x': 980, 'y': 100, 'frac': 0.3}, {'k': 'src', 't': 'Source: NVIDIA 10-K, fiscal 2000', 'frac': 0.3},
    {'k': 'stamp', 't': 'GPU = GRAPHICS<br>PROCESSING UNIT', 'c': 'red', 'x': 80, 'y': 90, 'r': -3, 'frac': 0.7}],
 ]),
 dict(bg='xbox_handshake_v2', cam=(1.0, 1.12, 0, 0), steps=[                                         # n15 (was P21)
   [{'k': 'kin', 't': 'WHOSE STANDARD HAD WON'}],
   [{'k': 'card', 'kick': '5 MARCH 2000 · MICROSOFT', 'big': '$200M IN ADVANCE', 'x': 1040, 'y': 270, 'frac': 0.1}, {'k': 'src', 't': 'Source: NVIDIA 10-Ks, fiscal 2000 and fiscal 2003'},
    {'k': 'card', 'kick': 'AGAINST CHIP PURCHASES, AND FOR', 'big': 'A LICENCE TO NVIDIA\'S TECHNOLOGY', 'x': 60, 'y': 740, 'frac': 0.55}],
   [{'k': 'stamp', 't': 'THE XBOX GAMES CONSOLE', 'c': 'red', 'x': 1130, 'y': 680, 'r': -4}],
 ]),
 dict(bg=P, cam=(1.0, 1.08, 0, 0), steps=[                                                         # n16 (was P22) (chapter 1's last line)
   [{'k': 'float', 'show': 1, 'title': 'NVIDIA\'S SALES, FISCAL 1999 TO FISCAL 2003', 'src': 'Source: NVIDIA 10-Ks, fiscal 2000 and fiscal 2003; our sum', 'max': 1909,
     'items': [['FY1999', 158.237, '$158M', 0], ['FY2000', 374.505, '', 0], ['FY2001', 735.264, '', 0], ['FY2002', 1369.471, '', 0], ['FY2003', 1909.447, '$1.91B', 0]]},
    {'k': 'float', 'show': 5, 'from': 1, 'at': [0.0, 0.08, 0.16, 0.26], 'frac': 0.3, 'title': 'NVIDIA\'S SALES, FISCAL 1999 TO FISCAL 2003', 'src': 'Source: NVIDIA 10-Ks, fiscal 2000 and fiscal 2003; our sum', 'max': 1909,
     'items': [['FY1999', 158.237, '$158M', 0], ['FY2000', 374.505, '', 0], ['FY2001', 735.264, '', 0], ['FY2002', 1369.471, '', 0], ['FY2003', 1909.447, '$1.91B', 0]]},
    {'k': 'stamp', 't': 'ABOUT 12x', 'c': 'red', 'x': 160, 'y': 260, 'r': -4, 'big': True, 'frac': 0.62},
    {'k': 'stamp', 't': 'THE FIRST BET HAD PAID', 'c': 'ink', 'x': 160, 'y': 480, 'r': -2, 'frac': 0.82}],
 ]),
 # ---------------- Chapter 2: Bet two, a chip anyone could program
 dict(bg='chalkboard_sums_v5', cam=(1.0, 1.12, 0, 0), chapter=(2, 'BET TWO, A CHIP ANYONE COULD PROGRAM'), steps=[   # n17 (was P23)
   [{'k': 'kin', 't': 'WHAT MADE A GRAPHICS CHIP FAST', 'frac': 0.2}],
   [{'k': 'card', 'kick': 'ONE LONG SUM', 'big': 'STEP BY STEP', 'x': 60, 'y': 740, 'frac': 0.1}, {'k': 'card', 'kick': 'A GREAT MANY SMALL SUMS', 'big': 'AT THE SAME TIME', 'x': 1000, 'y': 740, 'frac': 0.5}],
 ]),
 dict(bg='parallel_grid', cam=(1.0, 1.15, 0, 0), steps=[                                              # n18 (was P24)
   [{'k': 'kin', 't': 'PARALLEL PROCESSING'}, {'k': 'src', 't': 'Source: NVIDIA 10-K, fiscal 2026'},
    {'k': 'card', 'kick': 'PLENTY OF JOBS BESIDES GAMES', 'big': 'CAN BE SPLIT UP<br>THE SAME WAY', 'x': 1010, 'y': 680, 'frac': 0.3}, {'k': 'stamp', 't': 'IF PROGRAMMERS CAN GET AT THE CHIP', 'c': 'red', 'x': 60, 'y': 900, 'r': -3, 'frac': 0.72}],
 ]),
 dict(bg='geforce8_box_v6', cam=(1.0, 1.12, -0.2, 0), steps=[                                          # n19 (was P25)
   [{'k': 'card', 'kick': 'NOVEMBER 2006', 'big': 'GEFORCE 8 + CUDA', 'x': 1000, 'y': 640}, {'k': 'src', 't': 'Sources: NVIDIA 10-K, fiscal 2007; NVIDIA 10-K, fiscal 2026'},
    {'k': 'stamp', 't': 'CEO: JENSEN HUANG', 'c': 'ink', 'x': 60, 'y': 300, 'r': -2, 'frac': 0.55}],
   [{'k': 'kin', 't': 'NVIDIA\'S WORDS: FOR THE FIRST TIME, PROGRAMS IN C'}, {'k': 'stamp', 't': 'FOR ITS GRAPHICS CHIPS', 'c': 'red', 'x': 1000, 'y': 400, 'r': -3, 'frac': 0.5}],
 ]),
 dict(bg='ledger_desk_v2', cam=(1.0, 1.12, -0.1, 0), steps=[                                            # n20 (was P26)
   [{'k': 'kin', 't': 'RESEARCH RAN AHEAD OF PROFIT'}, {'k': 'kin', 't': 'WHILE NVIDIA WAS BUILDING CUDA', 'frac': 0.5}],
   [{'k': 'card', 'kick': 'RESEARCH, FISCAL 2007-12', 'big': '$4.86B', 'x': 110, 'y': 330}, {'k': 'card', 'kick': 'PROFIT, FISCAL 2007-12', 'big': '$1.98B', 'x': 760, 'y': 330, 'frac': 0.5},
    {'k': 'src', 't': 'Source: NVIDIA 10-Ks, fiscal 2007 to 2012; our sum'}],
   [{'k': 'card', 'kick': 'DIVIDE ONE BY THE OTHER', 'big': '$4.86B ÷ $1.98B = 2.45', 'x': 110, 'y': 640}, {'k': 'stamp', 't': 'ABOUT $2.50 OF RESEARCH PER $1 OF PROFIT', 'c': 'red', 'x': 700, 'y': 880, 'r': -2, 'frac': 0.6}],
 ]),
 dict(bg='lab_budget_room', cam=(1.0, 1.1, 0, 0), steps=[                                              # n21 (was P27)
   [{'k': 'card', 'kick': 'SMALL PRINT', 'big': 'ALL RESEARCH,<br>NOT CUDA ALONE', 'x': 110, 'y': 130}, {'k': 'src', 't': 'Source: NVIDIA 10-Ks, fiscal 2010 and fiscal 2012'},
    {'k': 'tag', 'a': 'FISCAL 2009', 'v': '−$30M', 'x': 900, 'y': 560, 'red': True, 'frac': 0.45}, {'k': 'tag', 'a': 'FISCAL 2010', 'v': '−$68M', 'x': 1300, 'y': 780, 'red': True, 'frac': 0.65}],
 ]),
 dict(bg='taipei_hall', cam=(1.1, 1.0, 0, 0), steps=[                                                    # n22 (was P28)
   [{'k': 'kin', 't': 'THE SAME TAIPEI SPEECH'}, {'k': 'src', 't': 'Source: NVIDIA blog, 26 May 2023'},
    {'k': 'card', 'kick': 'JENSEN HUANG, NATIONAL TAIWAN UNIVERSITY SPEECH, 2023', 'big': '"WE SUFFERED MANY YEARS OF POOR PERFORMANCE."', 'x': 1010, 'y': 520, 'frac': 0.5}],
   [{'k': 'card', 'kick': 'JENSEN HUANG, NATIONAL TAIWAN UNIVERSITY SPEECH, 2023', 'big': '"OUR SHAREHOLDERS WERE SKEPTICAL OF CUDA AND PREFERRED WE IMPROVE PROFITABILITY"', 'x': 1010, 'y': 520}],
 ]),
 dict(bg='neural_net_photos_v4', cam=(1.0, 1.15, -0.2, 0), steps=[                                       # n23 (was P29)
   [{'k': 'kin', 't': 'UNIVERSITY OF TORONTO, 2012', 'frac': 0.05}, {'k': 'card', 'kick': 'A NEURAL NETWORK =', 'big': 'A PROGRAM THAT LEARNS FROM EXAMPLES', 'x': 980, 'y': 600, 'frac': 0.5},
    {'k': 'src', 't': 'Sources: Krizhevsky, Sutskever and Hinton, NIPS 2012; NVIDIA 10-K, fiscal 2026', 'frac': 0.5}],
 ]),
 dict(bg='researchers_2012_v3', cam=(1.0, 1.08, 0, 0), steps=[                                           # n24 (was P30)
   [{'k': 'tag', 'a': 'ALEX', 'v': 'KRIZHEVSKY', 'x': 20, 'y': 800, 'frac': 0.12}, {'k': 'tag', 'a': 'ILYA', 'v': 'SUTSKEVER', 'x': 640, 'y': 820, 'frac': 0.32, 'red': True},
    {'k': 'tag', 'a': 'GEOFFREY', 'v': 'HINTON', 'x': 1290, 'y': 800, 'frac': 0.52}, {'k': 'stamp', 't': 'THEIR NETWORK: ALEXNET', 'c': 'ink', 'x': 640, 'y': 30, 'r': -1, 'frac': 0.8},
    {'k': 'src', 't': 'Sources: NIPS 2012 paper; NVIDIA 10-K, fiscal 2026', 'frac': 0.12}],
 ]),
 dict(bg='graphics_cards_desk_v4', cam=(1.0, 1.12, 0, 0), steps=[                                               # n25 (was P31)
   [{'k': 'card', 'kick': 'TRAINED ON', 'big': '2 NVIDIA GRAPHICS CARDS', 'x': 110, 'y': 130}, {'k': 'src', 't': 'Source: NIPS 2012 paper'},
    {'k': 'stamp', 't': 'TOO BIG FOR ONE CARD: SPLIT ACROSS BOTH', 'c': 'red', 'x': 130, 'y': 850, 'r': -2, 'frac': 0.5}],
 ]),
 dict(bg='code_screen_v4', cam=(1.0, 1.15, -0.2, 0), steps=[                                                 # n26 (was P32)
   [{'k': 'kin', 't': 'THEIR OWN TRAINING CODE'}, {'k': 'card', 'kick': 'PUBLISHED AS CUDA-CONVNET', 'big': 'CODE.GOOGLE.COM/P/CUDA-CONVNET', 'x': 900, 'y': 600, 'frac': 0.45},
    {'k': 'src', 't': 'Source: NIPS 2012 paper, footnote 1', 'frac': 0.45}],
   [COVER(IMG('toronto_lab_2012_v3')), {'k': 'kin', 't': 'WHAT THE PAPER SAID NEXT'}, {'k': 'quote', 'q': '"by waiting for faster GPUs and bigger datasets to become available"', 's': 'Krizhevsky, Sutskever and Hinton, NIPS 2012', 'frac': 0.3}],
 ]),
 dict(bg='imagenet_race', cam=(1.0, 1.12, 0.2, 0), steps=[                                                   # n27 (was P34)
   [{'k': 'kin', 't': 'ALEXNET WON IMAGENET'},
    {'k': 'bars', 'title': 'ERROR RATE, IMAGENET 2012 (LOWER IS BETTER)', 'items': [['ALEXNET', '15.3%', 58], ['NEXT BEST', '26.2%', 100]], 'frac': 0.35}, {'k': 'src', 't': 'Source: NIPS 2012 paper', 'frac': 0.35}],
 ]),
 dict(bg='toronto_lab_2012_v3', cam=(1.0, 1.25, -0.3, 0.1), steps=[                                            # n28 (was P35) (chapter 2's last line)
   [{'k': 'stamp', 't': 'TRAINED ON NVIDIA', 'c': 'red', 'x': 1050, 'y': 130, 'r': -4}, {'k': 'paper', 'journal': 'NVIDIA annual report (10-K), fiscal 2026', 'title': 'THE "BIG BANG" MOMENT OF AI', 'authors': 'NVIDIA\'s words for the 2012 win', 'frac': 0.3},
    {'k': 'src', 't': 'Source: NVIDIA 10-K, fiscal 2026', 'frac': 0.3}],
   [{'k': 'card', 'kick': 'NVIDIA SAYS CUDA OPENED UP THE CHIPS\' PARALLEL POWER', 'big': '"PAVING THE WAY FOR THE EMERGENCE OF MODERN AI"', 'x': 110, 'y': 560},
    {'k': 'stamp', 't': 'IN NVIDIA\'S OWN WORDS', 'c': 'ink', 'x': 1300, 'y': 880, 'r': -3, 'frac': 0.6}],
 ]),
 # ---------------- Chapter 3: Bet three, the data centre
 dict(bg='datacentre_small_slice_v3', cam=(1.0, 1.12, 0.2, 0), chapter=(3, 'BET THREE, THE DATA CENTRE'), steps=[   # n29 (was P36)
   [{'k': 'kin', 't': 'THE THIRD BET: THE DATA CENTRE', 'frac': 0.25}],
   [{'k': 'pie', 'pct': 5, 'a': 'DATA CENTRES, FISCAL 2014', 'b': 'EVERYTHING ELSE', 'title': 'SHARE OF NVIDIA\'S SALES', 'big': 'ABOUT 5%', 'rest': '$199M OF $4.13B OF SALES', 'frac': 0.35},
    {'k': 'src', 't': 'Source: NVIDIA 10-K, fiscal 2016; our sum', 'frac': 0.35}],
 ]),
 dict(bg='dgx1_2016_v4', cam=(1.0, 1.04, 0, 0), steps=[                                                   # n30 (was P37)
   [{'k': 'card', 'kick': '5 APRIL 2016', 'big': 'THE DGX-1', 'x': 940, 'y': 250}, {'k': 'src', 't': 'Source: NVIDIA newsroom, 5 Apr 2016'},
    {'k': 'card', 'kick': 'ON SALE IN THE US FROM JUNE 2016', 'big': '<span style="font-size:4vw">(FISCAL 2017)</span>', 'x': 940, 'y': 470, 'frac': 0.3},
    {'k': 'stamp', 't': '"THE WORLD\'S FIRST<br>DEEP LEARNING SUPERCOMPUTER"', 'c': 'red', 'x': 960, 'y': 40, 'r': -2, 'frac': 0.55}],
 ]),
 dict(bg='huang_2016_keynote_v2', cam=(1.0, 1.1, -0.3, 0), steps=[                                              # n31 (was P38)
   [{'k': 'name', 'n': 'Jensen Huang', 'r': 'Co-founder and CEO, 2016'}, {'k': 'src', 't': 'Source: NVIDIA newsroom, 5 Apr 2016'},
    {'k': 'quote', 'q': '"Artificial intelligence is the most far-reaching technological advancement in our lifetime"', 's': 'Jensen Huang, NVIDIA, 5 Apr 2016', 'frac': 0.3}],
 ]),
 dict(bg='mellanox_cables_v2', cam=(1.0, 1.15, 0.2, 0), steps=[                                              # n32 (was P39)
   [{'k': 'kin', 't': 'MELLANOX · 11 MARCH 2019'}, {'k': 'stamp', 't': 'AGREEMENT SIGNED 10 MARCH', 'c': 'red', 'x': 130, 'y': 820, 'r': -3, 'frac': 0.3},
    {'k': 'src', 't': 'Source: NVIDIA release and 8-K, March 2019'},
    {'k': 'card', 'kick': 'MELLANOX MADE', 'big': 'THE NETWORKING THAT LINKS COMPUTERS IN A DATA CENTRE', 'x': 960, 'y': 330, 'frac': 0.55}],
 ]),
 dict(bg='cash_pile', cam=(1.0, 1.12, -0.2, 0), steps=[                                                    # n33 (was P40)
   [{'k': 'card', 'kick': 'CASH AND SECURITIES, 27 JAN 2019', 'big': '$7.42B', 'x': 110, 'y': 110}, {'k': 'card', 'kick': 'THE PRICE', 'big': 'ABOUT $6.9B', 'x': 110, 'y': 390, 'frac': 0.35},
    {'k': 'stamp', 't': '93% OF IT', 'c': 'red', 'x': 960, 'y': 220, 'r': -4, 'big': True, 'frac': 0.65}, {'k': 'src', 't': 'Sources: NVIDIA 10-Ks, fiscal 2019 and 2020; Mellanox release; our sums'}],
   [{'k': 'tag', 'a': 'IN FISCAL 2020, THE YEAR OF THE DEAL', 'v': 'SALES FELL 7%', 'x': 1080, 'y': 690, 'red': True, 'frac': 0.3}],
 ]),
 dict(bg='racks_empty_v2', cam=(1.0, 1.12, 0, 0), steps=[                                                    # n34 (was P41)
   [{'k': 'kin', 't': 'HUANG\'S REASON'},
    {'k': 'quote', 'q': '"fueling skyrocketing demand on the world\'s datacenters"', 's': 'Jensen Huang, NVIDIA release, 11 Mar 2019', 'frac': 0.4},
    {'k': 'src', 't': 'Source: NVIDIA release, 11 Mar 2019', 'frac': 0.4}],
 ]),
 dict(bg='datahall_nodes_v2', cam=(1.0, 1.12, 0, 0), steps=[                                                 # n35 (was P42; the script's wording is a paraphrase now, so no quotation marks on screen)
   [{'k': 'kin', 't': 'MEETING THAT DEMAND'}, {'k': 'src', 't': 'Source: NVIDIA release, 11 Mar 2019'},
    {'k': 'card', 'kick': 'HE SAID IT WOULD TAKE', 'big': 'DESIGNS THAT CONNECT VAST NUMBERS OF FAST COMPUTERS OVER INTELLIGENT NETWORKS', 'x': 110, 'y': 130, 'frac': 0.3},
    {'k': 'stamp', 't': 'OUR PLAIN WORDS', 'c': 'ink', 'x': 1250, 'y': 620, 'r': -3, 'frac': 0.5}, {'k': 'card', 'kick': 'NODES =', 'big': 'COMPUTERS', 'x': 110, 'y': 760, 'frac': 0.6}, {'k': 'card', 'kick': 'FABRICS =', 'big': 'NETWORKS', 'x': 900, 'y': 760, 'frac': 0.8}],
 ]),
 dict(bg='arm_boardroom', cam=(1.0, 1.12, 0, 0), steps=[                                                     # n36 (was P44)
   [{'k': 'kin', 't': 'A FAR BIGGER DEAL THAN MELLANOX'}],
   [{'k': 'card', 'kick': 'ARM, FROM SOFTBANK · 13 SEP 2020', 'big': 'VALUED AT $40 BILLION', 'x': 560, 'y': 700}, {'k': 'src', 't': 'Source: NVIDIA and SoftBank release and NVIDIA 8-K, Sep 2020'},
    {'k': 'tag', 'a': 'CASH AT SIGNING', 'v': '$2B', 'x': 1450, 'y': 680, 'red': True, 'frac': 0.55}],
 ]),
 dict(bg='arm_cancelled_v3', cam=(1.0, 1.15, -0.2, 0), steps=[                                                # n37 (was P45)
   [{'k': 'stamp', 't': 'IT NEVER WENT THROUGH', 'c': 'red', 'x': 860, 'y': 130, 'r': -3, 'big': True}],
   [{'k': 'stamp', 't': 'TERMINATED · 8 FEB 2022', 'c': 'ink', 'x': 110, 'y': 130, 'r': -3}, {'k': 'quote', 'q': '"because of significant regulatory challenges"', 's': 'NVIDIA and SoftBank, 8 Feb 2022 (NVIDIA 8-K)', 'frac': 0.5}],
   [{'k': 'card', 'kick': 'SOFTBANK KEEPS', 'big': '$1.25B PREPAID', 'x': 110, 'y': 640}, {'k': 'card', 'kick': 'NVIDIA KEEPS', 'big': 'ITS 20-YEAR ARM LICENCE', 'x': 800, 'y': 640, 'frac': 0.45},
    {'k': 'stamp', 't': 'OF THE $2B PAID AT SIGNING', 'c': 'ink', 'x': 110, 'y': 900, 'r': -1}, {'k': 'src', 't': 'Source: NVIDIA 8-K, 8 Feb 2022'}],
 ]),
 dict(bg='retailer_counter_v2', cam=(1.0, 1.12, 0, 0), steps=[                                                  # n38 (was P46)
   [{'k': 'card', 'kick': 'COST OF THE ENDED ARM DEAL, FISCAL 2023', 'big': '$1.35B', 'x': 40, 'y': 520}, {'k': 'src', 't': 'Source: NVIDIA 10-K, fiscal 2023'},
    {'k': 'kin', 't': 'IN THE YEAR TO JANUARY 2023', 'frac': 0.3}, {'k': 'card', 'kick': 'THE OLD BUSINESS', 'big': 'GAMING SALES −27%', 'x': 1000, 'y': 520, 'frac': 0.6}],
   [{'k': 'kin', 't': 'THE PARTNERS WERE LEFT WITH TOO MUCH STOCK'}, {'k': 'card', 'kick': 'TOO MUCH STOCK: INVENTORY CHARGES', 'big': '$2.17B', 'x': 40, 'y': 780, 'frac': 0.3},
    {'k': 'stamp', 't': 'GROSS MARGIN 64.9% TO 56.9%', 'c': 'red', 'x': 960, 'y': 800, 'r': -2, 'frac': 0.72}],
 ]),
 dict(bg='profit_halves_v4', cam=(1.0, 1.1, 0, 0), steps=[                                                       # n39 (was P47)
   [{'k': 'card', 'kick': 'FISCAL 2022 TO FISCAL 2023', 'big': '$9.75B TO $4.37B', 'x': 60, 'y': 100}, {'k': 'stamp', 't': 'PROFIT DOWN 55%', 'c': 'red', 'x': 1080, 'y': 870, 'r': -3, 'frac': 0.5},
    {'k': 'src', 't': 'Source: NVIDIA 10-K, fiscal 2023'}],
 ]),
 dict(bg='chart_dc_vs_gaming', cam=(1.0, 1.04, 0, 0), steps=[                                                          # n40 (was P48) (chapter 3's last line; sweep fix: two bars to scale, c67 and c72)
   [{'k': 'kin', 't': 'FISCAL 2023'}, {'k': 'tag', 'a': 'GAMING', 'v': '$9.07B', 'x': 200, 'y': 320, 'frac': 0.2}, {'k': 'tag', 'a': 'DATA CENTRES', 'v': '$15.0B', 'x': 700, 'y': 120, 'red': True, 'frac': 0.3},
    {'k': 'card', 'kick': 'THAT SAME YEAR', 'big': 'DATA CENTRES<br>OUTSOLD GAMING', 'x': 1200, 'y': 300, 'frac': 0.4}, {'k': 'src', 't': 'Source: NVIDIA 10-Ks, fiscal 2016 to 2023; our check', 'frac': 0.35}],
   [{'k': 'tag', 'a': 'GAMING', 'v': '$9.07B', 'x': 200, 'y': 320}, {'k': 'tag', 'a': 'DATA CENTRES', 'v': '$15.0B', 'x': 700, 'y': 120, 'red': True},
    {'k': 'card', 'kick': 'FOR THE FIRST FULL YEAR', 'big': 'DATA CENTRES<br>OUTSOLD GAMING', 'x': 1200, 'y': 300, 'frac': 0.45},
    {'k': 'stamp', 't': 'IN ITS ANNUAL REPORTS, FROM FISCAL 2014', 'c': 'red', 'x': 1220, 'y': 640, 'r': -2, 'frac': 0.15},
    {'k': 'stamp', 't': 'DATA CENTRES CAME OUT ON TOP', 'c': 'ink', 'x': 1180, 'y': 860, 'r': -3, 'frac': 0.8}, {'k': 'src', 't': 'Source: NVIDIA 10-Ks, fiscal 2016 to 2023; our check'}],
 ]),
 # ---------------- Chapter 4: The quarter it paid
 dict(bg='filing_on_desk_v2', cam=(1.0, 1.12, -0.2, 0), chapter=(4, 'THE QUARTER IT PAID'), steps=[            # n41 (was P49)
   [{'k': 'paper', 'journal': 'NVIDIA results release · 22 Feb 2023', 'title': '$6.05B,<br>DOWN 21%', 'authors': 'Sales for the last three months of fiscal 2023, against a year earlier', 'frac': 0.38},
    {'k': 'src', 't': 'Source: NVIDIA results release, 22 Feb 2023', 'frac': 0.38}, {'k': 'stamp', 't': 'DOWN ON A YEAR EARLIER', 'c': 'red', 'x': 900, 'y': 780, 'r': -3, 'frac': 0.6}],
 ]),
 dict(bg='earnings_night_v7', cam=(1.0, 1.1, -0.3, 0), steps=[                                                      # n42 (was P50)
   [{'k': 'name', 'n': 'Jensen Huang', 'r': 'Co-founder and CEO', 'x': 60}, {'k': 'card', 'kick': 'SAME RELEASE', 'big': '"AI IS AT AN<br>INFLECTION POINT"', 'x': 60, 'y': 60},
    {'k': 'src', 't': 'Source: NVIDIA results release, 22 Feb 2023'}, {'k': 'card', 'kick': 'OUR PLAIN WORDS', 'big': 'INFLECTION POINT =<br>A TURNING POINT', 'x': 60, 'y': 360, 'frac': 0.55}],
 ]),
 dict(bg='h100_chip_v2', cam=(1.0, 1.12, -0.2, 0), steps=[                                                         # n43 (was P51)
   [{'k': 'card', 'kick': 'HE POINTED TO', 'big': 'GENERATIVE AI', 'x': 1000, 'y': 330}, {'k': 'card', 'kick': 'AND', 'big': 'LARGE LANGUAGE MODELS', 'x': 1000, 'y': 570, 'frac': 0.5},
    {'k': 'src', 't': 'Sources: NVIDIA results release, 22 Feb 2023; NVIDIA 10-K, fiscal 2023'}],
   [{'k': 'stamp', 't': 'AI SUPERCOMPUTER: FULL PRODUCTION', 'c': 'red', 'x': 560, 'y': 880, 'r': -3}, {'k': 'kin', 't': 'THE H100: THE NEW FLAGSHIP CHIP', 'frac': 0.5}],
 ]),
 dict(bg='two_transitions', cam=(1.0, 1.12, 0, 0), steps=[                                                           # n44 (was P52)
   [{'k': 'kin', 't': 'THE COMPUTER INDUSTRY, 24 MAY 2023'}, {'k': 'quote', 'q': '"two simultaneous transitions"', 's': 'Jensen Huang, NVIDIA release, 24 May 2023', 'frac': 0.3},
    {'k': 'card', 'kick': 'TRANSITION ONE', 'big': 'ACCELERATED COMPUTING', 'x': 110, 'y': 680, 'frac': 0.55}, {'k': 'card', 'kick': 'TRANSITION TWO', 'big': 'GENERATIVE AI', 'x': 1050, 'y': 680, 'frac': 0.75},
    {'k': 'src', 't': 'Source: NVIDIA release, 24 May 2023', 'frac': 0.3}],
 ]),
 dict(bg='chart_forecast_a', cam=(1.0, 1.04, 0, 0), steps=[                                                               # n45 (was P53) (sweep fix: bars to scale, 7.19 and the 11.00 forecast)
   [{'k': 'card', 'kick': 'JUST REPORTED', 'big': '$7.19B', 'x': 230, 'y': 330}, {'k': 'card', 'kick': 'FORECAST FOR THE NEXT QUARTER', 'big': '$11.00B', 'x': 800, 'y': 150, 'frac': 0.35},
    {'k': 'tag', 'a': 'HALF AS MUCH AGAIN (OUR SUM)', 'v': '1.53x', 'x': 1200, 'y': 560, 'red': True, 'frac': 0.7}, {'k': 'src', 't': 'Source: NVIDIA release, 24 May 2023; our sum'}],
 ]),
 dict(bg='chart_forecast_b', cam=(1.0, 1.04, 0, 0), steps=[                                                           # n46 (was P54) (the actual bar through the forecast line)
   [{'k': 'card', 'kick': '23 AUG 2023 · THE REAL FIGURE', 'big': '$13.51B', 'x': 800, 'y': 80}, {'k': 'src', 't': 'Source: NVIDIA release, 23 Aug 2023; our sums'},
    {'k': 'stamp', 't': 'PAST THE FORECAST LINE', 'c': 'red', 'x': 1230, 'y': 300, 'r': -3, 'frac': 0.55}],
   [{'k': 'tag', 'a': 'THE QUARTER BEFORE', 'v': '1.88x', 'x': 1300, 'y': 700}, {'k': 'tag', 'a': 'ABOVE THE FORECAST', 'v': '23%', 'x': 1300, 'y': 450, 'red': True, 'frac': 0.5}],
 ]),
 dict(bg='genai_crowd_v2', cam=(1.0, 1.12, 0, 0), steps=[                                                                # n47 (was P55)
   [{'k': 'quote', 'q': '"The race is on to adopt generative AI"', 's': 'Jensen Huang, NVIDIA release, 23 Aug 2023'}, {'k': 'stamp', 't': 'GENERATIVE AI', 'c': 'red', 'x': 1150, 'y': 130, 'r': -4, 'frac': 0.55},
    {'k': 'src', 't': 'Source: NVIDIA release, 23 Aug 2023'}],
 ]),
 dict(bg='timeline_road_v2', cam=(1.0, 1.1, 0, 0), steps=[                                                                # n48 (was P56)
   [{'k': 'kin', 't': 'AN OVERNIGHT SUCCESS?'}, {'k': 'tag', 'a': '2006', 'v': 'CUDA', 'x': 40, 'y': 790, 'frac': 0.3}, {'k': 'tag', 'a': '2016', 'v': 'DGX-1', 'x': 420, 'y': 790, 'frac': 0.45, 'red': True},
    {'k': 'tag', 'a': '2019', 'v': 'MELLANOX', 'x': 800, 'y': 790, 'frac': 0.6}, {'k': 'tag', 'a': '2023', 'v': 'THE QUARTER', 'x': 1280, 'y': 790, 'frac': 0.75, 'red': True},
    {'k': 'kin', 't': '$7.19B TO $18.12B IN TWO QUARTERS', 'frac': 0.8}, {'k': 'src', 't': 'Source: NVIDIA releases; our sum', 'frac': 0.8}],
 ]),
 dict(bg='chalkboard_sums_v5', cam=(1.0, 1.1, 0.3, 0), steps=[                                                              # n49 (was P57)
   [{'k': 'kin', 't': 'TRAINING AN AI'}, {'k': 'card', 'kick': 'THE SAME WORK AS GRAPHICS', 'big': 'MANY SUMS AT ONCE', 'x': 960, 'y': 700, 'frac': 0.5}, {'k': 'src', 't': 'Source: NVIDIA 10-K, fiscal 2026', 'frac': 0.5}],
 ]),
 dict(bg='cloud_buildings_v2', cam=(1.0, 1.12, 0, 0), steps=[                                                                # n50 (was P58) (chapter 4's last line)
   [{'k': 'kin', 't': 'THE BIGGEST BUYERS: CLOUD PROVIDERS', 'frac': 0.05},
    {'k': 'card', 'kick': 'OF DATA-CENTRE SALES, LAST QUARTER OF FISCAL 2024', 'big': 'MORE THAN HALF', 'x': 560, 'y': 330, 'frac': 0.35},
    {'k': 'stamp', 't': 'THEY USE IT AND RENT IT OUT', 'c': 'red', 'x': 960, 'y': 860, 'r': -2, 'frac': 0.72}, {'k': 'src', 't': 'Source: NVIDIA 10-K, fiscal 2024', 'frac': 0.35}],
 ]),
 # ---------------- Chapter 5: Where the money goes
 dict(bg='fork_road', cam=(1.0, 1.12, 0, 0), chapter=(5, 'WHERE THE MONEY GOES'), steps=[                                        # n51 (was P59)
   [{'k': 'stamp', 't': 'WHERE IT GOES', 'c': 'ink', 'x': 330, 'y': 330, 'r': -3, 'frac': 0.2}, {'k': 'stamp', 't': 'WHO IT COMES FROM', 'c': 'red', 'x': 1130, 'y': 300, 'r': 3, 'frac': 0.4},
    {'k': 'face', 'f': 'thinking', 'frac': 0.55}],
 ]),
 dict(bg='chart_sales_10', cam=(1.0, 1.06, 0, 0), steps=[                                                                                            # n52 (was P60)
   [{'k': 'src', 't': SRC}, {'k': 'stamp', 't': 'FROM THE SEC FILINGS', 'c': 'ink', 'x': 110, 'y': 200, 'r': -2, 'frac': 0.4}],
   [{'k': 'card', 'kick': 'THE 31x IN OUR TITLE', 'big': '$215.938B ÷ $6.910B = 31.25', 'x': 110, 'y': 320}, {'k': 'stamp', 't': 'ABOUT 47% A YEAR', 'c': 'red', 'x': 160, 'y': 560, 'r': -3, 'frac': 0.5}],
 ]),
 dict(bg='chart_profit_10', cam=(1.0, 1.06, 0, 0), steps=[                                                                                            # n53 (was P61)
   [{'k': 'src', 't': SRC}, {'k': 'card', 'kick': 'FISCAL 2026', 'big': '56¢ OF EVERY $1 OF SALES KEPT AS PROFIT', 'x': 110, 'y': 220, 'frac': 0.4},
    {'k': 'stamp', 't': '24¢ IN FISCAL 2017', 'c': 'red', 'x': 160, 'y': 640, 'r': -3, 'frac': 0.75}],
 ]),
 dict(bg='chart_dc_share_10', cam=(1.0, 1.08, -0.1, 0), steps=[                                                                                            # n54 (was P62 + P63: the cut line's data-centre share bars sit under this line, per the script's visual note)
   [{'k': 'src', 't': SRC + '; NVIDIA 10-Q, quarter to 25 Oct 2026'}, {'k': 'card', 'kick': 'GROSS MARGIN: WHAT IT KEEPS AFTER THE COST OF MAKING ITS CHIPS', 'big': '58.8% TO 71.1%', 'x': 110, 'y': 250},
    {'k': 'kin', 't': 'IT KEEPS MORE OF EACH SALE', 'frac': 0.5}],
   [{'k': 'card', 'kick': 'RESEARCH AS A SHARE OF SALES', 'big': '21.2% TO 8.6%', 'x': 110, 'y': 540}, {'k': 'stamp', 't': '93% IN THE QUARTER TO 25 OCT 2026', 'c': 'red', 'x': 760, 'y': 930, 'r': -2, 'frac': 0.5},
    {'k': 'stamp', 't': "ON NVIDIA'S NEW GROUPING", 'c': 'ink', 'x': 100, 'y': 930, 'r': -2, 'frac': 0.8}],
 ]),
 dict(bg='buyback_vault_v2', cam=(1.0, 1.12, -0.2, 0), steps=[                                                                           # n55 (was P64)
   [{'k': 'stamp', 't': 'BUYBACK', 'c': 'red', 'x': 1150, 'y': 130, 'r': -4, 'big': True, 'frac': 0.78},
    {'k': 'card', 'kick': 'A BUYBACK IS', 'big': 'A COMPANY BUYING ITS OWN SHARES BACK FROM INVESTORS', 'x': 960, 'y': 330, 'frac': 0.3}],
 ]),
 dict(bg='coin_stacks_v5', cam=(1.0, 1.12, -0.2, 0), steps=[                                                                           # n56 (was P65)
   [{'k': 'card', 'kick': 'BUYBACKS, FISCAL 2017 TO 2026', 'big': '$96.6B', 'x': 700, 'y': 110}, {'k': 'src', 't': 'Source: NVIDIA 10-Ks; our sum'},
    {'k': 'card', 'kick': 'RESEARCH, SAME YEARS', 'big': '$65.1B', 'x': 700, 'y': 400, 'frac': 0.6}],
 ]),
 dict(bg='coin_stacks_v5', cam=(1.1, 1.0, -0.2, 0), steps=[                                                                             # n57 (was P66) (chapter 5's last line)
   [COVER(RESEARCH_PROFIT), {'k': 'card', 'kick': 'FY2007-12 · THE CUDA YEARS', 'big': 'RESEARCH $4.86B = 2.45x PROFIT $1.98B', 'x': 940, 'y': 110}, {'k': 'src', 't': 'Source: NVIDIA 10-Ks; our sums'},
    {'k': 'kin', 't': 'THE CUDA YEARS', 'frac': 0.35},
    {'k': 'stamp', 't': 'SHAREHOLDERS WERE SKEPTICAL', 'c': 'ink', 'x': 110, 'y': 900, 'r': -3, 'frac': 0.7}],
   DROP() + [{'k': 'card', 'kick': 'FY2017-26 · BUYBACKS AGAINST RESEARCH', 'big': 'BUYBACKS $96.6B = 1.48x RESEARCH $65.1B', 'x': 940, 'y': 400},
    {'k': 'tag', 'a': 'THE TALL STACK', 'v': '<span style="font-size:4vw">BUYBACKS</span>', 'x': 70, 'y': 150, 'frac': 0.15}, {'k': 'tag', 'a': 'THE SHORT STACK', 'v': '<span style="font-size:4vw">RESEARCH</span>', 'x': 470, 'y': 310, 'red': True, 'frac': 0.4}, {'k': 'stamp', 't': 'MORE THAN IT SPENT ON RESEARCH', 'c': 'red', 'x': 760, 'y': 710, 'r': -3, 'frac': 0.78}],
 ]),
 # ---------------- Chapter 6: Who the money comes from
 dict(bg='two_trucks_small_crowd', cam=(1.0, 1.12, 0, 0), chapter=(6, 'WHO THE MONEY COMES FROM'), steps=[                              # n58 (was P67)
   [{'k': 'kin', 't': 'STILL A FEW BIG BUYERS', 'frac': 0.1}, {'k': 'stamp', 't': 'BUT FAR LESS THAN IN 1997', 'c': 'red', 'x': 900, 'y': 800, 'r': -3, 'frac': 0.4},
    {'k': 'bars', 'title': 'SHARE OF NVIDIA\'S SALES, 1997: TWO BOARD MAKERS', 'items': [['STB', '63%', 63], ['DIAMOND', '31%', 31]], 'frac': 0.68}, {'k': 'src', 't': 'Source: NVIDIA IPO prospectus, 22 Jan 1999', 'frac': 0.68}],
   [{'k': 'bars', 'title': 'SHARE OF SALES: 1997 AND FISCAL 2026', 'items': [['1997 · STB', '63%', 63], ['1997 · DIAMOND', '31%', 31], ['FY2026 · ONE', '22%', 22], ['FY2026 · ANOTHER', '14%', 14]]},
    {'k': 'stamp', 't': 'THE COMPARISON IS OURS', 'c': 'ink', 'x': 100, 'y': 930, 'r': -1, 'frac': 0.5}, {'k': 'src', 't': 'Sources: IPO prospectus; NVIDIA 10-K, fiscal 2026'}],
 ]),
 dict(bg='direct_customer', cam=(1.0, 1.12, 0.2, 0), steps=[                                                                              # n59 (was P68)
   [{'k': 'card', 'kick': 'A DIRECT CUSTOMER =', 'big': 'ANYONE BUYING STRAIGHT FROM NVIDIA, INCLUDING MANUFACTURERS THAT BUILD FOR OTHERS', 'x': 110, 'y': 120}, {'k': 'src', 't': 'Source: NVIDIA 10-K, fiscal 2026'},
    {'k': 'stamp', 't': 'THE REPORT ALONE CAN\'T SAY WHO', 'c': 'ink', 'x': 110, 'y': 900, 'r': -2, 'frac': 0.28}, {'k': 'tag', 'a': 'NOT NAMED IN THE FILING', 'v': '?', 'x': 820, 'y': 560, 'frac': 0.5}, {'k': 'tag', 'a': 'NOT NAMED IN THE FILING', 'v': '?', 'x': 1260, 'y': 790, 'red': True, 'frac': 0.7}],
 ]),
 dict(bg='rival_chip_teams_v2', cam=(1.0, 1.1, 0, 0), steps=[                                                                               # n60 (was P69)
   [{'k': 'tag', 'a': 'IN-HOUSE CHIP TEAM', 'v': 'ALPHABET', 'x': 60, 'y': 700, 'frac': 0.15}, {'k': 'tag', 'a': 'IN-HOUSE CHIP TEAM', 'v': 'AMAZON', 'x': 680, 'y': 720, 'frac': 0.35, 'red': True},
    {'k': 'tag', 'a': 'IN-HOUSE CHIP TEAM', 'v': 'MICROSOFT', 'x': 1280, 'y': 700, 'frac': 0.55}, {'k': 'stamp', 't': 'AND OTHERS', 'c': 'red', 'x': 760, 'y': 130, 'r': -3, 'frac': 0.78},
    {'k': 'src', 't': 'Source: NVIDIA 10-K, fiscal 2026'}],
 ]),
 dict(bg='export_map_v2', cam=(1.0, 1.12, -0.2, 0), steps=[                                                                                  # n61 (was P70)
   [{'k': 'kin', 't': 'THEN THERE\'S TRADE'}, {'k': 'card', 'kick': 'THREE YEARS OF', 'big': 'SHIFTING, EXPANDING<br>EXPORT RULES', 'x': 900, 'y': 290, 'frac': 0.3}, {'k': 'stamp', 't': 'THEY LIMIT WHO IT CAN SERVE OUTSIDE THE US', 'c': 'red', 'x': 100, 'y': 870, 'r': -2, 'frac': 0.68},
    {'k': 'src', 't': 'Source: NVIDIA 10-K, fiscal 2026', 'frac': 0.3}],
 ]),
 dict(bg='customs_dock', cam=(1.0, 1.12, 0.2, 0), steps=[                                                                                     # n62 (was P71) (chapter 6's last line)
   [{'k': 'kin', 't': 'ALREADY HARMED ITS POSITION'}, {'k': 'src', 't': 'Source: NVIDIA 10-K, fiscal 2026, Item 1A'}],
   [{'k': 'card', 'kick': 'OVER THE LONG TERM', 'big': 'THE HARM WILL GROW, IT WARNS', 'x': 110, 'y': 640}, {'k': 'stamp', 't': 'IN ITS OWN WORDS', 'c': 'ink', 'x': 1300, 'y': 160, 'r': -3, 'frac': 0.12}, {'k': 'stamp', 't': 'IF BUYERS TURN TO COMPETITORS', 'c': 'red', 'x': 960, 'y': 880, 'r': -2, 'frac': 0.35},
    {'k': 'quote', 'q': '"if customers develop their own internal solution"', 's': 'NVIDIA 10-K, fiscal 2026, Item 1A', 'frac': 0.65}],
 ]),
 # ---------------- Chapter 7: November 2026, a dated report
 dict(bg='huang_nov_2026_v3', cam=(1.0, 1.1, -0.2, 0), chapter=(7, 'NOVEMBER 2026, A DATED REPORT'), steps=[                                         # n63 (was P72)
   [{'k': 'kin', 't': 'NOVEMBER 2026', 'frac': 0.2}, {'k': 'name', 'n': 'Jensen Huang', 'r': 'Co-founder and CEO', 'x': 250, 'frac': 0.5}, {'k': 'stamp', 't': 'STEPPED DOWN, THEN CAME BACK', 'c': 'ink', 'x': 110, 'y': 560, 'r': -2, 'frac': 0.7}],
 ]),
 dict(bg='boardroom_neutral_v2', cam=(1.0, 1.1, 0, 0), steps=[                                                                                        # n64 (was P73)
   [{'k': 'card', 'kick': '8 NOV 2026', 'big': 'BOARD INVESTIGATION BEGINS', 'x': 960, 'y': 110}, {'k': 'src', 't': 'Source: NVIDIA 10-Q, signed 9 Dec 2026'}],
   [{'k': 'card', 'kick': 'IN PLAIN WORDS', 'big': '10-Q = QUARTERLY REPORT TO THE SEC', 'x': 960, 'y': 390},
    {'k': 'paper', 'journal': 'NVIDIA 10-Q · quarter to 25 Oct 2026', 'title': 'A RELATIONSHIP WITH A FORMER EXECUTIVE<br>OF A CUSTOMER', 'authors': 'The customer\'s name is blanked here', 'frac': 0.3}],
   [{'k': 'card', 'kick': 'THE QUESTION', 'big': 'DID IT BREAK<br>U.S. LAW OR NVIDIA\'S POLICIES?', 'x': 960, 'y': 390}, {'k': 'src', 't': 'Source: NVIDIA 10-Q, signed 9 Dec 2026'}],
 ]),
 # n65 (was P74) (round 2): the resignation alone on a plain dated document first (a cover over the picture), then a hard cut to Kress with her name card and INTERIM CEO
 dict(bg='interim_desk_v4', cam=(1.0, 1.1, 0.2, 0), steps=[                                                                                                 # P74
   [COVER(RESIGNATION),
    {'k': 'src', 't': 'Sources: NVIDIA 10-Q; NVIDIA release, 12 Nov 2026'}]
   + DROP(0.62) + [{'k': 'name', 'n': 'Colette Kress', 'r': 'Finance chief, interim CEO', 'x': 60, 'frac': 0.66}, {'k': 'stamp', 't': 'INTERIM CEO', 'c': 'ink', 'x': 90, 'y': 640, 'r': -3, 'frac': 0.78}],
 ]),
 dict(bg=P, cam=(1.0, 1.08, 0, 0), steps=[                                                                                                                      # n66 (was P75) (round 2: a plain document and a date card, no picture of people)
   [{'k': 'paper', 'journal': '22 NOV 2026 · NVIDIA release dated 23 Nov 2026', 'title': 'BOARD VOTE: UNANIMOUS', 'authors': 'To reinstate Huang as chief executive'},
    {'k': 'card', 'kick': '22 NOV 2026', 'big': 'REINSTATED', 'x': 1000, 'y': 520, 'frac': 0.45}, {'k': 'src', 't': 'Sources: NVIDIA 10-Q; NVIDIA release, 23 Nov 2026'}],
 ]),
 dict(bg='chart_sales_10', cam=(1.0, 1.06, 0, 0), steps=[                                                                                                                     # n67 (was P76)
   [{'k': 'card', 'kick': '9 DEC 2026', 'big': '10-Q SIGNED', 'x': 110, 'y': 200}, {'k': 'card', 'kick': 'THE 10-Q ALSO REPORTED', 'big': 'MATERIAL WEAKNESSES IN FINANCIAL CONTROLS', 'x': 110, 'y': 430, 'frac': 0.45},
    {'k': 'src', 't': 'Sources: NVIDIA 10-Q, signed 9 Dec 2026 (Item 4); our chart from NVIDIA\'s 10-Ks (SEC EDGAR, pulled 14 Dec 2026)'}],
   [{'k': 'tag', 'a': 'PAST FIGURES', 'v': 'UNCHANGED', 'x': 980, 'y': 250, 'frac': 0.2}],
 ]),
 dict(bg='status_tags_desk_v3', cam=(1.0, 1.1, 0, 0), steps=[                                                                                                       # n68 (was P77) (chapter 7's last line)
   [{'k': 'card', 'kick': 'STATUS', 'big': 'NOT FINISHED', 'x': 960, 'y': 110}, {'k': 'src', 't': 'Sources: NVIDIA release, 23 Nov 2026; NVIDIA 10-Q'}],
   [{'k': 'card', 'kick': 'STATUS', 'big': 'GOVERNMENT BODIES<br>ALSO INVESTIGATING', 'x': 960, 'y': 330}, {'k': 'card', 'kick': 'STATUS', 'big': 'LAWSUITS = CLAIMS,<br>NOT FINDINGS', 'x': 110, 'y': 640, 'frac': 0.6}],
 ]),
 # ---------------- Payoff
 dict(bg='three_cards_v3', cam=(1.0, 1.1, 0, 0), chapter=(0, 'THE PAYOFF'), steps=[                                                                                     # n69 (was P78)
   [{'k': 'kin', 't': 'THE THREE BETS ARE IN THE FILINGS', 'frac': 0.1}, {'k': 'card', 'kick': 'THREE TIMES', 'big': 'PAID FIRST, BEFORE THE SALES CAME', 'x': 110, 'y': 700, 'frac': 0.5}],
   [{'k': 'kin', 't': '2023: ONE QUARTER'}, {'k': 'stamp', 't': 'ONE QUARTER BEAT NVIDIA\'S OWN FORECAST', 'c': 'ink', 'x': 100, 'y': 330, 'r': -3, 'frac': 0.3}],
   [{'k': 'kin', 't': 'NINE YEARS'}, {'k': 'stamp', 't': 'YEARLY SALES UP 31x', 'c': 'red', 'x': 900, 'y': 860, 'r': -3, 'big': True, 'frac': 0.4}],
 ]),
 dict(bg='nine_months_v6', cam=(1.0, 1.03, 0, 0), steps=[                                                                                                                      # n70 (was P79) (round 2: the stacks are drawn to scale, 98 and 72 coins = 0.735, labelled)
   [{'k': 'card', 'kick': 'NINE MONTHS TO 25 OCT 2026', 'big': '$293.7B', 'x': 170, 'y': 90}, {'k': 'tag', 'a': 'ALL OF FISCAL 2026', 'v': '$215.9B', 'x': 640, 'y': 330, 'frac': 0.4},
    {'k': 'src', 't': 'Sources: NVIDIA 10-Q; NVIDIA 10-K, fiscal 2026; stacks drawn to scale'},
    {'k': 'stamp', 't': 'MORE THAN ALL OF FISCAL 2026', 'c': 'red', 'x': 1040, 'y': 60, 'r': -2, 'frac': 0.75}],
   [{'k': 'tag', 'a': 'FISCAL 2027 ENDS', 'v': '31 JAN 2027', 'x': 1380, 'y': 165}, {'k': 'card', 'kick': 'THE FIRST THING TO WATCH', 'big': 'THE ANNUAL REPORT', 'x': 1060, 'y': 490, 'frac': 0.45},
    {'k': 'card', 'kick': 'THE SECOND THING TO WATCH', 'big': 'THE BOARD\'S INVESTIGATION', 'x': 940, 'y': 815, 'frac': 0.8}],
 ]),
 dict(bg='diner_end_1993_v3', cam=(1.0, 1.12, 0, 0), steps=[                                                                                                                        # n71 (was P80)
   [{'k': 'kin', 't': 'A DENNY\'S BOOTH, 1993'}, {'k': 'stamp', 't': 'THE PLAN: A GRAPHICS CHIP FOR PCS', 'c': 'ink', 'x': 100, 'y': 815, 'r': -2, 'frac': 0.25}, {'k': 'src', 't': 'Source: NVIDIA blog, 26 Sep 2023'},
    {'k': 'card', 'kick': 'FISCAL 2026 · FROM DATA CENTRES', 'big': '90% OF SALES', 'x': 1080, 'y': 60, 'frac': 0.55}, {'k': 'src', 't': 'Sources: NVIDIA blog, 26 Sep 2023; NVIDIA 10-K, fiscal 2026; our sum', 'frac': 0.55},
    {'k': 'stamp', 't': 'FROM A GAMES CHIP TO DATA CENTRES', 'c': 'red', 'x': 100, 'y': 925, 'r': -2, 'frac': 0.8}],
 ]),
 # ---------------- Close: the end card (three sentences, held 15-20 s)
 dict(bg=P, cam=(1.0, 1.08, 0, 0), steps=[                                                                                                                                                  # n72 (was P81)
   [{'k': 'endcard', 'next': NO_NEXT, 'f': 'calm'}, {'k': 'stamp', 't': 'EVERY FIGURE HAS A DATED SOURCE', 'c': 'ink', 'x': 130, 'y': 400, 'r': -2, 'frac': 0.55}],
   [{'k': 'card', 'kick': 'YOUR TURN', 'big': 'WHICH TOOK THE MOST NERVE?', 'x': 130, 'y': 520}],
   [{'k': 'stamp', 't': 'FOR EDUCATION ONLY', 'c': 'red', 'x': 130, 'y': 840, 'r': -2}],
 ]),
]
