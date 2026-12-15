"""Script -> lines.json for Chatterbox: split sentences, narrator normalisation (say.py), Chatterbox respellings, numbers to words.
usage: python prep_lines.py script.md lines.json [--pronounce voice/pronounce.json]
Per-video respellings live in the video's own voice/pronounce.json (default: voice/pronounce.json beside the script; optional):
  {"respell": {"GEICO": "Guy-co"},      applied to the text before numbers become words (whole words)
   "after":   {"NV one": "N-V one"}}    applied to the finished spoken text (plain replace)
This file holds only the general rules (Chatterbox misreadings that hit any video)."""
import re, json, sys
import pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / '.claude/skills/capital-unwrapped-brand/scripts'))
from say import normalize
from num2words import num2words
CB = {"GEICO's": "Guy-co's", "GEICO": "Guy-co", "General Re": "General Ree", "US": "U.S."}   # Chatterbox says "GE-ico"; "Re" / "US" can be read as "re" / "us"
# GEICO / General Re are the Buffett video's names: they stay here only so that video's lines.json re-prepares byte for byte;
# move them to content/2026-12-12-buffett-real-engine/voice/pronounce.json (review 05 #8). New names go in the video's own pronounce.json.
PRON = {'respell': {}, 'after': {}}
def load_pron(path):
    """Read one video's pronounce.json into PRON (missing file = nothing extra)."""
    PRON['respell'], PRON['after'] = {}, {}
    if path and pathlib.Path(path).exists():
        d = json.load(open(path)); PRON['respell'].update(d.get('respell', {})); PRON['after'].update(d.get('after', {}))
def say(t):
    t = normalize(t)
    for k, v in {**CB, **PRON['respell']}.items(): t = re.sub(r"\b" + re.escape(k) + r"(?!\w)", v, t)
    t = t.replace("Geicos", "Guy-co's")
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
    t = re.sub(r'\d{1,3}(?:,\d{3})+(?:\.\d+)?|\d+(?:\.\d+)?', spoken, t)   # a comma after a number stays a comma ("the NV1, came out")
    for k, v in PRON['after'].items(): t = t.replace(k, v)
    return t
SPLIT = r'(?<=[.?!])\s+(?=[A-Z0-9"])'   # not at a colon: "said:" + a quote is one sentence, and spec writers count it as one
def prep(script_text):
    s = script_text.split('\n## Changes')[0].split('\n## Sources')[0]
    rows = []; sec = None; p = -1
    for line in s.splitlines():
        if line.startswith('## '): sec = line[3:]; continue
        m = re.match(r'\[([^\]]*)\]\s*(.*)', line)
        if m and sec:
            p += 1
            for si, x in enumerate([x for x in re.split(SPLIT, m.group(2)) if x.strip()]):
                rows.append({'p': p, 's': si, 'sec': sec, 'vis': m.group(1), 'text': x, 'say': say(x)})
    return rows
def main(argv):
    args = list(argv); pron = None
    if '--pronounce' in args: i = args.index('--pronounce'); pron = args[i + 1]; del args[i:i + 2]
    if len(args) != 2: sys.exit(__doc__)
    load_pron(pron or pathlib.Path(args[0]).resolve().parent / 'voice/pronounce.json')
    rows = prep(open(args[0]).read())
    if not rows: sys.exit(f'PREP LINES: no spoken paragraphs found in {args[0]} (a paragraph is a line that starts [box] under a ## section): check the script')
    json.dump(rows, open(args[1], 'w'), indent=0); print(len(rows), 'sentences')
if __name__ == '__main__': main(sys.argv[1:])
