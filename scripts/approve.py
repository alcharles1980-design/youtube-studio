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
      --no: writes  **Albert (D Mon YYYY, no):** "his words"  on the box, unticks it, and adds a ledger row marked no (his refusal or his choice against).
      --not-yet: he has not answered ("I will shortly"). Writes  **Albert (D Mon YYYY, not yet):** "his words", unticks the box, takes back an earlier yes on it, grants
      NO further round, and adds a ledger row marked not-yet. With the date and words of a "no" already on the box it corrects that "no" (recorded as a refusal by mistake).
      Refuses: words with fewer than two letters; no --source; a box that is not one of Albert's (no **Albert** in it); a box that does not exist or matches more
      than one; a yes made of "no", "not yet", "wait" and the like (record it with --no). "Yes" and "Do it" are real answers and are accepted.
  A box that says "Albert decides" (the rounds box, "at most 3 rounds, then Albert decides") can be asked and recorded like a box marked **Albert**: yes = he accepts the work as it
      stands (box ticked, no further round without a later word); no = rework, exactly ONE more round of each kind. The tool writes the rounds scored at that moment
      beside the row in memory/APPROVALS.md ("[rounds when recorded: cold=7 viewer=4]"). A word typed by hand on a page counts for nothing (`check` fails it).
  python3 scripts/approve.py ask content/<folder> --box "<text of ONE box of his>" --question "<the one question>" [--ask <id>]
      marks that box "(asked <date>)" (an older question on it is replaced, never two open) and prints the exact message to send Albert: one box, one question,
      one phone screen. --ask <id> (28 Dec 2026, INBOX i030) also writes that day as `asked` on the open ask in ops/asks.yaml (same checks as `record --ask`). Refuses a box that is not his, one that already carries his word, a question with more than one question mark, or one over 600 characters.
      His answer is then written with `record` (post-mortem N16: on 14 Dec he was once asked four things at once). A question of his is not an approval.
  python3 scripts/approve.py topic-message content/<folder> --words "<his message, exactly>" --date "24 Dec 2026" --source "<where and when he sent it>"
      (23 Dec 2026) puts on record the message in which Albert himself gave this video's topic (company plus content type or objective), when the video is started:
      one line on status.md and a row in memory/APPROVALS.md marked "topic" (not a yes to any box; a line typed by hand counts for nothing). One per video.
      Whoever starts the video from his message (main chat or showrunner) records it FOR that video. The same message for a second video needs --again "<why>".
      Known limit: like `record`, the tool cannot prove the words are his; `engine.py check` and the board list every box ticked this way, with words and source.
  python3 scripts/approve.py record-topic content/<folder> --box topic|opening
      (Albert, 23 Dec 2026 21:30 and 23:21 ET: his topic message is his yes to the topic box and to the opening approval.) Takes no words, date or box text:
      all come from that record. It can tick those two boxes only, and refuses without the record, with any box above still open (or [~] without its stated reason it does not apply; no [~] in 4b), (opening) without a
      saved PASS of the fresh opening review, on a held video, or once he has been asked or has said no. Every other box of his needs `record`.
  python3 scripts/approve.py proceed-angle content/<folder>
      (Albert, 30 Dec 2026 22:03 ET) an angle-and-title ask he has not answered within 60 minutes: the top-ranked angle proceeds. It takes no time: the sent time is the
      `asked_at` line `ask --ask <id>` wrote on the open ask in ops/asks.yaml, or that line's commit time if later (commit it when you send; a repeated ask restarts the hour).
      Ticks the topic box ONLY, with his standing rule's own words, and the ledger row names the rule, the ask and the sent time. Refuses without his topic message on
      record (the topic itself must be his), without such an ask or with it uncommitted, before 60 minutes, once any answer of his is on the box, and on a held video. It never
      covers upload, publish, spend past a cap or any other box. A later answer of his is recorded with `record` (or record --no) as always, and wins.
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
import datetime, hashlib, os, pathlib, re, subprocess, sys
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
FORM = re.compile(r'\*\*Albert \((\d{1,2}) ' + MON + r' (\d{4})(, no|, not yet)?\):\*\*[ \t]*["“]([^"“”]+)["”]')      # not yet = **Albert (29 Dec 2026, not yet):** "words" (engine.YN reads group 4)
SUFFIX = {'yes': '', 'no': ', no', 'not-yet': ', not yet'}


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
    with again=True (record --again, 19 Dec 2026) the source also has to match, so a same-day repeat of a short answer gets its own row).
    A repeat is a repeat only on the SAME box ("1. Yes 2. Yes" is two approvals): a yes dropped that way would leave a box without its own row."""
    # a row taken from his topic message belongs to its own box: it never swallows a later `record` of the same words
    had = ledger_rows(); new = dict(video=video, box=cell(box)[:140])
    if any((again or not r['source'].startswith("Albert's topic message, ")) and r['date'] == date and r['video'] == video and norm(r['words']) == norm(words) and r['yn'] == yn and same_box(r, new) and (not again or norm(r.get('source', source)) == norm(source))
           and not any(x['yn'] != yn and same_box(x, new) for x in had[i + 1:]) for i, r in enumerate(had)): return False      # another answer since: the same words are a new one
    t = LEDGER.read_text() if LEDGER.exists() else HEAD
    LEDGER.parent.mkdir(parents=True, exist_ok=True)
    LEDGER.write_text(t.rstrip('\n') + '\n' + f'| {date} | {cell(video)} | {cell(box)[:140]} | "{cell(words)}" | {yn} | {cell(source)} |\n')
    return True


def box_head(label):
    """a box's label without what was written on the box after it (an answer, "(asked ...)", a note)"""
    return re.split(r' Albert \(| +\(asked| +\(his topic message| +\[rounds when recorded', label)[0].strip()


