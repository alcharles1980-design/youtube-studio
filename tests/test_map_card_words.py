"""stills_prep.plain_card (pictures review r13 finding 13, PILOT_LESSONS 134): map.md prints a picture card's words, never its raw HTML. Run: python3 tests/test_map_card_words.py"""
import pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'pipeline/qa'))
import stills_prep as sp
fails = []
raw = '</div><div style="width:9vw"><div style="position:absolute"><img src="bg/cv_salestwo_0.jpg" style="display:block"></div></div><div>'
out = sp.plain_card(raw, lambda n: 'words of ' + n)
if '<' in out or 'div' in out or out != 'PICTURE words of cv_salestwo_0': fails.append(f'cover card: {out!r}')
if sp.plain_card('13.7B TO 27.1B') != '13.7B TO 27.1B': fails.append('plain text unchanged')
if '<' in sp.plain_card('<b>bold</b> text'): fails.append('other markup stripped')
print('\n'.join(fails) if fails else 'map card words test: all good'); sys.exit(1 if fails else 0)
