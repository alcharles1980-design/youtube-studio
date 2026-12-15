#!/usr/bin/env python3
"""Albert's word, written down once, in one form, with a ledger (setup review, 14 Dec 2026; QUALITY_STANDARD "his own words only").

On 14 Dec the pilot opening's approval was never written down and a box was closed with an agent-written reason. This tool is the only way
his word reaches a status page:

  python3 scripts/approve.py record content/<folder> --box "<text that matches ONE box>" --words "<Albert's exact words>" [--date "14 Dec 2026"] [--source "chat, 14 Dec 22:42 ET"]
      writes  **Albert (D Mon YYYY):** "his words"  on that box of status.md (the form scripts/engine.py albert_word reads; contract_check GATE-4 and
      scripts/review.py read it too), ticks the box when it is one of his own ([ ] -> [x]), and appends a row to memory/APPROVALS.md
      (an append-only ledger: date, video, box, words, source). A refusal or deferral ("no", "not yet", "wait") is NOT recorded as a yes.
  python3 scripts/approve.py ask content/<folder> --box "<text of ONE box of his>" --question "<the one question>"
      marks that box "(asked <date>)" (an older question on it is replaced, never two open) and prints the exact message to send Albert: one box, one question,
      one phone screen. Refuses a box that is not his, one that already carries his word, a question with more than one question mark, or one over 600 characters.
      His answer is then written with `record` (post-mortem N16: on 14 Dec he was once asked four things at once).
  python3 scripts/approve.py check [content/<folder> ...]
      FAILS (exit 1) when a status page carries Albert's word in that form that is not in the ledger (so a word cannot be typed in by hand), or when the
      ledger has a row for a page whose text no longer carries it. Default: every content/*/status.md.
  python3 scripts/approve.py list [content/<folder>]     the ledger rows
  python3 scripts/approve.py --help

Dates are Albert's day (scripts/clock.py). The words are his: never reword them; mark our reading separately."""
import pathlib, re, sys
DEFER = re.compile(r"^\W*(no|nope|not yet|not now|not sure|wait|later|hold on|hold|pending|maybe|undecided|no thanks|don't|do not|stop)\b[\s\S]{0,40}$", re.I)   # a short answer that starts with a refusal or a deferral ("not yet, wait") is not a yes either

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'scripts'))
import clock  # noqa: E402

LEDGER = ROOT / 'memory/APPROVALS.md'
HEAD = ('# Albert\'s approvals: an append-only ledger (setup review, 14 Dec 2026)\n\n'
        'One row each time Albert\'s own words approve, decide or refuse something on a video. Written by `python3 scripts/approve.py record`; '
        '`approve.py check` fails when a status page carries his word that is not here. Never edit or delete a row: add a correcting row. '
        'The words are exactly his; anything of ours is marked "our reading" elsewhere.\n\n'
        '| date | video | box | his words | source |\n|---|---|---|---|---|\n')
MONTHS = 'Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec'.split()
FORM = re.compile(r'\*\*Albert \((\d{1,2}) (Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec) (\d{4})\):\*\*[ \t]*["“]([^"“”]+)["”]')


def die(msg, code=2):
    print('approve: ' + msg, file=sys.stderr); sys.exit(code)


def eng():
    import engine
    return engine


def norm(t): return ' '.join(str(t).lower().split())


def cell(t): return str(t).replace('|', '/').replace('\n', ' ').strip()


def ledger_rows():
    rows = []
    for line in LEDGER.read_text().splitlines() if LEDGER.exists() else []:
        if not line.startswith('| ') or line.startswith('| date') or set(line) <= set('|- '): continue
        c = [x.strip() for x in line.strip().strip('|').split(' | ')]
        if len(c) >= 4: rows.append(dict(date=c[0], video=c[1], box=c[2], words=c[3], source=c[4] if len(c) > 4 else ''))
    return rows