def same_box(a, b):
    """do two ledger rows answer the same box of the same video? The label is our own and cut short, so what was written on the box after it (an answer, "(asked ...)", a note) is left out."""
    x, y = box_head(a['box']), box_head(b['box'])
    return a['video'] == b['video'] and (x == y or x.startswith(y + ' ') or y.startswith(x + ' '))


def in_force(rows):
    """the rows without the yes rows that a LATER row (by place in the ledger, not by date) on the same video and box took back with a "no" or a "not yet": what a tool that
    reads only the ledger may act on. A yes written after that counts again."""
    return [r for i, r in enumerate(rows) if not (r['yn'] == 'yes' and any(x['yn'] in ('no', 'not-yet') and same_box(r, x) for x in rows[i + 1:]))]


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
    opt, pos = parse(a, ('--box', '--words', '--date', '--source', '--ask'), ('--no', '--not-yet', '--overtakes', '--again'))
    if len(pos) != 1 or not opt.get('box') or not opt.get('words'): die('usage: approve.py record content/<folder> --box "<box text>" --words "<his words>" --source "<where and when he said it>" [--date "14 Dec 2026"] [--no | --not-yet]')
    if not str(opt.get('source', '')).strip() or len(re.findall(r'\w', opt.get('source', ''))) < 6: die('--source is required: where and when he said it (for example "chat, 15 Dec 2026 09:40 ET"). Words with no source are not recorded.')
    if opt.get('no') and opt.get('not-yet'): die('--no and --not-yet are two different answers: give one. Nothing was changed.')
    if opt.get('not-yet') and opt.get('ask'): die('a "not yet" answers no question, so it closes no ask: leave out --ask. Nothing was changed.')
    yn = 'no' if opt.get('no') else 'not-yet' if opt.get('not-yet') else 'yes'; no = yn != 'yes'      # no: not a yes (it never ticks, and it unticks)
    e = eng(); folder = folder_of(pos[0])
    words = ' '.join(opt['words'].split()).replace('"', "'").replace('“', "'").replace('”', "'")
    if len(re.findall(r'[^\W\d_]', words)) < 2: die(f'his words need at least two letters (got "{words}"): "..." or an empty answer is not a word of his.')
    if not no and (e.NOT_A_YES.match(words) or DEFER.match(words)): die(f'"{words}" is a refusal or a deferral, not a yes: it is not recorded as his approval. Record it with --no if he refused or chose against (**Albert (date, no):**), or with --not-yet if he has not answered yet (**Albert (date, not yet):**); the box stays open.')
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
    form = f'**Albert ({d}{SUFFIX[yn]}):** "{words}"'
    # --again (19 Dec 2026, PILOT_LESSONS 103): he can give the same short answer ("Yes") to two different questions on one day; the ledger row's source tells them apart.
    said = list(FORM.finditer(b.group(4)))
    cut = max((i for i, x in enumerate(said) if e.YN[x.group(4)] != yn), default=-1)      # his words since the last different answer: an earlier one was taken back
    if not opt.get('again') and any(norm(words) == norm(x.group(5)) for x in said[cut + 1:]): die('that word is already on this box (if he really said it again, to a new question, add --again)')
    text = re.sub(r'\s*\(asked[^)]*\)', '', b.group(4))                                    # the question is answered
    mark = ' ' if no and b.group(2) in 'xX' else 'x' if not no and b.group(2) == ' ' else b.group(2)      # a no or a not yet after his yes: the box is open again
    lines[n] = f'{b.group(1)}{mark}{b.group(3)}{text.rstrip()} {form}'
    if not no and not e.albert_word(lines[n]): die('internal: the line written is not read back as his word; nothing was changed')
    for j, ln in enumerate(lines):
        m2 = re.match(r'(\s*- \[ \] )(.*)$', ln)
        if m2 and j != n and m2.group(2).strip() in [x.strip() for x in over]: lines[j] = f"{ln.rstrip()} [~] overtaken by Albert's word {d} (not ticked)"
    (folder / 'status.md').write_text('\n'.join(lines))
    box = re.sub(r'[`*]', '', FORM.sub('', b.group(4)).rstrip())[:90]      # our label is the box, never an answer already on it (in_force compares labels)
    if decision:
        box = box[:60]      # the rounds scored when he said it: the engine reads them back, so a later round is told from an earlier one even on the same day
        sec = dsec
        box += ' [rounds when recorded: ' + ' '.join(f'{k}={v}' for k, v in sorted(e.rounds_snapshot(folder, sec).items())) + ']'
    added = ledger_add(d, folder.name, box, words, opt['source'].strip(), yn, again=bool(opt.get('again')))
    left = [r for r in in_force(ledger_rows()) if r['yn'] == 'yes' and same_box(r, dict(video=folder.name, box=cell(box)[:140]))] if no else []
    if left: die(f'the box is unticked, but a yes of his for it still stands in memory/APPROVALS.md ("{left[-1]["words"][:60]}", {left[-1]["date"]}): this {yn} did not reach the ledger. Tell the lead.')
    if ask_id: close_ask(e, ask_id, words, d, folder.name)
    print(f'recorded on {folder.name}/status.md line {n + 1}: {form}' + ((' (box unticked)' if no else ' (box ticked)') if mark != b.group(2) else ' (box left open)' if no else '') + ('; added to memory/APPROVALS.md' if added else '; already in the ledger'))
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
        if inside and re.match(r'  asked(_at)?:', ln): continue
        if inside and re.match(r'  status:', ln): out += [f'  asked: "{clock.today().isoformat()}"', f'  asked_at: "{clock.today().isoformat()} {clock.now():%H:%M} ET"']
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
    topic = b.group(4).startswith(TOPIC_BOXES['topic'][1])
    if topic and not opt.get('ask') and any(x['status'] == 'open' and x.get('asked_at') and x.get('video') == folder.name and x.get('covers') and x['covers'] in b.group(4) for x in e.load_asks()):
        die('an open ask already times this box: give --ask <id>, so the hour restarts with this question. Nothing was changed.')
    if opt.get('ask'): ask_problem(e, opt['ask'], folder, b.group(4)); mark_asked(e, opt['ask'])
    text = re.sub(r'\s*\(asked[^)]*\)', '', b.group(4)).rstrip()
    lines[n] = f'{b.group(1)}{b.group(2)}{b.group(3)}{text} (asked {clock.day_text()})'
    (folder / 'status.md').write_text('\n'.join(lines))
    hour = ''
    if topic and opt.get('ask') and topic_record(folder)[0]:      # his rule of 30 Dec 2026: told in the message
        hour = '\nNo reply within an hour: I go ahead with this title and angle and build the script; a later answer of yours wins.'
        print('Commit ops/asks.yaml now: the hour counts from it. Unanswered after 60 minutes: python3 scripts/approve.py proceed-angle content/' + folder.name)
    print(f'marked "(asked {clock.day_text()})" on {folder.name}/status.md line {n + 1}.\n\nSend Albert exactly this:\n---\n{folder.name[11:]}: {re.sub(r"[`*]", "", text)[:90]}\n\n{q}\n\nReply with your own words; I write them down exactly.{hour}\n---')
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
            if f'{m.group(1)} {m.group(2)} {m.group(3)}' == r['date'] and eng().YN[m.group(4)] == r['yn'] and norm(m.group(5)) == norm(r['words']): return None
        return (f"the row of {r['date']} (\"{r['words'][:40]}\") is in memory/APPROVALS.md but its words are not on content/{r['video']}/status.md in the written form "
                f"**Albert ({r['date']}):** \"...\": a row typed into the ledger alone is not an approval. Use: python3 scripts/approve.py record content/{r['video']} --box \"<box text>\" --words \"<his exact words>\" --source \"<where and when he said it>\"")
    w = squash(r['words'])
    if any(w in squash(p_.read_text()) for p_ in row_places(r)): return None
    return f"the row of {r['date']} ({r['video']}) is not backed by its page or by the file its source column names: use python3 scripts/approve.py record"


