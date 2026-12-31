#!/usr/bin/env python3
"""One pre-review command: every automatic check, one PASS / FAIL table (20 Dec 2026, Albert's speed-up plan item 2; PILOT_LESSONS 118).

usage: python3 scripts/precheck.py content/<folder> [--stage script|pictures|render] [--serial] [--json]
       python3 scripts/precheck.py content/<folder> --stage outline      (pipeline/qa/outline_check.py, before the fresh outline read)
  A NOTE row does not fail: still areas, bare background and shot rotation only advise on scene films (Albert, 29 Dec 2026).
  --stage  script   (default when no pictures exist) ai_tells (known-wrong wording, R10 fragments), fix_quotes, contract_check --stage script, quote_ground, xbrl_match, evidence_check
           pictures the script checks + scene_events, card_sources, overlay_overlap, docpage_quotes, media_listed, variety_check, R18 imagery checks (unique_images, archive_sources, motion_check, layout_variety, text_fit, clips_check, spend_check, ai_disclosure), info_check, plan_holds, frame_fill (the newest pictures pack's stills),
                    contract_check --stage render (the PICTURES-REVIEW / ROUNDS-PICTURES / LISTEN-BODY lines are what the later reviews and voice produce, so they are shown but do not count here)
           render   the pictures checks + the whole of contract_check --stage render (nothing set aside)
  Checks run two at a time and take about 2 minutes or less. Exit 0 = every row PASS (or SKIP: not applicable, said why); 1 = any FAIL.
Every run over committed files also keeps its result, PASS or FAIL, in <video>.<stage>.last.json there (P118).
On PASS it writes a small UNTRACKED stamp (WORK/precheck/<video>.<stage>.json, git-ignored; contract C9: no tracked file is written): the stage, the commit and a hash of the video's tracked
files (audits/, handoff/, status.md and media.json left out, since reviews and notes change them). `scripts/review.py launch` refuses without a stamp that matches the video as committed now
(script stage for cold / fact / viewer; pictures stage for pictures / opening; none for compliance); `--skip-precheck "<reason, 15+ characters>"` goes ahead and is logged in the launch record."""
import concurrent.futures as cf, hashlib, json, os, pathlib, re, subprocess, sys, time

ROOT = pathlib.Path(__file__).resolve().parent.parent
QA = ROOT / 'pipeline/qa'
RANK = {'script': 0, 'pictures': 1, 'render': 2}
KIND_STAGE = {'cold': 'script', 'fact': 'script', 'viewer': 'script', 'pictures': 'pictures', 'opening': 'pictures'}      # compliance: nothing to precheck
SET_ASIDE = ('PICTURES-REVIEW', 'ROUNDS-PICTURES', 'LISTEN-BODY')      # produced by the review or the voice that follows the pictures stage
EXCLUDE = ('audits/', 'handoff/', 'status.md', 'media.json')
STAMP_DIR = lambda: pathlib.Path(os.environ.get('YS_PRECHECK_DIR') or ROOT / 'WORK/precheck')


def git(*a):
    return subprocess.run(['git', *a], cwd=ROOT, capture_output=True, text=True)


def video_hash(folder):
    """sha256 over the tracked files of the video folder AS COMMITTED (git ls-tree: path and blob id), left out: audits/, handoff/, status.md, media.json. '' when not in git."""
    folder = pathlib.Path(folder).resolve(); rel = str(folder.relative_to(ROOT))
    r = git('ls-tree', '-r', 'HEAD', '--', rel)
    if r.returncode: return ''
    rows = []
    for line in r.stdout.splitlines():
        meta, _, path = line.partition('\t'); sub = path[len(rel) + 1:]
        if sub.startswith(EXCLUDE) or sub in EXCLUDE: continue
        rows.append(f'{meta.split()[2]} {path}')
    return hashlib.sha256('\n'.join(sorted(rows)).encode()).hexdigest()[:24]


def stamp_path(folder, stage): return STAMP_DIR() / f'{pathlib.Path(folder).name}.{stage}.json'


def last_path(folder, stage): return STAMP_DIR() / f'{pathlib.Path(folder).name}.{stage}.last.json'


def last_result(folder, kind):
    """(P118) the newest precheck RESULT, PASS or FAIL, of the video as committed now, at the stage this review needs or a later one; None when none is on record."""
    need = KIND_STAGE.get(kind); h = video_hash(folder); found = []
    for st in RANK:
        if need is None or not h or RANK[st] < RANK[need]: continue
        try: s = json.loads(last_path(folder, st).read_text())
        except (OSError, ValueError): continue
        if s.get('hash') == h: found.append(s)
    return max(found, key=lambda s: s.get('ts', 0), default=None)


