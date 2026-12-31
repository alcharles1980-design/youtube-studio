#!/usr/bin/env python3
"""The production engine's eyes: every video's next step, who owns it, and which topic comes next (channel/ENGINE.md).

One source of truth, no second copy: each video's `status.md` (boxes in gate order), the topics list and the launch
order in channel/CONTENT_GUIDE.md section 6. This script only READS them, except `start`, which makes a new video
folder from content/_template/, marks the topic's row and rewrites content/BOARD.md.

usage:
  python3 scripts/engine.py check [--json]         exit 0 no STOP; 3 every STOP is listed (an OPEN ask in ops/asks.yaml names that video AND its `covers` phrase is in that box); 1 a STOP that is not listed; 2 the engine itself failed (reason on stderr). Contract: ops/CONTRACT_check_json in this file's header below.
  python3 scripts/engine.py brief [AGENT] [FOLDER]   the brief for the next step (FOLDER may be written content/<folder>/): Albert's direction, the box, what to read, the flaws page, the last handoff note
  python3 scripts/engine.py board [--write | --check] [--json]   every video: stage, next step, who; the topic queue
  python3 scripts/engine.py next [--json] [--free]   the one next action for an agent, and what is waiting on Albert now
                                                  (--free: leave out videos another agent holds on an unmerged video/ branch)
  python3 scripts/engine.py start N [--slug S] [--date YYYY-MM-DD] [--dry-run]   new folder for topic N from the template
  python3 scripts/engine.py check                 the brakes: videos in production, spend, overdue re-checks, approvals with no date

Box marks in status.md:  [x] done (date + finding)   [ ] open   [~] waived (n/a, or an accepted exception, with the reason)
A box with **Albert ...** in it is Albert's: an agent prepares it, asks, adds "(asked <date>)" to the box, and never ticks it.
Settings (limits, budgets, re-check dates, start_without_asking): ops/engine.json.
--write saves content/BOARD.md; --check fails if it is stale. The board does not count days (it prints the date he was asked); `next` and `check` do. Waiting on Albert = his open boxes in status pages + ops/asks.yaml, oldest first.

`check --json` (contract C1 of the round-2 setup review; tests/test_state_check_json.py pins it):
  {"exit_code": 0|1|2|3, "stop": n, "warn": n, "items": [{"level": "STOP"|"WARN", "code": "<stable-kebab-code>", "video": "<folder or ''>",
   "box": "<the box's text, first 80 characters, or ''>", "message": "<plain words>", "listed": true|false, "ask": "<ask id or ''>"}]}
  The process exit code equals "exit_code". "listed" is true for a STOP only when an OPEN ask names that same video AND its `covers` phrase is found in that box.
  There is no exception list: a ticked approval with no recorded words of Albert's is a STOP that holds THAT ONE video until `scripts/approve.py record` writes his words.

ONE function answers "may this video move, and what is its next step": moves(). state.py, `show`, the board, `next`, `start` and `brief` all call it;
a video held by a STOP is never offered as work anywhere."""
import csv, datetime, importlib.util, io, json, pathlib, re, shutil, subprocess, sys, shlex

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from clock import today as _today      # Albert's date (US Eastern), never the machine's own date (15 Dec 2026 setup review)
CONTENT = ROOT / 'content'
TOPICS = CONTENT / 'topics/2026-12-12_first-30-topics.csv'
GUIDE = ROOT / 'channel/CONTENT_GUIDE.md'
SETTINGS = ROOT / 'ops/engine.json'
BOARD = CONTENT / 'BOARD.md'
COSTS = ROOT / 'sessions/costs.csv'
DEFAULTS = dict(wip_limit=2, run_limit_usd=3, video_budget_usd=5, month_budget_usd=40, max_fix_rounds=7, formula_share_warn=0.5, channel_created=False,
                start_without_asking=False, next_topic_asked='', last_policy_check='', policy_check_every_days=60, last_demand_scan='', demand_scan_every_days=31)
ALBERT = re.compile(r"\*\*Albert|Albert's (final )?yes|by Albert\b", re.I)
ASKED = re.compile(r'\(asked[^)]*\)', re.I)
# ONE written form for Albert's own word on any box (15 Dec 2026, pre-merge review #1/#2): **Albert (14 Dec 2026):** "his words"
# (straight or curly quotes, at least one character inside). A pending note ("Waiting for Albert to say "approved"", "Albert's "yes" pending",
# "Ask Albert for his "yes" on 15 Dec") is NOT it. contract_check.check_gate4 and the ticked-approval check below both use albert_word().
ALBERT_FORM = '**Albert (D Mon YYYY):** "his words"'
ALBERT_WORD = re.compile(r'\*\*Albert \((\d{1,2}) (Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec) (\d{4})\):\*\*[ \t]*["\u201c]((?=[^"\u201c\u201d]*[^\s"\u201c\u201d])[^"\u201c\u201d]+)["\u201d]')
# Words that are a refusal or a deferral, not a yes (15 Dec 2026, confirmation review F2): the form with these does not tick a box.
NOT_A_YES = re.compile(r"^\W*(no|nope|not yet|not now|wait|later|hold|hold on|pending|maybe|undecided|no thanks)\W*$", re.I)
def albert_word(text, video=None):
    """-> (datetime.date, his words) for the first **Albert (D Mon YYYY):** "words" in `text`, else None (also None for a date that does not exist).
    With `video` given, only a word that is in memory/APPROVALS.md for that video counts: a word typed by hand on a page counts for nothing (final fixes G3)."""
    rows = ledger_rows() if video else None
    for m in ALBERT_WORD.finditer(standing_yes(text)):
        try: d = datetime.date(int(m.group(3)), MONTHS.index(m.group(2).lower()) + 1, int(m.group(1)))
        except ValueError: continue
        if d > _today() or NOT_A_YES.match(m.group(4).strip()): continue      # a future date, or "no" / "not yet", is not his word for this box
        if video and ledger_row_for(video, d, 'yes', m.group(4).strip(), rows, text) is None: continue
        return d, m.group(4).strip()
    return None
MONTHS = 'jan feb mar apr may jun jul aug sep oct nov dec'.split()
# 29 Dec 2026: his third answer, "not yet" (he has not answered: "I will shortly"), is written **Albert (29 Dec 2026, not yet):** "his words". It withdraws every
# earlier yes on that box (as a later "no" does), grants NO further round, and with the date and words of an earlier "no" it corrects that "no" (written as a refusal by mistake).
# YN reads the middle of WORD_FORM / approve.FORM: the one place the three answers are told apart.
YN = {None: 'yes', ', no': 'no', ', not yet': 'not-yet'}
def standing_yes(text):
    """the part of a box's text whose yes-words still stand: what follows his last "no" or "not yet" on it"""
    end = max((m.end() for m in WORD_FORM.finditer(text) if m.group(4)), default=0)
    return text[end:]


# Contract C2: his "no" is written **Albert (15 Dec 2026, no):** "his words". The box stays open; the engine says: rework, then ask again.
ALBERT_NO = re.compile(r'\*\*Albert \((\d{1,2}) (Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec) (\d{4}), no\):\*\*[ \t]*["\u201c]((?=[^"\u201c\u201d]*[^\s"\u201c\u201d])[^"\u201c\u201d]+)["\u201d]')
DECIDES = re.compile(r'Albert decides', re.I)      # a box that says the decision is his: an agent's [~] never closes it
# A step whose own box says it waits for a decision of Albert's is not work an agent can do now ("then Albert decides" is the rule inside the gate-4 box, not a wait)
WAITS = re.compile(r"after Albert|(?<!then )Albert decides|\(asked|awaiting Albert|waits? for Albert", re.I)


def _dates_in(text, rx):
    out = []
    for m in rx.finditer(text):
        try: out.append((datetime.date(int(m.group(3)), MONTHS.index(m.group(2).lower()) + 1, int(m.group(1))), m.group(4).strip()))
        except ValueError: continue
    return out


def albert_words(text):
    """Every yes-word of his in `text` -> [(date, words)] (not future-dated, not "no" / "not yet")."""
    return [(d, w) for d, w in _dates_in(standing_yes(text), ALBERT_WORD) if d <= _today() and not NOT_A_YES.match(w)]


def albert_no(text):
    """-> (date, words) of his first "no" in `text` (form in contract C2), else None."""
    got = _dates_in(text, ALBERT_NO)
    return got[0] if got else None


def round_limit():
    """The one number of 'at most N rounds, then Albert decides': max_fix_rounds in ops/engine.json (contract C3). Everything reads it here and nowhere else."""
    try: return int(checked_limits(settings())[0]['max_fix_rounds'])
    except (OSError, ValueError) as e: sys.exit(f'engine: ops/engine.json cannot be read ({type(e).__name__}: {str(e)[:120]}): the limit of fix rounds is not known')


# ---------------------------------------------------------------------------------------------------------------------------------
# The rounds rule and Albert's decision on it (ONE place; scripts/review.py, pipeline/qa/contract_check.py, pipeline/qa/versions.py and this file's
# video_state all call it; 15 Dec 2026, final fixes G1/G3/G4). "At most N rounds, then Albert decides."
#   - A box that says "Albert decides" can be asked and recorded with scripts/approve.py. Until the limit is reached it is an agent's box.
#   - When the scored rounds of any review kind of the section have reached the limit without a pass, or run past it, the section needs his decision.
#   - His recorded YES dated on or after the latest scored round: he accepts the work as it stands; the rule passes; NO further round without a later word.
#   - His recorded NO dated on or after the latest scored round: rework; exactly ONE more round of each kind, then the box needs a new word.
#   - A word dated before the latest scored round counts for nothing. A word that is not in memory/APPROVALS.md (typed by hand) counts for nothing.
# ---------------------------------------------------------------------------------------------------------------------------------
KIND_GLOBS = {'cold': ('scorecard',), 'fact': ('fact_review',), 'viewer': ('value_review', 'viewer_test'), 'pictures': ('pictures_review',), 'opening': ('opening_review',), 'compliance': ('compliance_review',)}
SCORED = ('cold', 'viewer', 'pictures', 'opening')
# the status.md box that holds the rounds rule of that gate: (section label, words the box text holds, lower case). A box of the section that says "Albert decides" is preferred.
ROUNDS_BOX = {'cold': ('4', 'cold_review_prompt.md'), 'viewer': ('4', 'value_review_prompt.md'), 'pictures': ('6', 'visual_review_prompt.md'), 'opening': ('4b', 'fresh opening review')}
COUNTED_VERDICTS = ('PASS', 'FIX FIRST', 'REJECTED', 'LAUNCHED')
COUNTS_LABEL = re.compile(r'\[rounds when recorded: ([^\]]*)\]')


def gate_rows():
    f = ROOT / 'evals/gate_log.csv'
    if not f.is_file(): return []
    with open(f, newline='', encoding='utf-8') as fh: return list(csv.DictReader(fh))


def kind_files(folder, kind):
    """The saved report files of this kind in audits/ (the launch records and rejected ones sit in sub-folders)."""
    a = pathlib.Path(folder) / 'audits'
    return sorted({p for k in KIND_GLOBS[kind] for p in a.glob(f'*{k}*.md')}) if a.is_dir() else []


def kind_rows(folder, kind, verdicts=COUNTED_VERDICTS):
    """The gate_log rows of this video and kind. A LAUNCHED row (written when the round was launched) is dropped once a later row of the same round exists
    (saved or rejected), so a round is one round however many rows it wrote."""
    v = pathlib.Path(folder).name
    rows = [r for r in gate_rows() if r.get('video') == v and r.get('kind') == kind]
    done = {(r.get('round') or '') for r in rows if (r.get('verdict') or '').upper() in ('PASS', 'FIX FIRST', 'REJECTED')}
    return [r for r in rows if (r.get('verdict') or '').upper() in verdicts and not ((r.get('verdict') or '').upper() == 'LAUNCHED' and (r.get('round') or '') in done)]


def _file_day(p): return (re.match(r'\d{4}-\d{2}-\d{2}', pathlib.Path(p).name) or [''])[0]


def round_dates(folder, kind):
    """The days of the scored rounds of one kind, oldest first: the larger of (gate_log rows: launched, saved and rejected ones all count) and (saved report
    files). Moving, renaming or deleting a file cannot lower the count; launching a review counts it whether or not it is saved."""
    rows = sorted(r.get('date') or '' for r in kind_rows(folder, kind)); files = sorted(_file_day(p) for p in kind_files(folder, kind))
    return rows if len(rows) >= len(files) else files


def scored_rounds(folder):
    """-> (count, [dates]) of the scored cold-review rounds of one video (a content folder path)."""
    d = round_dates(folder, 'cold')
    return len(d), sorted(x for x in (datetime.date.fromisoformat(s) if re.match(r'\d{4}-\d{2}-\d{2}$', s) else None for s in d) if x)


def _norm(t): return ' '.join(str(t).lower().split())


def ledger_rows():
    sys.path.insert(0, str(ROOT / 'scripts'))
    import approve
    return approve.ledger_rows()


def day_text(d): return f'{d.day} {MONTHS[d.month - 1].capitalize()} {d.year}'


# (31 Dec 2026) a yes counts on a box only with a ledger row recorded for THAT box, whatever its date: no older yes is let through. Only a "no" or "not yet"
# older than this day, which approves nothing, is still read where it was written.
NO_BOX_FROM = datetime.date(2026, 12, 20)


def row_names_box(row, text):
    """True when this ledger row was recorded on the box with this text: its label (approve.py cuts it at 60 or 90 characters) is the start of the box's own."""
    import approve
    body = approve.FORM.sub('', re.sub(r'^\s*- \[.\] ', '', text)).rstrip()      # his words on the box are not part of its label (approve.record cuts it the same way)
    p = approve.box_head(approve.cell(re.sub(r'[`*]', '', body))); h = approve.box_head(row['box'])
    return bool(h) and p.startswith(h) and len(h) >= min(55, len(p))


