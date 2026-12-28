#!/usr/bin/env python3
"""Albert's word, written down once, in one form, with a ledger (setup review, 14 Dec 2026, round 2 on 15 Dec; QUALITY_STANDARD "his own words only").

On 14 Dec the pilot opening's approval was never written down and a box was closed with an agent-written reason. This tool is the only way
his word reaches a status page:

  python3 scripts/approve.py record content/<folder> --box "<text that matches ONE box of his>" --words "<Albert's exact words>" --source "<where and when he said it>" [--date "14 Dec 2026"] [--no] [--ask <id>] [--overtakes] [--again]
      --ask <id>: also sets that ask in ops/asks.yaml to answered (today's date, his words, a pointer to the ledger row); an unknown id refuses before anything is written.
      --overtakes: a yes is refused while an earlier unticked AGENT box of the same section is open (an approval must not jump the work in front of it); with --overtakes it is
      recorded and each of those boxes gets a dated note "[~] overtaken by Albert's word <date>" (they are NOT ticked).
      yes (the default): writes  **Albert (D Mon YYYY):** "his words"  on that box of status.md (the form scripts/engine.py albert_word reads; contract_check and
      scripts/review.py read it too), ticks the box ([ ] -> [x]) and appends a row to memory/APPROVALS.md (an append-only ledger: date, video, box (our label),
      his words, yes/no, source).
      --no: writes  **Albert (D Mon YYYY, no):** "his words"  on the box, leaves it unticked, and adds a ledger row marked no (his refusal or his choice against).
      Refuses: words with fewer than two letters; no --source; a box that is not one of Albert's (no **Albert** in it); a box that does not exist or matches more
      than one; a yes made of "no", "not yet", "wait" and the like (record it with --no). "Yes" and "Do it" are real answers and are accepted.
  A box that says "Albert decides" (the rounds box, "at most 3 rounds, then Albert decides") can be asked and recorded like a box marked **Albert**: yes = he accepts the work as it
      stands (box ticked, no further round without a later word); no = rework, exactly ONE more round of each kind. The tool writes the rounds scored at that moment
      beside the row in memory/APPROVALS.md ("[rounds when recorded: cold=7 viewer=4]"). A word typed by hand on a page counts for nothing (`check` fails it).
  python3 scripts/approve.py ask content/<folder> --box "<text of ONE box of his>" --question "<the one question>" [--ask <id>]
      marks that box "(asked <date>)" (an older question on it is replaced, never two open) and prints the exact message to send Albert: one box, one question,
      one phone screen. --ask <id> (28 Dec 2026, INBOX i030) also writes that day as `asked` on the open ask in ops/asks.yaml (same checks as `record --ask`). Refuses a box that is not his, one that already carries his word, a question with more than one question mark, or one over 600 characters.
      His answer is then written with `record` (post-mortem N16: on 14 Dec he was once asked four things at once). A question of his is not an approval.
  python3 scripts/approve.py check [content/<folder> ...]
      FAILS (exit 1) when (a) a status page carries Albert's word, in either form, that the ledger does not hold (so a word cannot be typed in by hand), or (b) the
      ledger has a row whose words are no longer on the page or in the file its source column names. A row edited after the fact is caught by the repo-wide
      append-only check (tests/test_append_only.py, contract C4), not here. Default: every content/*/status.md.
  python3 scripts/approve.py close --ask <id> content/<folder>
      (17 Dec 2026) closes an ask whose box already carries his recorded word (the case `record` refuses: "that word is already on this box"). Closes ONLY when the ask
      names this video and a `covers` phrase, a ticked box of that video holds the phrase, and his word on it is in memory/APPROVALS.md (engine.albert_word with the video).
      Otherwise it refuses and changes nothing. It never writes on a status page or in the ledger; it sets the ask to answered with his ledger words.
  python3 scripts/approve.py raise --id <id> --ask "<one question>" --why "<why>" --unblocks "<what moves>" [--video <folder> --covers "<box phrase>"] [--stop approval-without-words] [--blocks now|first-upload|later] [--default "(ours) ..."] [--source <repo path>]
      (17 Dec 2026) writes a NEW open ask into ops/asks.yaml in the file's own form (the only way an ask is written, never by hand), reloads it with the engine's own reader to validate it
      (restoring the file on a failure), refuses a repeated id, a straight quotation mark, more than one question, an unknown blocks or stop value, a default not marked (ours).
      `record --ask <id>` (17 Dec 2026) now applies close()'s checks before any write: the ask is open, names THIS video, and its covers phrase is in THIS box.
  python3 scripts/approve.py record --thaw A --words "<his new words>" --source "<where and when he said it>"    ends a fix-area freeze (rule: scripts/fix_rounds.py). The words
      must say thaw (or unfreeze) and name the area, and must not already be written in memory/ or ops/asks.yaml: an old quote cannot be spent on a freeze.
  python3 scripts/approve.py list [content/<folder>] [--since DAYS]     the ledger rows (date, video, box, words); --since 7 = the last seven days
  python3 scripts/approve.py --help

Dates are Albert's day (scripts/clock.py). The words are his: never reword them; our own label for the box is marked as ours in the ledger."""
import pathlib, re, sys
DEFER = re.compile(r"^\W*(no|nope|not yet|not now|not sure|wait|later|hold on|hold|pending|maybe|undecided|no thanks|don't|do not|stop)\b[\s\S]{0,40}$", re.I)   # a short answer that starts with a refusal or a deferral ("not yet, wait") is not a yes either

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'scripts'))
import clock  # noqa: E402