def describe(s):
    if not s: return 'none on record for this version'
    return f"{s['stage']} {s['result']}, {s['fails']} FAIL of {s['total']} checks at {s['head'][:8]} ({s['when']})"


def stamp_ok(folder, kind):
    """-> (ok, why) for review.py launch: a PASS stamp of the required stage or a later one, matching the video's tracked files as committed now."""
    need = KIND_STAGE.get(kind)
    if need is None: return True, f'no precheck is asked before a {kind} review'
    h = video_hash(folder)
    for st in sorted(RANK, key=RANK.get, reverse=True):
        if RANK[st] < RANK[need]: break
        f = stamp_path(folder, st)
        if not f.exists(): continue
        try: s = json.loads(f.read_text())
        except ValueError: continue
        if s.get('result') == 'PASS' and h and s.get('hash') == h: return True, f"precheck {st} PASS at {s.get('head', '')[:8]} ({s.get('when', '')})"
    cmd = f'python3 scripts/precheck.py content/{pathlib.Path(folder).name} --stage {need}'
    return False, f'no precheck PASS for this video as committed now (stage {need} or later; a change to the script, pictures or ledger needs a new one, and the files must be committed first). Run: {cmd}'


# ---------- the checks: each returns (status, detail) with status PASS / FAIL / SKIP ----------
def sh(cmd, env=None, timeout=300):
    e = dict(os.environ, **(env or {}))
    try: r = subprocess.run([str(c) for c in cmd], cwd=ROOT, capture_output=True, text=True, timeout=timeout, env=e)
    except subprocess.TimeoutExpired: return None, f'timed out after {timeout} s'
    return r, ''


def last(text, n=1): return ' | '.join(l.strip() for l in text.strip().splitlines()[-n:])[:200]


def tool(name, script, args_fn, ok_if=None):
    """A check that runs pipeline/qa/<script> and passes on exit 0 (or ok_if(output))."""
    def f(v, ctx):
        r, why = sh([sys.executable, QA / script, *args_fn(v, ctx)], env=ctx.get('env'))
        if r is None: return 'FAIL', why
        if 'Traceback' in r.stderr: return 'FAIL', 'crashed: ' + last(r.stderr)
        out = r.stdout + r.stderr; ok = ok_if(out) if ok_if else r.returncode == 0
        ctx.get('out', []).append(out)
        bad = [l for l in out.splitlines() if l.startswith('FAIL')]
        return ('PASS' if ok else 'FAIL'), (bad[0][:180] + (f' (+{len(bad) - 1} more)' if len(bad) > 1 else '') if bad and not ok else last(out))
    return f


def ai_tells_ok(out):
    kw = out.split('KNOWN-WRONG WORDING', 1)[-1] if 'KNOWN-WRONG WORDING' in out else ''
    r10 = out.split('R10 FRAGMENTS', 1)[1].split('\n\n', 1)[0] if 'R10 FRAGMENTS' in out else ''
    return not re.search(r'^\s+\[', kw, re.M) and not [l for l in r10.splitlines()[1:] if l.strip()]


def contract(stage, setaside=()):
    def f(v, ctx):
        r, why = sh([sys.executable, QA / 'contract_check.py', v, '--stage', stage, '--json'], timeout=600)
        if r is None: return 'FAIL', why
        try: rows = json.loads(r.stdout)['lines']
        except (ValueError, KeyError): return 'FAIL', 'no result: ' + last(r.stdout + r.stderr)
        fails = [m for l, m in rows if l == 'FAIL']
        aside = [m for m in fails if m.startswith(setaside)] if setaside else []
        real = [m for m in fails if m not in aside]
        if real: return 'FAIL', f'{len(real)} FAIL: ' + ' || '.join(m[:120] for m in real[:3]) + (f' (+{len(real) - 3} more)' if len(real) > 3 else '')
        return 'PASS', f'0 FAIL' + (f' ({len(aside)} left for the review: ' + ', '.join(m.split(":")[0] for m in aside) + ')' if aside else '')
    return f


def frame_fill(v, ctx):
    sys.path.insert(0, str(QA)); sys.path.insert(0, str(ROOT / 'scripts'))
    import contract_check
    pack = contract_check.newest_pack(pathlib.Path(v))
    if pack is None: return 'FAIL', 'no pictures pack of this video yet: python3 pipeline/qa/pictures_pack.py content/<folder> WORK/pictures_<round>'
    return tool('', 'frame_fill.py', lambda v_, c: [v_, pack, '--quiet'])(v, ctx)