def ledger_row_for(video, d, yn, words, rows=None, text=''):
    """The memory/APPROVALS.md row that holds this word of his (same video, day, answer and words), or None: a word on a page that is not in the ledger was typed by hand.
    With `text` (the box, or its line) the row must have been recorded on THAT box: a yes to one box is never copied to another."""
    for r in (rows if rows is not None else ledger_rows()):
        if r['video'] == video and r['date'] == day_text(d) and r['yn'] == yn and _norm(r['words']) == _norm(words):
            # a yes from his topic message or the angle rule counts on the ONE box it was recorded for, never copied to another box; from BOX_FROM every word does
            own = r['source'].startswith(("Albert's topic message, ", "Albert's standing rule on angles, "))
            if (own or (text and (yn == 'yes' or d >= NO_BOX_FROM))) and not (text and row_names_box(r, text)): continue
            return r
    return None


WORD_FORM = re.compile(r'\*\*Albert \((\d{1,2}) (Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec) (\d{4})(, no|, not yet)?\):\*\*[ \t]*["“]([^"“”]+)["”]')


def hand_words(folder):
    """-> [(yn, date text, words)] on this video's status.md that are NOT in the approvals record (typed by hand)."""
    st = pathlib.Path(folder) / 'status.md'
    if not st.is_file(): return []
    rows, out = ledger_rows(), []
    for line, m in ((l, m) for l in st.read_text().splitlines() for m in WORD_FORM.finditer(l)):
        try: d = datetime.date(int(m.group(3)), MONTHS.index(m.group(2).lower()) + 1, int(m.group(1)))
        except ValueError: continue
        yn = YN[m.group(4)]
        if not ledger_row_for(pathlib.Path(folder).name, d, yn, m.group(5).strip(), rows, line) and not held_elsewhere(pathlib.Path(folder).name, line, m, rows): out.append((yn, day_text(d), m.group(5).strip()))
    return out


def put_right(video, line):
    """For words on this box line that ARE in the record, but for another box: -> the sentence naming the approve.py record command that would put each right, else ''."""
    out = ''; body = re.sub(r'^\s*- \[.\] ', '', line)
    for m in WORD_FORM.finditer(body):
        date = f'{m.group(1)} {m.group(2)} {m.group(3)}'; yn = YN[m.group(4)]; words = m.group(5).strip()
        rows = [r for r in ledger_rows() if r['video'] == video and r['date'] == date and r['yn'] == yn and _norm(r['words']) == _norm(words)]
        if not rows or any(row_names_box(r, body) for r in rows): continue
        box = re.split(r'\s*\(?\*\*Albert \(', body)[0].strip()[:70]
        flag = {'yes': '', 'no': ' --no', 'not-yet': ' --not-yet'}[yn]
        out += (f'. "{words[:40]}" is recorded for another box ("{rows[0]["box"][:50]}"), not this one. Only if he said it for THIS box too: python3 scripts/approve.py record content/{video} '
                f'--box {shlex.quote(box)} --words {shlex.quote(words)} --date "{date}" --source "<where and when he said it for this box>" --again{flag}; if not, ask him')
    return out


def held_elsewhere(video, line, m, rows=None):
    """True when the word `m` (a WORD_FORM match on the status page line `line`) is an old yes, older than NO_BOX_FROM, on a box, that the ledger holds for this video but for
    another box: it was not typed by hand, whatever the box's mark and whatever else is on it, so a later answer of his passes the check. It still counts for nothing
    (ledger_row_for refuses it); a ticked box with no word of its own has its own STOP (approval-without-words). A word in no row of this video, a newer word copied to
    another box, and a copy outside a box are "typed by hand"."""
    d = datetime.date(int(m.group(3)), MONTHS.index(m.group(2).lower()) + 1, int(m.group(1)))
    if d >= NO_BOX_FROM or YN[m.group(4)] != 'yes' or not re.match(r'\s*- \[( |x|X|~)\] ', line): return False
    rows, words = rows if rows is not None else ledger_rows(), m.group(5).strip()
    return not ledger_row_for(video, d, 'yes', words, rows, line) and any(r['video'] == video and r['date'] == day_text(d) and r['yn'] == 'yes' and _norm(r['words']) == _norm(words) for r in rows)


def section_boxes(folder, sec):
    """-> [(line text of the box without its mark)] of the boxes of status.md section `sec` (label such as '4' or '4b')."""
    st = pathlib.Path(folder) / 'status.md'; out, cur = [], None
    if not st.is_file(): return out
    for line in st.read_text().splitlines():
        if line.startswith('## '):
            h = re.match(r'## (\d+[a-z]?)\.', line); cur = h.group(1) if h else None; continue
        b = re.match(r'\s*- \[( |x|X|~)\] (.*)', line)
        if b and cur == sec: out.append(b.group(2))
    return out


def decision_text(folder, sec):
    """The text of the box of section `sec` that holds the rounds rule: the first that says "Albert decides" (and names rounds); else the one a ROUNDS_BOX phrase names; else None."""
    boxes = section_boxes(folder, sec)
    for t in boxes:
        if DECIDES.search(t) and re.search(r'rounds?', t, re.I): return t
    for kind, (s, phrase) in ROUNDS_BOX.items():
        if s == sec:
            for t in boxes:
                if phrase in t.lower(): return t
    return None


def decision_sec(folder, text):
    """The section label ('4', '4b', '6') whose rounds box has this text, else None."""
    n = _norm(ASKED.sub('', text))
    for s in sorted({v[0] for v in ROUNDS_BOX.values()}):
        d = decision_text(folder, s)
        if d is not None and _norm(ASKED.sub('', d)) == n: return s
    return None


def is_decision_box(folder, text):
    """True when `text` is the text of a rounds box (scripts/approve.py accepts such a box for ask and record, as it does a box marked **Albert**)."""
    return decision_sec(folder, text) is not None


def decision_words(folder, sec):
    """-> [dict(date, yn, words, counts)] in order: the words of his on the section's rounds box that are in the approvals record (typed ones are left out)."""
    t = decision_text(folder, sec); out = []
    if t is None: return out
    rows = ledger_rows(); name = pathlib.Path(folder).name
    for m in WORD_FORM.finditer(ASKED.sub('', t)):
        try: d = datetime.date(int(m.group(3)), MONTHS.index(m.group(2).lower()) + 1, int(m.group(1)))
        except ValueError: continue
        yn = YN[m.group(4)]; w = m.group(5).strip()
        if d > _today() or (yn == 'yes' and NOT_A_YES.match(w)): continue
        r = ledger_row_for(name, d, yn, w, rows, t)
        if r is None: continue
        c = COUNTS_LABEL.search(r['box']); counts = {}
        if c:
            for kv in c.group(1).split():
                k, _, n = kv.partition('=')
                if n.isdigit(): counts[k] = int(n)
        out.append(dict(date=d, yn=yn, words=w, counts=counts))
    return out


def _passed(folder, kind):
    rows = kind_rows(folder, kind)
    return bool(rows) and (rows[-1].get('verdict') or '').upper() == 'PASS'


def rounds_snapshot(folder, sec):
    return {k: len(round_dates(folder, k)) for k, (s, _) in ROUNDS_BOX.items() if s == sec}


def gate_decision(folder, sec, new_round=False):
    """The one answer for one section's rounds rule. -> dict(sec, kinds, rounds {kind: n}, allowed {kind: n}, accepted, blocked [kinds that need his decision],
    rework (a valid no with a round left), word (the last valid word or None), box (the rounds box text or None), limit)."""
    kinds = [k for k, (s, _) in ROUNDS_BOX.items() if s == sec]; limit = round_limit()
    dates = {k: round_dates(folder, k) for k in kinds}
    words = decision_words(folder, sec)
    def at(w, k): return w['counts'].get(k, sum(1 for x in dates[k] if x <= w['date'].isoformat()))
    last = words[-1] if words else None
    # 18 Dec 2026: his yes decides the kinds that had reached the limit when he said it (`decided`); a kind of the same section still under its
    # limit (video 3: the viewer test had 0 rounds when he accepted the script after 5 cold rounds) runs as normal and does not undo his yes.
    decided = [k for k in kinds if last and at(last, k) >= limit] or kinds
    latest = max([x for k in decided for x in dates[k]] or [''])
    accepted = bool(last and last['yn'] == 'yes' and last['date'].isoformat() >= latest and all(len(dates[k]) <= at(last, k) for k in decided))
    mistaken = {(w['date'], _norm(w['words'])) for w in words if w['yn'] == 'not-yet'}      # a "no" corrected by a not-yet grants nothing
    grants = [w for i, w in enumerate(words)      # nor does a yes a later not-yet took back
              if (w['yn'] == 'yes' and not any(x['yn'] == 'not-yet' for x in words[i + 1:])) or (w['yn'] == 'no' and (w['date'], _norm(w['words'])) not in mistaken)]
    allowed = {}
    for k in kinds:
        al = limit
        for w in grants:
            if w['yn'] != 'no': continue
            a = at(w, k)
            if a > 0 and a <= len(dates[k]) and w['date'].isoformat() < dates[k][a - 1]: continue      # a word dated before the latest round counts for nothing
            if a >= al: al = a + 1
        allowed[k] = al
    n = {k: len(dates[k]) for k in kinds}
    blocked = [k for k in kinds if not (accepted and k in decided) and (n[k] > limit or (n[k] == limit and not _passed(folder, k))) and n[k] >= allowed[k]]
    rework = any(not (accepted and k in decided) and n[k] >= limit and n[k] < allowed[k] for k in kinds)
    return dict(sec=sec, kinds=kinds, rounds=n, allowed=allowed, accepted=accepted, blocked=blocked, rework=rework, word=last, grant=grants[-1] if grants else None, box=decision_text(folder, sec), limit=limit, decided=decided)


def round_check(folder, kind, new_round=False):
    """The round rule for one gate. new_round=True asks about launching one more round today (it is refused after his yes, and after the one round a no allows).
    -> dict(rounds, limit, ok, need (the number of the first round with no word), word (iso date, words) of the last valid word, box, accepted)."""
    sec = ROUNDS_BOX[kind][0]; d = gate_decision(folder, sec)
    n = d['rounds'][kind] + (1 if new_round else 0); limit = d['limit']; w = d['grant']      # the word that gives leave: a not-yet never does
    word = (w['date'].isoformat(), w['words']) if w else None
    if new_round and d['accepted'] and kind in d['decided']: ok = False
    elif n <= limit: ok = True
    elif new_round: ok = n <= d['allowed'][kind]
    else: ok = (d['accepted'] and kind in d['decided']) or n <= d['allowed'][kind]      # his yes on the box decides only the kinds that were waiting for him
    return dict(rounds=n, limit=limit, ok=ok, need=(None if ok else (n if new_round else d['allowed'][kind] + 1)), word=word, box=ROUNDS_BOX[kind], accepted=d['accepted'], decided=kind in d['decided'])


def rounds_allowed(folder, rounds_box_text=None):
    """Rounds allowed for the gate-4 cold review of a video: round_limit() plus one for each recorded no of his given after the limit (one word = one more round)."""
    return gate_decision(folder, '4')['allowed']['cold']


DATE = re.compile(r'\b(\d{1,2}) (Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*(?: (\d{4}))?\b|\b(\d{4})-(\d{2})-(\d{2})\b')
ELI5 = re.compile(r"explained like you'?re (5|five)", re.I)
SLUG = re.compile(r'[a-z0-9][a-z0-9-]{1,60}$')
# Which page to read for a stage (matched on words in the status.md section title).
DOCS = [('start', 'channel/PRODUCTION_PROCESS.md step 1; channel/ENGINE.md section 3 (the branch is the claim)'),
        ('research', '.claude/skills/yt-video-research/SKILL.md; channel/PACKAGING.md sections 1-2'),
        ('outline', 'content/_template/outline.md; channel/FIRST_CUT.md'),
        ('cold review', 'pipeline/qa/cold_review_prompt.md; pipeline/qa/fact_review_prompt.md (fresh agents)'),
        ('script', 'channel/RULES.md R10; channel/SCRIPT_FLAWS.md; the pillar blueprint in channel/blueprints/'),
        ('lines', 'pipeline/voice/README.md steps 1-2'),
        ('pictures', 'channel/FIRST_CUT.md; pipeline/render/engine/README.md; pipeline/qa/visual_review_prompt.md'),
        ('voice', 'pipeline/voice/README.md'),
        ('opening', 'render_video.py VIDEO WORK --opening (channel/QUALITY_STANDARD.md gate 9)'),
        ('render', 'pipeline/render/engine/README.md; channel/BENCHMARK.md'),
        ('package', 'channel/PACKAGING.md; pipeline/qa/package_check.py; pipeline/qa/safety_check.py (gate 11b)'),
        ('store', 'scripts/export_video.py index; content/README.md'),
        ('publish', 'the video\'s UPLOAD.md; channel/GROWTH.md section 5; scripts/scoreboard.py')]
# Which specialist is first to handle a stage (channel/TEAM.md), matched on words in the status.md section title.
AGENTS = [('start', 'showrunner'), ('research', 'scout, then source-researcher (the claims ledger)'), ('outline', 'story-editor'),
          ('cold review', 'cold-reviewer and fact-checker (fresh contexts)'), ('script', 'scriptwriter'), ('lines', 'voice-producer'),
          ('pictures', 'art-director'), ('voice', 'voice-producer'), ('opening', 'voice-producer (hook lines, hook voice), art-director (visuals/hook_page.py), then render-engineer (render, opening review)'), ('render', 'render-engineer, then qc-inspector'),
          ('package', 'packager, then compliance-officer (fresh context)'), ('store', 'render-engineer'), ('publish', 'analyst')]
# Days after the upload at which an after-upload box falls due (matched on the box's words; anything else is due at once).
DUE = [(r'48[- ]hours?|first 48', 2), (r'\b28[- ]days?\b', 28), (r'\b7[- ]days?\b', 7), (r'A/B result', 14), (r'lessons written back', 28)]


ASKS = ROOT / 'ops/asks.yaml'
BLOCKS = ('now', 'first-upload', 'later')      # contract C8: what an open question holds up