def check(a):
    folders = [folder_of(x) for x in a] if a else [p.parent for p in sorted(ROOT.glob('content/*/status.md')) if not p.parent.name.startswith(('_', 'zz'))]   # zz-*: git-ignored check copies (19 Dec 2026)
    rows = ledger_rows(); bad = []; n = 0; held = []
    for f in folders:
        text = (f / 'status.md').read_text()
        for line, m in ((l, m) for l in text.split('\n') for m in FORM.finditer(l)):
            n += 1; d = f'{m.group(1)} {m.group(2)} {m.group(3)}'; w = m.group(5).strip(); yn = eng().YN[m.group(4)]
            day = day_of(d)
            if not (day and eng().ledger_row_for(f.name, day, yn, w, rows, line)):
                if eng().held_elsewhere(f.name, line, m, rows): held.append(f'{f.name}: "{w[:60]}" ({d}) is recorded for another box: it does not count there (a ticked box with no word of its own: engine.py check shows the STOP and the command)'); continue
                bad.append(f'{f.name}/status.md: **Albert ({d}{SUFFIX[yn]}):** "{w[:60]}" is not in memory/APPROVALS.md (if it is his real word: python3 scripts/approve.py record ...; if not, take it off the page)')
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
    for h in held: print('HELD: ' + h)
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
        if ask['covers'] in b['text'] and b['state'] == 'done' and not e.went_ahead_only(folder.name, b['text']):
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


