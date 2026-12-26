#!/usr/bin/env python3
"""cloud_gate.py: ONE verdict for one PUSHED commit before it goes to review, from Hugging Face machines side by side (docs/CLOUD_GATE.md; design: docs/redesign/cloud-gate.md).

  python3 pipeline/cloud_gate.py <commit>   [--wait S: poll up to S seconds, default 480]   [--again]   [--accept-lost TAG "why" ...]

  a  the full test suite, split over machines        the same slots and engine as `cloud_checks.py suite`
  d  every test file the diff adds or changes, run 10 times     a run that fails some of the time is FLAKY, a run past 300 s is SLOW: both fail, with the times
  b  the guard-removal table: not built in this change (change request 173)
  c  forced failures of outside calls, e  fresh clone, f  static rules: not built

Exit: 0 PASS, 1 FAIL (a red, for good), 2 NO VERDICT, 3 RUNNING (run the SAME command again: it polls, nothing is bought twice).
The first run of a commit writes its commit record (in the git folder, ys_gate_runs/<commit>.json): the slots (check name, key, job, the steps it must report), which never change,
and the commit's reds, which only grow. --again buys another job of a BROKEN slot. A commit that cannot be read in full is never PASS and nothing is bought for it: the next step
is a new commit. Run it from a work copy whose gate program files are committed: it refuses otherwise."""
import argparse, contextlib, hashlib, json, os, re, statistics, sys, types

import cloud_checks as cc, paidjob

REPEAT = 10            # part d: runs of each added or changed test file
SLOW_S = 300           # part d: a single run longer than this, on the job's machine (2 to 3 times slower than GitHub's), is SLOW
SUITE_JOBS = 10        # part a: CI's other steps in 1 job, the tests in 9. From 9 on the slowest job is the slowest single test file (814 s; 7 shards: 989 s); billing is by the minute
MAX_GROUPS = 16        # machines part d may use
NOT_REPEATED = ('tests/test_cloud_states.py',)      # part d: one run takes 991 s on the job's machine, ten fit no job. The suite (part a) runs it; part d names it NOT COVERED
NOT_BUILT = (('b', 'not built in this change (guard table: change request 173)'), ('c', 'not built: forced failures of outside calls'), ('e', 'not built: fresh clone'), ('f', 'not built: static rules'))
PARTS = (('a', 'full test suite'), ('d', 'new or changed test files'))      # part b later adds slots with its own label, and nothing else
FLAVOR = 'cpu-upgrade'      # the machine of every job of the gate
# the files a job's key is made from: with an edit of one of them not committed, every job would be keyed anew and paid for a second time (25 Dec 2026: 16 jobs)
PROGRAM = ('pipeline/cloud_gate.py', 'pipeline/cloud_checks.py', 'pipeline/cloudjobs/run_check.py', 'pipeline/paidjob.py')
RECORD = ('commit', 'base', 'files', 'source', 'source_sha256', 'times', 'slots', 'reds')


def git_out(*a):
    r = cc.git(*a)
    if r.returncode: raise cc.NoVerdict(f'git {" ".join(a)[:80]} failed: {r.stderr[-200:]} This run launched nothing.')
    return r.stdout


# ---------- what the commit changes ----------
def base_of(sha):
    """the commit the diff is taken against: where the commit left origin's main (asked of origin itself); for a commit already on main, its first parent"""
    tip = git_out('ls-remote', 'origin', 'refs/heads/main').split('\t')[0]
    if not tip: raise cc.NoVerdict('origin has no branch main to compare the commit with. This run launched nothing.')
    git_out('fetch', '-q', '--no-tags', 'origin', 'refs/heads/main')      # a no-op when the clone has it already
    base = git_out('merge-base', tip, sha).strip()
    return git_out('rev-parse', '--verify', sha + '~1').strip() if base == sha else base


def diff_files(base, sha):
    return [f for f in git_out('diff', '--name-only', '--no-renames', '--diff-filter=d', '-z', base, sha).split('\0') if f]      # every kind but a deletion; --no-renames: a rename is an added file, whatever diff.renames says


def unrepeated(files):
    """changed test files part d does not run: shell tests, test_*.py anywhere else under tests/, and NOT_REPEATED"""
    return [f for f in files if f.startswith('tests/') and (f in NOT_REPEATED or f.endswith('.sh') or (re.search(r'/test_[^/]*\.py$', f) and not re.fullmatch(r'tests/test_\w+\.py', f)))]


def repeated(files): return [f for f in files if re.fullmatch(r'tests/test_\w+\.py', f) and f not in unrepeated(files)]


