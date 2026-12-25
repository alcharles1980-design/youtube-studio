#!/usr/bin/env python3
"""Ship first, review after, for small low-risk changes (Albert, 23 Dec 2026 20:28 ET: "Yes, review after (Recommended)").

  bash scripts/ship.sh "<title>" --review-after "<what you checked yourself>"     the only way to ship one
  python3 scripts/review_after.py check [--base REF]                             may this branch ship that way? (writes nothing)
  python3 scripts/review_after.py status | open [--json]                         what is still waiting for its review, and how old (writes nothing)
  python3 scripts/review_after.py overdue                                        exit 1 when a debt is older than 24 hours (scripts/ship.sh asks)
  python3 scripts/review_after.py paid REPORT COMMIT                             the fresh review of COMMIT, done after the merge; then commit and ship
                                                                                 (refused for a builder: the same rule as  agents.py reviewed)

Everything is REVIEW FIRST unless it is on the short allow list: an edit of a file named in ops/review_after_allow.yaml that main already has, or a
plain page under docs/ that nothing loads as instructions. Any new program, a new test included, is reviewed first.
At most 60 changed lines outside record pages, and no earlier review-after ship still
unreviewed. A debt is paid by a report that names the commit and has the exact line "Verdict: PASS". Findings are fixed forward; the debt stays
open until a report says PASS. A debt older than 24 hours stops every ship until it is paid.
The record is ops/review_debt.csv (append-only)."""
import argparse, csv, datetime, fnmatch, hashlib, io, json, os, pathlib, re, subprocess, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'scripts'))
import agents
import clock

LOG, REVIEWS = 'ops/review_debt.csv', 'docs/reviews'
COLS = ['date', 'branch', 'commit', 'lines', 'event', 'report', 'sha256', 'note']
MAX_LINES = 60
MAX_HOURS = 24
# The short ALLOW list (with plain docs): one file, read from MAIN's copy. Every other file is review first. Editing the list needs a review.
ALLOW = 'ops/review_after_allow.yaml'
MAIN = 'refs/remotes/origin/main'
# Whatever its path: code that can spend or send something out (read in the whole file, before and after the change).
SENDS = re.compile(r'upload_file|upload_folder|upload_large_folder|\bHfApi\b|run_job|run_uv_job|create_commit|\bpaidjob\b|videos\(\)|thumbnails\(\)'
                   r'|requests\.(post|put|patch|delete)\b|\burlopen\(|netlify|kie\.ai|\bcurl\b[^\n]*(-X ?(POST|PUT|PATCH|DELETE)|--data|-d |-F )|\bgit\b\W{1,6}push\b|\bhf\b\W{1,6}(jobs|upload)\b|\bgh\b\W{1,6}(pr|api|run|workflow)\b|\w+_launch\b|\blaunch_job\b|\bcloud_render\b|\brender_(video|fg)\b')


def git(*a, check=True):
    r = subprocess.run(['git', *a], cwd=ROOT, capture_output=True, text=True)
    if r.returncode and check: raise agents.Refused(f'git {" ".join(a[:3])} failed: {r.stderr.strip()[:200]}')
    return r.stdout if not r.returncode else None


def at(rev, path):
    """-> PATH's text at REV, or None when it is not there. A git call that fails refuses (agents.Refused)."""
    listed = git('ls-tree', '--full-tree', rev, '--', path).strip()
    return git('cat-file', 'blob', listed.split('\t', 1)[0].split()[2]) if listed else None


def rows(rev=None):
    """The debt log at REV (None = this folder)."""
    if rev is None: t = (ROOT / LOG).read_text() if (ROOT / LOG).exists() else ''
    else: t = at(rev, LOG) or ''
    if not t.strip(): return []
    rd = csv.DictReader(io.StringIO(t))
    if rd.fieldnames != COLS: raise agents.Refused(f'{LOG} has the wrong header ({rd.fieldnames})')
    return list(rd)


def paid_ok(r, main):
    """True when the paid row's saved report (here, or on main when this branch is behind) is the one it names and is a PASS for that commit."""
    if not (r['report'] or '').startswith(REVIEWS + '/'): return False
    f = ROOT / r['report']
    text = f.read_text(errors='replace') if f.is_file() else git('show', f'{main}:{r["report"]}', check=False)
    return bool(text) and hashlib.sha256(text.encode()).hexdigest() == r['sha256'] and not report_problem(text, r['commit'])


def report_problem(text, commit):
    verdicts = [m.group(0).rstrip() for m in re.finditer(r'(?im)^[ \t#>*_-]*verdict[ \t*_]*:.*$', text)]
    if not verdicts or any(v != 'Verdict: PASS' for v in verdicts): return 'the report needs the exact line "Verdict: PASS" and no other verdict line'
    if 'FIX FIRST' in text or any(int(n) for n in re.findall(r'(?i)REAL findings[ \t*_]*:[ \t*_]*(\d+)', text)): return 'the report also says FIX FIRST or counts REAL findings'
    if commit[:7] not in text: return f'the report does not name the commit {commit[:8]}'
    return ''


