#!/usr/bin/env python3
"""Tick the boxes of a video's status.md that a recorded or re-run check proves (30 Dec 2026, Albert: "Get the upgrades done first"): on that day the engine's
STOP "status behind the work" held a video for 45 minutes while the outline, both outline reads, the script and the fact review already existed.

  python3 scripts/status_sync.py <video> [<video> ...] [--dry-run]     <video> = content/<folder> or the folder name
  python3 scripts/status_sync.py --branch [--dry-run]                  every video this branch changed (step_done.sh)
Also run by `review.py save`, by `precheck.py` on a PASS and by step_done.sh.

For every open box: TICK it with the evidence on its line (date, check, result, commit), or LEAVE it open and print exactly why. It never ticks: a box of
Albert's (only approve.py writes those), a box marked "(no check)" or with no machine-readable check, a box whose check failed, is missing or read an older
script / ledger / screens. Nothing is ticked while the video's own files have uncommitted changes. A second run changes nothing. The only file written is the
video's status.md, by rename. Exit 0 unless a named folder is not a video."""
import json, os, pathlib, re, subprocess, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
QA = ROOT / 'pipeline/qa'
for _p in (ROOT / 'scripts', QA):
    if str(_p) not in sys.path: sys.path.insert(0, str(_p))
import clock, engine, precheck, versions  # noqa: E402

OPEN = re.compile(r'^(\s*- \[) (\] )(.*)$')


class Left(Exception):
    """The box stays open; the message says why."""


class Ctx:
    """One video's facts, each read at most once."""
    def __init__(self, v):
        self.v = v; self.cache = {}

    def git(self, *a): return subprocess.run(['git', *a], cwd=self.v, capture_output=True, text=True, env=versions.git_env(), timeout=60).stdout

    def dirty(self):
        """Uncommitted files of the video that a box could rest on (notes, reports and picture drafts left out, as in precheck.EXCLUDE)."""
        if 'dirty' not in self.cache:
            top = self.git('rev-parse', '--show-toplevel').strip()
            if not top: raise Left('this folder is not in git, so no evidence can name a commit')
            rel = self.v.resolve().relative_to(pathlib.Path(top).resolve()).as_posix() + '/'
            paths = [l[3:].strip('"') for l in self.git('status', '--porcelain', '-uall', '--', '.').splitlines()]
            self.cache['dirty'] = [p[len(rel):] for p in paths if p.startswith(rel) and not p[len(rel):].startswith(precheck.EXCLUDE + ('visuals/parts/',))]
        return self.cache['dirty']

    def head(self): return self.git('rev-parse', '--short=8', 'HEAD').strip()

    def contract(self, stage):
        """-> [(level, message)] of contract_check.py run now at this stage (the same run the box names)."""
        if stage not in self.cache:
            r = subprocess.run([sys.executable, str(QA / 'contract_check.py'), str(self.v), '--stage', stage, '--json'], capture_output=True, text=True, timeout=900)
            try: self.cache[stage] = [tuple(x) for x in json.loads(r.stdout)['lines']]
            except (ValueError, KeyError): raise Left(f'contract_check --stage {stage} gave no result: {precheck.last(r.stdout + r.stderr)}')
        return self.cache[stage]

    def review(self, kind, states=('current',), real=True):
        """-> (file name, verdict words) of a saved review of this kind that PASSED, read the files as they are now and went through review.py save."""
        key = {v: k for k, v in versions.KEY_KIND.items()}[kind]
        s = versions.review_status(self.v, key)
        if s['file'] is None: raise Left(f'no saved {kind} review in audits/')
        name = s['file'].name
        if s['state'] not in states: raise Left(f'the newest {kind} review ({name}) is {s["state"]}: it did not read the files as they are now')
        if s['verdict'] is not True: raise Left(f'the newest {kind} review ({name}) is not a pass ({s["verdict_note"]})')
        saved, why = versions.tool_saved(self.v, kind, s['file'])
        if not saved: raise Left(why)
        if real:
            sha = versions.file_sha256(s['file'])
            rows = [r for r in engine.gate_rows() if r.get('report_sha256') == sha]
            n = (rows[-1].get('real') or '') if rows else ''
            if n != '0': raise Left(f'{name} passed with {n or "an unrecorded number of"} REAL finding(s) on the current version: no check shows they were fixed')
        return name, s['verdict_note']

    def script_fact(self):
        """The fact review of the script and ledger as they are now (screens that moved since do not change a Sources line or the ledger)."""
        return self.review('fact', ('current', 'stalescreen'))[0]

    def precheck_rows(self, names):
        """Every named row is PASS in a precheck result of this exact version (stage pictures or render) kept on this machine."""
        h = precheck.video_hash(self.v); found = []
        for st in ('pictures', 'render'):
            try: rec = json.loads(precheck.last_path(self.v, st).read_text())
            except (OSError, ValueError): continue
            if h and rec.get('hash') == h and rec.get('rows'): found.append(rec)
        if not found: raise Left(f'no precheck result for this version on this machine: python3 scripts/precheck.py content/{self.v.name} --stage pictures')
        rec = max(found, key=lambda r: r.get('ts', 0)); rows = dict(rec['rows'])
        bad = [f'{n} {rows.get(n, "not run")}' for n in names if rows.get(n) != 'PASS']
        if bad: raise Left(f'precheck {rec["stage"]} at {rec["head"][:8]}: ' + ', '.join(bad))
        return f'precheck {rec["stage"]}: {", ".join(names)} PASS'


