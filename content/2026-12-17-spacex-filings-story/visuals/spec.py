# Picture plan for the BODY of the SpaceX video (script draft 3o). HEADER written by the lead art-director, 19 Dec 2026.
# The 59 entries (one per script paragraph after the hook, in order) live in visuals/parts/NN_*.py; see parts/README.md for the ranges.
# Shared helpers below are the ONLY place figures/colours/covers are defined; parts import them with:  from spec import *   (see README).
# Steps: step i appears with sentence i; an overlay with 'frac' appears that far into its sentence. Engine limits (page_tmpl.html):
#   cards: last 3 kept per paragraph (a COVER is a card); stamps: last 2; quote, kin, name, src, note, face: 1 each; tags: all.
import pathlib, runpy
HOOK_PARAGRAPHS = 4   # script paragraphs 0-3 are the hook; spec index 0 = script paragraph 4 (Promise, 1 sentence)
P = 'paper'           # the plain paper page (the only background that may be used more than twice)
HERE = pathlib.Path(__file__).resolve().parent
# ---- sources: one constant per claim group (R12: the on-screen source line = the script note's Source:)
SRC_Q3 = 'Source: SpaceX Q3 2026 release; 10-Q'
SRC_424 = 'Source: SpaceX 424B4, 11 Jun 2026'
SRC_NASA = 'Source: NASA SP-2014-617'
SRC_FAA = 'Source: FAA launch reports'
# ---- COVER / DROP / IMG: a full-frame picture swapped in INSIDE a paragraph (copied from the NVIDIA video; tilt cancelled exactly).
# A cover is a card, so at most 3 per paragraph, and never mix other cards in a paragraph that uses covers beyond the 3-card limit.
# Sizes are vw/vh sums on purpose: contract_check NUMBERS would read px values as numbers drawn on screen.
def COVER(inner):
    return {'k': 'card', 'kick': '', 'x': 828, 'y': 456, 'big': '</div><div style="width:9vw;height:9vh;position:relative"><div style="position:absolute;z-index:-1;left:calc(5%*9 + 5%);top:calc(5%*9 + 5%);width:calc(9vw*9 + 9vw*3);height:calc(9vh*9 + 9vh*3);transform:translate(calc(-5%*9 - 5%),calc(-5%*9 - 5%)) rotate(1.2deg);overflow:hidden">' + inner + '</div></div><div>'}
def DROP(frac=None):   # three empty off-screen cards push a cover out of the 3-card window (a hard cut back to the background)
    return [dict({'k': 'card', 'kick': '', 'big': '', 'x': 3000 + i * 10, 'y': 3000}, **({'frac': frac} if frac else {})) for i in range(3)]
def IMG(name):         # any picture in backgrounds/ as a cover's content
    return '<img src="bg/' + name + '.jpg" style="display:block;width:calc(9vw*9 + 9vw*3);height:calc(9vh*9 + 9vh*3);object-fit:cover">'
def CV(name, stage, frac=None):
    """A chart/plate cover: backgrounds/cv_<name>_<stage>.jpg made by charts.py (same pixels as the matching bg CH(name, stage)). Returns an overlay dict."""
    d = COVER(IMG(f'cv_{name}_{stage}'))
    if frac: d['frac'] = frac
    return d
def CH(name, stage):   # background name of a chart picture, for dict(bg=CH('cots', 0), cam=NOCAM, ...)
    return f'ch_{name}_{stage}'
def BG(name):          # a background used as a cover's picture (e.g. a drawn scene swapped in mid-paragraph)
    return COVER(IMG(name))
NOCAM = (1.0, 1.0, 0, 0)       # charts: no camera move (the chart must not crop or drift)
SLOW = (1.0, 1.08, 0, 0)       # drawn scenes: gentle push-in
SLOWER = (1.0, 1.05, 0.2, 0.1)
# ---- charts.py: what each chart picture is (name -> stages). Drawn to scale, labelled, >= 90 px inside the frame.
#   cots(2) starlink_sales(2) starlink_profit(2) rocket_sales(2) two2025(2) group_sales(2) ai_vs_starlink(3) ipo(3) q3(2) q3seg(2) ops9(2) gap(2) cash(2)
#   perdollar(3) nine(4) backlog(3) launches(2) revsub(3) good(3) reuse(2) attempts(2) reasons(3) compute(1) words(2) payers(3)
# ---- overlay helpers (positions keep every overlay >= 32 px inside every edge; the chapter band covers y > 910 for the first 3 s)
def kin(t, frac=None):                  return _f({'k': 'kin', 't': t}, frac)
def src(t, frac=None):                  return _f({'k': 'src', 't': t}, frac)
def note(t, big=True, frac=None):       return _f({'k': 'note', 't': t, 'big': big}, frac)   # big=True: 34 px boxed note (phone legible)
def stamp(t, c='ink', x=110, y=300, r=-3, big=False, frac=None): return _f({'k': 'stamp', 't': t, 'c': c, 'x': x, 'y': y, 'r': r, **({'big': True} if big else {})}, frac)
def card(kick, big, x=110, y=300, frac=None): return _f({'k': 'card', 'kick': kick, 'big': big, 'x': x, 'y': y}, frac)
def tag(a, v, x, y, red=False, frac=None):    return _f({'k': 'tag', 'a': a, 'v': v, 'x': x, 'y': y, **({'red': True} if red else {})}, frac)
def quote(q, s, frac=None):             return _f({'k': 'quote', 'q': q, 's': s}, frac)
def name(n, r, frac=None):              return _f({'k': 'name', 'n': n, 'r': r}, frac)   # a name card only: NO drawn likeness of a real person (P24)
def face(f, frac=None):                 return _f({'k': 'face', 'f': f}, frac)          # the Analyst (our own character)
def chap(n, t, frac=None):              return _f({'k': 'chap', 'n': n, 't': t}, frac)
def blocks(items, frac=None):           return _f({'k': 'blocks', 'items': items}, frac)
def split2(a, b, frac=None):            return _f({'k': 'split2', 'a': a, 'b': b}, frac)
def pie(pct, a, b, title, frac=None):   return _f({'k': 'pie', 'pct': pct, 'a': a, 'b': b, 'title': title}, frac)
def bars(title, items, frac=None):      return _f({'k': 'bars', 'title': title, 'items': items}, frac)   # items [label, text, value]; width = value x 9.5 px; first bar red
def endcard(nxt, f='calm', frac=None):  return _f({'k': 'endcard', 'next': nxt, 'f': f}, frac)
def _f(d, frac):
    if frac: d['frac'] = frac
    return d
# The end card names no next video (the script names none): cover the engine's 'NEXT VIDEO' panel with a paper block (copied from the NVIDIA spec).
NO_NEXT = '<div style="position:absolute;inset:-44px;background:#F7F5F0"></div>'
# ---- chapter titles for the band (kept short enough for one line)
CH_TITLES = {1: 'PAID STEP BY STEP', 2: 'A CUSTOMER, THEN A ROCKET THAT COMES BACK', 3: 'THE DISH PAYS', 4: 'A THIRD BUSINESS, AND A SHARE SALE',
             5: 'THE THIRD QUARTER OF 2026', 6: 'WHAT SPACEX SAYS IT IS BUILDING', 7: 'WHAT COULD GO WRONG'}
def build_spec():
    """Concatenate the four parts in order (used by the engine through SPEC below)."""
    out = []
    for f in sorted((HERE / 'parts').glob('[0-9][0-9]_*.py')):
        out += runpy.run_path(str(f), init_globals={k: v for k, v in globals().items() if not k.startswith('__')})['ENTRIES']
    return out
SPEC = build_spec()
