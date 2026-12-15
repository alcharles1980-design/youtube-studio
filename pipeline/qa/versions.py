#!/usr/bin/env python3
"""Version stamps: which script, ledger, picture plan, hook page and lines a review or a sheet actually read
(process audit rows 4 and 5, 14 Dec 2026: draft 5b had no fact review; stale lines.json and stills were reviewed as current;
the scriptwriter and the showrunner edited claims `says` and the check compared the writer with their own edit).

  python3 pipeline/qa/versions.py stamp FOLDER   short sha256 (12 hex) of script.md, claims.yaml, visuals/spec.py,
                                                 visuals/hook_page.py, voice/lines.json. Run it at LAUNCH (when you brief the
                                                 reviewer, not when you save the review) and put "Script sha:", "Claims sha:",
                                                 "Revision:" and "Claims blob:" in the brief; the reviewer echoes them at the top
                                                 of the saved review. ("Claims blob:" is `git hash-object -w claims.yaml`: the
                                                 ledger as the reviewer saw it, kept in git's object store.)
  (15 Dec 2026) "Spoken sha:" = sha of the spoken text alone (spoken_text(): what prep_lines.py voices). A fifth stamp line. Only the cold
  review (scorecard) judges the spoken text, so it stays current ('current-spoken') while that matches, even after a notes-only edit
  changes the Script sha. The viewer test reads the picture notes and the fact review judges Sources: both need the full Script sha.
  python3 pipeline/qa/versions.py selftest       throw-away git repo test of the ledger comparison and the newest-file rule
  python3 pipeline/qa/versions.py check FOLDER   the newest audits/*fact_review*.md and *scorecard*.md: does the
                                                 "Script sha:" match the script now, does a fact review's "Claims sha:" match the
                                                 ledger now, and is the verdict a pass (fact review "Fact integrity: PASS", old
                                                 "Facts: OK" / "Facts: PASS" accepted; scorecard 85+ and fact integrity PASS; viewer
                                                 test PASS)? Lists the claims rows whose `says` or `quote` differ from the
                                                 review's "Claims blob:" (old reviews: from its "Revision:", with a warning).
                                                 Exit 1 if any review is missing its stamp, is of another version or did not pass.

"Newest" = the latest date in the file name, then the name with numbers read as numbers (draft10 after draft9), and only
then the change time (a git clone gives every file the same time, so the time cannot lead).
Imported by contract_check.py (REVIEWED-VERSION, LEDGER-CHANGED) and scripts/pre_albert.py.
"""
import hashlib, os, pathlib, re, subprocess, sys

REPO = pathlib.Path(__file__).resolve().parents[2]
TRACKED = ['script.md', 'claims.yaml', 'visuals/spec.py', 'visuals/hook_page.py', 'voice/lines.json']
SHA = re.compile(r'^\W*Script sha:\s*([0-9a-f]{7,64})\b', re.I | re.M)
CSHA = re.compile(r'^\W*Claims sha:\s*([0-9a-f]{7,64})\b', re.I | re.M)
BLOB = re.compile(r'^\W*Claims blob:\s*([0-9a-f]{7,64})\b', re.I | re.M)
SPOKEN = re.compile(r'^\W*Spoken sha:\s*([0-9a-f]{7,64})\b', re.I | re.M)
REV = re.compile(r'^\W*Revision:\s*([0-9a-f]{6,40})\b', re.I | re.M)


def sha(path):
    p = pathlib.Path(path)
    return hashlib.sha256(p.read_bytes()).hexdigest()[:12] if p.is_file() else None