def ledger_add(date, video, box, words, source):
    """Append one row (never edits an old one). -> False when the same date, video, box and words are already there."""
    if any(r['date'] == date and r['video'] == video and norm(r['words']) == norm(words) and norm(r['box']) == norm(box) for r in ledger_rows()): return False
    t = LEDGER.read_text() if LEDGER.exists() else HEAD
    LEDGER.parent.mkdir(parents=True, exist_ok=True)
    LEDGER.write_text(t.rstrip('\n') + '\n' + f'| {date} | {cell(video)} | {cell(box)[:90]} | "{cell(words)}" | {cell(source)} |\n')
    return True


def folder_of(arg):
    p = pathlib.Path(arg)
    if not p.is_absolute(): p = ROOT / p if (ROOT / p).is_dir() else ROOT / 'content' / p
    if not (p / 'status.md').is_file(): die(f'{arg} has no status.md. Use content/<folder>.')
    return p.resolve()


def record(a):
    opt, pos, i = {}, [], 0
    while i < len(a):
        if a[i] in ('--box', '--words', '--date', '--source'):
            if i + 1 >= len(a): die(f'{a[i]} needs a value')
            opt[a[i][2:]] = a[i + 1]; i += 2
        elif a[i].startswith('--'): die(f'unknown option {a[i]}. See: python3 scripts/approve.py --help')
        else: pos.append(a[i]); i += 1
    if len(pos) != 1 or not opt.get('box') or not opt.get('words'): die('usage: approve.py record content/<folder> --box "<box text>" --words "<his words>" [--date "14 Dec 2026"] [--source "..."]')
    e = eng(); folder = folder_of(pos[0])
    words = ' '.join(opt['words'].split()).replace('"', "'").replace('“', "'").replace('”', "'")
    if not words.strip("' "): die('his words are empty')
    if e.NOT_A_YES.match(words) or DEFER.match(words): die(f'"{words}" is a refusal or a deferral, not a yes: it is not recorded as his approval. Write it on the box as a plain note instead.')
    d = opt.get('date') or clock.day_text()
    m = re.match(r'^(\d{1,2}) (Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec) (\d{4})$', d)
    if not m: die('--date is written like 14 Dec 2026')
    import datetime
    try: dd = datetime.date(int(m.group(3)), MONTHS.index(m.group(2)) + 1, int(m.group(1)))
    except ValueError: die(f'{d} is not a real date')
    if dd > clock.today(): die(f'{d} is in the future (today is {clock.day_text()}): his word cannot be dated ahead')
    lines = (folder / 'status.md').read_text().split('\n'); hits = []
    for n, line in enumerate(lines):
        b = re.match(r'(\s*- \[)( |x|X|~)(\] )(.*)$', line)
        if b and norm(opt['box']) in norm(b.group(4)): hits.append(n)
    if len(hits) != 1:
        print(f'approve: --box must match exactly one box; it matched {len(hits)}.', file=sys.stderr)
        for n in hits[:8]: print(f'  line {n + 1}: {lines[n][:110]}', file=sys.stderr)
        sys.exit(2)
    n = hits[0]; b = re.match(r'(\s*- \[)( |x|X|~)(\] )(.*)$', lines[n])
    form = f'**Albert ({d}):** "{words}"'
    if FORM.search(b.group(4)) and norm(words) in norm(b.group(4)): die('that word is already on this box')
    text = re.sub(r'\s*\(asked[^)]*\)', '', b.group(4)) if e.ALBERT.search(b.group(4)) else b.group(4)       # the question is answered
    mark = 'x' if (b.group(2) == ' ' and e.ALBERT.search(b.group(4))) else b.group(2)
    lines[n] = f'{b.group(1)}{mark}{b.group(3)}{text.rstrip()} {form}'
    if not e.albert_word(lines[n]): die('internal: the line written is not read back as his word; nothing was changed')
    (folder / 'status.md').write_text('\n'.join(lines))
    src = opt.get('source') or f'recorded by approve.py, {clock.stamp()}'
    box = re.sub(r'[`*]', '', b.group(4))[:90]
    added = ledger_add(d, folder.name, box, words, src)
    print(f'recorded on {folder.name}/status.md line {n + 1}: {form}' + (' (box ticked)' if mark != b.group(2) else '') + ('; added to memory/APPROVALS.md' if added else '; already in the ledger'))
    return 0


