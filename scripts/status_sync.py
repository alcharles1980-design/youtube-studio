#!/usr/bin/env python3
"""Which open boxes of a video's status.md can be proved now? REPORT ONLY: it writes nothing (30 Dec 2026; the STOP "status behind the work" held a video
45 minutes while the files existed; a first version wrote the ticks itself and its review reproduced wrong ones, so a person applies them).

  python3 scripts/status_sync.py <video> [<video> ...]        <video> = content/<folder> or the folder name

For every open box, by its line number: "PROVABLE" with the exact line to put there (date, check, result, commit), which the showrunner or the owning agent
reads and applies as any tick; or "NEEDS a person/agent" with why. Never provable: a box of Albert's (only approve.py writes those), a box marked "(no check)"
or without a machine-readable check, a check that failed, is missing or read an older script / ledger / screens / voice. Nothing is provable while the video's
own files have uncommitted changes. Exit 0 unless a named folder is not a video."""
import json, pathlib, re, subprocess, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
QA = ROOT / 'pipeline/qa'
for _p in (ROOT / 'scripts', QA):
    if str(_p) not in sys.path: sys.path.insert(0, str(_p))
import clock, engine, precheck, versions, voice_check  # noqa: E402

BOX = re.compile(r'^(\s*- \[)( |x|X|~)(\] )(.*)$')
WORDING_LISTS = ('R10 FRAGMENTS', 'FILLER / LABELS', 'CHANNEL-CONTEXT PHRASES', 'TIME RUNS BACKWARDS', 'KNOWN-WRONG WORDING')      # the five the box names


class Left(Exception):
    """The box stays for a person or agent; the message says why."""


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

    def committed(self, f):
        """The evidence file must be in the commit the line names."""
        if not self.git('log', '-1', '--format=%H', '--', str(f)).strip() or self.git('status', '--porcelain', '--', str(f)).strip(): raise Left(f'{f.name} is not committed yet')

    def head(self): return self.git('rev-parse', '--short=8', 'HEAD').strip()

    def contract(self, stage):
        """-> [(level, message)] of contract_check.py run now at this stage (the same run the box names)."""
        if stage not in self.cache:
            r = subprocess.run([sys.executable, str(QA / 'contract_check.py'), str(self.v), '--stage', stage, '--json'], capture_output=True, text=True, timeout=900)
            try: self.cache[stage] = [tuple(x) for x in json.loads(r.stdout)['lines']]
            except (ValueError, KeyError): raise Left(f'contract_check --stage {stage} gave no result: {precheck.last(r.stdout + r.stderr)}')
        return self.cache[stage]

    def review(self, kind, states=('current',), real=True):
        """-> (file, verdict words) of a saved review of this kind that PASSED, read the files as they are now, went through review.py save and is committed."""
        key = {v: k for k, v in versions.KEY_KIND.items()}[kind]
        s = versions.review_status(self.v, key)
        if s['file'] is None: raise Left(f'no saved {kind} review in audits/')
        name = s['file'].name
        if s['state'] not in states: raise Left(f'the newest {kind} review ({name}) is {s["state"]}: it did not read the files as they are now')
        if s['verdict'] is not True: raise Left(f'the newest {kind} review ({name}) is not a pass ({s["verdict_note"]})')
        saved, why = versions.tool_saved(self.v, kind, s['file'])
        if not saved: raise Left(why)
        if real:      # the report's own "REAL: N" line; a guessed count is not evidence
            said = re.findall(r'^[^\w\n]*REAL:\s*(\d+)[^\w\n]*$', s['file'].read_text(errors='replace'), re.M)
            if not said or said[-1] != '0': raise Left(f'{name} has ' + (f'{said[-1]} REAL finding(s) on the current version' if said else 'no "REAL: N" line') + ': no check shows nothing is open')
        self.committed(s['file'])
        return s['file'], s['verdict_note']

    def script_fact(self):
        """The fact review of the script and ledger as they are now (screens that moved since do not change a Sources line or the ledger)."""
        return self.review('fact', ('current', 'stalescreen'))[0].name

    def precheck_rows(self, names):
        """Every named row is PASS in a precheck result of this exact version (stage pictures or render) kept on this machine."""
        h = precheck.video_hash(self.v); found = []
        for st in ('pictures', 'render'):
            try: rec = json.loads(precheck.last_path(self.v, st).read_text())
            except (OSError, ValueError): continue
            if h and rec.get('hash') == h and rec.get('rows'): found.append(rec)
        if not found: raise Left(f'no precheck result for this version on this machine: python3 scripts/precheck.py content/{self.v.name} --stage pictures')
        rec = max(found, key=lambda r: r.get('ts', 0)); rows = dict(rec['rows'])
        if not rec.get('local') or rec['local'] != precheck.local_sha(self.v): raise Left(f'pictures, voice or review files git does not see changed since precheck {rec["stage"]} ran (or it kept no record of them): run it again')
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
    return f'{name}: every section and field filled, no template placeholder'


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


