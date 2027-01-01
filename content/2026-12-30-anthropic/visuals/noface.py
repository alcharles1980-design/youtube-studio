#!/usr/bin/env python3
"""The no-face version of Amodei's scene in the opening (docs/PORTRAITS.md: after NO FACE): the person from behind before a screen with ANTHROPIC in our lettering; the name card stays.
Use:  python3 content/2026-12-30-anthropic/visuals/noface.py   then join_scenes.py and retime.py. Needs visuals/backgrounds/an_p03_14.jpg and depth/an_p03_14.png."""
import pathlib, re
V = pathlib.Path(__file__).resolve().parent
p = V / 'parts/00_hook.yaml'; s = p.read_text()
a = s.index('  - id: an_p03_04\n'); b = s.index('  - id: an_p03_11\n'); bl = s[a:b].replace('an_p03_04', 'an_p03_14')
bl = re.sub(r"    portrait: true\n", "    people: true\n", bl)
bl = re.sub(r"    sh: .*\n", "    sh: m i g p c\n", bl)
bl = re.sub(r"    set: .*\n", "    set: chief from behind before a wall screen\n", bl)
bl = re.sub(r"    s: .*\n(?:      .*\n)*", "    s: a man with short dark curly hair in a dark navy suit seen only from behind, head and shoulders, placed in the right third of the frame, looking up at one very large wide wall screen that is completely blank flat dark navy, a dim office, no face visible\n", bl)
rest = re.sub(r"(    sh: \S \S \S )\S( \S)", r"\1d\2", s[b:], count=1)      # the pen on the share paper is a document picture: without the painting the opening still has three kinds
p.write_text(s[:a] + bl + rest)
g = V / 'v5/graphics.yaml'; t = g.read_text()
if 'an_p03_14' not in t: g.write_text(t.replace('no_tag:', "  an_p03_14: [{kind: word, box: [110, 110, 1120, 400], bg: transparent, t: ANTHROPIC, size: 180}]\nno_tag:", 1))
print('no-face scene set; now: join_scenes.py, retime.py')