# ---------- one function per kind of box: return the evidence words, or raise Left ----------
def no_fails(c, stage):
    lines = c.contract(stage); fails = [m for l, m in lines if l == 'FAIL']
    if fails: raise Left(f'contract_check --stage {stage}: {len(fails)} FAIL, e.g. {fails[0][:120]}')
    return sum(l == 'WARN' and not m.startswith('   ') for l, m in lines)


def passes(c, code, stage='script'):
    """The contract lines that start with this code exist and every one of them is PASS."""
    hit = [(l, m) for l, m in c.contract(stage) if m.startswith(code + ':')]
    if not hit: raise Left(f'contract_check prints no {code} line for this video, so nothing checked it')
    bad = [m for l, m in hit if l != 'PASS']
    if bad: raise Left(f'contract_check: {bad[0][:140]}')
    return f'contract_check --stage {stage}: {code} PASS'


def filled(c, name):
    if not (c.v / name).is_file(): raise Left(f'no {name}')
    bad = precheck.unfilled(c.v, name)
    if bad: raise Left(f'{name} is not filled in: ' + '; '.join(bad[:4]) + (f' (+{len(bad) - 4} more)' if len(bad) > 4 else ''))
    return f'{name}: no template placeholder or empty required field'


def box_value(c): return filled(c, 'brief.md') + '; ' + passes(c, 'VALUE')


def box_r27(c):
    words = passes(c, 'STORY')
    try: lead = json.loads((c.v / 'metadata.json').read_text()).get('lead')
    except (OSError, ValueError): lead = None
    if not lead: raise Left('metadata.json has no "lead"')
    return f'{words}; metadata.json lead: {lead}'


def box_structure(c):
    import yaml
    a = filled(c, 'metadata.json'); filled(c, 'outline.md')
    s = json.loads((c.v / 'metadata.json').read_text()).get('structure') or {}
    book = yaml.safe_load((ROOT / 'research/structure/codebook.yaml').read_text())['fields']
    for k in ('hook_type', 'order', 'ending_type'):
        allowed = list(book.get(k, {}).get('values') or [])
        if allowed and s.get(k) not in allowed: raise Left(f'metadata.json structure.{k} "{s.get(k)}" is not a word of research/structure/codebook.yaml')
    return f'{a}; outline.md filled; structure words are the codebook\'s ({s.get("type")}, {s.get("hook_type")}, {s.get("order")}, version {s.get("blueprint_version")})'