def slots_of(sha, source, files):
    """every job the commit's verdict rests on, fixed once"""
    out = cc.shard_slots(sha, source, SUITE_JOBS, label='a', flavor=FLAVOR)
    tests = repeated(files); n = min(MAX_GROUPS, len(tests))
    for k in range(n):
        mine = tests[k::n]; spec = dict(files=mine, times=REPEAT, limit=SLOW_S, user='runner', setup=cc.ci_plan(sha)[0])
        out.append(cc.make_slot(sha, source, f'repeat-{k + 1}of{n}', 'repeat', spec, spec, [f'{f} #{i}' for f in mine for i in range(1, REPEAT + 1)], label='d', flavor=FLAVOR))
    return out


# ---------- the commit record ----------
def record_of(sha):
    return (cc.ROOT / git_out('rev-parse', '--git-common-dir').strip()).resolve() / 'ys_gate_runs' / f'{sha}.json'      # shared by every worktree, as the paid-job records are


def read_record(sha):
    """-> (record, is it of the old format: no slots, only what failed)"""
    f = record_of(sha)
    try:
        r = json.loads(f.read_text())
        if r['commit'] == sha and 'slots' not in r and isinstance(r['failed'], dict): return r, True
        whole = r['commit'] == sha and all(k in r for k in RECORD) and hashlib.sha256(r['source'].encode()).hexdigest() == r['source_sha256']
    except (OSError, ValueError, KeyError, TypeError, AttributeError): whole = False
    if not whole: raise cc.NoVerdict(f'REFUSED: the commit record {f} is damaged. Look at the Hugging Face jobs, then delete the file (the next run reads the commit anew).')
    return r, False


def plan_of(api, sha):
    """-> (record, is it old, why the commit cannot be read in full or None, the hub's jobs of this commit that are no slot of the plan). A new record is written only after the
    hub was asked for this commit's jobs and every one listed is a slot's; under another name and then linked into place: never half a file, and of two first runs one wins."""
    source = cc.job_source()      # read BEFORE the check below: what is read here is what is committed
    edited = git_out('status', '--porcelain', '--', *PROGRAM)
    if edited: raise cc.NoVerdict('REFUSED: the gate\'s own program has edits that are not committed, so its jobs would be launched and paid a second time:\n' + edited + 'Commit or put them back, then run this again. This run launched nothing.')
    f = record_of(sha)
    if not f.exists():
        base = base_of(sha); files = diff_files(base, sha)
        plan = dict(commit=sha, base=base, files=files, source=source, source_sha256=hashlib.sha256(source.encode()).hexdigest(), times=REPEAT, slots=slots_of(sha, source, files), reds={})
        try: listed = list(api.list_jobs(labels={'ys_gate': sha}))
        except Exception as e: return plan, False, f'the hub could not be asked whether this commit has jobs already ({cc.why_of(e)}): nothing is bought; run the same command again', []
        keys = {s['key'] for s in plan['slots']}
        foreign = [j for j in listed if (j.labels or {}).get('ys_key') not in keys]
        if foreign: return plan, False, f'the hub has {len(foreign)} job(s) of this commit that are not of this plan (main moved, or the job program changed): it cannot be read in full, nothing is bought; the next step is a new commit', foreign
        f.parent.mkdir(parents=True, exist_ok=True); tmp = f.with_name(f'.{f.name}.{os.getpid()}.tmp'); tmp.write_text(json.dumps(plan))
        with contextlib.suppress(FileExistsError): os.link(tmp, f)
        tmp.unlink()
    plan, old = read_record(sha)
    if old: return plan, True, 'its record is of an older gate, which fixed no slots: nothing is bought; the next step is a new commit', []
    if plan['source'] != source: print(f"note: the jobs of this commit use the job program of its first run (sha256 {plan['source_sha256'][:12]}), not the one here.")
    return plan, False, None, []


def foreign_slots(jobs):
    """the other jobs of the commit, so that their reds are read: no steps are expected of them, so none is ever green, and nothing is bought for them"""
    keys = sorted({(j.labels or {}).get('ys_key') or j.id for j in jobs})
    return [dict(check=f'other-{k}', mode='shard', key=k, steps=None, label='a', video=cc.REPO_VIDEO, flavor=FLAVOR, timeout=cc.TIMEOUT['shard']) for k in keys]


def keep_red(sha, reds, check, found):
    """a red run is a red run: in memory at once, then into the commit record, and no later run takes it away"""
    cc.add_reds(reds.setdefault(check, []), found)
    with paidjob.locked():
        if not record_of(sha).exists(): return
        r, old = read_record(sha)
        if old: return
        cc.add_reds(r['reds'].setdefault(check, []), found); paidjob.atomic(record_of(sha), json.dumps(r))