def load_records(path):
    """Read a records file: a list of blocks, each `- key: value` then `  key: value`, one line per value, optional double quotes
    (no escapes: write Albert's quotation marks as curly ones). A small fixed form on purpose (no YAML library needed, same
    answer everywhere); real YAML readers read it the same way (tests/test_state_asks.py checks that). -> list of dicts."""
    out = []
    if not path.exists(): return out
    for n, raw in enumerate(path.read_text().splitlines(), 1):
        line = raw.rstrip()
        if not line.strip() or line.lstrip().startswith('#'): continue
        m = re.match(r'(- |  )([a-z_][a-z_0-9]*):\s*(.*)$', line)
        if not m: sys.exit(f'engine: {path.relative_to(ROOT)} line {n} is not "- key: value" or "  key: value": {line[:60]}')
        if m.group(1) == '- ': out.append({})
        elif not out: sys.exit(f'engine: {path.relative_to(ROOT)} line {n}: a value before the first "- "')
        v = m.group(3).strip()
        if len(v) >= 2 and v[0] == v[-1] == '"': v = v[1:-1]
        out[-1][m.group(2)] = v
    return out


def load_asks():
    """ops/asks.yaml -> list of dicts. Fields (contract C7/C8): id, ask (one plain question), raised (the day the question first appears in a repo file),
    asked (OPTIONAL: the day it was really put to Albert; only questions truly sent carry it), why, unblocks, blocks (now | first-upload | later),
    default (what we suggest, marked "(ours)"), status (open | answered), answer (his words, when answered), source (a repo path), video and covers
    (optional: the content folder and a phrase of the status box this ask stands for). `raised` and `asked` come back as dates (or None).
    Refuses: a missing field, a repeated id, an unknown blocks value, a source under /tmp, an answered ask with no words."""
    out = []
    for a in load_records(ASKS):
        for k in ('id', 'ask', 'raised', 'why', 'unblocks', 'status', 'blocks', 'default', 'source'):
            if not a.get(k): sys.exit(f'engine: ops/asks.yaml: ask "{a.get("id", "?")}" has no {k}')
        if a['status'] not in ('open', 'answered'): sys.exit(f'engine: ops/asks.yaml: ask {a["id"]}: status must be open or answered')
        if a['blocks'] not in BLOCKS: sys.exit(f'engine: ops/asks.yaml: ask {a["id"]}: blocks must be one of {", ".join(BLOCKS)}')
        if a['status'] == 'answered' and not a.get('answer'): sys.exit(f'engine: ops/asks.yaml: ask {a["id"]} is answered but has no answer (write his words)')
        if a['source'].startswith('/tmp') or '/tmp/' in a['source']: sys.exit(f'engine: ops/asks.yaml: ask {a["id"]}: the source must be a path in this repo, never /tmp')
        if '(ours)' not in a['default'].lower(): sys.exit(f'engine: ops/asks.yaml: ask {a["id"]}: the suggested default must be marked "(ours)"')
        for k in ('raised', 'asked'):
            if a.get(k):
                try: a[k] = datetime.date.fromisoformat(a[k])
                except ValueError: sys.exit(f'engine: ops/asks.yaml: ask {a["id"]}: {k} must be YYYY-MM-DD')
            else: a[k] = None
        a['since'] = a['asked'] or a['raised']
        out.append(a)
    ids = [a['id'] for a in out]
    dup = sorted({i for i in ids if ids.count(i) > 1})
    if dup: sys.exit('engine: ops/asks.yaml has a repeated id: ' + ', '.join(dup))
    return out


def load_settings(path=None):
    """the settings file as it is written, or OSError / ValueError saying why not: the ONE reader of ops/engine.json for every money path and every brake (settings() here,
    pipeline/paidjob.py off_reason, pipeline/render/cloud_render.py settings). It must hold ONE object, and no key twice: a list, a word or null there used to end a paid
    launch in a raw AttributeError, and a key written twice (a merge that kept both sides' line) was read last-one-wins without a word."""
    def pairs(items):
        seen = set()
        for k, _ in items:
            if k in seen: raise ValueError(f'ops/engine.json has the key {k!r} twice: one of the two lines must go')
            seen.add(k)
        return dict(items)
    try:
        with open(SETTINGS if path is None else path, encoding='utf-8') as fh: d = json.load(fh, object_pairs_hook=pairs)
    except RecursionError: raise ValueError('ops/engine.json is nested too deep to be read')
    if not isinstance(d, dict): raise ValueError(f'ops/engine.json holds a {type(d).__name__}, not an object of settings')
    return d


NUMBER_SETTINGS = ('max_fix_rounds', 'formula_share_warn', 'policy_check_every_days', 'demand_scan_every_days')      # compared or counted by the engine: a finite number at or above 0


def settings():
    s = dict(DEFAULTS)
    if SETTINGS.exists(): s.update(load_settings())
    return s


BRAKE_LIMITS = ('run_limit_usd', 'video_budget_usd', 'month_budget_usd')
LIMIT_CEILING = 1000.0      # dollars: no limit of Albert's is near it (the largest is the $40 month budget); a figure above it is a slip of the hand or a damaged file


def limit_problem(v):
    """-> (the limit in dollars, None), or (None, what is wrong with it). The ONE rule for a limit of Albert's: a finite number above 0 and at most LIMIT_CEILING. The money guard
    (pipeline/spend_guard.py limit_value) and the brakes here (checked_limits) both ask this function; it lives here because the engine also runs where pipeline/ is not copied."""
    if isinstance(v, bool): return None, 'is not a number (bool)'      # true would read as $1
    try: v = float(v)
    except (ValueError, TypeError, OverflowError) as e: return None, f'is not a number ({type(e).__name__})'
    if not (0 < v <= LIMIT_CEILING): return None, f'is {v}: it must be a number above 0 and at most {LIMIT_CEILING:g}'
    return v, None


def checked_limits(s):
    """the figures the brakes compare against, checked ONCE: wip_limit (a finite number at or above 0) and the three money limits (limit_problem: the one
    rule for a limit, a finite number above 0 and at most its ceiling). -> (a copy of the settings in which a figure that fails is 0, the tightest reading, so no comparison
    on it can read "no brake" or end in a raw error; [(key, what is wrong)]). A NaN there made every comparison false: no brake; a word ended the engine in a TypeError."""
    s, bad = dict(s), []
    w = s.get('wip_limit')
    plain = lambda v: not isinstance(v, bool) and isinstance(v, (int, float)) and 0 <= v <= 10 ** 9      # NaN, inf and a number too long to be one all fail the range
    if not plain(w): bad.append(('wip_limit', f'ops/engine.json wip_limit is {str(w)[:40]!r}: it must be a number at or above 0')); s['wip_limit'] = 0
    for k in NUMBER_SETTINGS:      # the engine's other numbers: its built-in figure stands in, and the STOP says so
        if not plain(s.get(k)): bad.append((k, f'ops/engine.json {k} is {str(s.get(k))[:40]!r}: it must be a number at or above 0 (the built-in {DEFAULTS[k]} is used meanwhile)')); s[k] = DEFAULTS[k]
    for k in BRAKE_LIMITS:
        v, why = limit_problem(s.get(k))
        if why: bad.append((k, f'ops/engine.json {k} {why}')); s[k] = 0
        elif not isinstance(s[k], (int, float)): s[k] = v      # "40" reads as 40, as the money guard reads it
    return s, bad


# What may ONE video cost (Albert, 27 Dec 2026 23:41 ET: SpaceX to $11, that video only). The ONE answer for every guard: the money guard (pipeline/spend_guard.py logged),
# the cloud render (video_cap), the R18g check (pipeline/qa/spend_check.py), the brake and the board here, and scripts/pm.py. The run limit and the month budget stay above it.
VIDEO_NAME = re.compile(r'\d{4}-\d{2}-\d{2}-[A-Za-z0-9._-]+')
VIDEO_TICK = re.compile(r'on this video, up to \$(\d+(?:\.\d+)?)')
ENTRY_KEYS = ('usd', 'date', 'source')


def _day(text):
    """'27 Dec 2026' -> date, else None."""
    m = re.fullmatch(r'(\d{1,2}) ([A-Z][a-z]{2}) (\d{4})', text) if isinstance(text, str) else None
    try: return datetime.date(int(m.group(3)), MONTHS.index(m.group(2).lower()) + 1, int(m.group(1))) if m else None
    except ValueError: return None


def budget_entry(name, s):
    """-> (dollars, None) for a good ops/engine.json video_budgets entry of this video folder, (None, None) when there is none, (None, what is wrong) when it cannot be used:
    the general limit then holds (never more money). Good = {"usd": above 0 and at most the month budget, "date": the day of his words, not before the video nor after today,
    "source": where his words are}, and no other key."""
    m = s.get('video_budgets')
    if m is None: return None, None
    if not isinstance(m, dict): return None, f'video_budgets is a {type(m).__name__}, not a map of video folder to entry'
    if name not in m: return None, None
    e = m[name]
    if not VIDEO_NAME.fullmatch(name): return None, 'is not a video folder name'
    if not isinstance(e, dict) or sorted(e) != sorted(ENTRY_KEYS): return None, 'must hold exactly usd, date and source'
    usd = e['usd']
    if isinstance(usd, bool) or not isinstance(usd, (int, float)): return None, f'usd is not a number ({type(usd).__name__})'
    month = limit_problem(s.get('month_budget_usd'))[0]
    if month is None or not 0 < usd <= month: return None, f'usd {str(usd)[:20]} is not above 0 and at most the month budget'
    d, born = _day(e['date']), _day_iso(name[:10])
    if d is None or born is None or not born <= d <= _today(): return None, f'date {str(e["date"])[:20]!r} is not a day like 27 Dec 2026 between the video\'s own date and today'
    if not isinstance(e['source'], str) or not e['source'].strip(): return None, 'source (where his words are) is empty'
    return float(usd), None


def _day_iso(text):
    try: return datetime.date.fromisoformat(text)
    except ValueError: return None


def _ticked(video, above):
    """the highest figure above `above` that a TICKED box of the video's status.md says ("... on this video, up to $X", with his words and date) and a yes row of
    memory/APPROVALS.md backs (approve.row_problem; the same words, date and figure; not dated before the video), else None."""
    p = pathlib.Path(video); f = (p if len(p.parts) > 1 else CONTENT / p.name) / 'status.md'
    born = _day_iso(p.name[:10])
    if born is None or not f.is_file(): return None
    lines = [(line, float(m.group(1)), m.group(1)) for line in f.read_text().splitlines() for m in [VIDEO_TICK.search(line)] if m and line.lstrip().startswith('- [x]') and float(m.group(1)) > above]
    if not lines: return None
    import approve
    rows = [r for r in approve.in_force(approve.ledger_rows()) if r['video'] == p.name and r['yn'] == 'yes' and (_day(r['date']) or datetime.date.min) >= born and approve.row_problem(r) is None]
    return max((v for line, v, text in lines for w in approve.FORM.finditer(line)
                if not w.group(4) and any(r['date'] == f'{w.group(1)} {w.group(2)} {w.group(3)}' and approve.norm(r['words']) == approve.norm(w.group(5)) and text in VIDEO_TICK.findall(r['box']) for r in rows)), default=None)


def video_budget(video, base, s=None):
    """-> (dollars this video may cost, where that figure comes from, True when it is this video's own and not `base`). `video`: the folder's name or path; `base`: the general
    limit, already checked by the caller; `s`: the settings (read when not given). A figure of its own is the video_budgets entry, or a higher one from a ticked box of its
    status.md. Whatever cannot be read gives `base` (or the entry already read): never more money."""
    cap, why, own = base, 'ops/engine.json video_budget_usd', False
    try:
        name = pathlib.Path(video).name      # a `video` that is no name (a list, a number) has no figure of its own; the guard's own check refuses it by name
        s = settings() if s is None else s
        usd, _ = budget_entry(name, s)
        if usd is not None: cap, why, own = usd, f"ops/engine.json video_budgets, Albert {s['video_budgets'][name]['date']}", True
        v = _ticked(video, cap)
        if v is not None and limit_problem(v)[0] is not None: cap, why, own = v, 'the approval recorded on status.md', True
    except Exception: pass
    return cap, why, own


def video_dirs():
    return sorted(p for p in CONTENT.iterdir() if p.is_dir() and re.match(r'\d{4}-\d{2}-\d{2}-', p.name))


def find_date(text, base):
    """The first date written in `text` ("14 Dec 2026", "14 December", "2026-12-14"), or None. A date with no year
    takes the year of `base` (the video folder's date), or the next one if that would fall before `base`."""
    m = DATE.search(text or '')
    if not m: return None
    try:
        if m.group(4): return datetime.date(int(m.group(4)), int(m.group(5)), int(m.group(6)))
        day, mon = int(m.group(1)), MONTHS.index(m.group(2).lower()) + 1
        if m.group(3): return datetime.date(int(m.group(3)), mon, day)
        d = datetime.date(base.year, mon, day)
        return d if d >= base else datetime.date(base.year + 1, mon, day)
    except ValueError:
        return None


def parse_status(path):
    """-> (now_line, [box dicts in file order]). Only boxes under numbered '## N. Title' sections count; '## 4b. Title' is a section
    of its own that comes after 4 (sec 4.5, label '4b'), so the first open box in FILE order is what `next` names."""
    now, boxes, sec = '', [], None
    for line in path.read_text().splitlines():
        if line.startswith('**Now:**'): now = line
        h = re.match(r'## (\d+)([a-z]?)\. (.+)', line)
        if h: sec = (int(h.group(1)) + (0.5 if h.group(2) else 0), h.group(3).strip(), h.group(1) + h.group(2)); continue
        if line.startswith('## '): sec = None; continue
        b = re.match(r'\s*- \[( |x|X|~)\] (.*)', line)
        if b and sec:
            text = b.group(2).strip()
            albert = bool(ALBERT.search(ALBERT_WORD.sub('', text)))      # his recorded word inside an agent's box does not make it his box (F4)
            state = {' ': 'open', '~': 'waived'}.get(b.group(1), 'done')
            agent_waiver = state == 'waived' and (albert or bool(DECIDES.search(text))) and not albert_word(text, path.parent.name)
            if agent_waiver: state = 'open'      # a [~] an agent wrote never closes a box that is his or that says he decides (contract: round 2, finding 14)
            boxes.append(dict(state=state, text=text, sec=sec[0], title=sec[1], label=sec[2], albert=albert or agent_waiver, agent_waiver=agent_waiver))
    return now, boxes


def doc_for(title):
    t = title.lower()
    return next((d for k, d in DOCS if k in t), 'channel/PRODUCTION_PROCESS.md')