def wording_lists(out):
    """-> the names of the five must-be-empty lists of an ai_tells output that are missing or hold a line."""
    lines = out.split('\n'); bad = []
    for name in WORDING_LISTS:
        at = next((i for i, l in enumerate(lines) if l.startswith(name)), None)
        if at is None: bad.append(name + ' (not printed)'); continue
        for l in lines[at + 1:]:
            if l and not l[0].isspace(): break
            if l.strip(): bad.append(name); break
    return bad


def box_ai_tells(c):
    r = subprocess.run([sys.executable, str(QA / 'ai_tells.py'), str(c.v / 'script.md')], capture_output=True, text=True, timeout=300)
    if r.returncode and 'Traceback' in r.stderr: raise Left('ai_tells crashed: ' + precheck.last(r.stderr))
    bad = wording_lists(r.stdout)
    if bad: raise Left('ai_tells: not empty: ' + ', '.join(bad))
    try: who = c.review('cold', ('current', 'current-spoken'), real=False)[0].name      # "rhythm varied" is a reader's judgement
    except Left: who = c.script_fact()
    return f'ai_tells: the five must-be-empty lists empty; rhythm read by {who}'


def box_sources(c):
    for n in ('script.md', 'claims.yaml'):
        if (c.v / n).is_file() and re.search(r'\bVERIFY\b', (c.v / n).read_text(errors='replace')): raise Left(f'{n} still holds a VERIFY mark')
    return f'fact review of this script and ledger PASS, 0 REAL ({c.script_fact()}, it judges the Sources lines); no VERIFY mark left'


def box_contract_script(c):
    import yaml
    try: scope = (yaml.safe_load((c.v / 'claims.yaml').read_text()) or {}).get('scope')
    except (OSError, ValueError, AttributeError, yaml.YAMLError): scope = None
    if scope != 'all': raise Left('claims.yaml does not say scope: all')
    warns = no_fails(c, 'script')
    read = f'; warnings handed to {c.script_fact()}' if warns else ''      # "every warning read": the fact review is given this output
    return f'contract_check --stage script: 0 FAIL, {warns} WARN, scope all{read}'


def box_cold(c):
    f, note = c.review('cold', ('current', 'current-spoken'))
    gd = engine.gate_decision(c.v, '4'); n, lim = gd['rounds'].get('cold', 0), gd['limit']
    if gd['blocked'] or n > lim: raise Left(f'{n} scored rounds against a limit of {lim}: this box is Albert\'s now (approve.py)')
    return f'cold review {note} ({f.name}), 0 REAL, round {n} of {lim}'


def box_fact(c):
    f, note = c.review('fact'); return f'{note} ({f.name}), 0 REAL'


def box_viewer(c):      # its brief asks for no REAL line: the verdict decides
    f, note = c.review('viewer', real=False); return f'{note} ({f.name})'


def box_opening(c):
    """The review hears a film: its launch record keeps what THAT film was made of, and that must be what is there now. No rule for the pictures review:
    nothing records what its stills were made from, so a person ticks it."""
    f, note = c.review('opening')
    try: rec = json.loads((c.v / 'audits/_launch' / (f.stem + '.json')).read_text())
    except (OSError, ValueError): rec = {}
    was = rec.get('film_inputs')
    if not was: raise Left(f'the launch record of {f.name} does not say what its film was made of: review it again')
    now = voice_check.input_record(c.v, 'opening')
    moved = {k for k in set(was) | set(now) if was.get(k) != now.get(k)}
    hooks, at = voice_check.hook_files(c.v), rec.get('hook_files') or {}
    moved |= {k for k in (set(hooks) | set(at)) - set(was) - set(now) if hooks.get(k) != at.get(k)}
    if moved: raise Left(f'changed since the film {f.name} reviewed: {", ".join(sorted(moved)[:4])}')
    if not voice_check.has_narration(was): raise Left('the film was not made with a voice file of this folder, so nothing shows its voice is current')
    if rec.get('film_pictures') != voice_check.pictures_sha(c.v): raise Left(f'the pictures are not shown to be the ones in the film {f.name} reviewed (changed since, or not recorded when it was filmed)')
    return f'{note} ({f.name}), 0 REAL, its film was made of the voice, hook page and pictures as they are now'