def spoken_text(script_path):
    """Exactly the spoken text of a script (15 Dec 2026): the same extraction as pipeline/voice/prep_lines.py: from the first "## "
    heading up to "## Changes" / "## Sources"; only lines of the form "[picture note] spoken words" count (the title, the intro and the
    headings are not spoken); only the LEADING picture note is removed; whatever follows it is kept as is, [square brackets] inside the spoken words included (prep_lines voices them, so any change to them must re-stamp); whitespace normalised to single spaces.
    A notes-only edit (header, Sources, Changes, picture notes) leaves it, and so the Spoken sha, unchanged. '' when the file is missing."""
    p = pathlib.Path(script_path)
    if not p.is_file(): return ''
    s = p.read_text()
    m = re.search(r'^## ', s, re.M)
    s = s[m.start():] if m else ''
    s = s.split('\n## Changes')[0].split('\n## Sources')[0]
    out, sec = [], None
    for line in s.splitlines():
        if line.startswith('## '): sec = line[3:]; continue
        m = re.match(r'\[([^\]]*)\]\s*(.*)', line)
        if m and sec: out.append(m.group(2))      # as is: a [...] inside the spoken words is voiced by prep_lines, so it must change the stamp
    return ' '.join(' '.join(out).split())


def spoken_sha(path):
    p = pathlib.Path(path)
    return hashlib.sha256(spoken_text(p).encode()).hexdigest()[:12] if p.is_file() else None


def stamps(folder):
    f = pathlib.Path(folder)
    return {n: sha(f / n) for n in TRACKED}


def git_env():
    """The environment for a git call that must act on REPO: the repository variables a hook or a parent git sets (GIT_DIR,
    GIT_INDEX_FILE ... = `git rev-parse --local-env-vars`) are taken out, or they point git at the wrong repository."""
    drop = set(subprocess.run(['git', 'rev-parse', '--local-env-vars'], capture_output=True, text=True, timeout=30).stdout.split())
    return {k: v for k, v in os.environ.items() if k not in drop}


def git(*args, cwd=None):
    return subprocess.run(['git', *args], cwd=cwd or REPO, capture_output=True, text=True, env=git_env(), timeout=60)


def newest(folder, key):
    """The newest audit file whose name holds `key` (a word or a tuple of words: fact_review, scorecard), or None.
    Order: the date at the start of the name, then the version number (draft|round|v + number + letter: draft5b after draft5, round3 before
    draft5 on the same day), then the name with numbers read as numbers (draft10 after draft9), then the change
    time (only a last tie-break: after a git clone every file has the same time and the order must not depend on it)."""
    keys = (key,) if isinstance(key, str) else tuple(key)
    files = {p for k in keys for p in (pathlib.Path(folder) / 'audits').glob(f'*{k}*.md')}
    nat = lambda p: [(0, int(t), '') if t.isdigit() else (1, 0, t) for t in re.split(r'(\d+)', p.name)]
    date = lambda p: (re.match(r'\d{4}-\d{2}-\d{2}', p.name) or [''])[0]
    def ver(p):         # the version number, not the word before it: round3 must not beat draft5. Number, then letter, then sub-version:
        # draft5c < draft5c-r2 < draft5d. "round6" vs "draft5c" on the same day is compared by number (6 > 5): the word is not read; name rounds and drafts on one scale
        m = re.search(r'(?:draft|round|v)[-_ ]?(\d+)([a-z]?)(?:[-_]r(\d+))?', p.name)
        return (int(m.group(1)), m.group(2), int(m.group(3) or 0)) if m else (-1, '', 0)
    return max(files, key=lambda p: (date(p), ver(p), nat(p), p.stat().st_mtime)) if files else None


NOT_OPTIONS = r'(?!\s*(?:or\b|\|))'          # "Fact integrity: PASS or FAIL" / "PASS | FAIL" in a template line is not a verdict


