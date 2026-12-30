#!/usr/bin/env python3
"""after_voice.py: everything between the joined voice and the film of a scene video, in one command (Albert, 29 Dec 2026: speed up production).

  bash scripts/after_voice.sh content/<folder> [--commit REF] [--wait S]

1. The free gates, here, in seconds: SCENE-PLAN (scene_check), SCENE-FACTS, SCENE-VOICE, NUMBERS. A FAIL or a check that could not run stops it: nothing is bought.
2. The cloud listen job and the cloud pictures job, TOGETHER, both by pipeline/cloud_checks.py (its budgets, run records and adoption: run this again after a kill and it
   reads the jobs that are out, it buys nothing twice). It never passes --again or --accept-lost.
3. One table and the next command. Exit: 0 everything passed, 1 a FAIL, 2 something was NOT RUN, 3 a job is still running (run the same command again).

The film must be committed and pushed. Keep the same commit until the film is made, or name it with --commit: a newer commit is a new pair of jobs.
It never films, uploads, ticks a box or raises a cap."""
import argparse, contextlib, io, json, os, pathlib, re, subprocess, sys, time

ROOT = pathlib.Path(__file__).resolve().parents[1]
for _d in ('scripts', 'pipeline', 'pipeline/qa'): sys.path.insert(0, str(ROOT / _d))

GATES = ('SCENE-PLAN', 'SCENE-FACTS', 'SCENE-VOICE', 'NUMBERS')
JOBS = (('LISTEN', 'listen'), ('PICTURES', 'pictures'))
CHILD_WAIT = 480      # one cloud_checks call polls this long, then it is called again (it adopts)
TOTAL_WAIT = 4500      # both jobs may take their 3600 s timeout and a while to be scheduled
BEAT = 45      # [s] a line at least every minute
POLL = 3


def listed(video):
    """the media files the video's manifest names: on the hub, so not being on this disk is no fault of the plan"""
    try: return {f['path'] for f in json.loads((video / 'visuals/media_manifest.json').read_text())['files']}
    except (OSError, ValueError, KeyError, TypeError): return set()


def row(name, fails, note='', state=None):
    fails = [str(x).replace('\n', ' ') for x in fails]
    return (name, state or ('FAIL' if fails else 'PASS'), note or (fails[0] if fails else ''), fails)


def plan_row(v):
    import scene_check, scene_plan
    found = scene_check.check_plan(scene_plan.scenes(v), v); have = listed(v); fails, away = [], 0
    for f in found:
        m = re.search(r'picture file is missing \(([^)]+)\)', f)
        if m and m[1] in have: away += 1
        else: fails.append(f)
    return row('SCENE-PLAN', fails, '' if fails or not away else f'{away} picture(s) are not on this disk: their files are judged when the film is built')


def facts_rows(v):
    import scene_facts
    got = []; scene_facts.check(v, lambda level, text: got.append((level, text)))
    out = []
    for name, labels in (('SCENE-FACTS', ('SCENE-VALUES', 'SCENE-FACTS')), ('SCENE-VOICE', ('SCENE-VOICE',))):
        mine = [(l, t) for l, t in got if t.startswith(labels)]; fails = [t for l, t in mine if l == 'FAIL']
        unmeasured = any('could not run' in t or 'not measured' in t for _, t in mine)
        warns = sum(l == 'WARN' for l, _ in mine)
        out.append(row(name, fails, '' if fails else 'it could not be measured: ' + mine[0][1][:120] if unmeasured else f'{warns} WARN' if warns else '', 'NOT RUN' if unmeasured and not fails else None))
    return out


def numbers_row(v):
    import contract_check as cc
    spoken, _, raw = cc.read_script(v / 'script.md')
    if not spoken: return row('NUMBERS', ['script.md has no spoken paragraphs'])
    got = []; add = lambda level, text: got.append((level, text))
    cc.check_scene_pictures(v, spoken, raw, add); cc.check_hook_numbers(v, raw, add)
    mine = [(l, t) for l, t in got if t.startswith('NUMBERS')]
    if not mine: return row('NUMBERS', [], 'the check gave no line: ' + (got[0][1][:120] if got else 'nothing was read'), 'NOT RUN')
    return row('NUMBERS', [t for l, t in mine if l == 'FAIL'])


def free_gates(video):
    """-> [(name, PASS | FAIL | NOT RUN, note, [what failed])] in the order of GATES. A gate that raises is NOT RUN, never a pass."""
    v = pathlib.Path(video).resolve(); out = {}
    for names, fn in ((('SCENE-PLAN',), lambda: [plan_row(v)]), (('SCENE-FACTS', 'SCENE-VOICE'), lambda: facts_rows(v)), (('NUMBERS',), lambda: [numbers_row(v)])):
        try:
            with contextlib.redirect_stdout(io.StringIO()): rows = fn()
        except (Exception, SystemExit) as e: rows = [row(n, [], f'it could not run ({type(e).__name__}: {str(e)[:150]})', 'NOT RUN') for n in names]
        out.update({r[0]: r for r in rows})
    return [out[n] for n in GATES]


