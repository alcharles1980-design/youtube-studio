#!/usr/bin/env python3
"""One pre-review command: every automatic check, one PASS / FAIL table (20 Dec 2026, Albert's speed-up plan item 2; PILOT_LESSONS 118).

usage: python3 scripts/precheck.py content/<folder> [--stage script|opening|pictures|render] [--cut WORK/opening-test.mp4] [--serial] [--json]
  A NOTE row does not fail: still areas, bare background and shot rotation only advise on scene films (Albert, 29 Dec 2026).
  --stage  script   (default when no pictures exist) ai_tells (known-wrong wording, R10 fragments), fix_quotes, contract_check --stage script, quote_ground, xbrl_match, evidence_check
           pictures the script checks + scene_events, card_sources, overlay_overlap, docpage_quotes, media_listed, variety_check, R18 imagery checks (unique_images, archive_sources, motion_check, layout_variety, text_fit, clips_check, spend_check, ai_disclosure), info_check, plan_holds, frame_fill (the newest pictures pack's stills),
                    contract_check --stage render (the PICTURES-REVIEW / ROUNDS-PICTURES / LISTEN-BODY lines are what the later reviews and voice produce, so they are shown but do not count here)
           render   the pictures checks + the whole of contract_check --stage render (nothing set aside)
           opening  the hook's own checks only, for the opening review (30 Dec 2026: the pictures stage needs whole-film measurements that cannot exist before the body voice):
                    opening_check (pace --opening, loudness -16, number holds), the cut made from the current files, text_fit on the built hook page (hook.html beside the cut),
                    contract_check --stage voice (script, ledger, hook screens), a current passing fact review of the screens. --cut names the opening film.
  The script stage also FAILs on template placeholders or empty required fields in brief.md, outline.md and metadata.json (line numbers named).
  Checks run two at a time and take about 2 minutes or less. Exit 0 = every row PASS (or SKIP: not applicable, said why); 1 = any FAIL.
Every run over committed files also keeps its result, PASS or FAIL, in <video>.<stage>.last.json there (P118).
On PASS it writes a small UNTRACKED stamp (WORK/precheck/<video>.<stage>.json, git-ignored; contract C9: no tracked file is written): the stage, the commit and a hash of the video's tracked
files (audits/, handoff/, status.md and media.json left out, since reviews and notes change them). `scripts/review.py launch` refuses without a stamp that matches the video as committed now
(script stage for cold / fact / viewer; pictures stage for pictures; opening stage, of that same cut, for opening; none for compliance); `--skip-precheck "<reason, 15+ characters>"` goes ahead and is logged in the launch record."""
import concurrent.futures as cf, hashlib, json, os, pathlib, re, subprocess, sys, time

ROOT = pathlib.Path(__file__).resolve().parent.parent
QA = ROOT / 'pipeline/qa'
RANK = {'script': 0, 'pictures': 1, 'render': 2}      # a later stage covers an earlier one; 'opening' is a stage of its own and covers, and is covered by, none
STAGES = (*RANK, 'opening')
KIND_STAGE = {'cold': 'script', 'fact': 'script', 'viewer': 'script', 'pictures': 'pictures', 'opening': 'opening'}      # compliance: nothing to precheck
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


def local_sha(folder):
    """sha256 over what a check reads and video_hash does not: every untracked file of the video folder (git-ignored pictures and voice too), audits/ and media.json. '' when not in git."""
    folder = pathlib.Path(folder).resolve(); rel = str(folder.relative_to(ROOT))
    other, tracked = git('ls-files', '-z', '-o', '--', rel), git('ls-files', '-z', '--', f'{rel}/audits', f'{rel}/media.json')
    if other.returncode or tracked.returncode: return ''
    rows = [f'{p} {file_sha(ROOT / p)}' for p in sorted(set((other.stdout + tracked.stdout).split('\0')) - {''}) if '__pycache__' not in p and '/audits/_launch/' not in p]
    return hashlib.sha256('\n'.join(rows).encode()).hexdigest()[:24]


def stamp_path(folder, stage): return STAMP_DIR() / f'{pathlib.Path(folder).name}.{stage}.json'


def last_path(folder, stage): return STAMP_DIR() / f'{pathlib.Path(folder).name}.{stage}.last.json'


def covering(need):
    """The stages whose result answers for this one, best first."""
    return ['opening'] if need == 'opening' else sorted((s for s in RANK if RANK[s] >= RANK[need]), key=RANK.get, reverse=True)