def advises(label, fn):
    """MOTION / FRAME / SHOTS on a scene film (scene_plan.advisory; Albert, 29 Dec 2026): findings or no measurement give NOTE, which does not fail the run."""
    def f(v, ctx):
        sys.path.insert(0, str(QA)); import scene_plan
        if not scene_plan.advisory(v, label): return fn(v, ctx)
        if label == 'SHOTS': return shots(v)
        ctx = dict(ctx, out=[])
        try: s, d = fn(v, ctx)
        except Exception as e: s, d = 'FAIL', f'{type(e).__name__}: {str(e)[:150]}'
        out = ''.join(ctx['out'])
        found = [l for l in out.splitlines() if l.startswith('FAIL FRAME-FILL ' if label == 'FRAME' else 'FAIL ') or '(advisory, ' in l]
        unread = 'no probe film' in out or 'could not read' in out or 'no pictures in the plan' in out
        if s == 'PASS' and not found and not unread: return s, d
        measured = bool(found) and 'could not read' not in out
        return 'NOTE', scene_plan.advisory_text(len(found) if measured else None, found[0][:120] if found else d[:120])
    return f


def shots(v):
    """SHOTS on a scene film, read from the check's own findings (not its printed text): P28 fails and is said first; the rest is a NOTE."""
    import scene_plan, shot_kind
    try: fails, warns, info = shot_kind.run(v)
    except Exception as e: return 'NOTE', scene_plan.advisory_text(None, f'could not run: {type(e).__name__}: {str(e)[:100]}')
    must, rest = shot_kind.split(fails)
    if must: return 'FAIL', f'{must[0][:140]} (+{len(must) - 1} more that block' + (f'; {len(rest)} NOTE)' if rest else ')')
    if rest or info in shot_kind.NOT_JUDGED: return 'NOTE', scene_plan.advisory_text(len(rest) if rest else None, (rest or warns or [info])[0][:120])
    return 'PASS', info


def has(v, rel): return (pathlib.Path(v) / rel).exists()


def checks(v, stage):
    """-> [(name, fn, applicable?, why not)] for the stage."""
    spec, claims = has(v, 'visuals/spec.py'), has(v, 'claims.yaml')
    scene = has(v, 'visuals/SCENES.yaml')      # the film is built from it: a check that reads only spec.py would judge another film
    drawn, note = spec and not scene, 'reads spec.py; this film is built from visuals/SCENES.yaml (contract render says SCENE-UNMEASURED)' if scene else 'no visuals/spec.py yet'
    rows = [('ai_tells', tool('ai_tells', 'ai_tells.py', lambda v_, c: [v_ / 'script.md'], ai_tells_ok), True, ''),
            ('fix_quotes', tool('fix_quotes', 'fix_quotes.py', lambda v_, c: [v_]), True, ''),
            ('contract script', contract('script'), True, ''),
            *[(n, tool(n, f'{n}.py', lambda v_, c: [v_, '--quiet']), claims, 'no claims.yaml yet') for n in ('quote_ground', 'xbrl_match', 'evidence_check')]]      # PILOT_LESSONS 217-219
    if stage == 'script': return rows
    env_vis = lambda v_, c: [v_]
    rows += [('scene_events', tool('scene_events', 'scene_events.py', env_vis), drawn, note),
             ('card_sources', tool('card_sources', 'card_sources.py', env_vis), (spec or scene) and claims, 'no spec or claims'),
             ('overlay_overlap', tool('overlay_overlap', 'overlay_overlap.py', env_vis), drawn, note),
             ('docpage_quotes', tool('docpage_quotes', 'docpage_quotes.py', env_vis, lambda o: not re.search(r'^FAIL', o, re.M) and 'Traceback' not in o), has(v, 'visuals/panels.py') and (pathlib.Path(v) / 'research/sources').is_dir(), 'no visuals/panels.py or research/sources'),
             ('variety_check', tool('variety_check', 'variety_check.py', env_vis), spec or scene, 'no visuals/spec.py yet'),
             *[(n, tool(n, f'{n}.py', lambda v_, c: [v_, '--quiet']), spec or scene or has(v, 'visuals/imagery_plan.json'), 'no picture plan yet')       # R18 (20 Dec 2026): strict for R18 videos, advisory for older ones
               for n in ('unique_images', 'archive_sources', 'motion_check', 'layout_variety', 'text_fit', 'clips_check', 'spend_check', 'ai_disclosure',
                         'near_copy', 'scene_similarity', 'shot_kind')],     # the last three: R19 (20 Dec 2026), strict for videos from 2026-12-21 and SpaceX v5+
             ('info_check', tool('info_check', 'info_check.py', lambda v_, c: [v_, '--quiet']), drawn, note),
             ('plan_holds', tool('plan_holds', 'plan_holds.py', env_vis), (spec and has(v, 'voice/sentences.json')) or scene, 'no spec or body timings yet'),
             ('media_listed', tool('media_listed', 'media_listed.py', env_vis), spec or scene, 'no visuals/spec.py yet'),
             ('frame_fill', frame_fill, spec or scene, 'no visuals/spec.py yet'),
             ('contract render', contract('render', SET_ASIDE if stage == 'pictures' else ()), spec or scene, 'no visuals/spec.py yet')]
    labels = {'motion_check': 'MOTION', 'frame_fill': 'FRAME', 'shot_kind': 'SHOTS'}
    return [(n, advises(labels[n], fn) if n in labels else fn, ok, why) for n, fn, ok, why in rows]


