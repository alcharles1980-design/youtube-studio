"""Script -> lines.json for Chatterbox: split sentences, narrator normalisation (say.py), Chatterbox respellings, numbers to words.
usage: python prep_lines.py script.md lines.json"""
import re, json, sys
import pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / '.claude/skills/capital-unwrapped-brand/scripts'))
from say import normalize
from num2words import num2words
CB = {"GEICO's": "Guy-co's", "GEICO": "Guy-co", "General Re": "General Ree", "US": "U.S."}   # Chatterbox says "GE-ico"; "Re" / "US" can be read as "re" / "us"
def say(t):
    t = normalize(t)
    for k, v in CB.items(): t = re.sub(r"\b" + re.escape(k) + r"(?!\w)", v, t)
    t = t.replace("Geicos", "Guy-co's")
    t = re.sub(r'(\d+)(st|nd|rd|th)\b', lambda m: num2words(int(m.group(1)), to='ordinal'), t)
    def spoken(m):   # how a narrator says it: "a hundred and seventy-six", "the same hundred dollars"
        x = m.group(0).replace(',', '')
        w = num2words(float(x)) if '.' in x else num2words(int(x))
        before = t[:m.start()].split()[-1].lower() if t[:m.start()].split() else ''
        if before in ('the', 'same', 'those', 'these', 'his', 'its', 'their', 'our', 'your'):
            return re.sub(r'^one (hundred|thousand)', r'\1', w)
        return re.sub(r'^one (hundred|thousand)', r'a \1', w)
    t = re.sub(r'\d[\d,]*(?:\.\d+)?', spoken, t)
    return t
s = open(sys.argv[1]).read().split('\n## Changes')[0].split('\n## Sources')[0]
rows = []; sec = None; p = -1
for line in s.splitlines():
    if line.startswith('## '): sec = line[3:]; continue
    m = re.match(r'\[([^\]]*)\]\s*(.*)', line)
    if m and sec:
        p += 1
        for si, x in enumerate([x for x in re.split(r'(?<=[.?!:])\s+(?=[A-Z0-9"])', m.group(2)) if x.strip()]):
            rows.append({'p': p, 's': si, 'sec': sec, 'vis': m.group(1), 'text': x, 'say': say(x)})
json.dump(rows, open(sys.argv[2], 'w'), indent=0); print(len(rows), 'sentences')