def file_sha(path): return hashlib.sha256(pathlib.Path(path).read_bytes()).hexdigest() if path and pathlib.Path(path).is_file() else None


def last_result(folder, kind):
    """(P118) the newest precheck RESULT, PASS or FAIL, of the video as committed now, at the stage this review needs or a later one; None when none is on record."""
    need = KIND_STAGE.get(kind); h = video_hash(folder); found = []
    for st in (covering(need) if need and h else []):
        try: s = json.loads(last_path(folder, st).read_text())
        except (OSError, ValueError): continue
        if s.get('hash') == h: found.append(s)
    return max(found, key=lambda s: s.get('ts', 0), default=None)


def describe(s):
    if not s: return 'none on record for this version'
    return f"{s['stage']} {s['result']}, {s['fails']} FAIL of {s['total']} checks at {s['head'][:8]} ({s['when']})"


def stamp_ok(folder, kind, cut=None):
    """-> (ok, why) for review.py launch: a PASS stamp of the required stage or a later one, matching the video's tracked files as committed now."""
    need = KIND_STAGE.get(kind)
    if need is None: return True, f'no precheck is asked before a {kind} review'
    h = video_hash(folder)
    for st in covering(need):
        f = stamp_path(folder, st)
        if not f.exists(): continue
        try: s = json.loads(f.read_text())
        except ValueError: continue
        if s.get('result') == 'PASS' and h and s.get('hash') == h and (st != 'opening' or cut is None or s.get('cut_sha') == file_sha(cut)):
            if st == 'opening' and cut is not None:      # the version hash cannot see the voice (git ignores it): ask the film's own record
                said, detail = made_from(pathlib.Path(folder), {'cut': pathlib.Path(cut)})
                if said != 'PASS': return False, f'this cut is not of the files as they are now: {detail}'
            return True, f"precheck {st} PASS at {s.get('head', '')[:8]} ({s.get('when', '')})"
    cmd = f'python3 scripts/precheck.py content/{pathlib.Path(folder).name} --stage {need}' + (f' --cut {cut or "WORK/opening-test.mp4"}' if need == 'opening' else '')
    later = '' if need == 'opening' else ' or later'
    return False, f'no precheck PASS for this video as committed now{" and this cut" if need == "opening" else ""} (stage {need}{later}; a change to the script, pictures or ledger needs a new one, and the files must be committed first). Run: {cmd}'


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


# ---------- template placeholders (30 Dec 2026: a viewer test stopped on a brief.md that still held "<...>") ----------
TOKEN = re.compile(r'<[^<>\n`]{1,200}>')
STRUCTURE_FIELDS = ('type', 'blueprint', 'blueprint_version', 'hook_type', 'order', 'chapters', 'ending_type', 'title_formula', 'minutes', 'planned_change')      # twist_pct: the codebook says blank if none
COMPLETE_FROM = '2026-12-29'      # videos from here are held to the template's sections and fields; older ones were written before them
MARKS = re.compile(r'<TODO[^<>\n]*>?|\bTODO\b|\bTBC\b|\bTBD\b')
# (file, the start of a heading or bold label that must be there, with text under it); matched without numbering and case
NEEDED = {'brief.md': ('type and blueprint', 'format', 'the one question', 'the person the story is told through', 'viewer', 'after watching', 'why now', 'original angle', 'our own data',
                       'our own analysis', 'two ', 'realistic ai footage', 'budget'),
          'outline.md': ('type and structure', 'promise', 'opening', 'chapter', 'the person the story', 'money, plans', 'ending')}


def _hintless(text):
    """A field's text without bracketed hints, "<...>" and spare spaces."""
    text = TOKEN.sub(' ', text)
    while True:
        cut = re.sub(r'\([^()]*\)', ' ', text)
        if cut == text: return ' '.join(text.split())
        text = cut


