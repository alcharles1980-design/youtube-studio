#!/usr/bin/env python3
"""The template's end-card line keeps its <...> placeholders, so an unfinished script still FAILS pipeline/qa/safety_check.py (final fixes G8, 15 Dec 2026).
A copy of content/_template/script.md with every OTHER placeholder filled and only the end-card line left unfilled must FAIL ("template placeholders");
with the end card filled too, that FAIL is gone. The end card is three sentences (the picture plan of the template has three steps for it)."""
import pathlib, re, shutil, subprocess, sys, tempfile
ROOT = pathlib.Path(__file__).resolve().parent.parent
fails = []
tpl = (ROOT / 'content/_template/script.md').read_text()
end = next((l for l in tpl.splitlines() if l.startswith('[End card:')), None)
if end is None: fails.append('the template has no end-card line')
else:
    body = end.split('] ', 1)[1]
    if not re.search(r'<[^<>\n]{2,80}>', body): fails.append('the end-card line has no <...> placeholder: safety_check cannot see an unfinished end card')
    if len(re.split(r'(?<=[.?!])\s+', body.strip())) != 3: fails.append('the end-card line is not three sentences')
    def run(text):
        d = pathlib.Path(tempfile.mkdtemp()) / 'content/x'; d.mkdir(parents=True)
        (d / 'script.md').write_text(text); (d / 'metadata.json').write_text('{"title": "A plain title", "description": "d", "tags": []}')
        try: return subprocess.run([sys.executable, str(ROOT / 'pipeline/qa/safety_check.py'), str(d)], capture_output=True, text=True, timeout=120, cwd=ROOT).stdout
        finally: shutil.rmtree(d.parent.parent, ignore_errors=True)
    fill = lambda s: re.sub(r'<[^<>\n]{2,80}>', 'something plain', s)
    # fill the placeholders of every spoken line except the end card
    lines = []
    for l in tpl.splitlines():
        if l == end: lines.append(l)
        else: lines.append(fill(l))
    out = run('\n'.join(lines))
    if 'template placeholders' not in out: fails.append('a script whose only unfilled line is the end card does NOT fail safety_check: ' + out[-300:])
    out2 = run('\n'.join(fill(l) for l in tpl.splitlines()))
    if 'template placeholders' in out2: fails.append('with the end card filled the placeholder FAIL should be gone: ' + out2[-300:])
if fails: print('template placeholder test fails:\n  ' + '\n  '.join(fails)); sys.exit(1)
print('template placeholder test: all good')