def box_pre_albert(c):
    """The newest record is a PASS and everything it says it judged is the same now (its commit date proves nothing: step_done commits a step together)."""
    import pre_albert
    recs = sorted((c.v / 'audits').glob('*pre_albert_opening.md'))
    if not recs: raise Left('no pre_albert opening record in audits/')
    f = recs[-1]; text = f.read_text()
    if not text.startswith('# pre_albert opening: PASS'): raise Left(f'the newest record ({f.name}) is not a PASS')
    was = [l for l in text.split('```')[0].splitlines() if l.startswith(('- input ', '- stamp '))]
    if not was: raise Left(f'{f.name} does not say what it judged: run pre_albert.py --opening again')
    if 'WARN: --offline' in text: raise Left(f'{f.name} was made with --offline: the film was not checked on Hugging Face')
    now = pre_albert.judged(c.v, 'opening')
    film = [l for l in was if l.startswith('- input film pictures: ')]
    moved = sorted({l.split(': ')[0].split(' ', 2)[2] for l in (set(was) - set(film)) ^ set(now)})
    if film != [f'- input film pictures: {voice_check.pictures_sha(c.v)}']: moved.append('the pictures in the film it judged')
    if moved: raise Left(f'{f.name} judged another version of {", ".join(moved[:4])}: run pre_albert.py --opening again')
    c.committed(f)
    return f'pre_albert opening PASS (audits/{f.name}), the inputs it recorded are unchanged'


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
# No rule for "a fresh agent read the outline": a saved read has no verdict line or outline sha a tool can check, so a person ticks it.
RULES = [(r'Brief written \(brief\.md\)', lambda c: filled(c, 'brief.md')),
         (r'brief\.md \(channel/VALUE\.md\)', box_value),
         (r'outline\.md filled in', lambda c: filled(c, 'outline.md')),
         (r'\*\*story-editor\*\* R14 ->', lambda c: passes(c, 'R14')),
         (r'\*\*story-editor\*\* R27 ->', box_r27),
         (r'Structure choices recorded', box_structure),
         (r'`python3? pipeline/qa/ai_tells\.py', box_ai_tells),
         (r'Every number, date, name and quote has its Sources line', box_sources),
         (CC + r'--stage script`', box_contract_script),
         (r'Fresh agent with `pipeline/qa/cold_review_prompt\.md`', box_cold),
         (r'Viewer test \(`pipeline/qa/value_review_prompt', box_viewer),
         (r'Fresh fact-integrity review of the FINAL draft', box_fact),
         (r'Fresh opening review', box_opening),
         (r'`python3 scripts/pre_albert\.py [^`]*--opening', box_pre_albert),
         (CC + r'--stage voice`', box_contract_voice),
         (CC + r'`( \(on trial\))?: 0 FAIL before the pictures review', box_contract_before_review),
         (r'\(on trial\) ' + CC + r'` again, now with the voice timings', box_contract_timings)]


def judge(ctx, box):
    """-> (True, evidence) or (False, why it needs a person or agent)."""
    text = box['text']
    if box['albert'] or engine.ALBERT.search(text): return False, "Albert's box: only approve.py writes it"
    if '(asked' in text: return False, 'it has been put to Albert'
    if '(no check' in text: return False, 'marked "(no check)"'
    if re.search(r'\bnot (ticked|done)\b', text, re.I): return False, 'a person left it open on purpose'
    fn = next((f for rx, f in RULES if re.match(rx, text)), None) or box_lesson(text)
    if fn is None: return False, 'no machine-readable check'
    try:
        if ctx.dirty(): raise Left(f'uncommitted change in the video folder ({", ".join(ctx.dirty()[:3])}): commit, then run again')
        return True, fn(ctx)
    except Left as e: return False, str(e)
    except (Exception, SystemExit) as e: return False, f'the check could not run ({type(e).__name__}: {str(e)[:140]})'


def numbered_boxes(st):
    """[(line number, the line's match)] of the boxes under numbered sections, in the order engine.parse_status gives them."""
    out, inside = [], False
    for n, line in enumerate(st.read_text().splitlines(), 1):
        if line.startswith('## '): inside = bool(re.match(r'## \d+[a-z]?\. .', line)); continue
        m = BOX.match(line)
        if m and inside: out.append((n, m))
    return out


def report(folder):
    """-> [(provable?, line number, section label, box text, the line to put there, or why not)] for every open box. Writes nothing."""
    v = pathlib.Path(folder).resolve(); st = v / 'status.md'
    ctx = Ctx(v); rows = []; day = engine.day_text(clock.today())
    for box, (n, m) in zip(engine.parse_status(st)[1], numbered_boxes(st)):
        if box['state'] != 'open': continue
        ok, words = judge(ctx, box)
        if ok:
            words = re.sub(r'\*\*|\(asked|Albert', '', words)      # evidence never reads as his word or as a question to him
            words = f'{m.group(1)}x{m.group(3)}{m.group(4).rstrip()} ({day}, status_sync: {words}; commit {ctx.head()})'
        rows.append((ok, n, box['label'], box['text'], words))
    return rows


def main(a):
    if not a or '-h' in a or '--help' in a: print(__doc__); return 0 if a else 2
    if any(x.startswith('-') for x in a): print(f'status_sync: it takes video folders only (it writes nothing), not {[x for x in a if x.startswith("-")][0]}', file=sys.stderr); return 2
    folders = []
    for x in a:
        p = pathlib.Path(x).resolve() if pathlib.Path(x).is_dir() else (ROOT / x if (ROOT / x).is_dir() else ROOT / 'content' / x)
        if not (p / 'status.md').is_file(): print(f'status_sync: {x} is not a video folder (no status.md)', file=sys.stderr); return 2
        folders.append(p)
    for f in folders:
        rows = report(f); n = sum(r[0] for r in rows)
        print(f'STATUS REPORT {f.name}: {n} box(es) provable now, {len(rows) - n} need a person or agent (nothing written)')
        for ok, line, label, text, words in rows:
            print(f'  PROVABLE line {line} [{label}], put:\n    {words}' if ok else f'  NEEDS a person/agent, line {line} [{label}] {text[:70]}: {words}')
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