LEDGER = ROOT / 'memory/APPROVALS.md'
HEAD = ('# Albert\'s approvals: an append-only ledger (setup review, 14 Dec 2026; rebuilt 15 Dec 2026)\n\n'
        'One row each time Albert\'s own words approve, decide or refuse something on a video. Written by `python3 scripts/approve.py record`; '
        '`approve.py check` fails when a status page carries his word that is not here, or a row\'s words are no longer where its source says. '
        'Never edit or delete a row: add a correcting row (the repo-wide append-only check, tests/test_append_only.py, fails an edited row). '
        'His words are character for character as the source holds them; the column "box (our label)" is OUR label for what he answered, not his; '
        '"yes/no": yes = he approved or decided it, no = he refused or chose against it. A question of his is not an approval and is not here.\n\n'
        '| date | video | box (our label) | his words | yes/no | source |\n|---|---|---|---|---|---|\n')
MONTHS = 'Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec'.split()
MON = '(Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)'
# contract C2: yes = **Albert (15 Dec 2026):** "words"   no = **Albert (15 Dec 2026, no):** "words"
FORM = re.compile(r'\*\*Albert \((\d{1,2}) ' + MON + r' (\d{4})(, no)?\):\*\*[ \t]*["“]([^"“”]+)["”]')


def die(msg, code=2):
    print('approve: ' + msg, file=sys.stderr); sys.exit(code)


def eng():
    import engine
    return engine


def norm(t): return ' '.join(str(t).lower().split())


def squash(t): return ' '.join(str(t).split())


def cell(t): return str(t).replace('|', '/').replace('\n', ' ').strip()


def ledger_rows():
    """The rows of memory/APPROVALS.md. The words come back WITHOUT the quotation marks the ledger puts around them (R9: the dedupe compared quoted with unquoted)."""
    rows = []
    for line in LEDGER.read_text().splitlines() if LEDGER.exists() else []:
        if not line.startswith('| ') or line.startswith('| date') or set(line) <= set('|- '): continue
        c = [x.strip() for x in line.strip().strip('|').split(' | ')]
        if len(c) >= 6: rows.append(dict(date=c[0], video=c[1], box=c[2], words=c[3].strip('"“” '), yn=c[4], source=c[5]))
    return rows


def ledger_add(date, video, box, words, source, yn='yes', again=False):
    """Append one row (never edits an old one). -> False when the same date, video, words, answer and source are already there (one row per approval;
    with again=True (record --again, 19 Dec 2026) the source also has to match, so a same-day repeat of a short answer gets its own row)."""
    if any(r['date'] == date and r['video'] == video and norm(r['words']) == norm(words) and r['yn'] == yn and (not again or norm(r.get('source', source)) == norm(source)) for r in ledger_rows()): return False
    t = LEDGER.read_text() if LEDGER.exists() else HEAD
    LEDGER.parent.mkdir(parents=True, exist_ok=True)
    LEDGER.write_text(t.rstrip('\n') + '\n' + f'| {date} | {cell(video)} | {cell(box)[:140]} | "{cell(words)}" | {yn} | {cell(source)} |\n')
    return True