# ---------------------------------------------------------------------------------------------------------------------------------
# His topic message as his yes (Albert, 23 Dec 2026: "yes, you can work on that provision for the first version." and "YES is the answer").
# TWO boxes, held here word for word (not read from the template, so editing a page cannot widen what this may tick; tests hold the two equal).
# ---------------------------------------------------------------------------------------------------------------------------------
TOPIC_BOXES = {'topic': ('1', '**Albert said yes** to the topic, title A and the angle (date)'),
               'opening': ('4b', '**Albert approved the opening** (date; his own words only tick this box)')}
STANDING_FROM = datetime.date(2026, 12, 23)      # the day he said it: no older message and no older video is covered
TOPIC_LINE = re.compile(r'^\*\*Topic message \((\d{1,2} ' + MON + r' \d{4})\):\*\* "([^"\n]+)" ; source: (.+)$', re.M)
BOX_LINE = re.compile(r'(\s*- \[)( |x|X|~)(\] )(.*)$')


def day_of(text):
    m = re.match(r'^(\d{1,2}) ' + MON + r' (\d{4})$', str(text))
    if not m: return None
    try: return datetime.date(int(m.group(3)), MONTHS.index(m.group(2)) + 1, int(m.group(1)))
    except ValueError: return None


def put(path, text):
    """Whole file or nothing: a killed run leaves the old page."""
    tmp = path.with_name(path.name + '.part'); tmp.write_text(text); os.replace(tmp, path)


def video_day(folder):
    try: return datetime.date.fromisoformat(folder.name[:10])
    except ValueError: return None


TOPIC_SOURCE = "Albert's topic message, "      # a ledger source that starts so came from record-topic


def settled(e, folder, want, text):
    """A [~] box counts as done only when it is the template's own box followed by a stated reason it does not apply (the legend: "n/a" or the exception and why).
    Never one of his, never one he decides, never a reason that says the work is waiting, never one that claims he accepted something."""
    if text.startswith('**Albert') or e.DECIDES.search(want): return False
    t = want.replace('<slug>', folder.name[11:]).replace('<folder>', folder.name)
    if not text.startswith(t): return False
    why = text[len(t):]
    if re.search(r'\b(waiting|wait|pending|deferred|not yet|in progress|later)\b', why, re.I) or re.search(r'\bAlbert\b', why): return False
    sys.path.insert(0, str(ROOT / 'pipeline/qa'))
    try: import contract_check
    except (ImportError, OSError, SyntaxError): return False
    return contract_check._reason_ok(why)