# Section 4b holds three agents' work (17 Dec 2026, audit of video 2: the whole section was mapped to render-engineer, so the hook voice and hook_page.py were nobody's):
# the box text picks the one agent for THIS box; the section title alone names all three.
OPENING_BOXES = [(r'hook lines|hook voiced|voiced|prep_lines|say\.py|listen_check|hook_gaps|hook_mix', 'voice-producer'),
                 (r'hook_page|montage|stills of every hook chart', 'art-director')]
# Section 12's "Lessons written back" box writes MEMORY/DECISIONS/PILOT_LESSONS rows and runs the retro: the analyst may not write those, so it is the showrunner's (17 Dec 2026, review).
BOX_OWNERS = [(r'lessons written back', 'showrunner')]


def agent_for(title, text=''):
    t = title.lower()
    if text:
        mine = next((a for rx, a in BOX_OWNERS if re.search(rx, text, re.I)), '')
        if mine: return mine
    if 'opening' in t and text:
        one = next((a for rx, a in OPENING_BOXES if re.search(rx, text, re.I)), 'render-engineer')
        return one
    return next((a for k, a in AGENTS if k in t), 'showrunner')


def box_key(text, folder=None):
    """A box's identity for comparing a video's status.md with the template: its first 40 letters and digits, with folder
    names and <placeholders> taken out (process audit row 9)."""
    t = text.lower()
    for name in (folder.lower(), folder[11:].lower()) if folder else ():       # this video's own folder name and slug stand where the template has <folder> / <slug>
        if name: t = t.replace(name, '')
    t = re.sub(r'(content|video)/[\w<>\-]+', r'\1/', t)
    return re.sub(r'[^a-z0-9]+', '', re.sub(r'<[^<>]*>', '', t))[:40]


# A recorded exception to the template-drift WARN: the pilot was run on the first version of the checklist, and every later template
# change would otherwise warn about it forever. Any other video can record one in its status.md with a line
# "**Template drift accepted:** <reason of 20+ characters>".
DRIFT_ACCEPTED = {'2026-12-12-buffett-real-engine': 'the pilot ran on the first checklist; later template sections were never meant to be added to it (Albert approved its publishing path, 13 Dec 2026)'}


def drift_accepted(v):
    if v.name in DRIFT_ACCEPTED: return DRIFT_ACCEPTED[v.name]
    m = re.search(r'^\*\*Template drift accepted:\*\*\s*(.{20,})', (v / 'status.md').read_text(), re.M) if (v / 'status.md').exists() else None
    return m.group(1).strip() if m else ''


def commit_time(path):
    """Unix time of the last commit that touched `path`, or None (not in git, or no git here). Never the file's own time."""
    try:
        r = subprocess.run(['git', '-C', str(path.parent), 'log', '-1', '--format=%ct', '--', path.name], capture_output=True, text=True, timeout=20)
        return int(r.stdout.strip()) if r.returncode == 0 and r.stdout.strip() else None
    except (OSError, ValueError, subprocess.TimeoutExpired):
        return None


def status_drift(v, boxes):
    """-> (template boxes this video's status.md lacks, audit files more than a day newer than status.md). Rows 8 and 9 of
    research/process/2026-12-14_process_audit.md: a stale Now line and boxes, and a template change that never reached a live video.
    Boxes of sections the video has already passed (before its first open box) are not reported: they cannot be done any more,
    and a WARN for them every run is noise that hides the real ones."""
    tpl = CONTENT / '_template/status.md'
    have = {box_key(b['text'], v.name) for b in boxes}
    here = next((b['sec'] for b in boxes if b['state'] == 'open'), 0)
    acc, pilot = drift_accepted(v), v.name in DRIFT_ACCEPTED      # the pilot's exemption covers its own checklist's sections (before 10); the package, store and publish sections are checked
    missing = [b['text'] for b in parse_status(tpl)[1] if b['sec'] >= here and box_key(b['text'], 'x' * 11) not in have and not (acc and (not pilot or b['sec'] < 10))] if tpl.exists() else []
    st = commit_time(v / 'status.md')          # git commit times, never file times: a fresh clone gives every file the clone's own time (15 Dec 2026, review 01 R3)
    newer = []
    if st is not None and (v / 'audits').is_dir():
        pairs = [(commit_time(f), f) for f in (v / 'audits').glob('*') if f.is_file()]
        newer = [f for t, f in sorted((x for x in pairs if x[0] is not None), key=lambda x: x[0]) if t > st + 86400]
    return missing, [f.name for f in newer]



def now_mismatch(now, box):
    """'' when the status.md "Now" line names the stage of the first open box (a word of its title, or its gate number), else what it says.
    A Now line nobody rewrote after a stage was finished is how a video looks one stage behind (process audit row 8)."""
    text = re.sub(r'\*\*Waiting on:?\*\*.*', '', now.replace('**Now:**', '')).lower().strip()
    if not text or text.startswith('<'): return ''
    title = re.sub(r'\([^)]*\)', ' ', re.sub(r'`[^`]*`|\S*/\S*', ' ', box['title'].lower()))      # a path or a (note) in the title is not the stage's name
    words = {w for w in re.findall(r'[a-z]{4,}', title) if w not in ('gate', 'gates', 'only', 'hook')}
    mine = set(re.findall(r'gates? (\d+[a-z]?)', box['title'].lower()))
    if any(w in text for w in words) or (mine and mine & set(re.findall(r'gates? (\d+[a-z]?)', text))): return ''
    return text[:80]


def stage_evidence(v):
    """-> [(section number, plain description)]: files that only exist once a LATER stage has been done (17 Dec 2026, audit of video 2: the body was voiced, listened to,
    rendered and uploaded while status.md still stood at section 4, so no status check saw a problem). Section numbers are the template's: 4.5 opening, 7 body voice, 9 render."""
    out = []
    for f in sorted((v / 'audits').glob('*listen_body*')) if (v / 'audits').is_dir() else []: out.append((7, f'audits/{f.name} (the body voice was listened to)'))
    # (17 Dec 2026) no untracked file counts as evidence: voice/body.wav is git-ignored, so a clean clone (the check on GitHub) would build a different board.
    # The body voice counts when media.json records it (below) or a listen report is saved.
    try: files = json.load(open(v / 'media.json')).get('files', {}) if (v / 'media.json').is_file() else {}
    except (ValueError, AttributeError): files = {}
    for k in sorted(files if isinstance(files, dict) else []):
        # (19 Dec 2026) a cut Albert watched and sent back for rework is not work ahead of the open box: media.json marks it
        # "superseded": "<date>: <his words, as in memory/CORRECTIONS.md>" (SpaceX v1, his 17:52 ET notes). It stays on record; it is no longer evidence.
        if isinstance(files[k], dict) and str(files[k].get('superseded', '')).strip(): continue
        if re.search(r'^voice/picks/(?!hook)', k): out.append((7, f'media.json {k} (picked voice takes)'))
        elif re.search(r'previews/full-|renders/full', k): out.append((9, f'media.json {k} (a full render)'))
        elif re.search(r'previews/opening', k): out.append((4.5, f'media.json {k} (an opening test)'))
    return out


# Sections that may run side by side (19 Dec 2026, Albert: "comprehensively review these processes and optimize them starting from now"):
# the body voice (7) needs only the lines (5) and the approved opening (4b), not the pictures (6), and the pictures are re-fitted to the real
# voice timings afterwards (the section 7 seam and hold box). So voice evidence is not "ahead of the work" while the first open box is in 6.
PARALLEL = {7: {6}}


def behind_work(v, first_open):
    """-> dict(label, title, files) when files of a later stage exist but the first open box is in an earlier section, else None.
    A later stage that may run beside the open one (PARALLEL) is not behind."""
    ev = [(s, d) for s, d in stage_evidence(v) if first_open['sec'] < s and first_open['sec'] not in PARALLEL.get(s, set())]
    if not ev: return None
    ev.sort(key=lambda x: -x[0])      # the latest section first, so the files shown are the furthest-ahead ones (17 Dec 2026 review)
    return dict(label=first_open['label'], title=first_open['title'], files=[d for _, d in ev][:4], count=len(ev), later=ev[0][0])


def video_state(v):
    """One video's place in the process, read from its status.md. Nothing here depends on today's date (except the date of his words)."""
    st = v / 'status.md'
    try: meta = json.load(open(v / 'metadata.json')) if (v / 'metadata.json').exists() else {}
    except ValueError: meta = {'_broken': True}
    if not isinstance(meta, dict): meta = {'_broken': True}
    out = dict(folder=v.name, title=meta.get('title') or v.name[11:], topic_id=meta.get('topic_id'), pillar=meta.get('pillar', ''), due=None)
    if meta.get('_broken'): return dict(out, who='agent', stage='metadata.json does not load', sec=0, next='repair metadata.json (it is not valid JSON)', doc='content/_template/metadata.json', open=0, done=0, problems=[], problem_boxes=[])
    if not st.exists(): return dict(out, who='agent', stage='no status.md', sec=0, next='copy content/_template/status.md', doc='content/_template/README.md', open=0, done=0, problems=[], problem_boxes=[])
    now, boxes = parse_status(st)
    # The rounds rule (gate_decision above): a section whose scored rounds reached the limit without a pass, or ran past it, needs his decision on its rounds box.
    # The box is open whatever it says (an agent's [~] or tick never closes it) until his recorded yes accepts the work as it stands.
    out['rounds'] = len(round_dates(v, 'cold')); out['decisions'] = {}
    for sec_label in sorted({s for s, _ in ROUNDS_BOX.values()}):
        gd = gate_decision(v, sec_label)
        out['decisions'][sec_label] = dict(accepted=gd['accepted'], blocked=gd['blocked'], rework=gd['rework'])
        if gd['blocked'] and gd['box'] is not None:
            rb = next((b for b in boxes if b['label'] == sec_label and b['text'] == gd['box']), None)
            if rb is not None: rb.update(state='open', albert=True, over_limit=True, agent_waiver=False)
    opened = [b for b in boxes if b['state'] == 'open']
    # a ticked approval needs Albert's own word in the one written form (ALBERT_FORM); the "(asked <date>)" note an agent adds, or a pending note, does not count.
    # There is no exception list (removed 15 Dec 2026): such a box is a STOP that holds THIS video until `scripts/approve.py record` writes his words.
    problems, pboxes = [], []
    for b in boxes:
        if b['albert'] and b['state'] == 'done' and not albert_word(b['text'], v.name):
            problems.append(f'approval ticked without Albert\'s word in the form {ALBERT_FORM}: "{b["text"][:70]}"' + put_right(v.name, b['text'])); pboxes.append(b['text'])
    out['hand_words'] = hand_words(v)
    out['behind'] = behind_work(v, opened[0]) if opened else None
    # (17 Dec 2026) the open boxes of that first open section, so an ask about any of them (e.g. the rounds decision that keeps the section's check failing) can list the STOP
    out['behind_box'] = ' || '.join(b['text'] for b in opened if b['label'] == opened[0]['label']) if opened else ''
    keys = [re.sub(r'[^a-z0-9]+', ' ', m.group(0).lower()).strip() for b in boxes if b['albert'] and b['state'] == 'open' for m in [re.search(r'\*\*Albert[^*]*\*\*', ALBERT_WORD.sub('', b['text']))] if m]
    out['dup_approvals'] = sorted({k for k in keys if keys.count(k) > 1 and 'approv' in k})      # "Albert said yes" boxes differ by what they say yes to; an "approved the opening" named twice is one ask
    out['drift_missing'], out['drift_audits'] = status_drift(v, boxes)
    out.update(now=now, open=len(opened), done=sum(b['state'] == 'done' for b in boxes), waived=sum(b['state'] == 'waived' for b in boxes), problems=problems, problem_boxes=pboxes,
               upload_open=any(b['albert'] and b['state'] == 'open' and re.search(r'upload', b['text'], re.I) for b in boxes))
    seen_ask, asked = set(), []          # put to Albert (an approval, or numbers only he can read): parked; one approval named in two boxes is listed once
    for b in opened:
        if not ASKED.search(b['text']): continue
        m = re.search(r'\*\*Albert[^*]*\*\*', b['text']); k = re.sub(r'[^a-z0-9]+', ' ', m.group(0).lower()).strip() if m else b['text']
        if k not in seen_ask: seen_ask.add(k); asked.append(b['text'])
    if not boxes: return dict(out, who='agent', stage='status.md has no numbered sections', sec=0, next='rebuild it from content/_template/status.md', doc='content/_template/status.md')
    if not opened: return dict(out, who='nobody', stage='complete', sec=99, next='', doc='')
    nxt = opened[0]
    if 'publish' in nxt['title'].lower():
        # After the upload the steps of this section fall due on different days (at once, 48 hours, 7, 14 and 28 days):
        # the next step is the one due soonest that has not been put to Albert, wherever it stands in the list.
        up = [b for b in boxes if b['sec'] == nxt['sec'] and b['albert'] and re.search(r'upload', b['text'], re.I)]
        if up and up[0]['state'] == 'done':
            out['after_upload'] = True
            try: base = datetime.date.fromisoformat(v.name[:10])
            except ValueError: base = _today()          # a folder name that is not a real date: only used when the upload date has no year
            uploaded = find_date(ASKED.sub('', up[0]['text']), base)
            def due_of(b):
                days = next((d for pat, d in DUE if re.search(pat, b['text'], re.I)), 0)
                return uploaded + datetime.timedelta(days=days) if uploaded and days else None
            free = [b for b in opened if b['sec'] == nxt['sec'] and not ASKED.search(b['text'])]
            if free:
                nxt = min(free, key=lambda b: (due_of(b) or datetime.date.min, opened.index(b)))
                d = due_of(nxt)
                out['due'] = d.isoformat() if d else None
    head = []
    for b in opened:                       # his boxes that nothing of ours stands in front of, and that he has not been asked about yet
        if not b['albert']: break
        if not ASKED.search(b['text']): head.append(b['text'])
    if nxt['albert'] and not ASKED.search(nxt['text']) and nxt['text'] not in head: head.insert(0, nxt['text'])
    import approve      # his topic message is his yes to two boxes (23 Dec 2026): those two are not asked (approve.TOPIC_BOXES)
    covered = {want: which for which, (_, want) in approve.TOPIC_BOXES.items() if any(b['text'] == want for b in opened) and approve.topic_record(v)[0]}
    head = [t for t in head if t not in covered]
    out.update(albert_waiting=asked, albert_to_ask=head, albert_later=sum(b['albert'] and not ASKED.search(b['text']) and b['text'] not in covered for b in opened) - len(head))
    stage = f"{nxt['label']}. {nxt['title']}"
    out['now_mismatch'] = now_mismatch(now, nxt)
    out['box'] = nxt['text']
    said = list(WORD_FORM.finditer(nxt['text'])) if nxt['albert'] else []
    if said and said[-1].group(4) == ', not yet':      # he has not answered: the box waits for him, nothing on it for an agent to rework
        return dict(out, who='Albert', due=None, stage=stage, sec=nxt['sec'], doc='channel/ENGINE.md section 4',
                    next=f"Albert has not answered yet (\"{said[-1].group(5).strip()}\"): wait for his answer. The box: {ASKED.sub('', nxt['text']).strip()}")
    no = albert_no(nxt['text']) if nxt['albert'] else None
    if no:      # his "no" (contract C2): rework, then ask again. A later "(asked <date>)" means it was reworked and put to him again.
        am = ASKED.search(nxt['text'])
        try: base = datetime.date.fromisoformat(v.name[:10])
        except ValueError: base = _today()
        ad = find_date(am.group(0), base) if am else None
        if ad is None or ad <= no[0]:
            return dict(out, who='agent', agent=agent_for(nxt['title'], nxt['text']), rework=True, stage=stage, sec=nxt['sec'], doc=doc_for(nxt['title']),
                        next=f"Albert said no on {no[0].day} {MONTHS[no[0].month - 1].capitalize()} {no[0].year}: rework, then ask again. His words: \"{no[1]}\". The box: {ASKED.sub('', nxt['text']).strip()}")
    if ASKED.search(nxt['text']):          # he has been asked: nothing for an agent to do on this video until he answers
        return dict(out, who='Albert', due=None, stage=stage, sec=nxt['sec'], next=nxt['text'], doc='channel/ENGINE.md section 4')
    if nxt['text'] in covered:
        which = covered[nxt['text']]; bad = approve.topic_problem(sys.modules[__name__], v, which)
        cmd = f'python3 scripts/approve.py record-topic content/{v.name} --box {which}'
        if not bad or bad[0] == 'work':
            step = f'RECORD: {cmd}' if not bad else f'His topic message covers this box, so do not ask him for it, but it cannot be recorded yet: {bad[1]}. Finish that (ask him only if it truly cannot be done), then run: {cmd}'
            return dict(out, who='agent', agent='showrunner', stage=stage, sec=nxt['sec'], next=step, doc='channel/ENGINE.md section 4')
    if nxt['albert']:
        why = ' It has had more scored rounds than the limit allows: the decision is his.' if nxt.get('over_limit') else ''
        return dict(out, who='agent', agent='showrunner (the packet), with ' + agent_for(nxt['title'], nxt['text']), prepare=True, stage=stage, sec=nxt['sec'], doc='channel/ENGINE.md section 4 (what to send, and what to ask)',
                    next='Prepare this for Albert and send it with `python3 scripts/approve.py ask content/' + v.name + ' --box "<a phrase of the box>" --question "<one question>"` (it writes "(asked <date>)" on the box): ' + nxt['text'] + why)
    return dict(out, who='agent', agent=agent_for(nxt['title'], nxt['text']), stage=stage, sec=nxt['sec'], next=nxt['text'], doc=doc_for(nxt['title']), waits=bool(WAITS.search(nxt['text'])))