def folder_of(arg):
    p = pathlib.Path(arg)
    if not p.is_absolute(): p = ROOT / p if (ROOT / p).is_dir() else ROOT / 'content' / p
    if not (p / 'status.md').is_file(): die(f'{arg} has no status.md. Use content/<folder>.')
    return p.resolve()


def parse(a, valued, flags=()):
    opt, pos, i = {}, [], 0
    while i < len(a):
        if a[i] in valued:
            if i + 1 >= len(a): die(f'{a[i]} needs a value')
            opt[a[i][2:]] = a[i + 1]; i += 2
        elif a[i] in flags: opt[a[i][2:]] = True; i += 1
        elif a[i].startswith('--'): die(f'unknown option {a[i]}. See: python3 scripts/approve.py --help')
        else: pos.append(a[i]); i += 1
    return opt, pos


def boxes(lines, text):
    hits = []
    for n, line in enumerate(lines):
        b = re.match(r'(\s*- \[)( |x|X|~)(\] )(.*)$', line)
        if b and norm(text) in norm(b.group(4)): hits.append(n)
    return hits


def record(a):
    opt, pos = parse(a, ('--box', '--words', '--date', '--source', '--ask'), ('--no', '--overtakes', '--again'))
    if len(pos) != 1 or not opt.get('box') or not opt.get('words'): die('usage: approve.py record content/<folder> --box "<box text>" --words "<his words>" --source "<where and when he said it>" [--date "14 Dec 2026"] [--no]')
    if not str(opt.get('source', '')).strip() or len(re.findall(r'\w', opt.get('source', ''))) < 6: die('--source is required: where and when he said it (for example "chat, 15 Dec 2026 09:40 ET"). Words with no source are not recorded.')
    no = bool(opt.get('no'))
    e = eng(); folder = folder_of(pos[0])
    words = ' '.join(opt['words'].split()).replace('"', "'").replace('“', "'").replace('”', "'")
    if len(re.findall(r'[^\W\d_]', words)) < 2: die(f'his words need at least two letters (got "{words}"): "..." or an empty answer is not a word of his.')
    if not no and (e.NOT_A_YES.match(words) or DEFER.match(words)): die(f'"{words}" is a refusal or a deferral, not a yes: it is not recorded as his approval. Record it with --no (it is written **Albert (date, no):** and the box stays open).')
    d = opt.get('date') or clock.day_text()
    m = re.match(r'^(\d{1,2}) ' + MON + r' (\d{4})$', d)
    if not m: die('--date is written like 14 Dec 2026')
    import datetime
    try: dd = datetime.date(int(m.group(3)), MONTHS.index(m.group(2)) + 1, int(m.group(1)))
    except ValueError: die(f'{d} is not a real date')
    if dd > clock.today(): die(f'{d} is in the future (today is {clock.day_text()}): his word cannot be dated ahead')
    lines = (folder / 'status.md').read_text().split('\n'); hits = boxes(lines, opt['box'])
    if len(hits) != 1:
        print(f'approve: --box must match exactly one box; it matched {len(hits)}.', file=sys.stderr)
        for n in hits[:8]: print(f'  line {n + 1}: {lines[n][:110]}', file=sys.stderr)
        sys.exit(2)
    n = hits[0]; b = re.match(r'(\s*- \[)( |x|X|~)(\] )(.*)$', lines[n])
    dsec = e.decision_sec(folder, b.group(4)); decision = dsec is not None      # the rounds box ("at most 3 rounds, then Albert decides"): an agent's box until the limit, his to decide after it (G1)
    if not (e.ALBERT.search(b.group(4)) or decision): die(f'that box is not one of Albert\'s (no **Albert** in its text, and it does not say Albert decides): an agent does that work, and his word is not written on it. Line {n + 1}: {lines[n][:100]}')
    ask_id = opt.get('ask')
    if ask_id: ask_problem(e, ask_id, folder, b.group(4))      # 17 Dec 2026 review: the same checks close() uses, BEFORE any write
    over = [] if no else earlier_open_agent_boxes(e, folder, b.group(4))
    if over and not opt.get('overtakes'):
        print(f'approve: {len(over)} earlier box(es) of the same section are still open and are the agents\' work, so his word would jump over them:', file=sys.stderr)
        for t in over[:6]: print(f'  open: {t[:110]}', file=sys.stderr)
        print('Do that work first, or record with --overtakes (they are then marked "[~] overtaken by Albert\'s word <date>", never ticked). Nothing was changed.', file=sys.stderr); sys.exit(2)
    form = f'**Albert ({d}{", no" if no else ""}):** "{words}"'
    # --again (19 Dec 2026, PILOT_LESSONS 103): he can give the same short answer ("Yes") to two different questions on one day; the ledger row's source tells them apart.
    if not opt.get('again') and any(norm(words) == norm(x.group(5)) and (x.group(4) is not None) == no for x in FORM.finditer(b.group(4))): die('that word is already on this box (if he really said it again, to a new question, add --again)')
    if no and b.group(2) in 'xX' and not decision: die('that box is already ticked with a yes: his "no" now is a change of mind. Tell the lead; nothing was changed.')
    text = re.sub(r'\s*\(asked[^)]*\)', '', b.group(4))                                    # the question is answered
    mark = 'x' if (not no and b.group(2) == ' ') else (' ' if (no and decision) else b.group(2))      # a no on the rounds box after his yes: rework, the box is open again
    lines[n] = f'{b.group(1)}{mark}{b.group(3)}{text.rstrip()} {form}'
    if not no and not e.albert_word(lines[n]): die('internal: the line written is not read back as his word; nothing was changed')
    for j, ln in enumerate(lines):
        m2 = re.match(r'(\s*- \[ \] )(.*)$', ln)
        if m2 and j != n and m2.group(2).strip() in [x.strip() for x in over]: lines[j] = f"{ln.rstrip()} [~] overtaken by Albert's word {d} (not ticked)"
    (folder / 'status.md').write_text('\n'.join(lines))
    box = re.sub(r'[`*]', '', b.group(4))[:90]
    if decision:
        box = box[:60]      # the rounds scored when he said it: the engine reads them back, so a later round is told from an earlier one even on the same day
        sec = dsec
        box += ' [rounds when recorded: ' + ' '.join(f'{k}={v}' for k, v in sorted(e.rounds_snapshot(folder, sec).items())) + ']'
    added = ledger_add(d, folder.name, box, words, opt['source'].strip(), 'no' if no else 'yes', again=bool(opt.get('again')))
    if ask_id: close_ask(e, ask_id, words, d, folder.name)
    print(f'recorded on {folder.name}/status.md line {n + 1}: {form}' + (' (box ticked)' if mark != b.group(2) else ' (box left open)' if no else '') + ('; added to memory/APPROVALS.md' if added else '; already in the ledger'))
    return 0