def topic_boxes_recorded():
    """One line per box ticked from a topic message or under his standing rule on angles, for the report he sees: a false record is visible to him."""
    angles = [f"{r['video']}: topic box ticked under your standing rule on angles, not by an answer to the question ({r['source'].split('; ', 1)[-1]})"
              for r in in_force(ledger_rows()) if r['yn'] == 'yes' and r['source'].startswith(ANGLE_SOURCE)]
    return angles + [f"{r['video']}: \"{r['box'].split(' (date')[0]}\" ticked {r['date']} from your topic message \"{r['words']}\" ({r['source'][len(TOPIC_SOURCE):].split('; standing decisions')[0]})"
            for r in in_force(ledger_rows()) if r['yn'] == 'yes' and r['source'].startswith(TOPIC_SOURCE)]


def topic_record(folder):
    """-> (dict(date, words, source), None) for the topic message on record for this video, else (None, why). The line on the page AND the ledger row."""
    lines = TOPIC_LINE.findall((folder / 'status.md').read_text())
    if len(lines) != 1: return None, f'{len(lines)} topic-message lines on {folder.name}/status.md (there must be exactly one: approve.py topic-message writes it)'
    d, _, words, source = lines[0]
    if not any(r['video'] == folder.name and r['yn'] == 'topic' and r['date'] == d and r['words'] == words and r['source'] == source for r in ledger_rows()):
        return None, 'the topic-message line is not in memory/APPROVALS.md as written (typed or changed by hand): it counts for nothing'
    day = day_of(d)
    if day is None or day < STANDING_FROM or day > clock.today(): return None, f'the topic message is dated {d}: it must be from 23 Dec 2026 or later and not in the future'
    if video_day(folder) is None or video_day(folder) < STANDING_FROM: return None, f'{folder.name} is not a new video: the standing decision covers videos started from 23 Dec 2026'
    return dict(date=d, words=words, source=source), None


# what his yes on the opening accepts, beside the latest opening review: everything the opening film is built from. The render's own list (voice_check.input_names, what
# render_video.py --opening records) and the picture plan (his_word.plan_paths), plus what the film's build steps read that neither names. A name with no file yet is kept:
# adding or deleting it after his yes is a change too.
OPENING_ALSO = ('voice/lines.json', 'voice/hook_joined_lines.json', 'voice/hook_gaps.json', 'visuals/spec.py', 'visuals/scene.yaml', 'visuals/v5')


def opening_inputs(folder):
    sys.path.insert(0, str(ROOT / 'pipeline/qa')); import his_word, voice_check
    return tuple(dict.fromkeys((*voice_check.input_names(folder, 'opening'), *his_word.plan_paths(folder), *OPENING_ALSO)))


def opening_yes(e, folder, report):
    """True when his yes on the opening's rounds box covers the opening as it is now (his_word.yes_for, the one rule)."""
    sys.path.insert(0, str(ROOT / 'pipeline/qa')); import his_word
    paths = opening_inputs(folder) + ((str(report),) if report.is_file() else ())
    return bool(his_word.yes_for(folder, e.decision_text(folder, '4b'), paths))


def topic_problem(e, folder, which):
    """None when `record-topic --box which` may tick that box now (held videos aside: record_topic asks the engine), else (kind, why).
    kind: 'work' = agents still have something to finish; 'ask' = this message cannot stand for this box."""
    try:
        rec, why = topic_record(folder)
        if rec is None: return 'ask', why
        label, want = TOPIC_BOXES[which]
        tpl = e.parse_status(e.CONTENT / '_template/status.md')[1]
        page, sec = [], None                                    # (section label, mark, text) of every box, in file order
        for line in (folder / 'status.md').read_text().split('\n'):
            if line.startswith('## '): h = re.match(r'## (\d+[a-z]?)\.', line); sec = h.group(1) if h else None
            b = BOX_LINE.match(line)
            if b: page.append((sec, b.group(2), b.group(4).rstrip()))
        hits = [i for i, x in enumerate(page) if x[0] == label and x[2] == want]
        if len(hits) != 1: return 'ask', f'the {which} box is not on the page word for word, once, in section {label} (already answered, asked, refused or edited): only approve.py record can answer it'
        i = hits[0]
        if page[i][1] != ' ': return 'ask', f'the {which} box is marked [{page[i][1]}] without his words: only approve.py record can answer it'
        t = [n for n, b in enumerate(tpl) if b['text'] == want]
        if len(t) != 1: return 'ask', f'content/_template/status.md does not hold the {which} box exactly once, so what must come before it cannot be known'
        have = {e.box_key(x[2], folder.name) for x in page[:i]}
        gone = [b['text'] for b in tpl[:t[0]] if e.box_key(b['text'], 'x' * 11) not in have]
        if gone: return 'work', f'{len(gone)} box(es) the template has above it are not on this page (first: "{gone[0][:60]}")'
        for sec_, mark, text in page[:i]:
            if mark == '~' and sec_ != '4b':      # the opening's own checks and its fresh review are never excused
                want_ = next((b['text'] for b in tpl[:t[0]] if e.box_key(b['text'], 'x' * 11) == e.box_key(text, folder.name)), None)
                if want_ and settled(e, folder, want_, text): continue
            if mark not in 'xX': return 'work', f'a box above it is not done ([{mark}]; [~] counts only with its reason it does not apply, never in section 4b): "{text[:80]}"'
            if text.startswith('**Albert') and not e.albert_word(text, folder.name): return 'work', f'a box of his above it is ticked without his recorded word: "{text[:80]}"'
        if which == 'opening':
            for s in ('4', '4b'):
                if e.gate_decision(folder, s)['blocked']: return 'work', f'the review rounds of section {s} are over the limit and wait for his decision'
            rows = e.kind_rows(folder, 'opening')
            last = rows[-1] if rows else {}
            rep = ROOT / (last.get('report') or 'no-report')
            if not (e.gate_decision(folder, '4b')['accepted'] and opening_yes(e, folder, rep)):
                if (last.get('verdict') or '').upper() != 'PASS' or not rep.is_file() or hashlib.sha256(rep.read_bytes()).hexdigest() != last.get('report_sha256'):
                    return 'work', 'the latest fresh opening review is not a saved PASS (evals/gate_log.csv and its report: review.py launch opening, then save)'
    except (OSError, UnicodeError, ValueError, KeyError) as err:
        return 'work', f'the check could not run ({type(err).__name__}: {err})'
    return None