def missing(name, lines, tpl=()):
    """-> the needed headings (outline) or bold labels (brief) that are absent or hold nothing of the writer's: the template's own lines and hints, a
    bracketed note, a sub-heading, list numbers and punctuation are not an answer."""
    head = re.compile(r'##\s+(?:\d+[a-z]?\.\s*)?(.*)') if name == 'outline.md' else re.compile(r'(?:- )?\*\*(.+?)\*\*(.*)')
    stop = re.compile(r'##\s') if name == 'outline.md' else re.compile(r'##\s|(?:- )?\*\*')
    boiler = {l.strip() for l in tpl if l.strip()}
    hints = {m.group(1).strip().lower(): _hintless(m.group(2)) for m in map(head.match, tpl) if m and name == 'brief.md'}
    held = {}
    for i, line in enumerate(lines):
        m = head.match(line)
        if not m: continue
        label = m.group(1).strip().lower()
        body = [m.group(2)] if name == 'brief.md' else []
        for nxt in lines[i + 1:]:
            if stop.match(nxt): break
            if nxt.strip() not in boiler and not nxt.lstrip().startswith('#'): body.append(nxt)
        text = _hintless(' '.join(body))
        text = ''.join(re.sub(r'(?<!\S)\d+[.)](?!\S)', ' ', text).split())
        hint = ''.join(next((h for l, h in hints.items() if l[:12] == label[:12]), '').split())
        if hint: text = text.replace(hint, '')
        held.setdefault(label, []).append(bool(re.search(r'[^\W_]', text)))
    has = lambda k, w: k.startswith(w) or (name == 'outline.md' and re.search(r'\b' + re.escape(w), k))      # "6. Payoff and ending" holds the ending
    return [w for w in NEEDED[name] if not any(has(k, w) and any(v) for k, v in held.items())]


def no_questions(folder):
    """-> why brief.md lacks the viewer's three questions, or None: contract_check's own reading of them (three different lines of 20 letters or more)."""
    if str(QA) not in sys.path: sys.path.insert(0, str(QA))
    said = []
    try:
        import contract_check
        contract_check.check_value(pathlib.Path(folder), lambda level, msg: said.append((level, msg)), 'render')
    except Exception as e:
        if not said: return f'the viewer questions could not be read ({type(e).__name__})'
    return next((m for level, m in said if level != 'PASS' and m.startswith('VALUE: brief.md needs')), None)
DOCS = ('brief.md', 'outline.md', 'metadata.json')


def _fill_line(line):
    """A template line that the writer has to change: a brief field, a label with nothing after it, a table row with an empty cell, a blank "_"."""
    if re.match(r'\s*- \[', line): return False
    return bool(line.startswith('- **') or re.search(r':\**$', line) or (line.startswith('|') and re.search(r'\|\s*\|', line)) or 'chapter _' in line or TOKEN.search(line))


def unfilled(folder, name):
    """-> ["<name> line N: why"] for one of DOCS; [] when the file is missing (the reviews name their own required inputs)."""
    f = pathlib.Path(folder) / name
    if not f.is_file(): return []
    text = f.read_text(errors='replace'); lines = text.split('\n')
    if name == 'metadata.json':
        try: m = json.loads(text); s = m.get('structure') or {}
        except (ValueError, AttributeError): return [f'{name}: it is not valid JSON']
        blank = lambda x: x is None or not str(x).strip()
        empty = [k for k in ('title',) if blank(m.get(k))] + [f'structure.{k}' for k in STRUCTURE_FIELDS if blank(s.get(k))]
        def where(k): return next((i for i, l in enumerate(lines, 1) if f'"{k.split(".")[-1]}"' in l), 1)
        out = [f'{name} line {where(k)}: "{k}" is empty' for k in empty]
        for i, l in enumerate(lines, 1):      # only the template's "<...>" or a whole value "<words>": a description may say "from <10 to >5" or link <https://...>
            whole = [t for t in re.findall(r'"(<[^<>"]*>)"', l) if '://' not in t]
            out += [f'{name} line {i}: template placeholder {t}' for t in whole or (['<...>'] if '<...>' in l else []) + MARKS.findall(l)]
        return out
    try: tpl = (ROOT / 'content/_template' / name).read_text().split('\n')
    except OSError: return [f'{name}: content/_template/{name} is missing, so nothing can tell what is unfilled']
    tokens = {t for l in tpl for t in TOKEN.findall(l)} | {'<...>'}
    same = {l.rstrip() for l in tpl if _fill_line(l.rstrip())}
    out = []
    for i, line in enumerate(lines, 1):
        held = [t for t in TOKEN.findall(line) if t in tokens] + MARKS.findall(line)
        nxt = lines[i] if i < len(lines) else ''
        if held: out.append(f'{name} line {i}: template placeholder {held[0][:40]}')
        elif line.rstrip() in same and not nxt.startswith((' ', '\t')) and not (line.rstrip().endswith((':', ':**')) and nxt.strip() and nxt.rstrip() not in same and not nxt.startswith(('#', '- **'))):
            out.append(f'{name} line {i}: still the template\'s line, not filled in ("{line.strip()[:50]}")')
        elif name == 'brief.md' and re.match(r'- \*\*[^*]+:\*\*\s*$', line) and not nxt.strip(): out.append(f'{name} line {i}: empty field {line.strip()[:50]}')
    if not text.strip(): return [f'{name} line 1: the file is empty']
    out += [f'{name} line {i}: the title is empty' for i, l in enumerate(lines, 1) if name == 'brief.md' and re.match(r'#\s*Brief:?\s*$', l)]
    day = re.match(r'\d{4}-\d{2}-\d{2}', pathlib.Path(folder).resolve().name)
    if not day or day.group(0) >= COMPLETE_FROM:
        out += [f'{name} line -: missing or empty "{w.strip()}"' for w in missing(name, lines, tpl)]
        why = no_questions(folder) if name == 'brief.md' else None
        if why: out.append(f'{name} line {next((i for i, l in enumerate(lines, 1) if "After watching" in l), "-")}: the three viewer questions are not filled in')
    return out