def ask_problem(e, ask_id, folder, box_text):
    """Refuse (die) unless ask `ask_id` may be answered by his word on THIS box of THIS video: it exists, is open, names this video and a covers phrase that is in the box,
    and ops/asks.yaml has the status line close_ask will rewrite. Nothing has been written when this dies (17 Dec 2026 review: `record --ask` could overwrite his answer to another question)."""
    ask = next((x for x in e.load_asks() if x['id'] == ask_id), None)
    if ask is None: die(f'--ask {ask_id}: no such id in ops/asks.yaml; nothing was changed.')
    if ask['status'] != 'open': die(f"--ask {ask_id}: that ask is already {ask['status']}; nothing was changed.")
    if ask.get('video') != folder.name or not ask.get('covers'): die(f"--ask {ask_id}: that ask does not name {folder.name} and a covers phrase, so this box cannot stand for it; nothing was changed.")
    if ask['covers'] not in box_text: die(f"--ask {ask_id}: its covers phrase \"{ask['covers'][:50]}\" is not in this box, so his word on it does not answer that question; nothing was changed.")
    inside = False; found = False
    for ln in e.ASKS.read_text().split('\n'):
        if ln.startswith('- id:'): inside = ln.split(':', 1)[1].strip().strip('"') == ask_id
        if inside and re.match(r'  status:', ln): found = True
    if not found: die(f'--ask {ask_id}: no status line found in ops/asks.yaml; nothing was changed.')