def topic_message(a):
    opt, pos = parse(a, ('--words', '--date', '--source', '--again'))
    again = ' '.join(opt.get('again', '').split()).replace('|', '/')
    if len(pos) != 1 or not all(opt.get(k) for k in ('words', 'date', 'source')): die('usage: approve.py topic-message content/<folder> --words "<his message, exactly>" --date "24 Dec 2026" --source "<where and when he sent it>"')
    e = eng(); folder = folder_of(pos[0]); page = folder / 'status.md'
    words = ' '.join(opt['words'].split()).replace('"', "'").replace('“', "'").replace('”', "'").replace('|', '/')
    source = ' '.join(opt['source'].split()).replace('|', '/'); d = opt['date']; day = day_of(d)
    if len(re.findall(r'[^\W\d_]{2,}', words)) < 2: die('a topic message names a company and a content type or objective: that is not one.')
    if '?' in words or '**' in words or e.NOT_A_YES.match(words) or DEFER.match(words): die('that is a question, a refusal or a deferral, not a message giving a topic. Ask him instead.')
    if re.search(r'\balbert\b|\bthe owner\b', words, re.I): die('those words speak ABOUT him: they are a paraphrase. Give his own message, exactly.')
    if len(re.findall(r'\w', source)) < 6: die('--source is required: where and when he sent it (for example "chat, 24 Dec 2026 09:10 ET")')
    if day is None: die('--date is the day HE sent it, written like 24 Dec 2026')
    if day < STANDING_FROM or day > clock.today(): die(f'{d}: the standing decision covers messages from 23 Dec 2026 to today')
    if video_day(folder) is None or video_day(folder) < STANDING_FROM: die(f'{folder.name} is not a new video (started from 23 Dec 2026): ask him as before')
    other = next((r['video'] for r in ledger_rows() if r['yn'] == 'topic' and r['video'] != folder.name and norm(r['words']) == norm(words)), None)
    if other and len(re.findall(r'\w', again)) < 15: die(f'that message already started {other}. If he named two videos in one message, add --again "<why this message also gives this video>".')
    if again: source = f'{source} (again: {again})'
    line = f'**Topic message ({d}):** "{words}" ; source: {source}'
    text = page.read_text(); there = TOPIC_LINE.findall(text)
    mine = [r for r in ledger_rows() if r['yn'] == 'topic' and r['video'] == folder.name]
    same = [r for r in mine if (r['date'], r['words'], r['source']) == (d, words, source)]
    if there or len(mine) != len(same): die(f'{folder.name} already has a topic message on record (one per video; it is never replaced)')
    if any(b['state'] == 'done' and b['sec'] >= 2 for b in e.parse_status(page)[1]): die('this video is past the research gate: the message is put on record when the video is started. Ask him as before.')
    lines = text.split('\n'); at = next((n for n, l in enumerate(lines) if l.startswith('## ')), None)
    if at is None: die(f'{folder.name}/status.md has no sections; nothing was changed.')
    if not same: ledger_add(d, folder.name, 'topic message (the video was started from it; not a yes to any box)', words, source, 'topic')
    lines[at:at] = [line, '']
    put(page, '\n'.join(lines))
    print(f'topic message recorded on {folder.name}/status.md and in memory/APPROVALS.md. No box is ticked: run record-topic when the engine says RECORD.')
    return 0