def launch_order():
    """Topic ids in launch order, read from the table under '### Launch order' in CONTENT_GUIDE.md section 6."""
    text = GUIDE.read_text()
    m = re.search(r'### Launch order.*?\n((?:\|.*\n)+)', text)
    if not m: sys.exit('engine: could not read the launch order table in channel/CONTENT_GUIDE.md section 6')
    order = []
    for row in m.group(1).splitlines()[2:]:
        cells = [c.strip() for c in row.strip('|').split('|')]
        if len(cells) >= 2:
            for n in re.findall(r'\d+', cells[1]):
                if int(n) not in order: order.append(int(n))
    if not order: sys.exit('engine: the launch order table in channel/CONTENT_GUIDE.md has no topic numbers')
    return order


def pillars():
    """Topic id -> pillar letter, from the two tables in CONTENT_GUIDE.md section 6 (A, B, C or 'extra ...')."""
    sec = GUIDE.read_text().split('## 6.', 1)[-1].split('\n## 7.', 1)[0]
    out = {}
    for row in sec.splitlines():
        a = re.match(r'\| (\d+) \|.*\|\s*(A/B|A|B|C|extra[^|]*?)\s*\|\s*$', row)          # | 1 | title | A |
        b = re.match(r'\| (\d+) [^|]+\|\s*(A/B|A|B|C)\s*\|', row)                           # | 1 BlackRock | A | evidence |
        for m in (a, b):
            if m: out.setdefault(int(m.group(1)), m.group(2).strip())
    return out


def topics():
    return {int(r['#']): r for r in csv.DictReader(open(TOPICS, newline='')) if r['#'].strip().isdigit()}


def cost_rows():
    return [r for r in csv.DictReader(open(COSTS)) if (r.get('project') or '').strip() == 'youtube-studio'] if COSTS.exists() else []


def dollars(r):
    try: return float(r.get('actual_usd') or r.get('est_usd') or 0)
    except ValueError: return 0.0


def month_spend(month=None):
    """(month, dollars logged for this project in it). No month given: the latest month in the log (for the board,
    which must not change with the calendar). The money brake passes today's month. One counting rule: pipeline/qa/spend.py (21 Dec 2026)."""
    sys.path.insert(0, str(ROOT / 'pipeline/qa')); import spend as _spend
    rows = cost_rows()
    if month is None:
        if not rows: return '', 0.0
        month = max(r['utc'][:7] for r in rows)
    return month, _spend.spend(month=month, rows=rows)


def video_spend(folder):
    """Dollars logged for one video: cost rows whose `what` or `branch` names its folder or its slug. One counting rule: pipeline/qa/spend.py
    (an ESTIMATE stands only until its ACTUAL; a duplicated row counts once; tooling rows never count to a video)."""
    sys.path.insert(0, str(ROOT / 'pipeline/qa')); import spend as _spend
    return _spend.spend(video=folder, rows=cost_rows())


def albert_queue(from_status):
    """Everything Albert is waiting on: his open boxes in status pages (with "(asked <date>)") plus the open asks in ops/asks.yaml. An ask that
    names a video and a phrase (`covers`) takes the place of the status box that holds that phrase. Order: what blocks work NOW first, then
    first-upload, then later; inside a group the oldest first (asked date, else the day it was raised).
    -> [dict(kind, id, video, text, asked, raised, since, blocks, why, unblocks, default)]. Days waiting are worked out by whoever prints
    them (the board must not change with the calendar)."""
    asks = [a for a in load_asks() if a['status'] == 'open']
    out = []
    for folder, t in from_status:
        if any(a.get('video') == folder and a.get('covers') and a['covers'] in t for a in asks): continue
        m = ASKED.search(t)
        try: base = datetime.date.fromisoformat(folder[:10])
        except ValueError: base = _today()
        d = find_date(m.group(0), base) if m else None
        out.append(dict(kind='status', id='', video=folder, text=ASKED.sub('', t).replace('**', '').strip(), asked=d, raised=d, since=d, blocks='now', why='', unblocks='', default='', covers=''))
    for a in asks:
        out.append(dict(kind='ask', id=a['id'], video=a.get('video', ''), text=a['ask'], asked=a['asked'], raised=a['raised'], since=a['since'], blocks=a['blocks'], why=a['why'], unblocks=a['unblocks'], default=a['default'], covers=a.get('covers', '')))
    return sorted(out, key=lambda x: (BLOCKS.index(x['blocks']), x['since'] is None, x['since'] or datetime.date.max, x['asked'] is None, x['id'] or x['video']))


def waiting_line(q, today=None):
    """One line for one open question: '[asked 14 Dec 2026, 1 day] (id) text' when he was really asked, else '[not asked yet; raised 13 Dec 2026] ...'."""
    day = lambda d: f"{d.day} {MONTHS[d.month - 1].capitalize()} {d.year}"
    if q.get('asked'):
        d = 'asked ' + day(q['asked'])
        if today: n = (today - q['asked']).days; d += f", {n} day{'' if n == 1 else 's'}"
    else: d = 'not asked yet' + (f"; raised {day(q['raised'])}" if q.get('raised') else '')
    return f"[{d}] " + (f"({q['id']}) " if q['id'] else '') + q['text'] + (f" -> clears a STOP{' on ' + q['video'][11:] if q.get('video') else ''}: {q['clears']}" if q.get('clears') else '')


STOP_CLEARED_BY = {      # who ends each kind of STOP (cold-start review, 17 Dec 2026: a listed ask must read as blocking, with who clears it)
    'status-behind-the-work': 'Albert decides the box named in this ask; then an agent reconciles status.md with the files (tick what the files prove, or move the files)',
    'approval-without-words': 'Albert gives his own words; an agent records them with python3 scripts/approve.py record',
    'month-budget': 'Albert decides (lifts or keeps the brake)', 'video-budget': 'Albert decides (lifts or keeps the brake)', 'wip-limit': 'Albert decides, or an agent finishes a video',
}


def mark_stop_asks(queue, items, asks):
    """An open ask that LISTS a current STOP blocks work now, whatever its `blocks:` field says. Sets blocks='now' and `clears` (who ends the STOP); keeps the order."""
    for q in queue:
        if q['kind'] != 'ask': continue
        for i in items:
            if i['level'] == 'STOP' and listed_ask(i, asks) == q['id']:
                q['blocks'] = 'now'; q['clears'] = STOP_CLEARED_BY.get(i['code'], 'Albert decides'); break
    return sorted(queue, key=lambda x: (BLOCKS.index(x['blocks']), x['since'] is None, x['since'] or datetime.date.max, x['asked'] is None, x['id'] or x['video']))


def snapshot():
    s, vids, tp, order, pil = settings(), [video_state(v) for v in video_dirs() if not v.name.startswith('zz')], topics(), launch_order(), pillars()
    s, s_bad = checked_limits(s)      # the figures the brakes compare against, checked once, where they are loaded
    # A topic counts as started when a video folder carries its id or its title, or its row no longer says "Idea"
    # (a folder copied by hand has no topic_id: it must not be offered again).
    norm = lambda t: re.sub(r'[^a-z0-9]+', ' ', (t or '').lower()).strip()
    titles = {norm(v['title']) for v in vids}
    started = {v['topic_id'] for v in vids if v.get('topic_id')} | {n for n, r in tp.items() if norm(r['Title']) in titles or r.get('Status', '').strip().lower() not in ('', 'idea')}
    queue = [dict(id=n, title=tp[n]['Title'], pillar=pil.get(n, ''), status=tp[n]['Status']) for n in order if n in tp and n not in started]
    wip = [v for v in vids if v['who'] in ('agent', 'Albert') and v['sec'] <= 9]
    month, spent = month_spend()
    upcoming = [q['title'] for q in queue[:10]]
    eli5 = sum(bool(ELI5.search(t)) for t in upcoming)
    for v in vids: v['spent'] = video_spend(v['folder'])
    albert = [(v['folder'], t) for v in vids for t in v.get('albert_waiting', [])]
    queue_albert = albert_queue(albert)
    # Which topic comes next is Albert's to say (PRODUCTION_PROCESS step 0b) unless he has told the engine to follow the launch order.
    ask_topic = queue[0] if queue and len(wip) < s['wip_limit'] and not s['start_without_asking'] else None
    snap = dict(settings=s, setting_problems=s_bad, videos=vids, queue=queue, started=sorted(started), wip=len(wip), month=month, spent=spent,
                formula=dict(eli5=eli5, of=len(upcoming)), albert=albert, queue_albert=queue_albert, ask_topic=ask_topic,
                to_ask=[(v['folder'], t) for v in vids for t in v.get('albert_to_ask', [])],
                albert_later=sum(v.get('albert_later', 0) for v in vids),
                ready_to_upload=[v['folder'] for v in vids if v.get('upload_open') and v['sec'] >= 10])
    snap['queue_albert'] = mark_stop_asks(queue_albert, brake_items(snap)[0], load_asks())
    return snap


def held_by_others():
    """Videos claimed by another agent: branches on the remote named video/<slug> with a commit that main does not have,
    other than the branch we are on. -> ({slug: age of its last commit}, note). A note means the remote could not be
    read, so nothing is known about claims."""
    run = lambda *c: subprocess.run(['git', '-C', str(ROOT), *c], capture_output=True, text=True, timeout=45)
    fail = 'the remote could not be read, so claims are unknown'
    try:
        if run('fetch', '-q', '--prune', 'origin').returncode: return {}, fail
        here = run('rev-parse', '--abbrev-ref', 'HEAD').stdout.strip()
        out = run('branch', '-r', '--no-merged', 'origin/main', '--list', 'origin/video/*')
        if out.returncode: return {}, fail
        held = {}
        for b in out.stdout.split():
            if b.startswith('origin/video/') and b != f'origin/{here}':
                held[b.split('origin/video/', 1)[1]] = run('log', '-1', '--format=%cr', b).stdout.strip() or 'age unknown'
        return held, ''
    except (subprocess.TimeoutExpired, OSError):
        return {}, fail