def ask(a):
    opt, pos, i = {}, [], 0
    while i < len(a):
        if a[i] in ('--box', '--question'):
            if i + 1 >= len(a): die(f'{a[i]} needs a value')
            opt[a[i][2:]] = a[i + 1]; i += 2
        elif a[i].startswith('--'): die(f'unknown option {a[i]}. See: python3 scripts/approve.py --help')
        else: pos.append(a[i]); i += 1
    if len(pos) != 1 or not opt.get('box') or not opt.get('question'): die('usage: approve.py ask content/<folder> --box "<box text>" --question "<the one question>"')
    q = ' '.join(opt['question'].split())
    if q.count('?') > 1: die('one question only: that is more than one. Albert reads on a phone; ask the others in later messages.')
    if len(q) > 600: die(f'the question is {len(q)} characters: one phone screen is 600 or fewer. Say it shorter, put the detail in a file.')
    e = eng(); folder = folder_of(pos[0]); lines = (folder / 'status.md').read_text().split('\n'); hits = []
    for n, line in enumerate(lines):
        b = re.match(r'(\s*- \[)( |x|X|~)(\] )(.*)$', line)
        if b and norm(opt['box']) in norm(b.group(4)): hits.append(n)
    if len(hits) != 1: die(f'--box must match exactly one box; it matched {len(hits)}.')
    n = hits[0]; b = re.match(r'(\s*- \[)( |x|X|~)(\] )(.*)$', lines[n])
    if not e.ALBERT.search(b.group(4)): die('that box is not one of Albert\'s (no **Albert** in it): an agent does that work; nothing to ask.')
    if e.albert_word(b.group(4)): die('that box already carries his word.')
    text = re.sub(r'\s*\(asked[^)]*\)', '', b.group(4)).rstrip()
    lines[n] = f'{b.group(1)}{b.group(2)}{b.group(3)}{text} (asked {clock.day_text()})'
    (folder / 'status.md').write_text('\n'.join(lines))
    print(f'marked "(asked {clock.day_text()})" on {folder.name}/status.md line {n + 1}.\n\nSend Albert exactly this:\n---\n{folder.name[11:]}: {re.sub(r"[`*]", "", text)[:90]}\n\n{q}\n\nReply with your own words; I write them down exactly.\n---')
    return 0


def check(a):
    folders = [folder_of(x) for x in a] if a else [p.parent for p in sorted(ROOT.glob('content/*/status.md')) if not p.parent.name.startswith('_')]
    rows = ledger_rows(); bad = []; n = 0
    for f in folders:
        text = (f / 'status.md').read_text()
        for m in FORM.finditer(text):
            n += 1; d = f'{m.group(1)} {m.group(2)} {m.group(3)}'; w = m.group(4).strip()
            if not any(r['video'] == f.name and r['date'] == d and norm(w).strip('"\' ') == norm(r['words']).strip('"\' ') for r in rows):
                bad.append(f'{f.name}/status.md: **Albert ({d}):** "{w[:60]}" is not in memory/APPROVALS.md (if it is his real word: python3 scripts/approve.py record ...; if not, take it off the page)')
    if bad:
        print('FAIL: Albert\'s word on a status page that the ledger does not hold:'); [print('  ' + b) for b in bad]; return 1
    print(f'approve check: {n} word(s) on {len(folders)} status page(s), all in memory/APPROVALS.md ({len(rows)} ledger rows)'); return 0


def lst(a):
    rows = ledger_rows()
    if a: rows = [r for r in rows if r['video'] == folder_of(a[0]).name]
    for r in rows: print(f"{r['date']}  {r['video'][:34]:34}  \"{r['words'][:60].strip(chr(34))}\"  [{r['box'][:50]}]")
    print(f'{len(rows)} row(s)'); return 0


def main(a):
    if not a or a[0] in ('-h', '--help', 'help'): print(__doc__); return 0
    if a[0] == 'record': return record(a[1:])
    if a[0] == 'ask': return ask(a[1:])
    if a[0] == 'check': return check(a[1:])
    if a[0] == 'list': return lst(a[1:])
    die(f'unknown command {a[0]!r}. Commands: record, ask, check, list. See: python3 scripts/approve.py --help')


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