def verdict(key, text):
    """-> (True | False | None, what was read). None = no verdict written. Only ANCHORED verdict lines are read (15 Dec 2026, review #5), and
    the LAST such line wins (a re-run is appended): a fact review says "Fact integrity: PASS|FAIL" at the start of a line (bold marks allowed;
    the old "Facts: OK" / "Facts: PASS" still count as PASS, on a line of their own or after a short heading); a scorecard needs an anchored
    "Score: NN/100" line (else a loose reading, with a WARN) of 85 or more AND an anchored fact-integrity line (at the start of a line, or
    after a short "Score: 86/100," / "Overall 79," lead) saying PASS; the viewer test says "Viewer test: PASS" (or FIX FIRST). A line that
    goes on "or" / "|" after the word (an echoed option list) is never a verdict; neither is a mention in the middle of a sentence or a table row."""
    if key == 'fact_review':
        m = ([*re.finditer(r'^[^\w\n]*Fact integrity:\s*(PASS|FAIL)\b' + NOT_OPTIONS, text, re.I | re.M)]
             or [*re.finditer(r'^[^\n]{0,60}?\bFacts?:\s*\W*(OK|PASS|FAIL)\b' + NOT_OPTIONS, text, re.I | re.M)] or [None])[-1]
        if not m: return None, 'no anchored "Fact integrity: PASS|FAIL" line'
        return m.group(1).upper() in ('PASS', 'OK'), m.group(0).strip('*#> -')
    if key == 'scorecard':
        anch = re.findall(r'^\W*Score:?\W*(\d{2,3}(?:\.\d+)?)\s*/\s*100', text, re.I | re.M)     # the score line itself ("**Score: 83/100. ...")
        loose = [] if anch else (re.findall(r'(\d{2,3}(?:\.\d+)?)\s*/\s*100', text) or re.findall(r'Overall\W{0,30}(\d{2,3}(?:\.\d+)?)', text, re.I))
        sc = (anch or loose or [None])[-1]
        fis = re.findall(r'^[^\w\n]*(?:(?:Score:?\W*\d{2,3}(?:\.\d+)?\s*/\s*100|\d{2,3}(?:\.\d+)?\s*/\s*100|Overall\W{0,3}\d{2,3}(?:\.\d+)?)(?:[^\n]{0,80}?[,.;:])?\s+)?Fact integrity:?\s*\W{0,3}(PASS|FAIL)\b' + NOT_OPTIONS, text, re.I | re.M)
        if not sc or not fis: return None, 'no score or no anchored fact-integrity verdict' + (f' (score {sc})' if sc else '')
        ok = float(sc) >= 85 and fis[-1].upper() == 'PASS'
        return ok, f'score {sc}, fact integrity {fis[-1].upper()}' + ('' if anch else ' (WARN: no anchored "Score: NN/100" line; read loosely)')
    if key in VIEWER:
        m = re.findall(r'^[^\w\n]*Viewer test:?\s*\W{0,3}(PASS|FIX FIRST)\b' + NOT_OPTIONS, text, re.I | re.M)     # anchored (F3)
        return (m[-1].upper() == 'PASS', 'Viewer test: ' + m[-1].upper()) if m else (None, 'no "Viewer test: PASS|FIX FIRST" line')
    return None, ''


VIEWER = ('value_review', 'viewer_test')


def review_status(folder, key='fact_review'):
    """-> dict(file, state, stamp, now, revision, claims_stamp, claims_now, blob, verdict, verdict_note).
    state: 'none' (no such review), 'unstamped' (no Script sha), 'stale' (another script), 'noclaims' / 'staleclaims' (a fact review with no
    Claims sha, or of another ledger), 'current', 'current-spoken' (the SCORECARD only, 15 Dec 2026: a stamped review whose full Script sha is
    stale but whose "Spoken sha:" matches, so only notes changed, which nobody hears; `note` says so; never an unstamped review). The fact review
    and the viewer test need the full Script sha: the fact review judges the Sources section, and the viewer test reads the picture notes.
    A review with no Spoken sha line is judged on the full sha alone.
    verdict: True, False or None (see verdict())."""
    k = 'value_review' if key in VIEWER else key
    f = newest(folder, VIEWER if k == 'value_review' else key)
    folder = pathlib.Path(folder)
    now, cnow, snow = sha(folder / 'script.md'), sha(folder / 'claims.yaml'), spoken_sha(folder / 'script.md')
    if f is None: return dict(file=None, state='none', note='', spoken_stamp=None, spoken_now=snow, stamp=None, now=now, revision=None, claims_stamp=None, claims_now=cnow, blob=None, verdict=None, verdict_note='')
    text = f.read_text(errors='ignore')
    m, r, c, b = SHA.search(text), REV.search(text), CSHA.search(text), BLOB.search(text)
    stamp = m.group(1).lower() if m else None
    cs = c.group(1).lower() if c else None
    same = lambda a, z: bool(a and z and (z.startswith(a) or a.startswith(z)))
    state = 'unstamped' if not stamp else 'stale' if not same(stamp, now) else 'current'
    sp = SPOKEN.search(text); spoken_stamp = sp.group(1).lower() if sp else None; snote = ''
    if state == 'stale' and k == 'scorecard' and same(spoken_stamp, snow):          # only the scorecard; never an unstamped review (no Script sha = which script it read is not recorded)
        state = 'current-spoken'
        snote = f'full Script sha {stamp or "-"} is not the script now ({now}), but the Spoken sha {spoken_stamp} matches: only notes changed, the spoken text is the one reviewed'
    if state == 'current' and k == 'fact_review' and cnow:
        state = 'noclaims' if not cs else 'staleclaims' if not same(cs, cnow) else 'current'
    v, note = verdict(k, text)
    return dict(file=f, state=state, note=snote, spoken_stamp=spoken_stamp, spoken_now=snow, stamp=stamp, now=now, revision=r.group(1) if r else None, claims_stamp=cs, claims_now=cnow,
                blob=b.group(1).lower() if b else None, verdict=v, verdict_note=note)