def next_action(snap, held=(), today=None, claims_unknown=False, stopped=(), items=None):
    """The one next action for an agent. Reads moves(): a video a STOP names is never offered, and a STOP that names no video (the limit on videos in
    production, the money brakes) holds every NEW start. `held` = slugs another agent holds on a video/ branch. `stopped` = extra folders to hold."""
    s, today = snap['settings'], (today or _today()).isoformat()
    if claims_unknown:
        return dict(action='wait', why='--free was asked for but the remote could not be read: another agent may hold a video. '
                                       'Try again, or run without --free if you are the only agent working')
    if items is None: items = brake_items(snap)[0]
    mv = moves(snap, items, held)
    free = lambda slug: not any(slug == h or slug.startswith(h) or h.startswith(slug) for h in held)
    mine = [v for v in snap['videos'] if mv[v['folder']]['offer'] and v['folder'] not in stopped]
    ready = sorted([v for v in mine if not v.get('due') or v['due'] <= today], key=lambda v: -v['sec'])   # finish before starting; reviews that are due come first
    if ready:
        v = ready[0]
        kind = 'ask' if v.get('prepare') else ('review' if v.get('after_upload') else 'work')
        why = {'ask': 'the next box on this video is Albert\'s and he has not been asked yet',
               'review': 'published: this step is due now (channel/GROWTH.md section 5)',
               'work': 'the video furthest along with a step an agent can do now'}[kind]
        if v.get('rework'): why = 'Albert said no on this box: rework it, then ask him again'
        return dict(action=kind, folder=v['folder'], stage=v['stage'], agent=v.get('agent', 'showrunner'), step=v['next'], read=v['doc'], why=why)
    if any(i['level'] == 'STOP' and not i['video'] for i in items):
        return dict(action='wait', why='a STOP brake is on (see below): nothing new starts until it is cleared')
    queue = [q for q in snap['queue'] if free(slugify(q['title']))]
    elsewhere = len([h for h in held if not any(v['folder'][11:] == h for v in snap['videos'])])   # started on a branch, not on main yet
    if snap['wip'] + elsewhere < s['wip_limit'] and queue:
        q = queue[0]
        room = f"{snap['wip'] + elsewhere} video(s) in production" + (f" ({elsewhere} on another agent's branch)" if elsewhere else '') + f", limit {s['wip_limit']}"
        base = dict(topic=q['id'], title=q['title'], agent='showrunner (start), then scout', branch=f"video/{slugify(q['title'])}", command=f"python3 scripts/engine.py start {q['id']}")
        if not s['start_without_asking']:
            if s.get('next_topic_asked'):
                return dict(action='wait', why=f"Albert was asked on {s['next_topic_asked']} which topic starts next (the launch order says #{q['id']}); "
                                               'nothing else can be done until he answers or another video moves')
            return dict(base, action='ask', step=f'Ask Albert which topic starts next. The launch order says #{q["id"]}: {q["title"]}',
                        read='channel/PRODUCTION_PROCESS.md step 0b; channel/CONTENT_GUIDE.md section 6',
                        why=f'{room}: there is room for a new video, and which topic comes next is Albert\'s to say. After asking, write today\'s date in '
                            'next_topic_asked (ops/engine.json). Set start_without_asking to true only when he says the engine may follow the launch order')
        return dict(base, action='start', read='.claude/skills/yt-video-research/SKILL.md (the research gate comes first)',
                    why=f'{room}: room to start the next topic in the launch order (Albert has said the engine may follow it)')
    later = sorted(v['due'] for v in mine if v.get('due') and v['due'] > today)
    held_now = [f for f, m in mv.items() if m['held']]
    return dict(action='wait', why='nothing an agent may do now: every video is waiting on Albert' + (', held by a STOP' if held_now else '') + ' or the limit is reached'
                                   + (f'; the next review falls due on {later[0]}' if later else ''))


def render_board(snap):
    s, L = snap['settings'], []
    L += ['# Production board (generated by `python3 scripts/engine.py board --write`; do not edit by hand)', '',
          'Read from each video\'s `status.md`, the topics list and the launch order. How agents use it: `channel/ENGINE.md`.', '',
          '## Videos', '| Video | Stage (first open box) | Next step | Who | Boxes done / open / waived |', '|---|---|---|---|---|']
    items = brake_items(snap)[0]
    mv = moves(snap, items)
    for v in snap['videos']:
        m = mv[v['folder']]
        nxt = m['next'] if len(m['next']) <= 113 else m['next'][:110] + '...'
        who = 'HELD by a STOP: nobody works on it' if m['held'] else ('agent: prepare, then ask Albert' if v.get('prepare') else (v.get('agent') or v['who']) + (f" (due {v['due']})" if v.get('due') else ''))
        L.append(f"| [{v['title']}]({v['folder']}/) | {v['stage']} | {nxt.replace('|', '/')} | {who} | {v.get('done', 0)} / {v.get('open', 0)} / {v.get('waived', 0)} |")
    if not snap['videos']: L.append('| (none yet) | | | | |')
    L += ['', '## Waiting on Albert now (what blocks work now first)']
    waiting = [f"- {waiting_line(q)}" + (f" (video `{q['video']}`)" if q['video'] else '') + f" [blocks: {q['blocks']}]" for q in snap['queue_albert']]
    if snap['ask_topic']:
        q = snap['ask_topic']
        waiting.append(f"- Which topic starts next? The launch order says #{q['id']}: {q['title']} (PRODUCTION_PROCESS step 0b: Albert says which).")
    L += waiting or ['- nothing']
    import approve
    told = approve.topic_boxes_recorded()
    if told: L += ['', '## Ticked from your topic messages (tell us if one is not yours)'] + [f'- {t}' for t in told]
    stops = [i['message'] for i in items if i['level'] == 'STOP']
    if stops: L += ['', '## STOP brakes on now (`python3 scripts/engine.py check`)'] + [f'- {m}' for m in stops]
    if snap['to_ask']: L += ['', 'To prepare and send to him next (not asked yet):'] + [f'- `{f}`: {t.replace("**", "")}' for f, t in snap['to_ask']]
    if snap['albert_later']: L.append(f"- (later, in order: {snap['albert_later']} more approval(s) of his on the videos above; each video's `status.md` lists them)")
    if not s['channel_created']:
        L.append(f"- **The channel does not exist yet**, so nothing can be uploaded: `channel/LAUNCH.md` is his one-time list ({len(snap['ready_to_upload'])} video(s) at the package or upload stage).")
    L += ['', f"## Next topics (launch order, `channel/CONTENT_GUIDE.md` section 6): {len(snap['queue'])} not started", '| Order | # | Pillar | Title |', '|---|---|---|---|']
    L += [f"| {i} | {q['id']} | {q['pillar'] or '?'} | {q['title']} |" for i, q in enumerate(snap['queue'][:8], 1)] or ['| - | - | - | the list is empty: run the monthly scan (PRODUCTION_PROCESS step 0a) |']
    f = snap['formula']
    own = ''.join(f", ${cap:g} for {v['folder']}" for v in snap['videos'] for cap, _, mine in [video_budget(v['folder'], s['video_budget_usd'], s)] if mine)
    L += ['', '## Brakes and settings (`ops/engine.json`)',
          f"- Videos in production (an open box before the package stage): **{snap['wip']}** of {s['wip_limit']} allowed.",
          f"- A new topic starts: **{'on the launch order, without asking' if s['start_without_asking'] else 'only when Albert says which'}** (`start_without_asking`).",
          f"- Spend logged for {snap['month'] or 'no month yet'}: **${snap['spent']:.2f}** (a paid run above ${float(s['run_limit_usd']):g} needs his recorded yes; brake at ${s['month_budget_usd']} a month, ${s['video_budget_usd']} a video{own}; `sessions/costs.csv`, a row counts for a video when its `what` names the folder).",
          f"- Title mix of the next {f['of']} topics: **{f['eli5']} use \"Explained Like You're 5\"**" + (' (over half; Albert, 14 Dec 2026: "we will edit those as we go along", so each title is looked at again when its video is packaged: channel/GROWTH.md, "Title mix")' if f['of'] and f['eli5'] / f['of'] > s['formula_share_warn'] else '') + '.',
          f"- Last policy re-check: {s['last_policy_check'] or 'never'} (every {s['policy_check_every_days']} days). Last demand scan: {s['last_demand_scan'] or 'never'} (every {s['demand_scan_every_days']} days).", '']
    return '\n'.join(L)


def brake_items(snap, today=None):
    """-> ([dict(level, code, video, box, message)], (month, dollars logged in it)). `video` is the content folder a brake is about ('' when none);
    `box` is the full text of the box it is about ('' when none); `code` is stable (tests and tools match on it, never on the message).
    STOP: nothing new starts, and a video named in a STOP is not worked on, until it is cleared."""
    (s, bad), out, today = ((snap['settings'], snap['setting_problems']) if 'setting_problems' in snap else checked_limits(snap['settings'])), [], today or _today()      # snapshot() checked them where it loaded them; a snapshot made by hand is checked here
    add = lambda level, code, message, video='', box='': out.append(dict(level=level, code=code, video=video, box=box, message=message))
    for k, why in bad: add('STOP', 'bad-setting', f"{why}. A limit that cannot be read is a brake: nothing new starts and no paid run goes ahead until ops/engine.json is mended (git shows its last good state)")
    m = s.get('video_budgets')
    for name in (m if isinstance(m, dict) else [''] if m is not None else []):
        why = budget_entry(name, s)[1] or ('' if not name or (CONTENT / name).is_dir() else 'names no video folder here')
        if why: add('WARN', 'bad-video-budget', f"ops/engine.json video_budgets {name[:60]!r}: {why}; it gives no video more money")
    bad = {k for k, _ in bad}      # the brake on a figure that failed is the line above, not a comparison with the 0 that stands in for it
    if 'wip_limit' not in bad and snap['wip'] > s['wip_limit']: add('STOP', 'wip-limit', f"{snap['wip']} videos in production, limit {s['wip_limit']}: finish one before starting another")
    month, spent = month_spend(today.strftime('%Y-%m'))          # this calendar month, not the last month that happens to be in the log
    amount = lambda v: isinstance(v, (int, float)) and not isinstance(v, bool) and 0 <= v < float('inf')      # NaN fails it: a NaN total is at or above no brake
    if not amount(spent): add('STOP', 'bad-ledger', f"the spend logged for {month} reads as {spent!r}, not an amount: a row of sessions/costs.csv has an amount that is not a plain number at or above 0 (python3 pipeline/spend_guard.py t4-small 60 names the row); no paid run until it is mended")
    elif 'month_budget_usd' not in bad and spent >= s['month_budget_usd']: add('STOP', 'month-budget', f"${spent:.2f} logged for {month}: at the monthly brake (${s['month_budget_usd']}); ask Albert before any paid run")
    for v in snap['videos']:
        if not amount(v.get('spent', 0)): add('STOP', 'bad-ledger', f"{v['folder']}: the spend logged for this video reads as {v.get('spent')!r}, not an amount: mend its rows in sessions/costs.csv before going on with it", v['folder'])
        elif 'video_budget_usd' not in bad and v.get('open') and v.get('spent', 0) >= (cap := video_budget(v['folder'], s['video_budget_usd'], s)[0]):
            add('STOP', 'video-budget', f"{v['folder']}: ${v['spent']:.2f} logged for this video, at the per-video brake (${cap:g}); ask Albert before going on with it", v['folder'])
    if not s['channel_created'] and snap['ready_to_upload']:
        add('WARN', 'no-channel', f"no channel yet: {len(snap['ready_to_upload'])} video(s) are at the package or upload stage and cannot be published (channel/LAUNCH.md is Albert's list)")
    for key, every, what, code in (('last_policy_check', 'policy_check_every_days', 'YouTube policy re-check (channel/POLICY.md)', 'policy-recheck-due'),
                                   ('last_demand_scan', 'demand_scan_every_days', 'monthly demand scan (channel/CONTENT_GUIDE.md section 7)', 'demand-scan-due')):
        try: age = (today - datetime.date.fromisoformat(s[key])).days
        except (ValueError, TypeError): add('WARN', code, f'{what}: no date in ops/engine.json'); continue
        if age > s[every]: add('WARN', code, f'{what} is {age} days old (due every {s[every]}): do it before the next topic starts')
    for v in snap['videos']:
        for yn, dt, w in v.get('hand_words', []): add('STOP', 'typed-by-hand', f"{v['folder']}: typed by hand: not in the approvals record (memory/APPROVALS.md): **Albert ({dt}{dict((v_, k_ or '') for k_, v_ in YN.items())[yn]}):** \"{w[:50]}\". A word counts only when scripts/approve.py record wrote it", v['folder'], '')
        for p, bx in zip(v.get('problems', []), v.get('problem_boxes', [])): add('STOP', 'approval-without-words', f"{v['folder']}: {p} (only Albert's own words tick an approval)", v['folder'], bx)
        if v.get('due') and v['due'] < today.isoformat(): add('WARN', 'after-upload-due', f"{v['folder']}: an after-upload step fell due on {v['due']}: {v['next'][:80]}", v['folder'], v.get('box', ''))
    for v in snap['videos']:
        b = v.get('behind')
        if b: add('STOP', 'status-behind-the-work', f"{v['folder']}: status behind the work: {b.get('count', len(b['files']))} file(s) of a later stage exist ({'; '.join(b['files'][:2])}) but the first open box is in section {b['label']} ({b['title'][:50]}): bring status.md up to the work (tick what was done, with the check that was run, or reopen the later boxes and say why) before anything else is done", v['folder'], v.get('behind_box') or v.get('box', ''))
    for v in snap['videos']:
        for k in v.get('dup_approvals', []): add('WARN', 'duplicate-approval', f"{v['folder']}: two open boxes ask for the same approval (\"{k}\"): keep one, mark the other [~] with a pointer", v['folder'])
        if not v.get('open'): continue                      # a finished video is not kept up to date
        if v.get('drift_missing'): add('WARN', 'template-drift', f"{v['folder']}: status.md lacks {len(v['drift_missing'])} box(es) the template has (first: \"{v['drift_missing'][0][:60]}\"): add them or mark them [~] n/a with the reason (a template change does not reach a live video by itself)", v['folder'])
        if v.get('now_mismatch'): add('WARN', 'now-line-stale', f"{v['folder']}: the Now line says \"{v['now_mismatch']}\" but the first open box is in \"{v['stage']}\": rewrite the Now line", v['folder'])
        if v.get('drift_audits'): add('WARN', 'audits-newer', f"{v['folder']}: {len(v['drift_audits'])} file(s) in audits/ are more than a day newer than status.md (latest {v['drift_audits'][-1]}): tick what was done and rewrite the Now line", v['folder'])
    f = snap['formula']
    if f['of'] and f['eli5'] / f['of'] > s['formula_share_warn']:
        add('WARN', 'title-formula', f"{f['eli5']} of the next {f['of']} titles use one formula (\"Explained Like You're 5\"). Albert, 14 Dec 2026: \"we will edit those as we go along\": look at each title again at packaging (channel/GROWTH.md, Title mix)")
    return out, (month, spent)