def box_outline_read(c):
    reads = sorted((c.v / 'audits').glob('*outline*read*.md'))
    if not reads: raise Left('no outline read saved in audits/')
    def first(paths):
        t = c.git('log', '--diff-filter=A', '--format=%ct', '--', *paths).split()
        return int(t[-1]) if t else None
    read, script = first([str(p) for p in reads]), first(['script.md'])
    if read is None: raise Left('the outline read in audits/ is not committed')
    if script is not None and read > script: raise Left('the first outline read was committed after script.md, not before any sentence was written')
    return f'saved {", ".join("audits/" + p.name for p in reads[:3])}, committed no later than script.md'


def box_ai_tells(c):
    r = subprocess.run([sys.executable, str(QA / 'ai_tells.py'), str(c.v / 'script.md')], capture_output=True, text=True, timeout=300)
    if r.returncode and 'Traceback' in r.stderr: raise Left('ai_tells crashed: ' + precheck.last(r.stderr))
    if not precheck.ai_tells_ok(r.stdout): raise Left('ai_tells: the KNOWN-WRONG or R10 FRAGMENTS list is not empty')
    try: who = c.review('cold', ('current', 'current-spoken'), real=False)[0]      # "rhythm varied" is a reader's judgement
    except Left:
        who = c.script_fact()
    return f'ai_tells: must-be-empty lists empty; rhythm read by {who}'


def box_sources(c): return f'fact review of this script and ledger PASS, 0 REAL ({c.script_fact()}, it judges the Sources lines)'


def box_contract_script(c):
    import yaml
    try: scope = (yaml.safe_load((c.v / 'claims.yaml').read_text()) or {}).get('scope')
    except (OSError, ValueError, AttributeError, yaml.YAMLError): scope = None
    if scope != 'all': raise Left('claims.yaml does not say scope: all')
    warns = no_fails(c, 'script')
    read = f'; warnings handed to {c.script_fact()}' if warns else ''      # "every warning read": the fact review is given this output
    return f'contract_check --stage script: 0 FAIL, {warns} WARN, scope all{read}'


def box_cold(c):
    name, note = c.review('cold', ('current', 'current-spoken'))
    gd = engine.gate_decision(c.v, '4'); n, lim = gd['rounds'].get('cold', 0), gd['limit']
    if gd['blocked'] or n > lim: raise Left(f'{n} scored rounds against a limit of {lim}: this box is Albert\'s now (approve.py)')
    return f'cold review {note} ({name}), 0 REAL, round {n} of {lim}'


def box_review(kind):
    def f(c):
        name, note = c.review(kind)
        return f'{note} ({name}), 0 REAL' if kind != 'viewer' else f'{note} ({name})'
    return f


def box_pre_albert(c):
    recs = sorted((c.v / 'audits').glob('*pre_albert_opening.md'))
    if not recs: raise Left('no pre_albert opening record in audits/')
    f = recs[-1]
    if not f.read_text().startswith('# pre_albert opening: PASS'): raise Left(f'the newest record ({f.name}) is not a PASS')
    made = c.git('log', '-1', '--format=%H', '--', str(f)).strip()
    if not made: raise Left(f'{f.name} is not committed')
    since = [p for p in c.git('diff', '--name-only', '--relative', made, 'HEAD', '--', '.').splitlines() if p.startswith(('script.md', 'claims.yaml', 'visuals/', 'voice/'))]
    if since: raise Left(f'{f.name} is older than a change to {", ".join(since[:3])}: run pre_albert.py --opening again')
    return f'pre_albert opening PASS (audits/{f.name}), nothing it read changed since'


def box_contract_voice(c):
    if not (c.v / 'voice/lines.json').is_file(): raise Left('no voice/lines.json yet')
    warns = no_fails(c, 'voice'); passes(c, 'LINES', 'voice')
    return f'contract_check --stage voice: 0 FAIL, {warns} WARN, LINES PASS'