def earlier_open_agent_boxes(e, folder, box_text):
    """Texts of the open boxes BEFORE this one in the same section that are an agent's (not his, not the rounds box that is his to decide)."""
    _, bx = e.parse_status(folder / 'status.md')
    idx = next((i for i, x in enumerate(bx) if x['text'].strip() == box_text.strip()), None)
    if idx is None: return []
    return [x['text'] for x in bx[:idx] if x['label'] == bx[idx]['label'] and x['state'] == 'open' and not x['albert'] and not e.DECIDES.search(x['text'])]


def close_ask(e, ask_id, words, d, video, source=None):
    """Set the ask `ask_id` in ops/asks.yaml to answered: status, his words (answer), the day it was closed and where the words are kept. Same one-line-per-value form."""
    path = e.ASKS; lines = path.read_text().split('\n'); out = []; inside = False; done = False
    for ln in lines:
        if ln.startswith('- id:'): inside = ln.split(':', 1)[1].strip().strip('"') == ask_id
        if inside and re.match(r'  (answer|answered|answer_source):', ln): continue          # an older answer is replaced, never two
        if inside and re.match(r'  status:', ln):
            out += ['  status: "answered"', f'  answer: "{words.replace(chr(34), chr(39))}"', f'  answered: "{clock.today().isoformat()}"', f'  answer_source: "{source or f"memory/APPROVALS.md, {d}, {video}"}"']; done = True; continue
        out.append(ln)
    if not done: die(f'--ask {ask_id}: no status line found in ops/asks.yaml')
    path.write_text('\n'.join(out)); print(f'ask {ask_id}: set to answered in ops/asks.yaml')


def mark_asked(e, ask_id):
    """Write today as the ask's `asked` day (an older one is replaced); ask_problem has already found the ask and its status line."""
    out = []; inside = False
    for ln in e.ASKS.read_text().split('\n'):
        if ln.startswith('- id:'): inside = ln.split(':', 1)[1].strip().strip('"') == ask_id
        if inside and re.match(r'  asked:', ln): continue
        if inside and re.match(r'  status:', ln): out.append(f'  asked: "{clock.today().isoformat()}"')
        out.append(ln)
    e.ASKS.write_text('\n'.join(out))


def ask(a):
    opt, pos = parse(a, ('--box', '--question', '--ask'))
    if len(pos) != 1 or not opt.get('box') or not opt.get('question'): die('usage: approve.py ask content/<folder> --box "<box text>" --question "<the one question>"')
    q = ' '.join(opt['question'].split())
    if q.count('?') > 1: die('one question only: that is more than one. Albert reads on a phone; ask the others in later messages.')
    if len(q) > 600: die(f'the question is {len(q)} characters: one phone screen is 600 or fewer. Say it shorter, put the detail in a file.')
    e = eng(); folder = folder_of(pos[0]); lines = (folder / 'status.md').read_text().split('\n'); hits = boxes(lines, opt['box'])
    if len(hits) != 1: die(f'--box must match exactly one box; it matched {len(hits)}.')
    n = hits[0]; b = re.match(r'(\s*- \[)( |x|X|~)(\] )(.*)$', lines[n])
    if not (e.ALBERT.search(b.group(4)) or e.is_decision_box(folder, b.group(4))): die('that box is not one of Albert\'s (no **Albert** in it, and it does not say Albert decides): an agent does that work; nothing to ask.')
    if e.albert_word(b.group(4)): die('that box already carries his word.')
    if opt.get('ask'): ask_problem(e, opt['ask'], folder, b.group(4)); mark_asked(e, opt['ask'])
    text = re.sub(r'\s*\(asked[^)]*\)', '', b.group(4)).rstrip()
    lines[n] = f'{b.group(1)}{b.group(2)}{b.group(3)}{text} (asked {clock.day_text()})'
    (folder / 'status.md').write_text('\n'.join(lines))
    print(f'marked "(asked {clock.day_text()})" on {folder.name}/status.md line {n + 1}.\n\nSend Albert exactly this:\n---\n{folder.name[11:]}: {re.sub(r"[`*]", "", text)[:90]}\n\n{q}\n\nReply with your own words; I write them down exactly.\n---')
    return 0