def placeholders(v, ctx):
    bad = [x for n in DOCS for x in unfilled(v, n)]
    if not bad: return 'PASS', 'brief.md, outline.md, metadata.json: nothing left from the templates'
    nums = {}
    for x in bad: m = re.search(r'line (\d+)', x.split(': ')[0]); nums.setdefault(x.split()[0].rstrip(':'), []).append(m.group(1) if m else '-')
    return 'FAIL', f'{len(bad)} unfilled; ' + '; '.join(f'{n} line(s) {", ".join(l)}' for n, l in nums.items()) + f' (first: {bad[0]})'


# ---------- the opening stage ----------
def made_from(v, ctx):
    """The cut was made from the files as they are now (render_video.py writes <cut>.inputs.json; pre_albert.py reads the same record)."""
    sys.path.insert(0, str(QA)); import voice_check
    cut = ctx['cut']
    try: rec = json.loads(pathlib.Path(str(cut) + '.inputs.json').read_text())
    except (OSError, ValueError): return 'FAIL', f'no {cut.name}.inputs.json: film the opening with render_video.py --opening'
    if rec.get('mode') != 'opening' or rec.get('film_sha256') != voice_check.sha256(cut): return 'FAIL', 'the record is not of this opening film: film it again'
    was, now = rec.get('inputs') or {}, voice_check.input_record(v, 'opening')
    if not voice_check.has_narration(now): return 'FAIL', 'voice/hook_mix.wav (or hook.wav) is not in the video folder, so nothing shows the film has the current voice'
    moved = sorted(n for n in set(was) | set(now) if was.get(n) != now.get(n))
    if moved or not now: return 'FAIL', f'changed since the cut was filmed: {", ".join(moved[:4]) or "no input files found"}: film it again'
    return 'PASS', f'made from the current {len(now)} input files'


def hook_text_fit(v, ctx):
    page = ctx['cut'].parent / 'hook.html'
    if not page.is_file(): return 'FAIL', f'no hook.html beside the cut ({page}): render_video.py --opening builds it'
    out = STAMP_DIR() / f'{pathlib.Path(v).name}.textfit_hook.json'; out.parent.mkdir(parents=True, exist_ok=True)
    return tool('', 'text_fit.py', lambda v_, c: ['hook', v_, page, out])(v, ctx)


def opening_cut(v, ctx):
    r, why = sh([sys.executable, QA / 'opening_check.py', ctx['cut'], '--video-dir', v], env=ctx.get('env'), timeout=1800)
    if r is None: return 'FAIL', why
    if r.returncode == 0: return 'PASS', ' | '.join(l for l in r.stdout.splitlines() if l.startswith(('PACE', 'LOUDNESS', 'NUMBER HOLDS')))[:200]
    bad = [l for l in (r.stdout + r.stderr).splitlines() if 'FAIL' in l]
    return 'FAIL', (' | '.join(bad) or last(r.stdout + r.stderr))[:200]


def screens_reviewed(v, ctx):
    sys.path.insert(0, str(QA)); import versions
    s = versions.review_status(pathlib.Path(v), 'fact_review'); name = s['file'].name if s['file'] else 'none'
    if s['state'] != 'current' or s['verdict'] is not True: return 'FAIL', f'no current passing fact review of the screens (newest: {name}, {s["state"]}): python3 scripts/review.py launch fact content/{pathlib.Path(v).name}'
    ok, why = versions.tool_saved(pathlib.Path(v), 'fact', s['file'])
    return ('PASS', f'{name} read the screens as they are now') if ok else ('FAIL', why)