def box_contract_timings(c):
    if not (c.v / 'voice/sentences.json').is_file(): raise Left('no voice timings yet (voice/sentences.json)')
    warns = no_fails(c, 'render')
    if not any(l == 'PASS' and m.startswith('TIMINGS') for l, m in c.contract('render')): raise Left('contract_check: the TIMINGS line does not PASS')
    return f'contract_check --stage render: 0 FAIL, {warns} WARN, TIMINGS PASS'


def box_contract_before_review(c): return c.precheck_rows(['contract render'])


PRECHECK_ROWS = ('ai_tells', 'fix_quotes', 'scene_events', 'card_sources', 'overlay_overlap', 'docpage_quotes', 'variety_check', 'unique_images', 'archive_sources', 'motion_check',
                 'layout_variety', 'text_fit', 'clips_check', 'spend_check', 'ai_disclosure', 'near_copy', 'scene_similarity', 'shot_kind', 'info_check', 'plan_holds', 'media_listed', 'frame_fill')
R18_ROWS = ['unique_images', 'archive_sources', 'motion_check', 'layout_variety', 'text_fit', 'clips_check', 'spend_check', 'ai_disclosure']
LESSON = re.compile(r'^(?:\*\*[\w-]+\*\* )?(?:PILOT_LESSONS \d+|R17) -> .*\(([a-z0-9_, ]+)\)')


def box_lesson(text):
    """-> the check for a lesson box that names precheck rows in brackets, or None."""
    m = LESSON.match(text)
    if not m: return None
    names = [n.strip() for n in m.group(1).split(',')]
    if names == ['precheck']: names = R18_ROWS
    return (lambda c: c.precheck_rows(names)) if all(n in PRECHECK_ROWS for n in names) else None


CC = r'`python3 pipeline/qa/contract_check\.py [^`]*'
RULES = [(r'Brief written \(brief\.md\)', lambda c: filled(c, 'brief.md')),
         (r'brief\.md \(channel/VALUE\.md\)', box_value),
         (r'outline\.md filled in', lambda c: filled(c, 'outline.md')),
         (r'\*\*story-editor\*\* R14 ->', lambda c: passes(c, 'R14')),
         (r'\*\*story-editor\*\* R27 ->', box_r27),
         (r'Structure choices recorded', box_structure),
         (r'A fresh agent read the outline', box_outline_read),
         (r'`python3? pipeline/qa/ai_tells\.py', box_ai_tells),
         (r'Every number, date, name and quote has its Sources line', box_sources),
         (CC + r'--stage script`', box_contract_script),
         (r'Fresh agent with `pipeline/qa/cold_review_prompt\.md`', box_cold),
         (r'Viewer test \(`pipeline/qa/value_review_prompt', box_review('viewer')),
         (r'Fresh fact-integrity review of the FINAL draft', box_review('fact')),
         (r'Fresh opening review', box_review('opening')),
         (r'`python3 scripts/pre_albert\.py [^`]*--opening', box_pre_albert),
         (CC + r'--stage voice`', box_contract_voice),
         (r'Pictures cold review by a fresh agent', box_review('pictures')),
         (CC + r'`( \(on trial\))?: 0 FAIL before the pictures review', box_contract_before_review),
         (r'\(on trial\) ' + CC + r'` again, now with the voice timings', box_contract_timings)]


def judge(ctx, box):
    """-> (True, evidence) or (False, why the box stays open)."""
    text = box['text']
    if box['albert'] or engine.ALBERT.search(text): return False, "Albert's box: only approve.py writes it"
    if '(asked' in text: return False, 'it has been put to Albert'
    if '(no check' in text: return False, 'marked "(no check)": for a person or agent'
    fn = next((f for rx, f in RULES if re.match(rx, text)), None) or box_lesson(text)
    if fn is None: return False, 'no machine-readable check: for a person or agent'
    try:
        if ctx.dirty(): raise Left(f'uncommitted change in the video folder ({", ".join(ctx.dirty()[:3])}): commit, then run again')
        return True, fn(ctx)
    except Left as e: return False, str(e)
    except (Exception, SystemExit) as e: return False, f'the check could not run ({type(e).__name__}: {str(e)[:140]})'


