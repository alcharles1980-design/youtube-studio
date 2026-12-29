"""Script -> lines.json for Chatterbox: split sentences, narrator normalisation (say.py), Chatterbox respellings, numbers to words.
usage: python prep_lines.py script.md lines.json [--pronounce voice/pronounce.json]
Per-video respellings live in the video's own voice/pronounce.json (default: voice/pronounce.json beside the script; optional):
  {"respell": {"Siemens": "SEE-mens"},      applied to the text before numbers become words (whole words)
   "after":   {"NV one": "N-V one"},    applied to the finished spoken text (plain replace)
   "splitter": "v1"}                    OPTIONAL, only for a video voiced before 14 Dec 2026 (the Buffett pilot): the old sentence splitter (also splits after
                                        a colon) and the old number rule (swallows a comma after a number), so its saved lines.json prepares byte for byte.
                                        A new video leaves it out and gets the current behaviour (the template's file has none).
This file holds only the general rules (Chatterbox misreadings that hit any video)."""
import re, json, sys
import pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / '.claude/skills/capital-unwrapped-brand/scripts'))
from say import normalize
from num2words import num2words
CB = {"US": "U.S."}   # Chatterbox can read "US" as "us". Company and product names go in the video's own voice/pronounce.json, never here.
PRON = {'respell': {}, 'after': {}, 'splitter': 'v2'}
def load_pron(path):
    """Read one video's pronounce.json into PRON (missing file = nothing extra)."""
    PRON['respell'], PRON['after'], PRON['splitter'] = {}, {}, 'v2'
    if path and pathlib.Path(path).exists():
        d = json.load(open(path)); PRON['respell'].update(d.get('respell', {})); PRON['after'].update(d.get('after', {}))
        if d.get('splitter', 'v2') not in ('v1', 'v2'): sys.exit(f'PREP LINES: {path}: "splitter" must be "v1" (old videos only) or "v2"')
        PRON['splitter'] = d.get('splitter', 'v2')
MONTHS = 'January|February|March|April|May|June|July|August|September|October|November|December'
def spoken_dates(t):
    """A day and month are said as a narrator says them: "22 January" -> "the twenty-second of January",
    "January 22" -> "January the twenty-second". A bare cardinal ("twenty-two January") is rushed by the voice and heard
    as "twenty two" with the month lost (NVIDIA v1, 9 dates; Albert 17 Dec 2026). "the" is not doubled after "the"."""
    def dm(m):
        lead = '' if (t[:m.start()].split() or [''])[-1].lower() == 'the' else 'the '
        return lead + num2words(int(m.group(1)), to='ordinal') + ' of ' + m.group(3)
    DAY = r'(3[01]|[12]\d|[1-9])'     # 1-31 only: "0 March" is not a date (17 Dec 2026 review)
    t = re.sub(r'(?<![\d.,])\b' + DAY + r'(st|nd|rd|th)?(?: of)? (' + MONTHS + r')\b', dm, t)
    t = re.sub(r'\b(' + MONTHS + r') ' + DAY + r'(st|nd|rd|th)?\b(?![\d.,]\d)(?!,? ?\d{3})(?! (?:' + MONTHS + r'))(?! (?:times|years?|days?|weeks?|months?|people|percent|per|%))',
               lambda m: m.group(1) + ' the ' + num2words(int(m.group(2)), to='ordinal'), t)
    return t
def say(t):
    t = normalize(t)
    for k, v in {**CB, **PRON['respell']}.items(): t = re.sub(r"\b" + re.escape(k) + r"(?!\w)", v, t)
    if PRON['splitter'] != 'v1': t = spoken_dates(t)   # "22 January" -> "the twenty-second of January" (flaw V14, Albert 17 Dec 2026)
    t = re.sub(r'(\d+)(st|nd|rd|th)\b', lambda m: num2words(int(m.group(1)), to='ordinal'), t)
    def spoken(m):   # how a narrator says it: "a hundred and seventy-six", "the same hundred dollars"
        x = m.group(0).replace(',', '')
        w = num2words(float(x)) if '.' in x else num2words(int(x))
        pre = t[m.start() - 1] if m.start() else ''
        post = t[m.end()] if m.end() < len(t) else ''
        if pre.isalpha():      # a code such as H100, B200, GB200: no "a" in front ("Ha hundred"), a space after the letters
            return ' ' + w + (' ' if post.isalpha() else '')
        if post.isalpha():     # 3M, 401k: a space before the letters
            w += ' '
        before = t[:m.start()].split()[-1].lower() if t[:m.start()].split() else ''
        if before in ('the', 'same', 'those', 'these', 'his', 'its', 'their', 'our', 'your'):
            return re.sub(r'^one (hundred|thousand)', r'\1', w)
        return re.sub(r'^one (hundred|thousand)', r'a \1', w)
    if PRON['splitter'] == 'v1': t = re.sub(r'\d[\d,]*(?:\.\d+)?', spoken, t)   # old rule: a comma after a number is swallowed ("under a hundred the policies")
    else: t = re.sub(r'\d{1,3}(?:,\d{3})+(?:\.\d+)?|\d+(?:\.\d+)?', spoken, t)   # a comma after a number stays a comma ("the NV1, came out")
    for k, v in PRON['after'].items(): t = t.replace(k, v)
    return t
SPLIT = r'(?<=[.?!])\s+(?=[A-Z0-9"])'   # not at a colon: "said:" + a quote is one sentence, and spec writers count it as one
SPLIT_V1 = r'(?<=[.?!:])\s+(?=[A-Z0-9"])'   # the splitter before 14 Dec 2026 (splitter "v1": the Buffett pilot only)
def prep(script_text):
    s = script_text.split('\n## Changes')[0].split('\n## Sources')[0]
    rows = []; sec = None; p = -1
    for line in s.splitlines():
        if line.startswith('## '): sec = line[3:]; continue
        m = re.match(r'\[([^\]]*)\]\s*(.*)', line)
        if m and sec:
            p += 1
            for si, x in enumerate([x for x in re.split(SPLIT_V1 if PRON['splitter'] == 'v1' else SPLIT, m.group(2)) if x.strip()]):
                rows.append({'p': p, 's': si, 'sec': sec, 'vis': m.group(1), 'text': x, 'say': say(x)})
    return rows
def main(argv):
    args = list(argv); pron = None
    if '--pronounce' in args: i = args.index('--pronounce'); pron = args[i + 1]; del args[i:i + 2]
    if len(args) != 2: sys.exit(__doc__)
    load_pron(pron or pathlib.Path(args[0]).resolve().parent / 'voice/pronounce.json')
    rows = prep(open(args[0]).read())
    # a [picture note] with no words after it gives its paragraph no sentence, and the film's builder then breaks (i149, 19 Dec 2026)
    mute = [n for n, l in enumerate(open(args[0]).read().split('\n## Changes')[0].split('\n## Sources')[0].splitlines(), 1) if rows and re.fullmatch(r'\[[^\]]*\]\s*', l)]
    if mute: sys.exit(f'PREP LINES: line {", ".join(map(str, mute))} of {args[0]} is a picture note with no spoken words after it: move the note into a neighbouring paragraph')
    if not rows: sys.exit(f'PREP LINES: no spoken paragraphs found in {args[0]} (a paragraph is a line that starts [box] under a ## section): check the script')
    json.dump(rows, open(args[1], 'w'), indent=0); print(len(rows), 'sentences')
if __name__ == '__main__': main(sys.argv[1:])