def claims_uncommitted(folder):
    """True when claims.yaml differs from git's last commit (changed, staged or untracked): a stamp then names a ledger no commit holds,
    so "Revision:" is not the ledger the reviewer saw (the "Claims blob:" line is). False when git cannot say."""
    c = pathlib.Path(folder).resolve() / 'claims.yaml'
    r = git('status', '--porcelain', '--', str(c), cwd=c.parent)
    return r.returncode == 0 and bool(r.stdout.strip())


def git_show(rev, relpath):
    r = git('show', f'{rev}:{relpath}')
    return r.stdout if r.returncode == 0 else None


def ledger_changed(folder, rev, blob=None):
    """-> (ids, note). ids = claims rows whose `says` or `quote` differ from the ledger the reviewer saw, plus rows added since (nobody
    reviewed them). The reviewer's ledger is the git blob recorded at launch ("Claims blob:", `git hash-object -w claims.yaml`); with no
    blob (an old review) it is claims.yaml at git revision `rev`, which may already hold edits made before the stamp was written.
    note says why the list could not be made, else ''."""
    import yaml
    folder = pathlib.Path(folder).resolve()
    if blob:
        r = git('cat-file', 'blob', blob)
        old = r.stdout if r.returncode == 0 else None
        if old is None: return [], f'the recorded Claims blob {blob} is not in this repository'
    else:
        try: rel = folder.relative_to(REPO)
        except ValueError: return [], 'folder is outside the repo'
        old = git_show(rev, f'{rel}/claims.yaml')
        if old is None: return [], f'no claims.yaml at revision {rev} (unknown revision, or the ledger was not committed then)'
    try:
        rows = lambda txt: {str(c.get('id')): c for c in (yaml.safe_load(txt) or {}).get('claims') or [] if isinstance(c, dict)}
        a, b = rows(old), rows((folder / 'claims.yaml').read_text())
    except (yaml.YAMLError, AttributeError, OSError) as e: return [], f'claims.yaml does not load: {str(e)[:60]}'
    norm = lambda c, k: [' '.join(str(x).split()) for x in (c.get(k) if isinstance(c.get(k), list) else [c.get(k)] if c.get(k) else [])]
    ids = [i for i, c in b.items() if i not in a or any(norm(c, k) != norm(a[i], k) for k in ('says', 'quote'))]
    return ids, ''