def opening_checks(v, ctx):
    ok = bool(ctx.get('cut')) and ctx['cut'].is_file()
    why = 'no opening film: --cut WORK/opening-test.mp4 (render_video.py --opening makes it)'
    def need(fn): return fn if ok else (lambda v_, c: ('FAIL', why))
    text = checks(v, 'script')      # everything the script stage runs: the reviewer reads the same text files, and none of it needs the voice or the pictures
    return text + [(n, fn, True, '') for n, fn in (('opening_check', need(opening_cut)), ('made_from', need(made_from)), ('hook text_fit', need(hook_text_fit)),
                                           ('contract voice', contract('voice')), ('screens reviewed', screens_reviewed),
                                           *[(n, tool(n, f'{n}.py', lambda v_, c: [v_, '--quiet'])) for n in ('archive_sources', 'ai_disclosure')])]


def checks(v, stage):
    """-> [(name, fn, applicable?, why not)] for the stage (the opening stage: opening_checks)."""
    spec, claims = has(v, 'visuals/spec.py'), has(v, 'claims.yaml')
    scene = has(v, 'visuals/SCENES.yaml')      # the film is built from it: a check that reads only spec.py would judge another film
    drawn, note = spec and not scene, 'reads spec.py; this film is built from visuals/SCENES.yaml (contract render says SCENE-UNMEASURED)' if scene else 'no visuals/spec.py yet'
    rows = [('placeholders', placeholders, any(has(v, n) for n in DOCS), 'no brief.md, outline.md or metadata.json'),
            ('ai_tells', tool('ai_tells', 'ai_tells.py', lambda v_, c: [v_ / 'script.md'], ai_tells_ok), True, ''),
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


def run(folder, stage, serial=False, cut=None):
    v = pathlib.Path(folder).resolve()
    ctx = {'env': {'PYTHONPATH': os.pathsep.join(filter(None, [str(v / 'visuals'), os.environ.get('PYTHONPATH', '')]))}}
    if stage == 'opening':      # one heavy job at a time (heavylock), and wait for another agent's rather than fail at once
        ctx['cut'] = pathlib.Path(cut).resolve() if cut else None; serial = True
        ctx['env']['YS_HEAVY_WAIT'] = os.environ.get('YS_HEAVY_WAIT') or '900'
    todo = opening_checks(v, ctx) if stage == 'opening' else checks(v, stage); results = {}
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
    pos = [x for x in a if not x.startswith('--') and (a.index(x) == 0 or a[a.index(x) - 1] not in ('--stage', '--cut'))]
    cut = a[a.index('--cut') + 1] if '--cut' in a and a.index('--cut') + 1 < len(a) else None
    stage = a[a.index('--stage') + 1] if '--stage' in a and a.index('--stage') + 1 < len(a) else None
    if stage is not None and stage not in STAGES: print('precheck: --stage is script, opening, pictures or render', file=sys.stderr); return 2
    if len(pos) != 1: print('usage: precheck.py content/<folder> [--stage script|opening|pictures|render] [--cut FILM]', file=sys.stderr); return 2
    v = pathlib.Path(pos[0]); v = v if v.is_absolute() else (ROOT / v if (ROOT / v).is_dir() else ROOT / 'content' / v); v = v.resolve()
    if not (v / 'script.md').is_file(): print(f'precheck: {pos[0]} is not a video folder (no script.md)', file=sys.stderr); return 2
    stage = stage or ('pictures' if has(v, 'visuals/spec.py') else 'script')
    if stage == 'opening' and cut is None and (ROOT / 'WORK/opening-test.mp4').is_file(): cut = str(ROOT / 'WORK/opening-test.mp4')
    t0 = time.time(); rows = run(v, stage, '--serial' in a, cut)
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
        rec = dict(video=v.name, stage=stage, result='FAIL' if fails else 'PASS', hash=h, head=git('rev-parse', 'HEAD').stdout.strip(), when=clock.stamp(), ts=time.time(), rows=[[n, s] for n, s, *_ in rows])
        if stage == 'opening': rec['cut_sha'] = file_sha(cut)
        rec['local'] = local_sha(v)
        f = last_path(v, stage); f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text(json.dumps(dict(rec, fails=len(fails), total=len(rows)), indent=1))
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