def open_debts(branch, main=MAIN):
    """Debts not yet reviewed: every one on main, and every one in this copy that belongs to another branch."""
    on_main, here = rows(main), rows()
    stored = agents.read_json(agents.paid_path(), {})
    said = on_main + [r for r in here if r not in on_main and stored.get(r['commit']) == r['sha256']]      # a hand-written "paid" row closes nothing
    paid = {r['commit'] for r in said if r['event'] == 'paid' and paid_ok(r, main)}
    debts = [r for r in on_main if r['event'] == 'debt'] + [r for r in here if r['event'] == 'debt' and r not in on_main and r['branch'] != branch]
    return [r for r in debts if r['commit'] not in paid]


def age_hours(r):
    try: t = datetime.datetime.fromisoformat(r['date'])
    except (TypeError, ValueError): return float(MAX_HOURS + 1)      # a date nobody can read is not young
    return (clock.now() - (t if t.tzinfo else t.replace(tzinfo=clock.TZ))).total_seconds() / 3600


def listing(main=MAIN):
    def count(x): return int(x) if x and re.fullmatch('[0-9]+', x) else 0      # a bad number on main is one row's fault, not a crash of every ship
    return [dict(branch=r['branch'], commit=r['commit'], lines=count(r['lines']), date=r['date'], age_hours=round(age_hours(r), 1),
                 overdue=age_hours(r) > MAX_HOURS, note=r['note']) for r in open_debts(None, main)]


def pay_command(commit):
    return f'have a fresh agent review {commit[:8]}, then  python3 scripts/review_after.py paid <report> {commit[:8]}  and ship that commit'


def overdue(main=MAIN):
    """-> '' or why no ship may go: a debt is older than 24 hours. The ship that pays that debt itself still goes (it is then no longer owed)."""
    late = [d for d in listing(main) if d['overdue']]
    if not late: return ''
    return (f'a review owed for more than {MAX_HOURS} hours stops every ship: '
            + '; '.join(f'{d["branch"]} {d["commit"][:8]} ({d["age_hours"]:.0f} h old): {pay_command(d["commit"])}' for d in late[:4]))


def counted(base, head):
    """-> (changed lines, the code files) between BASE and HEAD, record pages left out."""
    n, files, seen = 0, [], set()
    for l in (git('diff', '--numstat', '-z', '--no-renames', '--ignore-submodules=none', base, head) or '').split('\0'):      # -z: a name is never quoted
        if not l.strip(): continue
        added, gone, f = l.split('\t', 2)
        seen.add(f)
        if f == LOG:
            if not agents.appended_only(base, f, head): raise agents.Refused(f'{LOG}: a line was removed or changed')
            continue
        if agents.review_free(f, base, head): continue      # records and plain docs need no review, so they are not counted
        if added == '-': raise agents.Refused(f'{f} is a binary file: review first')
        files.append((f, int(added), int(gone))); n += int(added) + int(gone)
    if set(agents.changed(base, head)) - seen: raise agents.Refused('git did not count every changed file: nothing is judged from that')
    return n, files


def allowed(rev):
    """The files named in ALLOW at REV (main's copy): "files:", then "- <path>" lines. No list: none. Any other line refuses."""
    out = set()
    for l in (at(rev, ALLOW) or '').splitlines():
        s = l.strip()
        if not s or s.startswith('#') or s == 'files:': continue
        m = re.fullmatch(r'- ([A-Za-z0-9_./-]+)', s)
        if not m: raise agents.Refused(f'{ALLOW}: a line is not "- <path>": {s[:80]}')
        out.add(m.group(1))
    return out


def refused_file(f, start, head):
    """-> why F is review first, or ''. An ALLOW rule (design rule 5): only a file named in ALLOW that main already has; every new program,
    a new test included, waits for its review, whatever it holds."""
    if f not in allowed(start): return f'{f} is not on the short list of files that may ship before review ({ALLOW})'
    was, now = at(start, f), at(head, f)
    if was is None: return f'{f} is new: every new program is reviewed first'
    if now is None: return f'{f} is removed: review first'
    if not (agents.plain(start, f) and agents.plain(head, f)): return f'{f} is, or was, a symlink or a submodule entry: review first'
    if SENDS.search(was) or SENDS.search(now): return f'{f} holds code that can spend or send something out'
    return ''


