# Picture plan for this video's BODY (every script paragraph after the hook). The hook has its own page: hook_page.py.
# A starter (13 Dec 2026): replace the example entries; keep one entry per script paragraph after the hook, in order.
HOOK_PARAGRAPHS = 4   # script paragraphs 0..N-1 are the hook: must equal len(SCENES) in hook_page.py and the voice's hook count
BUILDER = 'visuals/v5/build_scenes.py'   # the film is built from visuals/SCENES.yaml, not from SPEC below (the body's scenes are still to be written)
# Each entry: bg (a name from visuals/backgrounds/, no .jpg, or P for the plain paper page), cam (zoom from, zoom to, focus x,
# focus y), optional chapter=(n, 'TITLE') (n=0 for an unnumbered section), and steps: step i appears with sentence i
# (overlays persist within the paragraph). Any overlay can carry 'frac': 0-1 to appear that far into its sentence.
# Rules that the checks enforce (FIRST_CUT.md): a step with frac ~0.6 on every chapter's last line; each chapter's first
# cards with frac ~0.15 (the chapter title shows alone at the cut); every number on screen has a 'src' line or says example.
#
# Overlay kinds (the engine README has the full list):
#   {'k': 'kin', 't': 'HEADLINE STRIP'}                        {'k': 'card', 'kick': 'SMALL RED LINE', 'big': 'BIG WORDS', 'x': 110, 'y': 330}
#   {'k': 'stamp', 't': 'STAMP', 'c': 'red'|'ink', 'x', 'y', 'r': -4}   {'k': 'quote', 'q': 'words', 's': 'who, when'}
#   {'k': 'name', 'n': 'Name', 'r': 'role', 'x': 1250}          {'k': 'face', 'f': 'thinking'} (the Analyst; 15 faces, STYLE.md)
#   {'k': 'src', 't': 'Source: document, date'}                 {'k': 'note', 't': 'small caveat'}
#   {'k': 'bars', 'title': 'TITLE', 'items': [['LABEL', value, 'value text'], ...]}   {'k': 'pie', 'pct': 40, 'a': 'A', 'b': 'B', 'title': 'T'}
#   {'k': 'blocks', 'items': ['ONE', 'TWO', 'THREE']}           {'k': 'split2', 'a': 'LEFT', 'b': 'RIGHT'}
#   {'k': 'tag', 'a': 'small label', 'v': 'BIG VALUE', 'x', 'y', 'red': True}   {'k': 'jar', 'a': 'WORDS', 'b': 'result', 'x': 110}
#   {'k': 'chap', 'n': 1, 't': 'CHAPTER TITLE'} (a list of chapters on the intro page)
#   Scenes that draw words or numbers need their data (build.py stops if it is missing; later steps of the same kind may omit it):
#   {'k': 'timeline', 'title': 'TITLE', 'items': [['1951', 'LABEL'], ...]}  (up to 6)
#   {'k': 'float', 'show': N, 'from': K, 'at': [fractions], 'title': 'TITLE', 'src': 'Sources: ...', 'max': top value,
#    'note': 'label under the first bar', 'items': [['YEAR', value, 'value text', delay s], ...]}  (bars grow one by one; up to 6)
#   {'k': 'ruler', 'label': 'WHAT THE SCALE MEASURES', 'lo': 80, 'hi': 120, 'mid': 100, 'good': 'GOOD SIDE', 'bad': 'BAD SIDE'}, then {'k': 'rulerv', 'v': 96}
#   {'k': 'years', 'n': 38, 'good': 19, 'label': 'WHAT THE SQUARES SHOW'}
#   {'k': 'formula', 'src': 'SOURCE: ...', 'a': 'FIRST LINE', 'b': 'SECOND LINE (RED)'}
#   {'k': 'paper', 'journal': 'Journal · year', 'title': 'Study title', 'authors': 'Author, Author'}
#   {'k': 'endcard', 'next': 'THE NEXT VIDEO', 'f': 'calm'} (the last paragraph)
P = 'paper'
SPEC = [   # one entry per script paragraph after the hook (the starter script.md has 8: promise, 3 chapters, other side, payoff, two close paragraphs)
 dict(bg=P, cam=(1.0, 1.08, 0, 0), steps=[   # Promise
   [{'k': 'kin', 't': 'EXAMPLE: WHAT THIS VIDEO COVERS'}, {'k': 'chap', 'n': 1, 't': 'FIRST CHAPTER'}, {'k': 'chap', 'n': 2, 't': 'SECOND CHAPTER'}, {'k': 'chap', 'n': 3, 't': 'THIRD CHAPTER'}],
 ]),
 dict(bg=P, cam=(1.0, 1.1, 0, 0), chapter=(1, 'FIRST CHAPTER'), steps=[
   [{'k': 'card', 'kick': 'EXAMPLE', 'big': 'A FIRST FACT', 'x': 110, 'y': 330, 'frac': 0.15}, {'k': 'src', 't': 'Source: document, date'},
    {'k': 'stamp', 't': 'A LATE STEP', 'c': 'red', 'x': 1100, 'y': 700, 'r': -4, 'frac': 0.6}],
 ]),
 dict(bg=P, cam=(1.0, 1.1, 0, 0), chapter=(2, 'SECOND CHAPTER'), steps=[
   [{'k': 'timeline', 'title': 'EXAMPLE TIMELINE', 'items': [['1950', 'START'], ['1970', 'MIDDLE'], ['2000', 'NOW']], 'frac': 0.15},
    {'k': 'stamp', 't': 'A LATE STEP', 'c': 'ink', 'x': 1100, 'y': 760, 'r': -4, 'frac': 0.6}],
 ]),
 dict(bg=P, cam=(1.0, 1.1, 0, 0), chapter=(3, 'THIRD CHAPTER'), steps=[
   [{'k': 'bars', 'title': 'EXAMPLE CHART', 'items': [['A', 40, '40'], ['B', 70, '70']], 'frac': 0.15}, {'k': 'src', 't': 'Source: document, date'},
    {'k': 'face', 'f': 'thinking', 'frac': 0.6}],
 ]),
 dict(bg=P, cam=(1.0, 1.08, 0, 0), chapter=(0, 'THE OTHER SIDE'), steps=[
   [{'k': 'split2', 'a': 'FOR', 'b': 'AGAINST', 'frac': 0.15}, {'k': 'stamp', 't': 'FAIR', 'c': 'red', 'x': 1100, 'y': 760, 'r': -4, 'frac': 0.6}],
 ]),
 dict(bg=P, cam=(1.0, 1.1, 0, 0), chapter=(0, 'PAYOFF'), steps=[
   [{'k': 'card', 'kick': 'THE ANSWER', 'big': 'THE ANSWER IN FIVE WORDS', 'x': 110, 'y': 330, 'frac': 0.15},
    {'k': 'stamp', 't': 'A LATE STEP', 'c': 'red', 'x': 1100, 'y': 700, 'r': -4, 'frac': 0.6}],
 ]),
 dict(bg=P, cam=(1.0, 1.08, 0, 0), chapter=(0, 'WHAT TO WATCH'), steps=[   # Close: two things to watch next
   [{'k': 'blocks', 'items': ['FIRST THING, WITH ITS DATE', 'SECOND THING, WITH ITS DATE'], 'frac': 0.15},
    {'k': 'stamp', 't': 'A LATE STEP', 'c': 'ink', 'x': 1300, 'y': 470, 'r': -4, 'frac': 0.6}],
 ]),
 # The end card paragraph: three sentences (the next-video line, the comment question, the education-only line), so the
 # end card stays up long enough for YouTube's end screen (aim 15-20 s, proposed: channel/GROWTH.md section 4). One step for each sentence (R1).
 # 'next' must name the next video in the launch order, or one already public. Keep the stamps clear of the card (x 110-1090).
 dict(bg=P, cam=(1.0, 1.08, 0, 0), steps=[
   [{'k': 'endcard', 'next': 'THE NEXT VIDEO TITLE', 'f': 'calm'}],
   [{'k': 'stamp', 't': 'TELL US BELOW', 'c': 'red', 'x': 1190, 'y': 250, 'r': -3}],
   [{'k': 'stamp', 't': 'EDUCATION ONLY', 'c': 'ink', 'x': 1190, 'y': 400, 'r': 2}],
 ]),
]