def overlay(seen, reds):
    """a red in the commit record stands for its slot, whatever its jobs say now"""
    for check, x in seen.items():
        if reds.get(check): x.state = 'RED'


def old_reds(record):
    return [v if isinstance(v, str) else v[1] for found in record['failed'].values() for v in found.values()]


# ---------- part d's words (the verdict is the slot's) ----------
def judge_repeat(f, steps, times_wanted=REPEAT):
    """the runs of one test file -> (word, line): SLOW, FLAKY, FAILS, NO VERDICT or ok. A run cut by the end of its job, or one that was killed, is no run."""
    mine = [s for s in steps if s['name'].rpartition(' #')[0] == f and not s.get('cut') and not s.get('none')]; secs = [s['seconds'] for s in mine]
    times = f'{len(mine)} runs, {min(secs):.0f} / {statistics.median(secs):.0f} / {max(secs):.0f} s (fastest / median / slowest)' if mine else 'no run'
    red = sum(not s['ok'] for s in mine)
    end = 'SLOW' if any(s['rc'] is None for s in mine) else ('FLAKY' if red < len(mine) else 'FAILS') if red else 'NO VERDICT' if len(mine) != times_wanted else 'ok'
    why = next((s['failing'][-1][:200] for s in mine if not s['ok'] and s.get('failing')), '')
    return end, f'{end} {f}: {times}' + (f', {red} of {len(mine)} red' if red else '') + (f': {why}' if why else '')


def repeat_lines(slots, seen, times):
    out = []
    for s in slots:
        if s['label'] != 'd' or s['steps'] is None: continue
        jobs = seen[s['check']].jobs
        for f in s['spec']['files']:
            each = [judge_repeat(f, j.res.get('steps') or [], times) for j in jobs if j.res]
            out.append(next((e for e in each if e[0] in ('SLOW', 'FLAKY', 'FAILS')), None) or next((e for e in each if e[0] == 'ok'), None) or (each[-1] if each else ('NO VERDICT', f'NO VERDICT {f}: no result')))
    return out


# ---------- one run ----------
def coverage(sha, slots, seen):
    """every test file ran in exactly one shard: asked once every shard is green"""
    mine = [s for s in slots if s['label'] == 'a' and s['steps'] is not None]
    if not mine or any(seen[s['check']].state != 'GREEN' for s in mine): return []
    results = {s['check']: next(j.res for j in seen[s['check']].jobs if j.state == 'GREEN') for s in mine}
    return cc.merge(cc.files_at(sha), results, len(mine))


def report(sha, plan, slots, seen, reds, faults, notes, why, code):
    out = cc.ROOT / 'WORK/cloud_gate' / sha; out.mkdir(parents=True, exist_ok=True)
    print(f"CLOUD GATE {cc.STATE[code]}: commit {sha[:12]} against {plan['base'][:12]} ({len(plan['files'])} files changed)")
    parts = []
    ends = repeat_lines(slots, seen, plan['times']); skipped = unrepeated(plan['files'])
    for label, what in PARTS:
        mine = [s for s in slots if s['label'] == label]
        states = [seen[s['check']].state for s in mine]
        state = cc.STATE[cc.verdict(states, any(reds.get(s['check']) for s in mine), faults if label == 'a' else (), not why)] if mine else 'PASS'
        detail = ', '.join(f'{states.count(x)} {x}' for x in dict.fromkeys(states)) if mine else 'the diff adds or changes no test file'
        if label == 'd':
            bad = [l for e, l in ends if e != 'ok']
            if bad: detail += '; ' + '; '.join(bad[:4]) + (f'; and {len(bad) - 4} more' if len(bad) > 4 else '')
            if skipped: detail += f'; NOT COVERED (changed, not repeated): {", ".join(skipped)}'
        secs = max((j.res.get('seconds') or 0 for s in mine for j in seen[s['check']].jobs if j.res), default=0)
        parts.append(dict(part=label, what=what, state=state, detail=detail, seconds=secs))
        print(f"  {label}  {state:<10} {f'{secs / 60:.1f} min' if secs else '-':>9}  {len(mine):>2} slots  {what}: {detail}")
    for letter, text in NOT_BUILT: print(f'  {letter}  {text}')
    for s in slots:
        x = seen[s['check']]
        if x.state != 'GREEN' or x.faults or any(j.notes or (j.rec or {}).get('accepted_lost') for j in x.jobs):
            for line in cc.slot_lines(sha, s, x): print(line)
    accepted = [cc.lost_line(j.tag, j.rec['accepted_lost']) for x in seen.values() for j in x.jobs if (j.rec or {}).get('accepted_lost')]
    for line in accepted: print('  ' + line)
    for check, found in reds.items():
        for n, rc, failing in found[:3]: print(f'  RED {check}: {n}: ' + str((failing or [f'exit {rc}'])[-1])[:200])
    for line in notes + faults: print('  ' + line)
    (out / 'repeat.txt').write_text('\n'.join(l for _, l in ends) + '\n')
    print(f'  {cc.cost_text(seen)}; files: {out}')
    if code == 1: print('  FAIL stays for this commit: fix it in a new commit.' + (' Jobs still run: the same command collects them.' if any(x.state == 'RUNNING' for x in seen.values()) else ''))
    if code == 3: print('  STILL RUNNING: run the same command again (without --again); it only polls.')
    if code == 2: print(f'  NO VERDICT: ' + ('the next step is above (' + why + ')' if why else 'the next step of each slot is above' if not faults else 'fix the cause in a new commit; this commit gets no verdict'))
    (out / 'gate.json').write_text(json.dumps(dict(commit=sha, base=plan['base'], verdict=cc.STATE[code], reds=reds, accepted_lost=accepted, parts=parts), indent=1))