SOURCE_PATH = re.compile(r'(?:memory|channel|content|sessions|handoff)/[A-Za-z0-9_./-]+\.md')


def row_places(r):
    """The texts a ledger row's words must still be in: the video's status page and every file its source column names (and the archive a memory file rolls into)."""
    out = []
    page = ROOT / 'content' / r['video'] / 'status.md'
    if page.is_file(): out.append(page)
    for path in SOURCE_PATH.findall(r['source']):
        f = ROOT / path
        if f.is_file(): out.append(f)
        if path.startswith('memory/') and (ROOT / 'memory/ARCHIVE.md').is_file(): out.append(ROOT / 'memory/ARCHIVE.md')
    return out


def row_problem(r):
    """None when this ledger row holds up under approve.py's own check, else the reason (one reader for every tool that spends or acts on a recorded approval:
    pipeline/spend_guard.py). The same words, date and answer must be on the matching page of that video's status.md in Albert's written form (a row typed into the
    ledger alone is refused: use `approve.py record`); for a row with no video page (a project-level row) the words must still be in the file its source column names."""
    page = ROOT / 'content' / r['video'] / 'status.md'
    if page.is_file():
        for m in FORM.finditer(page.read_text()):
            if f'{m.group(1)} {m.group(2)} {m.group(3)}' == r['date'] and ('no' if m.group(4) else 'yes') == r['yn'] and norm(m.group(5)) == norm(r['words']): return None
        return (f"the row of {r['date']} (\"{r['words'][:40]}\") is in memory/APPROVALS.md but its words are not on content/{r['video']}/status.md in the written form "
                f"**Albert ({r['date']}):** \"...\": a row typed into the ledger alone is not an approval. Use: python3 scripts/approve.py record content/{r['video']} --box \"<box text>\" --words \"<his exact words>\" --source \"<where and when he said it>\"")
    w = squash(r['words'])
    if any(w in squash(p_.read_text()) for p_ in row_places(r)): return None
    return f"the row of {r['date']} ({r['video']}) is not backed by its page or by the file its source column names: use python3 scripts/approve.py record"


def check(a):
    folders = [folder_of(x) for x in a] if a else [p.parent for p in sorted(ROOT.glob('content/*/status.md')) if not p.parent.name.startswith(('_', 'zz'))]   # zz-*: git-ignored check copies (19 Dec 2026)
    rows = ledger_rows(); bad = []; n = 0
    for f in folders:
        text = (f / 'status.md').read_text()
        for m in FORM.finditer(text):
            n += 1; d = f'{m.group(1)} {m.group(2)} {m.group(3)}'; w = m.group(5).strip(); yn = 'no' if m.group(4) else 'yes'
            if not any(r['video'] == f.name and r['date'] == d and r['yn'] == yn and norm(w) == norm(r['words']) for r in rows):
                bad.append(f'{f.name}/status.md: **Albert ({d}{", no" if yn == "no" else ""}):** "{w[:60]}" is not in memory/APPROVALS.md (if it is his real word: python3 scripts/approve.py record ...; if not, take it off the page)')
    for r in rows:                                     # the reverse check: a row whose words are no longer where its source says
        if r['video'] not in [f.name for f in folders] and a: continue
        places = row_places(r)
        if not places: bad.append(f"memory/APPROVALS.md: the row of {r['date']} ({r['video']}, \"{r['words'][:40]}\") names no file that exists, so its words cannot be found again (source: {r['source'][:60]})"); continue
        w = squash(r['words'])
        if not any(w in squash(p.read_text()) for p in places):
            names = [str(p.relative_to(ROOT)) for p in places]
            bad.append(f"memory/APPROVALS.md: the row of {r['date']} ({r['video']}) holds \"{r['words'][:50]}\" but {' and '.join(names)[:120]} no longer carries those words: the page or the row was edited")
    if bad:
        print('FAIL: Albert\'s words and the ledger do not agree:'); [print('  ' + b) for b in bad]; return 1
    print(f'approve check: {n} word(s) on {len(folders)} status page(s), all in memory/APPROVALS.md, and every one of its {len(rows)} rows is still found where its source says'); return 0


