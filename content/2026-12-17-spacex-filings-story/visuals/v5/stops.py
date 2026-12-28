"""The three build stops of SpaceX v5 (pictures review of draft 5d): a kicker that is not "Chapter N: ...", a chart whole for too
short a time, a label whose own noun is not spoken while its picture shows. Plain functions, so tests/test_v5_builder.py can prove them."""
import re
HOLD = 2.5
norm = lambda s: re.sub(r'[^a-z0-9]', '', s.lower())
STOPWORDS = {'with', 'from', 'that', 'this', 'than', 'more', 'about', 'over', 'into', 'their', 'some', 'what', 'when', 'your'}

def kicker(sec):
    """The section name, when it may be shown over a headline; None for Promise, Payoff, Close and the like."""
    return sec if re.match(r'Chapter \d+: ', sec or '') else None

def too_short(whole):
    """whole: [(key, kind, seconds whole, seconds needed)] -> the lines that fail."""
    return [f'{k} {m} {h:.2f} s of {n:.1f}' for k, m, h, n in whole if h < n - 0.03]

def label_spoken(words, spoken, a, b):
    """words: the label; spoken: [[word, start, ...]]; a..b: the picture, same clock."""
    if words.startswith('Model:') or words.endswith('(model)'): return True      # it discloses that the picture shows a model; it names nothing that could be spoken
    stems = {norm(w)[:5] for w in words.split() if len(norm(w)) >= 3 and norm(w) not in STOPWORDS}
    said = [norm(w[0]) for w in spoken if a - 0.5 <= w[1] <= b + 0.3]
    return not stems or any(x.startswith(m) or (len(x) >= 4 and m.startswith(x)) for x in said for m in stems)

FIRST = 0.7                                                  # seconds after the picture's start at which the first figure or line begins to rise: readable by 1.0
FIGURES = ('chart', 'ring', 'timeline', 'sum', 'list')       # kinds whose parts are figures or lines
FRAMED = FIGURES + ('who', 'map', 'document')                # kinds page2.html draws an empty frame for (tests/test_v5_builder.py drives each)

def title_only(graphics):
    """graphics: [(key, kind, frame at, first part at)], seconds after the picture's start -> the lines that fail: nothing but the
    title for over 0.6 s, or a first figure later than FIRST."""
    out = []
    for k, kind, frame, first in graphics:
        bare = frame if kind in FRAMED else first
        if bare > 0.6: out.append(f'{k} {kind} only its title for {bare:.2f} s')
        elif kind in FIGURES and first > FIRST + 0.01: out.append(f'{k} {kind} first figure at {first:.2f} s')
    return out

def takeaway(headline, pic):
    """False when the box under a full-frame graphic would only say again what the graphic and the headline already say."""
    def words(g):
        if isinstance(g, dict): return [x for k, v in g.items() if k not in ('claim', 'on', 'state', 'colour', 'kind', 'view') for x in words(v)]
        if isinstance(g, list): return [x for v in g for x in words(v)]
        return [str(g)]
    tok = lambda t: {w[:5] if not w[0].isdigit() else w for w in re.findall(r'\d+(?:\.\d+)?|[a-z]{4,}', t.lower())}
    n_ = lambda t: re.sub(r'\b(one|two|three|four|five|six)\b', lambda m: str('one two three four five six'.split().index(m.group(1)) + 1), t.lower())
    new = tok(n_(pic['text']['words'])); have = tok(n_(' '.join(words(pic['graphic']) + [headline])))
    return bool(new) and len(new & have) < 0.5 * len(new)