def selftest():
    """On a throw-away git repo: LEDGER-CHANGED (an edited `says`, `quote` and a new row are listed; an edited `value` is not), the baseline
    is the blob recorded at launch (not HEAD), the newest-file rule (draft10 after draft9 even when draft9 is the newer file), the claims
    stamp and the verdicts. git runs with the repository variables of a calling hook taken out (git_env)."""
    import tempfile, shutil
    global REPO
    d = pathlib.Path(tempfile.mkdtemp()); keep = REPO
    try:
        REPO = d; v = d / 'content' / '2026-01-01-t'; v.mkdir(parents=True)
        g = lambda *a: subprocess.run(['git', '-c', 'user.name=t', '-c', 'user.email=t@t', *a], cwd=d, capture_output=True, text=True, check=True, env=git_env(), timeout=60)
        rows = lambda a, b, c, val: ('claims:\n- {id: c01, says: ["%s"], quote: "%s", value: %s}\n- {id: c02, says: ["two"], quote: "q2", value: 2}\n' % (a, b, val)) + c
        (v / 'claims.yaml').write_text(rows('176 billion dollars', 'it held 176', '', 1)); g('init', '-q'); g('add', '.'); g('commit', '-qm', 'a'); rev = g('rev-parse', '--short', 'HEAD').stdout.strip()
        bad = []
        def chk(name, cond):
            if not cond: bad.append(name)
        chk('same', ledger_changed(v, rev)[0] == [])
        (v / 'claims.yaml').write_text(rows('176 billion dollars', 'it held 176', '', 5)); chk('value only', ledger_changed(v, rev)[0] == [])
        (v / 'claims.yaml').write_text(rows('180 billion dollars', 'it held 176', '', 1)); chk('says', ledger_changed(v, rev)[0] == ['c01'])
        (v / 'claims.yaml').write_text(rows('176 billion dollars', 'it held 180', '', 1)); chk('quote', ledger_changed(v, rev)[0] == ['c01'])
        (v / 'claims.yaml').write_text(rows('176 billion dollars', 'it held 176', '- {id: c03, says: ["x"], value: 3}\n', 1)); chk('new row', ledger_changed(v, rev)[0] == ['c03'])
        chk('unknown rev', ledger_changed(v, 'deadbeef')[1] != '')
        # the baseline is the blob recorded at launch: an edit made BEFORE the launch (uncommitted) is not "changed since the review"
        (v / 'claims.yaml').write_text(rows('180 billion dollars', 'it held 176', '', 1))
        blob = git('hash-object', '-w', str(v / 'claims.yaml')).stdout.strip()
        chk('blob baseline: nothing changed since launch', ledger_changed(v, rev, blob)[0] == [])
        chk('HEAD baseline would list the pre-launch edit', ledger_changed(v, rev)[0] == ['c01'])
        (v / 'claims.yaml').write_text(rows('190 billion dollars', 'it held 176', '', 1)); chk('blob baseline: edit after launch', ledger_changed(v, rev, blob)[0] == ['c01'])
        chk('missing blob', ledger_changed(v, rev, '0' * 40)[1] != '')
        (v / 'claims.yaml').write_text(rows('176 billion dollars', 'it held 176', '', 1)); chk('N8 clean ledger is not flagged', not claims_uncommitted(v))
        (v / 'claims.yaml').write_text(rows('180 billion dollars', 'it held 176', '', 1)); chk('N8 edited ledger is flagged', claims_uncommitted(v))
        (v / 'claims.yaml').write_text(rows('176 billion dollars', 'it held 176', '', 1))
        (v / 'script.md').write_text('a'); (v / 'audits').mkdir()
        ss, cs = sha(v / 'script.md'), sha(v / 'claims.yaml')
        a9, a10 = v / 'audits' / 'x_fact_review_draft9.md', v / 'audits' / 'x_fact_review_draft10.md'
        a9.write_text(f'Fact integrity: PASS\nScript sha: {ss}\nClaims sha: {cs}\n'); a10.write_text('no stamp\n')
        os.utime(a10, (1_000_000, 1_000_000)); os.utime(a9, (2_000_000, 2_000_000))                         # draft9 is the NEWER file
        chk('draft10 after draft9 by name, not time', newest(v, 'fact_review') == a10 and review_status(v)['state'] == 'unstamped')
        b1, b2 = v / 'audits' / '2026-01-01_scorecard_a.md', v / 'audits' / '2026-01-02_scorecard_b.md'
        b1.write_text('x'); b2.write_text('x'); os.utime(b2, (1_000_000, 1_000_000)); os.utime(b1, (2_000_000, 2_000_000))
        chk('the later date wins over the later time', newest(v, 'scorecard') == b2)
        # N1: same date, the version number decides, not the word before it
        nv = lambda *n: [v / 'audits' / x for x in n]
        for old, new in (('2026-01-03_scorecard-round3.md', '2026-01-03_scorecard-draft5.md'), ('2026-01-04_scorecard-draft5.md', '2026-01-04_scorecard-draft5b.md'), ('2026-01-05_scorecard-draft5b.md', '2026-01-05_scorecard-draft5b_r2.md'),
                         ('2026-01-06_scorecard-draft5c-r2.md', '2026-01-06_scorecard-draft5d.md'), ('2026-01-07_scorecard-draft5c.md', '2026-01-07_scorecard-draft5c-r2.md'), ('2026-01-08_scorecard-draft5c.md', '2026-01-08_scorecard-round6.md')):
            o_, n_ = v / 'audits' / old, v / 'audits' / new
            o_.write_text('x'); n_.write_text('x'); os.utime(n_, (1_000_000, 1_000_000)); os.utime(o_, (2_000_000, 2_000_000))   # the older version is the NEWER file
            chk(f'newest {old} vs {new}', newest(v, 'scorecard') == n_); o_.unlink(); n_.unlink()
        a10.write_text(f'Fact integrity: PASS\nScript sha: {ss}\nClaims sha: {cs}\n'); s_ = review_status(v); chk('current', s_['state'] == 'current' and s_['verdict'] is True)
        a10.write_text(f'Script sha: {ss}\nFact integrity: FAIL\nClaims sha: {cs}\n'); chk('verdict FAIL', review_status(v)['verdict'] is False)
        a10.write_text(f'Facts: OK (0 REAL)\nScript sha: {ss}\nClaims sha: {cs}\n'); chk('old "Facts: OK" is a pass', review_status(v)['verdict'] is True)
        a10.write_text(f'# Fact review, draft 5b: Facts: PASS\nScript sha: {ss}\nClaims sha: {cs}\n'); chk('old "Facts: PASS" is a pass', review_status(v)['verdict'] is True)
        a10.write_text(f'Script sha: {ss}\n'); chk('no verdict', review_status(v)['verdict'] is None)
        a10.write_text(f'Fact integrity: PASS\nScript sha: {ss}\n'); chk('no Claims sha', review_status(v)['state'] == 'noclaims')
        a10.write_text(f'Fact integrity: PASS\nScript sha: {ss}\nClaims sha: {cs}\n'); (v / 'claims.yaml').write_text(rows('1', 'it', '', 1))
        chk('Claims sha of another ledger', review_status(v)['state'] == 'staleclaims')
        (v / 'claims.yaml').write_text(rows('176 billion dollars', 'it held 176', '', 1)); (v / 'script.md').write_text('b'); chk('stale script', review_status(v)['state'] == 'stale')
        (v / 'script.md').write_text('a')
        b2.write_text(f'# Score: 84/100, fact integrity PASS\nScript sha: {ss}\n'); chk('scorecard under 85', review_status(v, 'scorecard')['verdict'] is False)
        b2.write_text(f'# Score: 86/100, fact integrity PASS\nScript sha: {ss}\n'); chk('scorecard 86', review_status(v, 'scorecard')['verdict'] is True)
        b2.write_text(f'# Score: 90/100, fact integrity FAIL\n'); chk('scorecard with facts FAIL', review_status(v, 'scorecard')['verdict'] is False)
        b2.write_text('# Score: 90/100, fact integrity PASS\n\nre-run after edit:\n**Score: 80/100. Fact integrity: PASS.**\n'); chk('N6/N7 last score counts', review_status(v, 'scorecard')['verdict'] is False)
        b2.write_text('Round 1 notes: 90/100 is the target.\n**Score: 80/100. Fact integrity: PASS.**\n'); chk('N7 anchored score beats a loose 90/100', review_status(v, 'scorecard')['verdict'] is False)
        b2.write_text('Fact integrity: FAIL\n\nre-run:\n# Score: 90/100, fact integrity PASS\n'); chk('N6 last fact verdict counts', review_status(v, 'scorecard')['verdict'] is True)
        b2.write_text('Score 90 of 100\n90/100 Fact integrity: PASS\n'); chk('N7 loose fallback warns', 'WARN' in review_status(v, 'scorecard')['verdict_note'])
        a10.write_text(f'Fact integrity: FAIL\nScript sha: {ss}\n\nre-run:\nFact integrity: PASS\n'); chk('N6 last fact-review verdict', review_status(v)['verdict'] is True)
        # 15 Dec 2026 review #5: only anchored verdict lines count; an echoed option list or a sentence mentioning the words is not a verdict
        a10.write_text(f'Script sha: {ss}\nClaims sha: {cs}\nWrite one line: Fact integrity: PASS or FAIL\n'); chk('#5 template line "PASS or FAIL" is no verdict', review_status(v)['verdict'] is None)
        a10.write_text(f'Script sha: {ss}\nClaims sha: {cs}\nFact integrity: PASS | FAIL\n'); chk('#5 "PASS | FAIL" is no verdict', review_status(v)['verdict'] is None)
        a10.write_text(f'Script sha: {ss}\nClaims sha: {cs}\nFact integrity: FAIL\n\nThe earlier fact integrity: PASS was withdrawn.\n'); chk('#5 a sentence mentioning PASS does not override', review_status(v)['verdict'] is False)
        a10.write_text(f'Script sha: {ss}\nClaims sha: {cs}\n**Fact integrity: PASS.**\n'); chk('#5 bold anchored line', review_status(v)['verdict'] is True)
        b2.write_text('Score: 90/100. Fact integrity: PASS or FAIL\n'); chk('#5 scorecard echoed option list', review_status(v, 'scorecard')['verdict'] is None)
        b2.write_text('Score: 90/100, fact integrity PASS\n\nWe said 80/100 earlier; fact integrity FAIL was a mistake.\n'); chk('#5 scorecard sentence is not a verdict', review_status(v, 'scorecard')['verdict'] is True)
        (v / 'audits' / '2026-01-01_value_review_x.md').write_text('Viewer test: FIX FIRST\n\nre-run below\nViewer test: PASS\n'); chk('viewer test re-run', review_status(v, 'value_review')['verdict'] is True)
        (v / 'audits' / '2026-01-01_value_review_x.md').write_text('Viewer test: FIX FIRST\nThe template says Viewer test: PASS when done\n'); chk('F3 a mid-sentence viewer mention is not a verdict', review_status(v, 'value_review')['verdict'] is False)
        # 15 Dec 2026: Spoken sha. A notes-only edit keeps the cold review and viewer test current; a spoken edit, a fact review and an old review do not.
        v2 = d / 'content' / '2026-01-02-s'; (v2 / 'audits').mkdir(parents=True); sc = v2 / 'script.md'
        base = '# T\n\nintro\n\n## Hook\n[box x] It held 176 billion dollars.\n\n## Sources\n- a\n'
        sc.write_text(base); sp = spoken_sha(sc); chk('spoken text', spoken_text(sc) == 'It held 176 billion dollars.')
        sc.write_text(base.replace('intro', 'intro two').replace('- a', '- a (re-read)').replace('[box x]', '[other note]')); chk('notes-only edit keeps the Spoken sha', spoken_sha(sc) == sp)
        sc.write_text(base.replace('176 billion', '176 [x] billion')); chk('#4 a [..] inside the spoken words changes it', spoken_sha(sc) != sp and '[x]' in spoken_text(sc))
        sc.write_text(base.replace('176', '177')); chk('a spoken edit changes it', spoken_sha(sc) != sp)
        sc.write_text(base); full = sha(sc)
        (v2 / 'claims.yaml').write_text('claims: []\n'); cs2 = sha(v2 / 'claims.yaml')
        sg = v2 / 'audits' / '2026-01-02_scorecard_a.md'; vr = v2 / 'audits' / '2026-01-02_value_review_a.md'; fr = v2 / 'audits' / '2026-01-02_fact_review_a.md'
        sg.write_text(f'Script sha: {full}\nSpoken sha: {sp}\nScore: 90/100, fact integrity PASS\n'); vr.write_text(f'Script sha: {full}\nSpoken sha: {sp}\nViewer test: PASS\n')
        fr.write_text(f'Script sha: {full}\nSpoken sha: {sp}\nClaims sha: {cs2}\nFact integrity: PASS\n')
        sc.write_text(base.replace('- a', '- a (re-read)'))
        chk('scorecard current-spoken', review_status(v2, 'scorecard')['state'] == 'current-spoken' and review_status(v2, 'scorecard')['note'])
        chk('viewer test needs the full sha (it reads picture notes)', review_status(v2, 'value_review')['state'] == 'stale')
        unst = v2 / 'audits' / '2026-01-02_scorecard_u.md'; unst.write_text(f'Spoken sha: {sp}\nScore: 90/100, fact integrity PASS\n')
        chk('unstamped is never upgraded', review_status(v2, 'scorecard')['state'] == 'unstamped'); unst.unlink()
        chk('fact review needs the full sha', review_status(v2)['state'] == 'stale')
        sg.write_text(f'Script sha: {full}\nScore: 90/100, fact integrity PASS\n'); chk('old review without Spoken sha: full sha only', review_status(v2, 'scorecard')['state'] == 'stale')
        sc.write_text(base.replace('176', '177')); sg.write_text(f'Script sha: {full}\nSpoken sha: {sp}\nScore: 90/100, fact integrity PASS\n'); chk('spoken edit makes the scorecard stale', review_status(v2, 'scorecard')['state'] == 'stale')
        print('versions selftest:', 'PASS' if not bad else 'FAIL ' + '; '.join(bad)); return 0 if not bad else 1
    finally: REPO = keep; shutil.rmtree(d, ignore_errors=True)