def record_topic(a):
    opt, pos = parse(a, ('--box',))
    if len(pos) != 1 or opt.get('box') not in TOPIC_BOXES: die('usage: approve.py record-topic content/<folder> --box topic|opening   (no other box can be recorded this way)')
    e = eng(); folder = folder_of(pos[0]); which = opt['box']
    try: held = e.moves(e.snapshot())[folder.name]
    except (Exception, SystemExit) as err: die(f'the engine cannot say whether {folder.name} is held ({type(err).__name__}: {err}); nothing was changed.')
    if held['held']: die(f'{folder.name} is HELD by a STOP; nothing is recorded on it: {held["why"][:300]}')
    bad = topic_problem(e, folder, which)
    if bad: die(f'{bad[1]}. Nothing was changed.')
    rec = topic_record(folder)[0]; want = TOPIC_BOXES[which][1]; page = folder / 'status.md'
    lines = page.read_text().split('\n')
    n = next(i for i, l in enumerate(lines) if (b := BOX_LINE.match(l)) and b.group(4).rstrip() == want)
    b = BOX_LINE.match(lines[n])
    form = f'**Albert ({rec["date"]}):** "{rec["words"]}"'
    lines[n] = f'{b.group(1)}x{b.group(3)}{want} {form} (his topic message; standing decisions of 23 Dec 2026)'
    if not e.albert_word(lines[n]): die('the line would not be read back as his word; nothing was changed.')
    # the ledger first: killed between the two writes, check still passes (the words are on the page's topic line) and a second run finishes the job
    ledger_add(rec['date'], folder.name, re.sub(r'[`*]', '', want)[:90], rec['words'], f"{TOPIC_SOURCE}{rec['source']}; standing decisions of 23 Dec 2026 21:30 ET and 23:21 ET; {which} box", again=True)
    put(page, '\n'.join(lines))
    print(f'recorded on {folder.name}/status.md line {n + 1}: {form} ({which} box ticked, from his topic message)')
    return 0


ANGLE_SOURCE = "Albert's standing rule on angles, "      # a ledger source that starts so came from proceed-angle (engine.ledger_row_for counts it on its own box only)
ANGLE_DATE, ANGLE_SAID = '30 Dec 2026', 'chat, 30 Dec 2026 22:03 ET'
ANGLE_WAIT = datetime.timedelta(minutes=60)
ANGLE_WORDS = ("As for video angles, I need you to research the best angles in terms of what's most likely to gain the most traction. So what you did with linking Marvel to NVIDIA "
               "was smart. So you need to proceed. If I do not respond in a timely manner, such as an hour, to your request, and continue and build out the script.")


def line_committed(path, ask_id, key):
    """-> when the commit that holds this ask's `key` line was made (aware, ET); None when it is not committed or git cannot say."""
    inside = False
    for n, ln in enumerate(path.read_text().split('\n'), 1):
        if ln.startswith('- id:'): inside = ln.split(':', 1)[1].strip().strip('"') == ask_id
        if inside and ln.startswith(f'  {key}:'):
            r = subprocess.run(['git', '-C', str(path.parent), 'blame', '--porcelain', '-L', f'{n},{n}', '--', path.name], capture_output=True, text=True, timeout=60)
            at = re.search(r'^committer-time (\d+)$', r.stdout, re.M)
            if r.returncode or not at or r.stdout.startswith('0' * 40): return None
            return datetime.datetime.fromtimestamp(int(at.group(1)), clock.TZ)
    return None