def gate(api, o, sha, branch, url, reds):
    plan, old, why, foreign = plan_of(api, sha)
    if old:
        for line in old_reds(plan): cc.add_reds(reds.setdefault('old record', []), [(line, 1, [line])])
        code = cc.verdict([], bool(reds), readable=False)
        print(f'CLOUD GATE {cc.STATE[code]}: commit {sha[:12]}: {why}')
        for r in reds.get('old record', []): print(f'  RED {r[0][:300]}')
        return code
    for check, found in plan['reds'].items(): cc.add_reds(reds.setdefault(check, []), found)
    slots = plan['slots'] + foreign_slots(foreign)
    keep = lambda check, found: keep_red(sha, reds, check, found)
    if o.accept_lost: cc.accept_lost(api, sha, slots, o.accept_lost, keep)
    seen = cc.observe(api, sha, slots, keep); overlay(seen, reds)
    if why: notes = [why]
    else: notes = cc.launch(api, sha, branch, url, plan['source'], plan['slots'], seen, o.again, bool(reds), gate=True)
    seen = cc.poll(api, sha, slots, o.wait, keep); overlay(seen, reds)
    faults = coverage(sha, slots, seen)
    code = cc.verdict([x.state for x in seen.values()], any(reds.values()), faults, not why)
    try: report(sha, plan, slots, seen, reds, faults, notes if not why else [], why, code)      # the report cannot change the exit code
    except (Exception, paidjob.Stop) as e: print(f'the report could not be printed whole ({cc.why_of(e)}); CLOUD GATE {cc.STATE[code]}')
    return code


def known_reds(commit, reds):
    """every red known for this commit, from this run and from its record, when the run itself could not finish"""
    found = {k: list(v) for k, v in reds.items()}
    with contextlib.suppress(Exception):
        r, old = read_record(git_out('rev-parse', '--verify', f'{commit}^{{commit}}').strip())
        for check, more in ({'old record': [(l, 1, [l]) for l in old_reds(r)]} if old else r['reds']).items(): cc.add_reds(found.setdefault(check, []), more)
    return [f'{check}: {n}: ' + str((f or [f'exit {rc}'])[-1])[:200] for check, rows in found.items() for n, rc, f in rows]


def main(argv, api=None):
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument('commit'); a.add_argument('--wait', type=int, default=480); a.add_argument('--again', action='store_true'); a.add_argument('--accept-lost', nargs=2, metavar=('TAG', 'WHY'), action='append')
    o = a.parse_args(argv)
    reds = {}
    try:
        if api is None:
            from huggingface_hub import HfApi
            api = HfApi()
        sha, branch, url = cc.pushed_commit(o.commit)
        return gate(api, o, sha, branch, url, reds)
    except (Exception, paidjob.Stop) as e:
        found = known_reds(o.commit, reds)
        print(e if isinstance(e, (cc.NoVerdict, paidjob.Stop)) else f'{cc.why_of(e)} (run the same command again: a job that exists is read, not bought again)')
        for line in found: print('  RED ' + line)
        print(f"CLOUD GATE {'FAIL' if found else 'NO VERDICT'}")
        return 1 if found else 2


if __name__ == '__main__': sys.exit(main(sys.argv[1:]))
