#!/usr/bin/env python3
"""Ship first, review after, for small low-risk changes (Albert, 23 Dec 2026 20:28 ET: "Yes, review after (Recommended)").

  bash scripts/ship.sh "<title>" --review-after "<what you checked yourself>"     the only way to ship one
  python3 scripts/review_after.py check [--base REF]                             may this branch ship that way? (writes nothing)
  python3 scripts/review_after.py status                                         what is still waiting for its review
  python3 scripts/review_after.py paid REPORT COMMIT                             the fresh review of COMMIT, done after the merge; then commit and ship

Allowed only when: at most 60 changed lines outside record pages; no file of money, render, voice, publish or upload code, and none of the checks
themselves (lists below); no line removed from a test; and no earlier review-after ship still unreviewed. A debt is paid by a report that names the
commit and has the exact line "Verdict: PASS". Findings are fixed forward; the debt stays open until a report says PASS.
The record is ops/review_debt.csv (append-only)."""
import argparse, csv, fnmatch, hashlib, io, pathlib, re, subprocess, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'scripts'))
import agents

LOG, REVIEWS = 'ops/review_debt.csv', 'docs/reviews'
COLS = ['date', 'branch', 'commit', 'lines', 'event', 'report', 'sha256', 'note']
MAX_LINES = 60
# Review FIRST, always. A pattern's * also crosses "/".
REVIEW_FIRST = {
    'money, paid jobs, render, voice, pictures or publishing code': (
        'pipeline/paidjob.py', 'pipeline/spend_guard.py', 'pipeline/qa/spend.py', 'pipeline/cloud_checks.py', 'pipeline/cloudjobs/*', 'pipeline/render/*',
        'pipeline/imagery/*', 'pipeline/voice/*', 'pipeline/tts/*', 'pipeline/thumbnail/*', 'pipeline/publish/*', 'pipeline/cf_image.py',
        'pipeline/kie_client.py', 'pipeline/hf_*', 'scripts/deliver.py', 'scripts/export_video.py', 'scripts/media_prune.py', 'scripts/sync_voice.sh',
        'scripts/tooling_spend.py'),
    'approvals, brakes, decisions or rules': (
        'scripts/approve.py', 'scripts/engine.py', 'ops/*', 'memory/APPROVALS.md', 'content/*/status.md', 'channel/*', '*.schema.json'),
    'the checks that judge a change': (
        '.githooks/*', '.github/*', '.claude/*', '.agent-team.yaml', '.gitattributes', 'requirements*.txt', 'scripts/ship.sh', 'scripts/ship_state.jq',
        'scripts/ship_train.sh', 'scripts/merge_main.*', 'scripts/review_after.py', 'scripts/review.py', 'scripts/agents.py', 'scripts/fix_rounds.py',
        'scripts/failfirst.py', 'scripts/evidence_lint.py', 'scripts/ids.py', 'scripts/ci_shards.py', 'scripts/repo_ci.sh', 'scripts/fingerprint.sh',
        'scripts/session.sh', 'scripts/handoff_check.py', 'scripts/tempcap.py', 'tests/check_repo.py', 'tests/tree_guard.py', 'tests/*.txt'),
}
# Whatever its path: code that can spend or send something out (read in the whole file, before and after the change).
SENDS = re.compile(r'upload_file|upload_folder|upload_large_folder|\bHfApi\b|run_job|run_uv_job|create_commit|\bpaidjob\b|videos\(\)|thumbnails\(\)'
                   r'|requests\.(post|put|patch|delete)\b|\burlopen\(|netlify|kie\.ai|\bcurl\b[^\n]*(-X ?(POST|PUT|PATCH|DELETE)|--data|-d |-F )|\bgit push\b')


def git(*a, check=True):
    r = subprocess.run(['git', *a], cwd=ROOT, capture_output=True, text=True)
    if r.returncode and check: raise agents.Refused(f'git {" ".join(a[:3])} failed: {r.stderr.strip()[:200]}')
    return r.stdout if not r.returncode else None


def rows(rev=None):
    """The debt log at REV (None = this folder)."""
    if rev is None: t = (ROOT / LOG).read_text() if (ROOT / LOG).exists() else ''
    else: t = git('show', f'{rev}:{LOG}', check=False) or ''
    if not t.strip(): return []
    rd = csv.DictReader(io.StringIO(t))
    if rd.fieldnames != COLS: raise agents.Refused(f'{LOG} has the wrong header ({rd.fieldnames})')
    return list(rd)


def paid_ok(r, main):
    """True when the paid row's saved report (here, or on main when this branch is behind) is the one it names and is a PASS for that commit."""
    if not r['report'].startswith(REVIEWS + '/'): return False
    f = ROOT / r['report']
    text = f.read_text(errors='replace') if f.is_file() else git('show', f'{main}:{r["report"]}', check=False)
    return bool(text) and hashlib.sha256(text.encode()).hexdigest() == r['sha256'] and not report_problem(text, r['commit'])