def brakes(snap, today=None):
    """-> ([(level, message, video folder or None)], (month, dollars logged in it)): the same brakes as brake_items(), in the short form."""
    items, ms = brake_items(snap, today)
    return [(i['level'], i['message'], i['video'] or None) for i in items], ms


def listed_ask(item, asks):
    """The id of the OPEN ask that makes a STOP 'listed' (the missing words are known and asked for), else ''. Only an approval ticked without his words can be listed,
    and only through an ask that carries `stop: "approval-without-words"` AND names the same video AND whose `covers` phrase is found in that box. An ask that
    merely waits for his yes or no does not list a forged tick (final fixes G2); a word typed by hand is never listed."""
    if item['level'] == 'STOP' and item.get('code') == 'status-behind-the-work' and item['video']:
        # (17 Dec 2026) the status page lags the work only because a box waits on Albert's decision: listed by an open ask that names the
        # video and carries `stop: "status-behind-the-work"`. The video stays HELD; only the exit code says the STOP is known and asked.
        for a in asks:
            if a['status'] == 'open' and a.get('stop') == 'status-behind-the-work' and a.get('video') == item['video'] and a.get('covers') and a['covers'] in item.get('box', ''): return a['id']
        return ''
    if item['level'] == 'STOP' and item.get('code') in ('month-budget', 'video-budget', 'wip-limit'):
        # (17 Dec 2026) a money or work-in-progress brake is Albert's to lift: listed by an open ask carrying `stop: "<this code>"` (and naming the video, when the
        # brake is about one video), so state.py, `check` and pm.py agree that it is known and asked. The video, if any, stays HELD.
        for a in asks:
            if a['status'] == 'open' and a.get('stop') == item['code'] and (not a.get('video') or a.get('video') == item['video']): return a['id']
        return ''
    if item['level'] != 'STOP' or item.get('code') != 'approval-without-words' or not item['video'] or not item['box']: return ''
    for a in asks:
        if a['status'] == 'open' and a.get('stop') == 'approval-without-words' and a.get('video') == item['video'] and a.get('covers') and a['covers'] in item['box']: return a['id']
    return ''


def moves(snap, items=None, held=()):
    """THE one answer to 'may this video move, and what is its next step' (contract C1). -> {folder: dict(held, why, offer, who, agent, step, next, stage, doc, prepare)}.
      held   a STOP names this video: nobody works on it until the STOP is cleared (`why` says which). Other videos are not held by it.
      offer  an agent may be given this video's step now: it is an agent's step, the video is not held, the box does not wait for a decision of his,
             and no other agent holds it on a video/ branch (`held` = slugs of those).
      next   the words to show a person: the step, or 'HELD by a STOP: ...'.
    state.py (show, session file, state.json), the board, `next`, `start` and `brief` all read this; none re-derives it."""
    if items is None: items = brake_items(snap)[0]
    stopped = {}
    for i in items:
        if i['level'] == 'STOP' and i['video']: stopped.setdefault(i['video'], i['message'])
    free = lambda slug: not any(slug == h or slug.startswith(h) or h.startswith(slug) for h in held)
    out = {}
    for v in snap['videos']:
        why = stopped.get(v['folder'], '')
        step = v.get('next', '')
        out[v['folder']] = dict(held=bool(why), why=why, offer=v['who'] == 'agent' and not why and not v.get('waits') and free(v['folder'][11:]), who=v['who'], agent=v.get('agent', ''),
                                step=step, next=('HELD by a STOP (nothing is done on this video until it is cleared): ' + why) if why else step, stage=v['stage'], doc=v.get('doc', ''), prepare=bool(v.get('prepare')),
                                due=v.get('due'), after_upload=bool(v.get('after_upload')), rework=bool(v.get('rework')))
    return out


def slugify(title):
    stop = {'how', 'the', 'a', 'an', 'of', 'in', 'to', 'into', 'like', 'youre', 'explained', 'entire', 'history', 'and', 'with', 'by', 'for', 'from', 'is', 'on', 'at', 'its', 'his', 'her', 'who', 'do', 'we', 'what', 'why'}
    words = [w for w in re.findall(r"[a-z0-9]+", title.lower().replace("'", '')) if w not in stop and not w.isdigit()]
    return '-'.join(words[:4]) or 'video'


def start(n, slug=None, date=None, dry=False):
    tp, pil = topics(), pillars()
    if n not in tp: sys.exit(f'engine: no topic {n} in {TOPICS.relative_to(ROOT)}')
    if slug and not SLUG.fullmatch(slug): sys.exit('engine: --slug takes lower-case letters, digits and hyphens only (it becomes a folder name)')
    try: day = datetime.date.fromisoformat(date) if date else _today()
    except ValueError: sys.exit('engine: --date must be YYYY-MM-DD')
    try: snap = snapshot()
    except (OSError, ValueError) as e: sys.exit(f'engine: could not read the repo: {type(e).__name__}: {e}; nothing was started')
    if n in snap['started']: sys.exit(f'engine: topic {n} is already started (a video folder has its number or title, or its row no longer says "Idea")')
    stops = [m for lvl, m, f in brakes(snap)[0] if lvl == 'STOP' and not f]      # a STOP tied to one video holds that video, not a new one
    if snap['wip'] >= snap['settings']['wip_limit']: stops.append(f"{snap['wip']} videos already in production (limit {snap['settings']['wip_limit']})")
    if stops and not dry: sys.exit('engine: not starting, a brake is on:\n- ' + '\n- '.join(stops))
    title = tp[n]['Title']
    folder = CONTENT / f"{day.isoformat()}-{slug or slugify(title)}"
    print(('would make ' if dry else 'making ') + str(folder.relative_to(ROOT)), f'for topic {n}: {title}')
    if dry: return
    if folder.exists(): sys.exit(f'engine: {folder.relative_to(ROOT)} already exists')
    shutil.copytree(CONTENT / '_template', folder, ignore=shutil.ignore_patterns('__pycache__'))
    readme = (folder / 'README.md').read_text()
    cut = readme.find('# Video: <title>')                      # drop the template-only "how to copy this folder" section
    (folder / 'README.md').write_text(readme[cut:].replace('<title>', title) if cut >= 0 else readme)
    for f in ('status.md', 'brief.md', 'outline.md', 'packaging.md', 'UPLOAD.md'):
        p = folder / f
        if p.exists(): p.write_text(p.read_text().replace('<title>', title).replace('<working title>', title).replace('<Title>', title))
    st = folder / 'status.md'
    st.write_text(st.read_text().replace('**Now:** <stage>. **Waiting on:** <who / what>.', '**Now:** research gate (gate 1). **Waiting on:** Claude.')
                  .replace('<slug>', folder.name[11:]).replace('content/<folder>', f'content/{folder.name}').replace('<folder>', folder.name))
    sc = folder / 'script.md'
    if sc.exists(): sc.write_text(sc.read_text().replace('<Title>', title))
    meta = json.load(open(folder / 'metadata.json'))
    meta.update(title=title, topic_id=n, pillar=pil.get(n, ''))
    (folder / 'metadata.json').write_text(json.dumps(meta, indent=2, ensure_ascii=False) + '\n')
    mj = folder / 'media.json'
    if mj.exists():                                       # the store folder is this video's own (review 01: it was left as "videos/<this folder name>/")
        md = json.load(open(mj)); md['folder'] = f'videos/{folder.name}/'; mj.write_text(json.dumps(md, indent=2, ensure_ascii=False) + '\n')
    rows = list(csv.reader(open(TOPICS, newline='')))
    si = rows[0].index('Status')
    for r in rows[1:]:
        if r and r[0] == str(n): r[si] = f'In production: content/{folder.name}'
    buf = io.StringIO(); csv.writer(buf, lineterminator='\n').writerows(rows); TOPICS.write_text(buf.getvalue())
    if SETTINGS.exists():                                       # the question "which topic next" has been answered by this start
        cfg = load_settings()
        if cfg.get('next_topic_asked'): cfg['next_topic_asked'] = ''; SETTINGS.write_text(json.dumps(cfg, indent=2) + '\n')
    BOARD.write_text(render_board(snapshot()))                  # the repo check fails on a stale board, so the claim commit must carry it
    print(f'done, and content/BOARD.md rewritten. Commit and push the branch video/{folder.name[11:]} now (the push is the claim: '
          'channel/ENGINE.md section 3). Then the research gate: .claude/skills/yt-video-research/SKILL.md.')


# The section of each rule page to read for a stage (not the whole page): matched on words in the stage's title; the heading is looked up in the page itself at run time.
STAGE_SECTIONS = [(('script', 'outline', 'cold review', 'research', 'start'), {'channel/SCRIPT_FLAWS.md': ('A', 'B', 'C'), 'channel/PILOT_LESSONS.md': ('1', '2')}),
                  (('lines', 'voice'), {'channel/SCRIPT_FLAWS.md': ('D',), 'channel/PILOT_LESSONS.md': ('3',)}),
                  (('pictures', 'opening', 'render'), {'channel/SCRIPT_FLAWS.md': ('E',), 'channel/PILOT_LESSONS.md': ('4',)}),
                  (('package', 'store', 'publish'), {'channel/PILOT_LESSONS.md': ('5',)})]


def section_pointers(stage):
    """-> ['page: ## heading (line n)'] for the stage: the sections to read, found in the page itself, never the whole page."""
    low = stage.lower()
    want = {'channel/AGENT_STANDARDS.md': ('2',), 'channel/QUALITY_STANDARD.md': ('2',)}
    for keys, pages in STAGE_SECTIONS:
        if any(k in low for k in keys): want.update(pages); break
    gate = re.search(r'gates? (\d+[a-z]?)', low)
    out = []
    for rel, prefixes in want.items():
        p = ROOT / rel
        if not p.exists(): continue
        for n, line in enumerate(p.read_text().splitlines(), 1):
            m = re.match(r'## ([0-9A-Z]+)[. ]', line)
            if m and m.group(1) in prefixes: out.append(f"{rel}: \"{line[:70]}\" (line {n})" + (f"; inside it find `gate {gate.group(1)}`" if gate and rel.endswith('QUALITY_STANDARD.md') else ''))
    return out


def last_handoff(folder, agent=None):
    """The video's own newest handoff note (a file whose name does not start with an underscore: _note.md is the template's), else None.
    With `agent`: the newest note ADDRESSED to that agent (its file name ends -to-<agent>, or its first line says "to <agent>"), else None (17 Dec 2026: a note for someone else is not yours)."""
    ho = sorted(f for f in (folder / 'handoff').glob('*.md') if not f.name.startswith('_')) if (folder / 'handoff').is_dir() else []
    if agent:
        def mine(f):
            first = f.read_text().split('\n', 1)[0].lower()
            return bool(re.search(r'-to-' + re.escape(agent) + r'(?![a-z-])', f.stem.lower()) or re.search(r'\bto ' + re.escape(agent) + r'(?![a-z-])', first))
        ho = [f for f in ho if mine(f)]
    return ho[-1] if ho else None


def agent_name(text):
    """The one specialist's name in an engine agent string ('showrunner (the packet), with art-director' -> 'showrunner'), if it has a card."""
    for n in re.findall(r'[a-z]+(?:-[a-z]+)*', re.sub(r'\(.*?\)', '', text or '')):
        if (ROOT / '.claude/agents' / f'{n}.md').is_file(): return n
    return ''


def lessons_for(agent, limit=12):
    """-> lines of learning/agents/<agent>.md for the brief (the card's first `limit` lines), [] when there is none."""
    f = ROOT / 'learning/agents' / f'{agent}.md'
    return [l for l in f.read_text().splitlines() if l.strip()][:limit] if agent and f.is_file() else []