def not_committed(sha, rel):
    """files of the film that differ from the commit the jobs clone (audits/ and status.md are records: the jobs judge neither)"""
    def git(*a): return subprocess.run(['git', *a], cwd=ROOT, capture_output=True, text=True, check=True).stdout.split('\n')
    names = git('diff', '--name-only', sha, '--', rel) + git('ls-files', '--others', '--exclude-standard', '--', rel)
    return sorted({n for n in names if n and not n.startswith(f'{rel}/audits/') and n != f'{rel}/status.md'})


def own_state(mode, name, text):
    """the state cloud_checks printed for THIS job's slot ('' when it printed none). Its exit code speaks for the whole commit: a red of the other job makes it 1."""
    got = re.findall(rf'(?m)^  {mode}-{re.escape(name)}: ([A-Z]+)', text)
    return got[-1] if got else ''


def placed(mode, name, sha):
    """-> None when what this job owes is really on this disk for commit sha, else what is missing. Asked of the files themselves: cloud_checks lowers only an exit of 0 for it."""
    v = ROOT / 'content' / name
    if mode == 'pictures':
        import packs
        pack = ROOT / 'WORK' / f'pictures_cloud_{name}_{sha[:8]}'
        try: commit = json.loads((pack / 'cloud_pack.json').read_text())['commit']
        except (OSError, ValueError, KeyError, TypeError): return 'no pictures pack of this commit was placed'
        if commit != sha or not (pack / 'timings.txt').is_file(): return 'no finished pictures pack of this commit was placed'
        why = packs.stale(pack, v)
        return f'the gates will not read the pack: {why}' if why else None
    import listen_all
    mine = [f.read_text() for f in sorted((v / 'audits').glob('*_listen_cloud.md'))]
    mine = [t for t in mine if f'commit {sha[:12]},' in t.split('\n', 1)[0]]
    if not mine: return 'no sound report of this commit is in audits/'
    missing = []
    for check in listen_all.NAMES:
        m = re.search(rf'(?m)^- {check}: DONE \([^)]*\): voice/(\S+) sha256 (\S+): (\S+?\.md): ', mine[-1])
        report = v / 'audits' / m[3] if m else None
        if not (m and listen_all.recorded(v, m[1])[1] == m[2] and report.is_file() and m[2] in report.read_text()): missing.append(check)
    return f"sound report(s) not placed: {', '.join(missing)}" if missing else None


def result_of(mode, name, rc, text, sha=''):
    """-> (PASS | FAIL | NOT RUN | RUNNING, note) from a finished cloud_checks call, by this job's own slot and its own files"""
    state = own_state(mode, name, text)
    if state == 'RUNNING' or rc == 3: return 'RUNNING', 'still running'
    if state == 'RED' or (rc == 1 and re.search(rf'(?m)^  RED {mode}-{re.escape(name)}:', text)): return 'FAIL', 'see the RED lines above'
    if state == 'GREEN' and rc in (0, 1, 2):
        missing = placed(mode, name, sha)
        if not missing: return 'PASS', ''
        return 'NOT RUN', missing[:220]
    why = [l.strip() for l in text.splitlines() if re.search(r'REFUSED|not bought|NOT placed|next:|no verdict', l)]
    return 'NOT RUN', (why[-1] if why else f'cloud_checks exit {rc}: see the lines above')[:220]


def cloud_jobs(rel, sha, total):
    """both cloud_checks commands side by side -> {row name: (state, note, still out)}. Each prints into a file of its own, so a kill of this process cuts no launch in half."""
    logs = ROOT / 'WORK/after_voice'; logs.mkdir(parents=True, exist_ok=True); name = pathlib.PurePosixPath(rel).name
    t0 = time.time(); end = t0 + total; live, out = {}, {}
    def start(label, mode):
        f = logs / f'{sha[:12]}_{mode}_{os.getpid()}.log'; h = open(f, 'w')
        p = subprocess.Popen([sys.executable, '-u', str(ROOT / 'pipeline/cloud_checks.py'), mode, rel, '--commit', sha, '--wait', str(max(0, min(CHILD_WAIT, int(end - time.time()))))],
                             cwd=ROOT, stdout=h, stderr=subprocess.STDOUT, start_new_session=True)
        h.close(); live[label] = dict(mode=mode, p=p, f=f, read=0)
    def show(label, j):
        text = j['f'].read_text(errors='replace'); new = text[j['read']:]; new = new[:new.rfind('\n') + 1]
        for l in new.splitlines(): print(f"[{j['mode']}] {l}", flush=True)
        j['read'] += len(new); return text
    for label, mode in JOBS: start(label, mode)
    beat = 0.0
    while live:
        for label, j in list(live.items()):
            rc = j['p'].poll(); text = show(label, j)
            if rc is None: continue
            del live[label]
            state, note = result_of(j['mode'], name, rc, text, sha)
            if state == 'RUNNING' and time.time() < end: start(label, j['mode']); continue
            out[label] = ('NOT RUN', note, True) if state == 'RUNNING' else (state, note, False)      # (row, note, still out)
        if live and time.time() - beat >= BEAT:
            beat = time.time()
            print(f"after_voice: {(time.time() - t0) / 60:.0f} min; still out: {', '.join(j['mode'] for j in live.values())}" + ''.join(f"; {l.lower()} {s[0]}" for l, s in out.items()), flush=True)
        if live: time.sleep(POLL)
    return out