def lst(a):
    opt, pos = parse(a, ('--since',))
    rows = ledger_rows()
    if pos: rows = [r for r in rows if r['video'] == folder_of(pos[0]).name]
    if opt.get('since'):
        try: days = int(opt['since'])
        except ValueError: die('--since is a number of days, like --since 7')
        import datetime
        limit = clock.today() - datetime.timedelta(days=days)
        def day(r):
            m = re.match(r'^(\d{1,2}) ' + MON + r' (\d{4})$', r['date'])
            return datetime.date(int(m.group(3)), MONTHS.index(m.group(2)) + 1, int(m.group(1))) if m else datetime.date.min
        rows = [r for r in rows if day(r) >= limit]
    for r in rows: print(f"{r['date']}  {r['video'][:34]:34}  [{r['box'][:50]}]  {r['yn']}: \"{r['words'][:70]}\"")
    print(f'{len(rows)} row(s)'); return 0


def close(a):
    opt, pos = parse(a, ('--ask',))
    if len(pos) != 1 or not opt.get('ask'): die('usage: approve.py close --ask <id> content/<folder>')
    e = eng(); folder = folder_of(pos[0])
    ask = next((x for x in e.load_asks() if x['id'] == opt['ask']), None)
    if ask is None: die(f"--ask {opt['ask']}: no such id in ops/asks.yaml; nothing was changed.")
    if ask['status'] != 'open': die(f"ask {ask['id']} is already {ask['status']}; nothing was changed.")
    if ask.get('video') != folder.name or not ask.get('covers'): die(f"ask {ask['id']} does not name {folder.name} and a covers phrase, so no box can stand for it; nothing was changed.")
    _, bx = e.parse_status(folder / 'status.md')
    for b in bx:
        if ask['covers'] in b['text'] and b['state'] == 'done':
            w = e.albert_word(b['text'], folder.name)
            if w:
                d = f"{w[0].day} {MONTHS[w[0].month - 1]} {w[0].year}"
                close_ask(e, ask['id'], w[1], d, folder.name); return 0
    die(f"no ticked box of {folder.name} holding \"{ask['covers'][:40]}\" carries his word that memory/APPROVALS.md also holds; nothing was changed. Ask him, then `record --ask {ask['id']}`.")


STOPS = ('approval-without-words', 'month-budget', 'video-budget', 'wip-limit')


def raise_ask(a):
    """`approve.py raise`: write a NEW open ask into ops/asks.yaml in the file's own form (the only way an ask is written; never hand-edit asks), validated by reloading."""
    opt, pos = parse(a, ('--id', '--ask', '--why', '--unblocks', '--video', '--covers', '--stop', '--blocks', '--default', '--source'))
    if pos or not all(opt.get(k) for k in ('id', 'ask', 'why', 'unblocks')): die('usage: approve.py raise --id <id> --ask "<one question>" --why "<why>" --unblocks "<what moves>" [--video <folder> --covers "<box phrase>"] [--stop approval-without-words] [--blocks now|first-upload|later] [--default "(ours) ..."] [--source <repo path>]')
    e = eng(); vals = {k: ' '.join(str(v).split()) for k, v in opt.items()}
    if not re.fullmatch(r'[a-z0-9][a-z0-9-]*', vals['id']): die('--id is lower-case words joined by hyphens (like nvidia-opening-v4)')
    for k, v in vals.items():
        if '"' in v: die(f'--{k} holds a straight quotation mark: the file has no escapes, write curly quotes instead')
    q = vals['ask']
    if q.count('?') > 1: die('one question only: --ask holds more than one question mark.')
    if len(q) > 600: die(f'--ask is {len(q)} characters: one phone screen is 600 or fewer.')
    blocks = vals.get('blocks', 'later')
    if blocks not in e.BLOCKS: die(f'--blocks must be one of {", ".join(e.BLOCKS)}')
    if vals.get('stop') and vals['stop'] not in STOPS: die(f'--stop must be one of {", ".join(STOPS)}')
    if vals.get('covers') and not vals.get('video'): die('--covers needs --video (the content folder the box is on)')
    if vals.get('video') and not (ROOT / 'content' / vals['video'] / 'status.md').is_file(): die(f"--video {vals['video']}: no content/{vals['video']}/status.md")
    default = vals.get('default', '(ours) no default: waiting for his answer')
    if '(ours)' not in default.lower(): die('--default must be marked "(ours)": a suggestion, never his word')
    path = e.ASKS; before = path.read_text() if path.exists() else ''
    if any(x['id'] == vals['id'] for x in e.load_asks()): die(f"--id {vals['id']} already exists in ops/asks.yaml: one question per decision; nothing was changed.")
    rec = [('id', vals['id']), ('ask', q), ('raised', clock.today().isoformat()), ('why', vals['why']), ('unblocks', vals['unblocks']), ('status', 'open'), ('blocks', blocks),
           ('default', default), ('source', vals.get('source', 'ops/asks.yaml'))] + [(k, vals[k]) for k in ('video', 'covers', 'stop') if vals.get(k)]
    block = '\n'.join(('- ' if i == 0 else '  ') + f'{k}: "{v}"' for i, (k, v) in enumerate(rec)) + '\n'
    path.write_text(before.rstrip('\n') + '\n\n' + block)
    try: e.load_asks()
    except SystemExit as err:
        path.write_text(before); die(f'the new ask does not load ({err}); ops/asks.yaml is unchanged.')
    print(f"raised ask {vals['id']} in ops/asks.yaml (blocks: {blocks}). Not yet put to Albert: send it with `approve.py ask` on its box, then answer with `record --ask {vals['id']}`.")
    return 0