def brief(snap, args):
    """The brief for the specialist who takes the next step of a video: everything a fresh agent needs in one print, read from the repo, nothing invented.
    No folder named: the video next_action() would offer (a held video is never offered). Under 800 words, then the stage's rules
    block (stage_rules: every rule, none cut; 18 Dec 2026 pre-flight: every specialist sees every rule for its stage).
    Exit 0; 1 the video is held; 4 the rules block is over its budget (it is still printed whole); 5 both held and over budget."""
    pos = [x for x in args if not x.startswith('--')]
    agent_arg = next((x for x in pos if (ROOT / '.claude/agents' / f'{x}.md').is_file()), '')      # `brief voice-producer [FOLDER]`
    folders = [re.sub(r'^(\./)?content/', '', x).rstrip('/') for x in pos if x != agent_arg]      # `content/<folder>/` (tab-completed) is the same as `<folder>`
    items = brake_items(snap)[0]
    mv = moves(snap, items)
    if folders:
        vids = [v for v in snap['videos'] if v['folder'] == folders[0] or v['folder'].endswith(folders[0])]
        if not vids: print(f'engine: no video named {folders[0]}'); return 1
    else:
        act = next_action(snap, items=items)
        vids = [v for v in snap['videos'] if v['folder'] == act.get('folder')] if act['action'] in ('work', 'ask', 'review') else []
        if not vids: print('engine: no video has a step an agent can do now (name a folder to read its brief anyway). Example:  ' + f"python3 scripts/engine.py brief {agent_arg or 'art-director'} {snap['videos'][-1]['folder'] if snap['videos'] else '<folder>'}"); return 1
    v = vids[0]; m = mv[v['folder']]
    folder = CONTENT / v['folder']
    L = [f"# Brief: {v['title']} ({v['folder']})", f"Stage: {v['stage']}   Agent: {v.get('agent') or agent_for(v['stage'], v.get('box', ''))}"]
    owner = agent_name(v.get('agent') or agent_for(v['stage'], v.get('box', '')))
    if agent_arg and owner and agent_arg != owner:      # an agent was named whose box is not next: say whose step it is
        L += ['', f'## NOT YOUR STEP: the next step of this video is {owner}\'s (stage {v["stage"]}), not {agent_arg}\'s', f'Read this brief for context only; the {agent_arg} card says what you own. Do not do the {owner}\'s box.']
    if m['held']:
        L += ['', '## HELD', f"A STOP is on this video, so there is no step to take: {m['why']}", 'Clear it (or ask Albert), then run `python3 scripts/engine.py next` again.']
    else:
        L += ['', '## The step (a box in status.md)', v.get('next', '')]
    L += ['', '## Read first', f"- {v.get('doc') or doc_for(v['stage'])}", '- the sections of the rule pages for this stage (not the whole pages):'] + [f'  - {x}' for x in section_pointers(v['stage'])]
    L += [f"- content/{v['folder']}/status.md (the live checklist); content/{v['folder']}/brief.md (Albert's direction for this video is at its top)"]
    b = folder / 'brief.md'
    D = ['', "## Albert's direction for this video (top of brief.md, verbatim)"] + b.read_text().splitlines()[:25] if b.exists() else []
    who = agent_arg or agent_name(v.get('agent') or agent_for(v['stage']))
    les = lessons_for(who)
    if les: L += ['', f'## Your lessons ({who}; learning/agents/{who}.md)'] + les
    ho = last_handoff(folder, who or None)
    L += ['', '## Last handoff note'] + ([f'{ho.name} (addressed to {who or "the next agent"}; first 20 lines)'] + ho.read_text().splitlines()[:20] if ho else ([f'none addressed to {who or "the next agent"} (the other notes are for other agents: read handoff/ only if you need them)'] if last_handoff(folder) else ['none yet (this video has no handoff note of its own)']))
    stops = [i['message'] for i in items if i['level'] == 'STOP' and i['video'] in ('', v['folder']) and not (m['held'] and i['message'] == m['why'])]      # the STOP that holds the video was printed once, under HELD
    L += ['', '## Brakes on this video'] + ([f'- STOP: {x}' for x in stops] or ['- the STOP above (HELD)' if m['held'] else '- none'])
    L += ['', '## Write only', f'- content/{v["folder"]}/ (your stage\'s files), then tick the box with the date and what the check found; never tick a box that is Albert\'s; save the note in handoff/.']
    while D and len(' '.join(L + D).split()) > 800 and len(D) > 3: D = D[:-2]      # keep it a brief: shorten the quoted direction first (the lessons and brakes are never cut), say so
    if D and len(D) < len(b.read_text().splitlines()[:25]) + 2: D.append('[cut: the brief is limited to 800 words; read brief.md]')
    if ho and len(' '.join(L + D).split()) > 800:      # still over: quote less of the handoff note (the lessons and brakes stay whole), say so
        a = L.index('## Last handoff note') + 2      # first quoted line
        z = L.index('## Brakes on this video') - 1
        quoted = L[a:z]
        while quoted and len(' '.join(L[:a] + quoted + L[z:] + D).split()) > 785: quoted.pop()
        L[a:z] = quoted + [f'[cut: read content/{v["folder"]}/handoff/{ho.name}]']
    card = who if (ROOT / '.claude/agents' / f'{who}.md').is_file() else ''
    rs = rules_stage(v['stage'], card)
    R = stage_rules(rs, agent=card or 'showrunner')
    if R and rs != v['stage']: R[1] += f" (your own section; this video is at {v['stage']})"
    other = [h.split('.')[0] for h in agent_sections(who) if h.split(' ')[0] != rs.split(' ')[0]] if R else []
    if other: R.append('- your other sections\' rules: ' + '; '.join(f'`python3 scripts/rules.py stage {k}`' for k in other))
    text = '\n'.join(L + D + R)      # the rules block sits after the 800-word brief and is printed whole (never cut)
    print(text)
    over = OVER_MARK in text      # its own code, held or not: a STOP on the video must not hide that the job needs splitting
    return (5 if m['held'] else 4) if over else (1 if m['held'] else 0)


# size budget of the brief's rules block (23 Dec 2026, review 1 T7). Never a cut: a block over it is printed whole, the rules past the
# budget are named and `brief` exits 4, or 5 when the video is also held (the job has more rules than one agent can hold: split it).
RULES_CAP = 120          # lines
RULES_CAP_WORDS = 2500
OVER_MARK = 'OVER THE RULES BUDGET'


def agent_sections(agent):
    """-> ['N. Title', ...]: the numbered sections of content/_template/status.md whose owner (AGENTS) names this agent."""
    tpl = CONTENT / '_template/status.md'
    if not agent or not tpl.is_file(): return []
    heads = re.findall(r'(?m)^## (\d+b?\. .*)$', tpl.read_text())
    return [h for h in heads if re.search(rf'(?<![\w-]){re.escape(agent)}(?![\w-])', agent_for(h))]


def rules_stage(stage, agent=''):
    """The stage whose rules the brief prints: the video's own stage, unless the named agent does not own it (a NOT YOUR STEP
    brief), then that agent's first own section (its other sections are named in the block's header by stage_rules)."""
    own = agent_sections(agent)
    if not agent or not own or any(stage.split(' ')[0] == h.split(' ')[0] for h in own): return stage
    return own[0]


def stage_rules(stage, root=None, agent='showrunner'):
    """-> lines: every rule for this stage and every cross-cutting one for this agent, from the rules knowledge base (scripts/rules_kb.py `for`;
    docs/RULES_KB.md), stamped with the ruleset version, so the specialist sees its rules in the brief (pre-flight of video 3, 18 Dec 2026, Albert:
    "have we run through all the learnings, mistakes that we made, that we do not make them again?"; 23 Dec 2026: nothing is cut).
    [] when the stage has no number (a finished video) or channel/CURRENT_RULES.md is missing. A copy without scripts/rules_kb.py (a scratch
    fixture) prints the CURRENT_RULES section whole and says so."""
    root = root or ROOT
    num = re.match(r'(\d+b?)\.', stage or '')
    f = root / 'channel/CURRENT_RULES.md'
    if not num or not f.is_file(): return []
    key = num.group(1); full = f'`python3 scripts/rules.py stage {key} --full`'
    kbf = root / 'scripts/rules_kb.py'
    if not kbf.is_file():
        sec = next((s for s in re.split(r'(?m)^(?=## )', f.read_text()) if re.match(rf'## {re.escape(key)}\. ', s)), None)
        if sec is None: return []
        rules = [l for l in sec.splitlines() if l.startswith('- ')]
        return ['', f'## Rules for this stage ({len(rules)} in channel/CURRENT_RULES.md section {key}, no rules knowledge base in this copy; whole text: {full})'] + rules
    spec = importlib.util.spec_from_file_location('rules_kb_brief', kbf); kb = importlib.util.module_from_spec(spec); spec.loader.exec_module(kb)
    reg = kb.Registry(root)
    if reg.stage_key(key) is None: return []
    n, m, lines, over = kb.brief_lines(reg, agent, key, RULES_CAP - 2, RULES_CAP_WORDS)
    head = ['', f'## Rules for this stage (RULESET {reg.version}: {n} for section {key}, {m} cross-cutting; one rule: `python3 scripts/rules.py show <id>`; whole text: {full}; cross-cutting: `python3 scripts/rules.py stage every`)']
    tail = [] if not over else [f'## {OVER_MARK}: this block is {len(lines) + 2} lines, {len(" ".join(lines).split())} words (budget {RULES_CAP} lines, {RULES_CAP_WORDS} words). Nothing is cut above. SPLIT THE JOB.',
                                f'{len(over)} rules are past the budget; give them to a second pass: ' + ' '.join(over)]
    return head + lines + tail


def went_ahead_only(video, text):
    """True when every yes on this box is the 60-minute angle rule's own (approve.py proceed-angle): the work moved on, but he has NOT answered the ask."""
    rows = ledger_rows()
    got = [ledger_row_for(video, d, 'yes', w, rows, text) for d, w in albert_words(text)]
    return bool(got) and all(r is not None and r['source'].startswith("Albert's standing rule on angles, ") for r in got)


def ask_box_warns(asks):
    """-> brake items: an ask is still OPEN but the status box it covers is already ticked (a word was recorded and the register not closed: `approve.py record --ask <id>`)."""
    out = []
    for a in asks:
        if a['status'] != 'open' or not a.get('video') or not a.get('covers') or a.get('stop'): continue      # an ask with `stop:` is open BECAUSE its box was ticked without his words
        st = CONTENT / a['video'] / 'status.md'
        if not st.is_file(): continue
        for b in parse_status(st)[1]:
            if a['covers'] in b['text'] and b['state'] == 'done' and not went_ahead_only(a['video'], b['text']):
                out.append(dict(level='WARN', code='ask-open-box-ticked', video=a['video'], box=b['text'],
                                message=f"{a['video']}: ask {a['id']} is still open in ops/asks.yaml but its box is ticked (\"{a['covers'][:50]}\"): close it with `python3 scripts/approve.py record ... --ask {a['id']}` or set it answered"))
                break
    return out


def run_check(snap, as_json):
    items, (month, spent) = brake_items(snap)
    asks = [a for a in load_asks()]
    import approve
    items = items + ask_box_warns(asks) + [dict(level='WARN', code='recorded-from-topic-message', video=l.split(':', 1)[0], box='', message=l) for l in approve.topic_boxes_recorded()]
    out = []
    for i in items:
        ask = listed_ask(i, asks)
        out.append(dict(level=i['level'], code=i['code'], video=i['video'], box=i['box'][:80], message=i['message'], listed=bool(ask), ask=ask))
    n = sum(i['level'] == 'STOP' for i in out)
    code = 0 if not n else (1 if any(i['level'] == 'STOP' and not i['listed'] for i in out) else 3)
    if as_json:
        print(json.dumps(dict(exit_code=code, stop=n, warn=len(out) - n, videos_in_production=snap['wip'], month=month, spent_usd=spent, items=out), indent=2)); return code
    for i in out: print(f"{i['level']}  {i['message']}" + (f"  [waiting on Albert: ask {i['ask']}]" if i['listed'] else ''))
    print(f"{n} STOP, {len(out) - n} WARN  (videos in production {snap['wip']}/{snap['settings']['wip_limit']}; {month} ${spent:.2f} logged)")
    return code


def main(a):
    if not a or a[0] in ('-h', '--help'): print(__doc__); return 0
    cmd = a[0]
    if cmd == 'start':
        def opt(k):
            if k not in a: return None
            if a.index(k) + 1 >= len(a) or a[a.index(k) + 1].startswith('--'): sys.exit(f'engine: {k} needs a value')
            return a[a.index(k) + 1]
        if len(a) < 2 or not a[1].isdigit(): sys.exit('engine: start takes a topic number, the # column in content/topics/ (python3 scripts/engine.py start 11)')
        odd = [x for x in a[2:] if x.startswith('--') and x not in ('--slug', '--date', '--dry-run')]      # "--dry" once started a video for real (14 Dec 2026)
        if odd: sys.exit(f'engine: start does not know {", ".join(odd)} (it takes --slug, --date and --dry-run); nothing was started')
        start(int(a[1]), opt('--slug'), opt('--date'), '--dry-run' in a); return 0
    try: snap = snapshot()
    except (OSError, ValueError, KeyError, SystemExit) as e:      # a file the engine could not read: exit 2, the reason on stderr (contract C1), never a half answer
        msg = e.code if isinstance(e, SystemExit) and isinstance(e.code, str) else f'{type(e).__name__}: {e}'
        print(f'engine: could not read the repo: {msg}', file=sys.stderr)
        if cmd == 'check' and '--json' in a: print(json.dumps(dict(exit_code=2, stop=0, warn=0, items=[], error=str(msg))))
        return 2
    if cmd == 'board':
        text = render_board(snap)
        if '--json' in a: print(json.dumps(snap, indent=2, default=str)); return 0
        if '--check' in a:
            if not BOARD.exists() or BOARD.read_text() != text: print('content/BOARD.md is stale: run python3 scripts/engine.py board --write'); return 1
            print('content/BOARD.md is current'); return 0
        if '--write' in a: BOARD.write_text(text); print('wrote', BOARD.relative_to(ROOT))
        else: print(text)
        try:      # printed only, never written into the tracked board: it is this machine's state (docs/STALLS.md)
            import stall
            print('\n'.join(stall.latest_lines(stall.common_dir())))
        except Exception as e: print(f'stall watch: could not be read ({type(e).__name__})')
        return 0
    if cmd == 'next':
        held, note = held_by_others() if '--free' in a else ({}, '')
        items = brake_items(snap)[0]
        act = next_action(snap, held, claims_unknown=bool(note), items=items)
        if '--json' in a:
            day = _today()
            print(json.dumps(dict(next=act, waiting_on_albert=snap['albert'], queue_albert=[dict(q, days=(day - q['since']).days if q['since'] else None) for q in snap['queue_albert']], to_ask=snap['to_ask'],
                                  brakes=[(i['level'], i['message']) for i in items], held=held, note=note), indent=2, default=str)); return 0
        print('NEXT:', act['action'].upper())
        for k in ('folder', 'topic', 'title', 'branch', 'stage', 'agent', 'step', 'command', 'read', 'why'):
            if k in act: print(f'  {k}: {act[k]}')
        if held: print('HELD BY ANOTHER AGENT (video/ branches on the remote with work not yet in main): ' + ', '.join(f'{k} (last commit {v})' for k, v in sorted(held.items())))
        if note: print('NOTE:', note)
        print('WAITING ON ALBERT NOW (blocks-now first, then oldest first):' + ('' if snap['queue_albert'] or snap['ask_topic'] else ' nothing'))
        for q in [x for x in snap['queue_albert'] if x['blocks'] == 'now']: print('  - ' + waiting_line(q, _today()) + (f" (video {q['video']})" if q['video'] else '') + f" [blocks: {q['blocks']}]")
        _rest = sum(x['blocks'] != 'now' for x in snap['queue_albert'])
        if _rest: print(f"  ({_rest} more that do not block work now: python3 scripts/state.py show, or ops/asks.yaml)")
        if snap['ask_topic']: print(f"  - which topic starts next (the launch order says #{snap['ask_topic']['id']}: {snap['ask_topic']['title']})")
        if snap['albert_later']: print(f"  (later, in order: {snap['albert_later']} more approval(s) of his)")
        for i in items: print(f"{i['level']}: {i['message']}")
        return 0
    if cmd == 'check':
        return run_check(snap, '--json' in a)
    if cmd == 'brief':
        return brief(snap, a[1:])
    print(__doc__); return 1


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