def report_problem(text, commit):
    verdicts = [m.group(0).rstrip() for m in re.finditer(r'(?im)^[ \t#>*_-]*verdict[ \t*_]*:.*$', text)]
    if not verdicts or any(v != 'Verdict: PASS' for v in verdicts): return 'the report needs the exact line "Verdict: PASS" and no other verdict line'
    if 'FIX FIRST' in text or any(int(n) for n in re.findall(r'(?i)REAL findings[ \t*_]*:[ \t*_]*(\d+)', text)): return 'the report also says FIX FIRST or counts REAL findings'
    if commit[:7] not in text: return f'the report does not name the commit {commit[:8]}'
    return ''


def open_debts(branch, main='origin/main'):
    """Debts not yet reviewed: every one on main, and every one in this copy that belongs to another branch."""
    on_main, here = rows(main), rows()
    paid = {r['commit'] for r in on_main + here if r['event'] == 'paid' and paid_ok(r, main)}
    debts = [r for r in on_main if r['event'] == 'debt'] + [r for r in here if r['event'] == 'debt' and r not in on_main and r['branch'] != branch]
    return [r for r in debts if r['commit'] not in paid]


def counted(base, head):
    """-> (changed lines, the code files) between BASE and HEAD, record pages left out."""
    n, files = 0, []
    for l in (git('diff', '--numstat', '--no-renames', base, head) or '').splitlines():
        added, gone, f = l.split('\t', 2)
        if agents.is_record(f) or f == LOG: continue
        if added == '-': raise agents.Refused(f'{f} is a binary file: review first')
        files.append((f, int(added), int(gone))); n += int(added) + int(gone)
    return n, files


def problem(branch, base='origin/main', head='HEAD'):
    """-> '' when this branch may ship before its review, else why not."""
    start = git('merge-base', base, head).strip()
    n, files = counted(start, head)
    why = []
    if n > MAX_LINES: why.append(f'{n} changed lines, over the limit of {MAX_LINES}')
    for f, _added, gone in files:
        hit = next((k for k, pats in REVIEW_FIRST.items() if any(fnmatch.fnmatch(f, p) for p in pats)), None)
        if hit: why.append(f'{f} is {hit}'); continue
        if f.startswith('tests/'):
            if gone: why.append(f'{f}: lines were removed from a test')
            continue
        if f.endswith(('.py', '.sh', '.js', '.jq')) or '.' not in f.rsplit('/', 1)[-1]:
            for rev in (start, head):
                if SENDS.search(git('show', f'{rev}:{f}', check=False) or ''): why.append(f'{f} holds code that can spend or send something out'); break
    debts = open_debts(branch, base)
    if debts: why.append('an earlier review-after ship is still unreviewed: ' + ', '.join(f'{r["branch"]} {r["commit"][:8]}' for r in debts[:4])
                         + ' (have it reviewed, then  python3 scripts/review_after.py paid <report> <commit>)')
    return '; '.join(why[:6])


def write(all_rows):
    with open(ROOT / LOG, 'w', newline='') as fh:
        w = csv.DictWriter(fh, COLS, lineterminator='\n'); w.writeheader(); w.writerows(all_rows)


def today():
    import clock
    return clock.today().isoformat()


def record(branch, commit, note, base='origin/main'):
    """One debt row for COMMIT. A row of this same branch that never reached main is replaced: the review is of what ships."""
    on_main = rows(base)
    keep = [r for r in rows() if not (r['event'] == 'debt' and r['branch'] == branch and r not in on_main)]
    n, _ = counted(git('merge-base', base, commit).strip(), commit)
    keep.append(dict(date=today(), branch=branch, commit=commit, lines=str(n), event='debt', report='', sha256='', note=' '.join(note.split())))
    write(keep)


def paid(report, commit):
    full = (git('rev-parse', '-q', '--verify', commit + '^{commit}', check=False) or '').strip()
    have = [r for r in rows() + rows('origin/main') if r['event'] == 'debt' and full and r['commit'] == full]
    if not have: raise agents.Refused(f'no review debt is recorded for {commit} (python3 scripts/review_after.py status)')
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
    print(f'review debt of {full[:8]} paid: commit {LOG} and {REVIEWS}/{src.name}')


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('cmd', choices=['check', 'record', 'status', 'paid']); ap.add_argument('args', nargs='*')
    ap.add_argument('--base', default='origin/main'); ap.add_argument('--branch')
    a = ap.parse_args(argv)
    try:
        branch = a.branch or git('branch', '--show-current').strip()
        if a.cmd == 'check':
            why = problem(branch, a.base)
            print(f'review-after: REFUSED: {why}' if why else 'review-after: allowed'); return 1 if why else 0
        if a.cmd == 'record':
            if len(a.args) != 2 or len(a.args[1].split()) < 5: raise agents.Refused('record COMMIT "<what you checked yourself, at least five words>"')
            record(branch, a.args[0], a.args[1], a.base)
        elif a.cmd == 'paid':
            if len(a.args) != 2: raise agents.Refused('paid REPORT COMMIT')
            paid(*a.args)
        else:
            d = open_debts(None, a.base)
            print('\n'.join(f'UNREVIEWED {r["date"]} {r["branch"]} {r["commit"][:8]} ({r["lines"]} lines): {r["note"]}' for r in d) or 'no review is owed')
    except agents.Refused as e:
        print(f'review-after: REFUSED: {e}', file=sys.stderr); return 1
    return 0


if __name__ == '__main__':
    sys.exit(main())
