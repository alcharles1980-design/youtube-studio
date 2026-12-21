"""pipeline/qa/card_overlap.py (pictures review r13 findings 3 and 4, PILOT_LESSONS 130): a subtitle printed over a headline fails; a kicker wider than its card fails; words inside their
card pass; text hidden under a later filled box is ignored; letter spacing counts in the width. Run: python3 tests/test_card_overlap.py"""
import pathlib, sys
from PIL import Image, ImageDraw, ImageFont
ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'pipeline/qa'))
import card_overlap as co
fails = []
def expect(c, m):
    if not c: fails.append(m)
d = ImageDraw.Draw(Image.new('RGB', (1920, 1080)))
import pathlib as _pl
INTER = str(_pl.Path(__file__).resolve().parent.parent / 'env/fonts/Inter-ExtraBold.otf'); ANTON = str(_pl.Path(__file__).resolve().parent.parent / 'env/fonts/Anton-Regular.ttf')      # the repo's bundled fonts (OFL): the same on every machine
fi, fa = ImageFont.truetype(INTER, 40), ImageFont.truetype(ANTON, 210)
# 1. the old big-number card: the 210 px headline's ink runs 65 px below its line, so a subtitle placed one line (218 px) lower prints over it
head = co.text_box(d, (50, 100), '$13.7B TO $27.1B', fa, 'la'); sub_bad = co.text_box(d, (50, 100 + 210 + 8 + 12), 'ALMOST DOUBLE', fi, 'la')
sub_ok = co.text_box(d, (50, 100 + 210 + 8 + 65 + 12), 'ALMOST DOUBLE', fi, 'la')
msgs = co.analyse([(head, '$13.7B TO $27.1B', False, 0), (sub_bad, 'ALMOST DOUBLE', False, 0)], [])
expect(msgs and 'prints over' in msgs[0], f'subtitle over headline must fail: {msgs} {head} {sub_bad}')
expect(not co.analyse([(head, '$13.7B TO $27.1B', False, 0), (sub_ok, 'ALMOST DOUBLE', False, 0)], []), 'subtitle below the ink must pass')
# 2. a letter-spaced kicker is wider than textlength says, and a kicker past the card edge fails
s = 'NEW SATELLITES (STARLINK V3, A PLAN)'
plain, spaced = co.text_box(d, (100, 100), s, fi, 'la'), co.text_box(d, (100, 100), s, fi, 'la', 2)
expect(spaced[2] - plain[2] >= 2 * (len(s) - 1) - 1, f'letter spacing counted: {plain} {spaced}')
card = (80, 60, int(plain[2]) + 20, 400)       # sized to the unspaced text: the spaced kicker spills out
expect(co.analyse([(spaced, s, True, 1)], [card]) and 'card it sits in ends' in co.analyse([(spaced, s, True, 1)], [card])[0], 'kicker past the card must fail')
expect(not co.analyse([(plain, s, True, 1)], [(80, 60, int(plain[2]) + 80, 400)]), 'kicker inside the card passes')
# 3. a highlight strip (short) is not a card; a shadow of the same size is passed over for the card drawn on it
expect(not co.analyse([((110, 100, 400, 140), 'word', False, 0)], [(100, 95, 200, 150)]), 'a strip under 150 px high is not a card')
expect(not co.analyse([((110, 100, 400, 140), 'word', False, 2)], [(120, 120, 520, 420), (100, 100, 500, 400)]), 'card drawn after its shadow')
# 4. text hidden under a later filled box (a stage that redraws its box) is not judged
a, b = (900, 400, 1500, 440), (900, 410, 1500, 450)
expect(not co.analyse([(a, 'old line', False, 0), (b, 'old line two', False, 0)], [(890, 390, 1510, 460)], [0]), 'covered text ignored')
expect(co.analyse([(a, 'line', False, 1), (b, 'line two', False, 1)], [(890, 390, 1510, 460)], [0]), 'text drawn after the box is judged')
# 5. the SpaceX video's own charts and panels (only where its files are in this checkout)
v = ROOT / 'content/2026-12-17-spacex-filings-story'
if (v / 'visuals/charts.py').exists():
    fl, lines = co.run(v); expect(not fl, f'SpaceX charts and panels: {fl[:3]}')
print('\n'.join(fails) if fails else 'card_overlap test: all good'); sys.exit(1 if fails else 0)