def main(a):
    if a == ['selftest']: return selftest()
    if len(a) != 2 or a[0] not in ('stamp', 'check'): sys.exit(__doc__)
    folder = pathlib.Path(a[1])
    if a[0] == 'stamp':
        for n, h in stamps(folder).items(): print(f'{n:22} {h or "(missing)"}')
        blob = git('hash-object', '-w', str((folder / 'claims.yaml').resolve())).stdout.strip() if (folder / 'claims.yaml').is_file() else ''
        print(f'\nScript sha: {sha(folder / "script.md")}\nClaims sha: {sha(folder / "claims.yaml")}')
        print('Revision: ' + git('rev-parse', '--short', 'HEAD').stdout.strip() + f'\nClaims blob: {blob}\nSpoken sha: {spoken_sha(folder / "script.md")}')
        if claims_uncommitted(folder): print('\nWARN: claims.yaml has uncommitted changes: "Revision:" does not hold this ledger; the reviewer is bound to the "Claims blob:" line, so give it exactly that.')
        print('\nPut these five lines in the reviewer\'s brief BEFORE launch; the reviewer echoes them at the top of the saved review.')
        return 0
    bad = 0
    for key in ('fact_review', 'scorecard', 'value_review'):
        s = review_status(folder, key)
        if s['state'] == 'none': print(f'{key}: no file in audits/'); bad += 1; continue
        print(f"{key}: {s['file'].name}: {s['state'].upper()} (stamp {s['stamp'] or '-'}, script now {s['now']}; claims stamp {s['claims_stamp'] or '-'}, now {s['claims_now']}; revision {s['revision'] or '-'}); verdict: {s['verdict_note'] or '-'} -> "
              + {True: 'PASS', False: 'NOT A PASS', None: 'NOT FOUND'}[s['verdict']])
        bad += s['state'] not in ('current', 'current-spoken') or s['verdict'] is not True
        if s['note']: print('  NOTE: ' + s['note'])
        if key == 'fact_review' and (s['blob'] or s['revision']):
            ids, note = ledger_changed(folder, s['revision'], s['blob'])
            print(f"  LEDGER-CHANGED since {'blob ' + s['blob'] if s['blob'] else 'revision ' + s['revision'] + ' (WARN: an old review with no Claims blob line; HEAD-at-stamp may already hold the edits)'}: " + (', '.join(ids) if ids else 'none') + (f' ({note})' if note else ''))
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