def problem(branch, base=MAIN, head='HEAD'):
    """-> '' when this branch may ship before its review, else why not."""
    start = git('merge-base', base, head).strip()
    n, files = counted(start, head)
    why = []
    if n > MAX_LINES: why.append(f'{n} changed lines, over the limit of {MAX_LINES}')
    forged = agents.bad_debt_row(start, head)
    if forged: why.append(forged)
    why += [w for w in (refused_file(f, start, head) for f, _a, _g in files) if w]
    debts = open_debts(branch, base)
    if debts: why.append('an earlier review-after ship is still unreviewed: ' + ', '.join(f'{r["branch"]} {r["commit"][:8]}' for r in debts[:4])
                         + ' (have it reviewed, then  python3 scripts/review_after.py paid <report> <commit>)')
    return '; '.join(why[:6])


def write(all_rows):
    with open(ROOT / LOG, 'w', newline='') as fh:
        w = csv.DictWriter(fh, COLS, lineterminator='\n'); w.writeheader(); w.writerows(all_rows)


def today():
    return clock.now().isoformat(timespec='minutes')


def record(branch, commit, note, base=MAIN):
    """One debt row for COMMIT. A row of this same branch that never reached main is replaced: the review is of what ships."""
    on_main = rows(base)
    n, files = counted(git('merge-base', base, commit).strip(), commit)
    if not files: return      # records and payments only: nothing is owed (a change of mode alone counts 0 lines and IS owed)
    keep = [r for r in rows() if not (r['event'] == 'debt' and r['branch'] == branch and r not in on_main)]
    keep.append(dict(date=today(), branch=branch, commit=commit, lines=str(n), event='debt', report='', sha256='', note=' '.join(note.split())))
    write(keep)


def paid(report, commit):
    full = (git('rev-parse', '-q', '--verify', commit + '^{commit}', check=False) or '').strip()
    have = [r for r in rows() + rows(MAIN) if r['event'] == 'debt' and full and r['commit'] == full]
    if not have: raise agents.Refused(f'no review debt is recorded for {commit} (python3 scripts/review_after.py status)')
    if any(r['event'] == 'paid' and r['commit'] == full and paid_ok(r, MAIN) for r in rows(MAIN)): raise agents.Refused(f'the debt of {full[:8]} is already paid on main: nothing was written')
    agents.not_your_own(os.environ.get('AGENT_ID', ''))      # the same rule as  agents.py reviewed
    src = pathlib.Path(report)
    if not src.is_file(): raise agents.Refused(f'no such report: {report}')
    why = report_problem(src.read_text(errors='replace'), full)
    if why: raise agents.Refused(why)
    dest = ROOT / REVIEWS / src.name
    if dest.exists() and dest.read_bytes() != src.read_bytes(): raise agents.Refused(f'{REVIEWS}/{src.name} already holds another report: give this one its own name')
    dest.parent.mkdir(parents=True, exist_ok=True); dest.write_bytes(src.read_bytes())
    kept = rows()
    kept += [r for r in have[:1] if r not in kept]
    write(kept + [dict(date=today(), branch=have[0]['branch'], commit=full, lines=have[0]['lines'], event='paid', report=f'{REVIEWS}/{src.name}', sha256=agents.sha256(str(dest)), note='')])
    with agents.registry(write=False):
        stored = agents.read_json(agents.paid_path(), {}); stored[full] = agents.sha256(str(dest)); agents.write_json(agents.paid_path(), stored)
    print(f'review debt of {full[:8]} paid: commit {LOG} and {REVIEWS}/{src.name}')


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('cmd', choices=['check', 'record', 'status', 'open', 'overdue', 'paid']); ap.add_argument('args', nargs='*')
    ap.add_argument('--base', default=MAIN); ap.add_argument('--branch'); ap.add_argument('--json', action='store_true')
    a = ap.parse_args(argv)
    try:
        branch = a.branch or git('branch', '--show-current').strip()
        if a.cmd == 'check':
            why = problem(branch, a.base)
            print(f'review-after: REFUSED: {why}' if why else 'review-after: allowed'); return 1 if why else 0
        if a.cmd == 'overdue':
            why = overdue(a.base)
            print(f'review-after: REFUSED: {why}' if why else 'review-after: nothing overdue')
            return 1 if why else 0
        if a.cmd == 'record':
            if len(a.args) != 2 or len(a.args[1].split()) < 5: raise agents.Refused('record COMMIT "<what you checked yourself, at least five words>"')
            record(branch, a.args[0], a.args[1], a.base)
        elif a.cmd == 'paid':
            if len(a.args) != 2: raise agents.Refused('paid REPORT COMMIT')
            paid(*a.args)
        else:
            d = listing(a.base)
            if a.json: print(json.dumps(d)); return 0
            print('\n'.join(f'UNREVIEWED {"OVERDUE " if r["overdue"] else ""}{r["age_hours"]:.0f} h old: {r["branch"]} {r["commit"][:8]} ({r["lines"]} lines): {r["note"]}' for r in d) or 'no review is owed')
    except agents.Refused as e:
        print(f'review-after: REFUSED: {e}', file=sys.stderr); return 1
    return 0


if __name__ == '__main__':
    sys.exit(main())
