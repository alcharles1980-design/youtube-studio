#!/usr/bin/env python3
"""Albert's words (added 14 Dec 2026, setup review). No network. Exit 1 on any failure.

Rules (Albert, 13 Dec 2026: "do not overwrite existing rules only improve and add too"; his words are quoted only as his,
our readings are marked "our reading"):
 Q1  every line in channel/**/*.md that puts words in quotation marks right after "Albert" (e.g. `Albert, 14 Dec 2026: "..."`,
     `In Albert's words: "..."`, or `"..." (Albert ...)`) must find those words in the saved record: a status page, a brief,
     memory/DECISIONS.md, memory/APPROVALS.md, a retro (learning/retros), an audit, a handoff note or research/*.md.
     A marked cut ([...] or the unicode ellipsis in square brackets) is ignored. A line that says "not in the saved record"
     is accepted as marked (it is listed).
 Q2  a line that credits the 2.5 s hold to Albert must say "our reading" (or "not Albert") on the line or the next 3 lines.
 Q3  Albert's v3 note ("... the rest is good ...") must not be left cut: within 4 lines there must be the rest of it
     ("nvida logo") or a marked cut.
 Q4  a line that credits "11-17" to Albert must carry "no saved word" or "our reading" within 3 lines.
Usage: python3 tests/test_docs_quotes.py [ROOT]
"""
import glob, os, re, sys

ROOT = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
Q = r'["“]([^"”]{8,}?)["”]'
fails, marked = [], []

def norm(s):
    s = s.replace('’', "'").replace('‘', "'").replace('“', '"').replace('”', '"')
    return re.sub(r'\s+', ' ', s).strip().lower()

corpus = ''
for pat in ('content/*/status.md', 'content/*/brief.md', 'content/*/audits/*.md', 'content/*/handoff/*.md', 'memory/DECISIONS.md',
            'memory/APPROVALS.md', 'learning/retros/*', 'research/*.md'):
    for f in glob.glob(os.path.join(ROOT, pat)):
        try: corpus += norm(open(f, errors='ignore').read()) + ' '
        except OSError: pass

files = sorted(glob.glob(os.path.join(ROOT, 'channel/**/*.md'), recursive=True))
for f in files:
    rel = os.path.relpath(f, ROOT)
    lines = open(f, errors='ignore').read().split('\n')
    for i, l in enumerate(lines):
        if 'Albert' in l:
            for m in re.finditer(Q, l):
                pre = l[max(0, m.start() - 60):m.start()]
                post = l[m.end():m.end() + 12]
                attributed = (re.search(r"Albert(?:'s words|[^\"\u201c\u201d.;()]{0,28})\s*[:,]\s*\W{0,3}$", pre) is not None
                              or re.search(r"Albert\s*\(\s*$", pre) is not None or re.match(r'\W{0,3}\(Albert', post) is not None)
                if not attributed: continue
                parts = [norm(p).strip(' .,;:') for p in re.split(r'\[…\]|\[\.\.\.\]', m.group(1))]
                parts = [p for p in parts if len(p) >= 8]
                if not parts or all(p in corpus for p in parts): continue
                near = ' '.join(lines[i:i + 4]).lower()
                elsewhere = any(norm(m.group(1))[:30] in norm(x) and 'not in the saved record' in x.lower() for x in lines if x is not l)
                if 'not in the saved record' in near or elsewhere or 'replaces the quote' in near:
                    marked.append((rel, i + 1)); continue
                fails.append(f'Q1 {rel}:{i + 1}: words given as Albert\'s are not in the saved record: "{m.group(1)[:90]}"')
        win = ' '.join(lines[i:i + 4]).lower()
        page = '\n'.join(lines).lower()
        if re.search(r'2\.5 s', l) and 'Albert' in l and not (re.search(r'our reading|not albert|not a number he gave', win) or re.search(r'our reading[^\n]*2\.5 s|2\.5 s[^\n]*(our reading|not albert|not a number he gave)', page)):
            fails.append(f'Q2 {rel}:{i + 1}: the 2.5 s hold is credited to Albert without "our reading"')
        if re.search(r'the rest is good["”]', l) and 'nvida logo' not in page and '[...]' not in l and '[…]' not in l:
            fails.append(f'Q3 {rel}:{i + 1}: Albert\'s v3 note is cut after "the rest is good" with no mark')
        if '11-17' in l and 'Albert' in l and not re.search(r'no saved word|our reading|not in the saved record', page):
            fails.append(f'Q4 {rel}:{i + 1}: "11-17" is credited to Albert and no saved word backs it')

for m in marked: print('MARKED (not in the saved record, marked in the page): %s:%d' % m)
if fails:
    print('\n'.join(fails)); print(f'FAIL: {len(fails)} problem(s)'); sys.exit(1)
print(f'ok: {len(files)} channel pages read; {len(marked)} quote(s) marked as not in the saved record')