def said(t): return ' '.join(re.findall(r'[a-z0-9]+', str(t).lower()))


def thaw_words_problem(words, area):
    """None when these words can end the freeze of `area`: they say thaw (or unfreeze), name the area, and are not a no."""
    w = f' {said(words)} '
    if not (' thaw ' in w or ' unfreeze ' in w) or f' {said(area)} ' not in w: return f'the words must say "thaw" and name the area ("{area}"): a general ok does not end a freeze'
    if re.search(r' (no|not|never|don t|dont|wait|stop) ', w) or DEFER.match(words): return 'those words are not a yes'


def record_thaw(a):
    """record --thaw A --words W --source S: NEW words of his for this one thaw. Words already written anywhere in the records are refused, so an old quote cannot be spent."""
    opt, pos = parse(a, ('--thaw', '--words', '--source'))
    area = opt.get('thaw', ''); words = squash(opt.get('words', '')).replace('"', "'"); source = squash(opt.get('source', ''))
    if pos or not (re.fullmatch(r'[a-z0-9-]+', area) and words and len(re.findall(r'\w', source)) >= 6): die('usage: approve.py record --thaw <area> --words "<his new words>" --source "<where and when he said it>"')
    why = thaw_words_problem(words, area)
    if why: die(why)
    for f in sorted((ROOT / 'memory').glob('*.md')) + [ROOT / 'ops/asks.yaml']:
        if f.is_file() and f' {said(words)} ' in f' {said(f.read_text(errors="replace"))} ': die(f'those words are already in {f.relative_to(ROOT)}: a thaw needs new words of his, said for this thaw; nothing was recorded')
    d = clock.day_text(); book = ROOT / 'memory/DECISIONS.md'; book.parent.mkdir(parents=True, exist_ok=True)
    before = book.read_text() if book.exists() else ''
    book.write_text(before.rstrip('\n') + f'\n- {d}: Albert thaws fix area {area}: "{words}" (written by approve.py record --thaw; said: {source})\n')
    ledger_add(d, 'youtube-studio', f'Thaw fix area {area}', words, f'memory/DECISIONS.md, record --thaw, {source}', again=True)
    print(f'recorded in memory/DECISIONS.md and memory/APPROVALS.md; now: python3 scripts/fix_rounds.py thaw {area}'); return 0


def main(a):
    if not a or a[0] in ('-h', '--help', 'help'): print(__doc__); return 0
    if a[0] == 'close': return close(a[1:])
    if a[0] == 'raise': return raise_ask(a[1:])
    if a[0] == 'record': return record_thaw(a[1:]) if '--thaw' in a else record(a[1:])
    if a[0] == 'ask': return ask(a[1:])
    if a[0] == 'check': return check(a[1:])
    if a[0] == 'list': return lst(a[1:])
    die(f'unknown command {a[0]!r}. Commands: record, ask, check, close, raise, list. See: python3 scripts/approve.py --help')


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