def proceed_angle(a):
    opt, pos = parse(a, ())      # no time is taken from the caller
    if len(pos) != 1: die('usage: approve.py proceed-angle content/<folder>')
    e = eng(); folder = folder_of(pos[0]); page = folder / 'status.md'; want = TOPIC_BOXES['topic'][1]
    try: held = e.moves(e.snapshot())[folder.name]
    except (Exception, SystemExit) as err: die(f'the engine cannot say whether {folder.name} is held ({type(err).__name__}: {err}); nothing was changed.')
    if held['held']: die(f'{folder.name} is HELD by a STOP; nothing is recorded on it: {held["why"][:300]}')
    if topic_record(folder)[0] is None: die(f'his rule covers the angle and title, not the topic: {topic_record(folder)[1]}. Nothing was changed.')
    lines = page.read_text().split('\n')
    hits = [(i, b) for i, l in enumerate(lines) if (b := BOX_LINE.match(l)) and b.group(4).startswith(want)]
    if len(hits) != 1: die('the topic box is not on the page once, word for word; nothing was changed.')
    n, b = hits[0]; rest = b.group(4)[len(want):].strip()
    asked = re.fullmatch(r'\(asked (\d{1,2} ' + MON + r' \d{4})\)', rest)
    if not asked or b.group(2) != ' ': die('the topic box must be open with one "(asked <date>)" and nothing else: not asked yet, already answered or edited. Only approve.py record can answer it.')
    timed = [x for x in e.load_asks() if x['status'] == 'open' and x.get('video') == folder.name and x.get('asked_at') and x.get('covers') and x['covers'] in b.group(4)]
    if len(timed) != 1: die(f'{len(timed)} open asks in ops/asks.yaml time this box (there must be one: approve.py raise, then ask --ask <id>); nothing was changed.')
    stamp = re.fullmatch(r'(\d{4}-\d{2}-\d{2}) (\d{2}):(\d{2}) ET', timed[0]['asked_at'])
    try: sent = datetime.datetime.combine(datetime.date.fromisoformat(stamp.group(1)), datetime.time(int(stamp.group(2)), int(stamp.group(3))), clock.TZ)
    except (AttributeError, ValueError): die(f'the asked_at of ask {timed[0]["id"]} is not "YYYY-MM-DD HH:MM ET"; nothing was changed.')
    if day_of(asked.group(1)) != sent.date(): die(f'the box says it was asked {asked.group(1)}, ask {timed[0]["id"]} says {timed[0]["asked_at"]}: ask again with --ask; nothing was changed.')
    committed = line_committed(e.ASKS, timed[0]['id'], 'asked_at')
    if committed is None: die('the ask is not committed (git commit ops/asks.yaml when you send it): the hour cannot be shown to have passed; nothing was changed.')
    sent = max(sent, committed)
    waited = clock.now() - sent
    if waited < ANGLE_WAIT: die(f'the question was sent {max(0, int(waited.total_seconds() // 60))} minutes ago: his rule gives him an hour. Nothing was changed.')
    said = [r for r in ledger_rows() if r['video'] == folder.name and r['box'].startswith(re.sub(r'[`*]', '', want)[:40]) and r['yn'] != 'topic']
    if said: die(f'an answer of his on this box is already in memory/APPROVALS.md ("{said[-1]["words"][:60]}"); nothing was changed.')
    sent_text = f'{clock.day_text(sent.date())} {sent.hour:02d}:{sent.minute:02d} ET'
    form = f'**Albert ({ANGLE_DATE}):** "{ANGLE_WORDS}"'
    lines[n] = f'{b.group(1)}x{b.group(3)}{want} {rest} {form} (his standing rule, not an answer to this question: asked {sent_text}, no reply in 60 minutes, the top-ranked angle and title proceed)'
    if not e.albert_word(lines[n]): die('the line would not be read back as his word; nothing was changed.')
    ledger_add(ANGLE_DATE, folder.name, re.sub(r'[`*]', '', want)[:90], ANGLE_WORDS, f'{ANGLE_SOURCE}{ANGLE_SAID}; angle and title asked {sent_text} (ops/asks.yaml {timed[0]["id"]}), unanswered after 60 minutes', again=True)
    put(page, '\n'.join(lines))
    print(f'recorded on {folder.name}/status.md line {n + 1}: the topic box is ticked under his standing rule of {ANGLE_SAID} (asked {sent_text}, unanswered). Angle and title only.')
    return 0


def main(a):
    if not a or a[0] in ('-h', '--help', 'help'): print(__doc__); return 0
    if a[0] == 'close': return close(a[1:])
    if a[0] == 'raise': return raise_ask(a[1:])
    if a[0] == 'topic-message': return topic_message(a[1:])
    if a[0] == 'record-topic': return record_topic(a[1:])
    if a[0] == 'proceed-angle': return proceed_angle(a[1:])
    if a[0] == 'record': return record_thaw(a[1:]) if '--thaw' in a else record(a[1:])
    if a[0] == 'ask': return ask(a[1:])
    if a[0] == 'check': return check(a[1:])
    if a[0] == 'list': return lst(a[1:])
    die(f'unknown command {a[0]!r}. Commands: record, topic-message, record-topic, proceed-angle, ask, check, close, raise, list. See: python3 scripts/approve.py --help')


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