def run(folder, stage, serial=False):
    v = pathlib.Path(folder).resolve()
    ctx = {'env': {'PYTHONPATH': os.pathsep.join(filter(None, [str(v / 'visuals'), os.environ.get('PYTHONPATH', '')]))}}
    todo = checks(v, stage); results = {}
    def one(row):
        name, fn, ok, why = row; t = time.time()
        if not ok: return name, ('SKIP', why, 0.0)
        try: s, d = fn(v, ctx)
        except Exception as e: s, d = 'FAIL', f'{type(e).__name__}: {str(e)[:150]}'
        return name, (s, d, time.time() - t)
    with cf.ThreadPoolExecutor(1 if serial else 2) as ex:
        for name, res in ex.map(one, todo): results[name] = res
    return [(n, *results[n]) for n, *_ in todo]


def main(a):
    if not a or a[0] in ('-h', '--help'): print(__doc__); return 0 if a else 2
    pos = [x for x in a if not x.startswith('--') and (a.index(x) == 0 or a[a.index(x) - 1] != '--stage')]
    stage = a[a.index('--stage') + 1] if '--stage' in a and a.index('--stage') + 1 < len(a) else None
    if stage == 'outline' and len(pos) == 1:      # before the script: its own checker, no stamp (no review launch asks for one)
        return subprocess.run([sys.executable, str(QA / 'outline_check.py'), pos[0] if pathlib.Path(pos[0]).is_dir() else str(ROOT / 'content' / pathlib.Path(pos[0]).name)]).returncode
    if stage is not None and stage not in RANK: print('precheck: --stage is script, pictures or render', file=sys.stderr); return 2
    if len(pos) != 1: print('usage: precheck.py content/<folder> [--stage script|pictures|render]', file=sys.stderr); return 2
    v = pathlib.Path(pos[0]); v = v if v.is_absolute() else (ROOT / v if (ROOT / v).is_dir() else ROOT / 'content' / v); v = v.resolve()
    if not (v / 'script.md').is_file(): print(f'precheck: {pos[0]} is not a video folder (no script.md)', file=sys.stderr); return 2
    stage = stage or ('pictures' if has(v, 'visuals/spec.py') else 'script')
    t0 = time.time(); rows = run(v, stage, '--serial' in a)
    fails = [r for r in rows if r[1] == 'FAIL']
    if '--json' in a: print(json.dumps(dict(video=v.name, stage=stage, result='FAIL' if fails else 'PASS', rows=rows), indent=1))
    else:
        print(f'PRECHECK {v.name}, stage {stage}')
        for n, s, d, secs in rows: print(f'  {s:4}  {n:17} {d[:150]}' + (f'  ({secs:.0f} s)' if secs >= 1 else ''))
        print(f'{"FAIL" if fails else "PASS"}: {len(fails)} FAIL of {len(rows)} checks in {time.time() - t0:.0f} s')
    h = video_hash(v)
    dirty = [l for l in git('status', '--porcelain', '-uall', '--', str(v)).stdout.splitlines() if not l[3:].startswith(tuple(f'{v.relative_to(ROOT)}/{e}' for e in EXCLUDE))]
    if h and not dirty:      # every result is kept, a FAIL too (P118): review.py launch stores it beside a skip reason. A run over uncommitted files is not a check of this version
        import datetime; sys.path.insert(0, str(ROOT / 'scripts')); import clock
        rec = dict(video=v.name, stage=stage, result='FAIL' if fails else 'PASS', hash=h, head=git('rev-parse', 'HEAD').stdout.strip(), when=clock.stamp())
        f = last_path(v, stage); f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text(json.dumps(dict(rec, fails=len(fails), total=len(rows), ts=time.time()), indent=1))
    if not fails:
        if not h: print('(no stamp: this folder is not committed in git yet, so there is nothing to match a review launch against)')
        elif dirty: print(f'(no stamp: {len(dirty)} uncommitted change(s) in the video folder, e.g. {dirty[0][3:]}: commit them, then run again, so the stamp covers exactly what was checked)')
        else:
            f = stamp_path(v, stage)
            f.write_text(json.dumps(rec, indent=1))
            print(f'stamp: {f.relative_to(ROOT) if f.is_relative_to(ROOT) else f} (untracked)')
    return 1 if fails else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))

# Holds PILOT_LESSONS PL156 (channel/PILOT_LESSONS.md row 156; rule R18, 20 Dec 2026): this file is that lesson's check.