def sync(folder, dry=False):
    """-> [(ticked?, section label, box text, evidence or why)] for every open box; writes status.md unless dry."""
    v = pathlib.Path(folder).resolve(); st = v / 'status.md'
    if not st.is_file(): return []
    ctx = Ctx(v); boxes = [b for b in engine.parse_status(st)[1] if b['state'] == 'open']
    out = [(*judge(ctx, b), b) for b in boxes]
    ticks = {}
    for ok, words, b in out:
        if ok: ticks.setdefault(b['text'], words)
    if ticks and not dry:
        d = clock.today(); day = engine.day_text(d); head = ctx.head()
        lines = st.read_text().split('\n')
        for i, line in enumerate(lines):
            m = OPEN.match(line)
            if m and m.group(3).strip() in ticks:
                words = re.sub(r'\*\*|\(asked|Albert', '', ticks[m.group(3).strip()])      # evidence never reads as his word or as a question to him
                lines[i] = f'{m.group(1)}x{m.group(2)}{m.group(3).rstrip()} ({day}, status_sync: {words}; commit {head})'
        tmp = st.with_name('status.md.tmp'); tmp.write_text('\n'.join(lines)); os.replace(tmp, st)
    return [(ok, b['label'], b['text'], words) for ok, words, b in out]


def report(folder, rows, dry=False, quiet=False):
    n = sum(r[0] for r in rows)
    print(f'STATUS SYNC {pathlib.Path(folder).name}: {n} box(es) {"would be " if dry else ""}ticked, {len(rows) - n} left open' + (' (dry run: nothing written)' if dry else ''))
    for ok, label, text, words in rows:
        if ok or not quiet: print(f'  {"TICK" if ok else "LEFT"} [{label}] {text[:70]}: {words}')


def after(folder, quiet=True):
    """The call from review.py save and precheck.py: never fails its caller."""
    try:
        rows = sync(folder)
        if any(r[0] for r in rows):
            report(folder, rows, quiet=quiet); print('  (status.md changed: commit it, then python3 scripts/state.py write)')
    except (Exception, SystemExit) as e: print(f'NOTE: status_sync could not run ({type(e).__name__}: {str(e)[:120]}): python3 scripts/status_sync.py content/{pathlib.Path(folder).name}')


def branch_videos():
    """content/<folder> paths this branch changed since it left origin/main, plus uncommitted ones."""
    git = lambda *a: subprocess.run(['git', *a], cwd=ROOT, capture_output=True, text=True, env=versions.git_env(), timeout=60).stdout
    base = git('merge-base', 'HEAD', 'origin/main').strip() or git('merge-base', 'HEAD', 'main').strip()
    paths = (git('diff', '--name-only', base, 'HEAD', '--', 'content').splitlines() if base else []) + [l[3:] for l in git('status', '--porcelain', '-uall', '--', 'content').splitlines()]
    names = sorted({p.split('/')[1] for p in paths if p.startswith('content/') and p.count('/') >= 2})
    return [ROOT / 'content' / n for n in names if engine.VIDEO_NAME.fullmatch(n) and (ROOT / 'content' / n / 'status.md').is_file()]


def main(a):
    if not a or '-h' in a or '--help' in a: print(__doc__); return 0 if a else 2
    dry, quiet = '--dry-run' in a, '--quiet' in a
    bad = [x for x in a if x.startswith('--') and x not in ('--dry-run', '--quiet', '--branch')]
    if bad: print(f'status_sync: unknown option {bad[0]}', file=sys.stderr); return 2
    folders = branch_videos() if '--branch' in a else []
    for x in (x for x in a if not x.startswith('--')):
        p = pathlib.Path(x).resolve() if pathlib.Path(x).is_dir() else (ROOT / x if (ROOT / x).is_dir() else ROOT / 'content' / x)
        if not (p / 'status.md').is_file(): print(f'status_sync: {x} is not a video folder (no status.md)', file=sys.stderr); return 2
        folders.append(p)
    for f in folders: report(f, sync(f, dry), dry, quiet)
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