def table(rows, nxt):
    print('\nAFTER VOICE')
    for name, state, note in rows: print(f'{name:12}{state:9}{note[:200]}')
    print(f'NEXT: {nxt}')


def main(argv):
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument('folder'); a.add_argument('--commit', default='HEAD'); a.add_argument('--wait', type=int, default=TOTAL_WAIT)
    o = a.parse_args(argv)
    v = pathlib.Path(o.folder).resolve(); rel = f'content/{v.name}'
    again = f'bash scripts/after_voice.sh {rel}' + (f' --commit {o.commit}' if o.commit != 'HEAD' else '')
    if v != ROOT / rel or not (v / 'visuals/SCENES.yaml').is_file():
        print(f'after_voice: {o.folder} is not a scene film of this repo (content/<folder> with visuals/SCENES.yaml); nothing was run'); return 2
    import cloud_checks
    try:
        sha, _, _ = cloud_checks.pushed_commit(o.commit)
        dirty = not_committed(sha, rel)
    except (cloud_checks.NoVerdict, subprocess.CalledProcessError) as e: print(f'after_voice: {e} Commit and push, then: {again}'); return 2
    if dirty: print(f"after_voice: {len(dirty)} file(s) differ from commit {sha[:12]}, so the jobs would judge another film: {', '.join(dirty[:6])}. Commit and push them, then: {again}"); return 2
    same = f'bash scripts/after_voice.sh {rel} --commit {sha}'      # the SAME jobs: without --commit a newer commit (even of records only) buys new ones. `again`: after a fix, a new commit
    print(f'after_voice: {rel} at commit {sha[:12]}: the free gates first', flush=True)
    gates = free_gates(v); rows = [r[:3] for r in gates]
    for name, state, note, fails in gates:
        print(f'{name}: {state}' + (f': {note}' if note else ''), flush=True)
        for f in fails[:8]: print(f'  FAIL {f[:250]}')
        if len(fails) > 8: print(f'  and {len(fails) - 8} more')
    bad = [r for r in gates if r[1] != 'PASS']
    if bad:
        table(rows + [(label, 'NOT RUN', 'not bought: a free gate did not pass') for label, _ in JOBS], f"fix {', '.join(r[0] for r in bad)} (above), commit, push, then: {again}" if any(r[1] == 'FAIL' for r in bad) else f'fix why the check could not run, then: {same}')
        return 1 if any(r[1] == 'FAIL' for r in bad) else 2
    print('after_voice: the free gates passed; the cloud listen and pictures jobs start together', flush=True)
    got = cloud_jobs(rel, sha, o.wait)
    rows += [(label, got[label][0], got[label][1]) for label, _ in JOBS]
    states = [got[label] for label, _ in JOBS]
    if any(s[0] == 'FAIL' for s in states):
        code, nxt = 1, f'fix what the RED lines name, commit, push, then: {again}'
        if any(s[2] for s in states): nxt = f'first read the job that is still out: {same} ; then {nxt}'
    elif any(s[2] for s in states): code, nxt = 3, f'run this again (it reads the jobs that are out): {same}'
    elif any(s[0] != 'PASS' for s in states):
        code, nxt = 2, f"run this again: {same}. If a job ended with no verdict, fix its cause and then: " + '; '.join(
            f'python3 pipeline/cloud_checks.py {mode} {rel} --commit {sha} --again' for label, mode in JOBS if got[label][0] != 'PASS')
    else:
        code, nxt = 0, f'bash scripts/render_fg.sh {rel} WORK/{v.name}'
        print(f'Read the sound reports in {rel}/audits/ and the pictures pack before filming; render_video runs its own gate first (reviews, listen-back).')
    table(rows, nxt)
    return code


if __name__ == '__main__': sys.exit(main(sys.argv[1:]))
