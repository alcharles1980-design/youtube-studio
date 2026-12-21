"""Build a video's body picture plan in parts, by several art-directors at once, then join it into ONE visuals/spec.py.
(19 Dec 2026, Albert: "comprehensively review these processes and optimize them starting from now"; channel/ENGINE.md section "Parallel parts".)

usage:
  python3 scripts/spec_join.py status FOLDER              the parts, their ranges, what is missing, whether spec.py is joined
  python3 scripts/spec_join.py check FOLDER NN            one part on its own: RANGE, one entry per paragraph, one step per sentence,
                                                          backgrounds and cover pictures exist, every number drawn is in the script or the
                                                          ledger, quotes are held, and the plan's long holds inside the part (estimated
                                                          timings). Exit 1 on any FAIL.
  python3 scripts/spec_join.py stills FOLDER NN [--estimate]
                                                          contact sheets of that part's paragraphs, early and late in each (the other parts
                                                          drawn as plain pages), in content/zz-<folder>-pNN/sheets/. Uses the real
                                                          voice/sentences.json when there is one, else estimated timings (--estimate forces them).
  python3 scripts/spec_join.py join FOLDER [--dry-run]    every part -> one literal SPEC at the end of visuals/spec.py (checked by running it);
                                                          the part files are then removed (git history keeps them). From then on spec.py is
                                                          edited directly, by the art-director, as before.

The part file (visuals/parts/NN_name.py, NN = 01, 02, ...; written by one art-director, read by nobody else's part):
  RANGE = (first, last)          body indexes, inclusive (0 = the first script paragraph after the hook)
  ENTRIES = [dict(bg=..., cam=..., steps=[[...], ...]), ...]     one per paragraph in RANGE, in order
  It runs after spec.py's HEADER (everything above its first top-level `def build_spec` or `SPEC =`), so the header's helpers and
  constants are names it uses directly: no import line. Any other top-level name a part defines starts with _pNN_ (two parts never clash).

Why one spec.py at the end: every check reads spec.py's TEXT (versions.py's Screen sha, which makes fact and opening reviews go stale;
fact_diff.py's on-screen words; review_pack.py; evals.py). A part left unjoined would be a screen no check reads, so contract_check
FAILs PICTURES while any part file is left in visuals/parts/.
"""
import ast, io, json, os, pathlib, re, runpy, shutil, subprocess, sys, tokenize

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts')); import clock  # noqa: E402  (the repo's one clock: tests/test_clock_use.py)
PART_GLOB = '[0-9][0-9]_*.py'
MARK = '# ==== BODY PICTURE PLAN: joined by scripts/spec_join.py'


def die(msg, code=2): print('SPEC JOIN: ' + msg, file=sys.stderr); sys.exit(code)


def folder_of(arg):
    v = pathlib.Path(arg)
    if not v.is_absolute(): v = (pathlib.Path.cwd() / v)
    v = v.resolve()
    if not (v / 'visuals/spec.py').is_file(): die(f'{arg}: no visuals/spec.py (the lead art-director writes its header first)')
    if not (v / 'voice/lines.json').is_file(): die(f'{arg}: no voice/lines.json (gate 5, the lines, comes before the pictures)')
    return v


def parts_of(v): return sorted((v / 'visuals/parts').glob(PART_GLOB)) if (v / 'visuals/parts').is_dir() else []


def part_file(v, nn):
    nn = f'{int(nn):02d}'; fs = [f for f in parts_of(v) if f.name.startswith(nn + '_')]
    if not fs: die(f'no visuals/parts/{nn}_*.py in {v.name} (parts there: {", ".join(f.name for f in parts_of(v)) or "none"})')
    if len(fs) > 1: die(f'two part files start with {nn}_: ' + ', '.join(f.name for f in fs))
    return fs[0]


def split_spec(text, path='spec.py'):
    """-> (header text, joined?) The header is everything above the first top-level `def build_spec` or assignment to SPEC."""
    joined = MARK in text
    tree = ast.parse(text, filename=str(path))
    cut = None
    for node in tree.body:
        if (isinstance(node, ast.FunctionDef) and node.name == 'build_spec') or (
                isinstance(node, (ast.Assign, ast.AnnAssign)) and any(isinstance(t, ast.Name) and t.id == 'SPEC' for t in (node.targets if isinstance(node, ast.Assign) else [node.target]))):
            cut = node.lineno - 1 - len([d for d in getattr(node, 'decorator_list', [])]); break
    if cut is None: die(f'{path}: no top-level `def build_spec` or `SPEC = ...` line: the header must end where the parts begin')
    if not joined:
        after = [n for n in tree.body if n.lineno - 1 >= cut and not (isinstance(n, ast.FunctionDef) and n.name == 'build_spec')
                 and not (isinstance(n, (ast.Assign, ast.AnnAssign)) and any(isinstance(t, ast.Name) and t.id == 'SPEC' for t in (n.targets if isinstance(n, ast.Assign) else [n.target])))]
        if after: die(f'{path}: line {after[0].lineno} comes after the point where the parts begin (`def build_spec` / `SPEC =`), so a join would drop it: move it above that line')
    lines = text.splitlines(keepends=True)
    return ''.join(lines[:cut]), joined


def header_ns(v):
    sp = v / 'visuals/spec.py'; header, joined = split_spec(sp.read_text(), sp)
    ns = {'__file__': str(sp), '__name__': 'spec_header', '__builtins__': __builtins__}
    try: exec(compile(header, str(sp), 'exec'), ns)
    except Exception as e: die(f'the header of visuals/spec.py does not run: {type(e).__name__}: {e}')
    if 'HOOK_PARAGRAPHS' not in ns: die('the header of visuals/spec.py has no HOOK_PARAGRAPHS (the number of script paragraphs that are the hook)')
    return ns, header, joined


def counts(v, hook):
    """Sentences per body index, from voice/lines.json (the one source for how a paragraph splits into sentences)."""
    rows = json.load(open(v / 'voice/lines.json')); per = {}
    for r in rows: per[r['p']] = per.get(r['p'], 0) + 1
    body = sorted(p for p in per if p >= hook)
    if not body: die('voice/lines.json has no paragraph after the hook')
    if body != list(range(hook, body[-1] + 1)): die(f'voice/lines.json skips a paragraph after the hook ({body[:3]}...{body[-3:]})')
    return [per[p] for p in body]


def run_part(ns0, f):
    text = f.read_text()
    if re.search(r'^\s*(from\s+spec\s+import|import\s+spec\b)', text, re.M): die(f'{f.name}: remove the `spec` import line: the header\'s names are already there (the part runs after the header)')
    ns = dict(ns0)
    try: exec(compile(text, str(f), 'exec'), ns)
    except Exception as e: return None, None, set(), f'{f.name} does not run: {type(e).__name__}: {e}'
    own = {k for k in ns if k not in ns0 or ns[k] is not ns0[k]} - {'RANGE', 'ENTRIES', '__builtins__'}
    return ns.get('RANGE'), ns.get('ENTRIES'), own, None


def structure(f, rng, ents, cnt, hook, v):
    """-> list of (level, message) for one part's shape."""
    out = []; name = f.name
    if not (isinstance(rng, tuple) and len(rng) == 2 and all(isinstance(x, int) for x in rng)):
        return [('FAIL', f'{name}: RANGE must be a tuple of two body indexes, e.g. RANGE = (18, 32); it is {rng!r}')]
    a, b = rng
    if not (0 <= a <= b < len(cnt)): out.append(('FAIL', f'{name}: RANGE {rng} is outside the body (indexes 0-{len(cnt) - 1})')); return out
    if not isinstance(ents, list): return out + [('FAIL', f'{name}: ENTRIES must be a list of dicts, one per paragraph')]
    want = b - a + 1
    if len(ents) != want: out.append(('FAIL', f'{name}: {len(ents)} entries for RANGE {rng}, which holds {want} paragraphs (one entry per paragraph, in order)'))
    bgs = {p.stem for p in (v / 'visuals/backgrounds').glob('*.jpg')} | {'paper'}
    for k, e in enumerate(ents[:want]):
        i = a + k; p = hook + i
        if not isinstance(e, dict): out.append(('FAIL', f'{name}: entry {k} (paragraph {p}) is not a dict')); continue
        if not isinstance(e.get('bg'), str): out.append(('FAIL', f'{name}: paragraph {p} has no bg (a background name)'))
        elif e['bg'] not in bgs: out.append(('FAIL', f'{name}: paragraph {p} uses background "{e["bg"]}", which is not in visuals/backgrounds/'))
        st = e.get('steps')
        if not isinstance(st, list) or not all(isinstance(s, list) for s in st): out.append(('FAIL', f'{name}: paragraph {p} steps must be a list of lists (one list per sentence)')); continue
        if len(st) > cnt[i]: out.append(('FAIL', f'{name}: paragraph {p} has {len(st)} steps but {cnt[i]} sentence(s): the extra steps are never shown'))
        elif len(st) < cnt[i]: out.append(('FAIL', f'{name}: paragraph {p} has {len(st)} steps but {cnt[i]} sentence(s): build.py needs one step per sentence (a step may be [])'))
        for s in st:
            for o in s:
                if not isinstance(o, dict) or 'k' not in o: out.append(('FAIL', f'{name}: paragraph {p} holds an overlay that is not a dict with a k (kind): {str(o)[:60]}')); continue
                for pic in re.findall(r'bg/([\w.-]+)\.jpg', json.dumps(o)):
                    if pic not in bgs: out.append(('FAIL', f'{name}: paragraph {p} shows the picture bg/{pic}.jpg, which is not in visuals/backgrounds/'))
    return out


def own_names(f, own, nn):
    bad = sorted(n for n in own if not n.startswith(f'_p{nn}_') and not n.startswith('__'))
    return [('FAIL', f'{f.name}: defines {", ".join(bad)} at the top level: name it _p{nn}_<name> (or put it inside ENTRIES) so two parts never clash')] if bad else []


# ---------------------------------------------------------------- check copies (content/zz-*, git-ignored) for the per-part checks and stills
def placeholder(n): return dict(bg='paper', cam=(1.0, 1.0, 0, 0), steps=[[] for _ in range(n)])


def full_spec(v, ns0, cnt, only=None):
    """-> list of entries: every part that runs (only `only` when given), plain pages for the rest. Raises nothing: a broken part is a plain page."""
    spec = [placeholder(n) for n in cnt]
    for f in parts_of(v):
        if only and f != only: continue
        rng, ents, _, err = run_part(ns0, f)
        if err or not isinstance(rng, tuple) or not isinstance(ents, list): continue
        a, b = rng
        if 0 <= a <= b < len(cnt) and len(ents) == b - a + 1: spec[a:b + 1] = ents
    return spec


def check_copy(v, nn, spec, ns0):
    """A git-ignored copy of the video folder whose spec.py is a literal SPEC (`spec`), backgrounds linked, no audio."""
    cc = v.parent / f'zz-{v.name}-p{nn}'
    if cc.exists(): shutil.rmtree(cc)
    # Only what the checks and the stills read (19 Dec 2026: a copied status.md carried Albert's words into a folder the ledger does not name, and
    # approve.py check, run by the pre-commit hook over every content/*/status.md, blocked the next commit). Never status.md, media.json or audits/.
    (cc / 'visuals').mkdir(parents=True); (cc / 'voice').mkdir()
    for rel_ in ('script.md', 'claims.yaml', 'metadata.json', 'voice/lines.json', 'voice/sentences.json', 'voice/hook_durs.json', 'voice/pronounce.json'):
        if (v / rel_).is_file(): shutil.copy(v / rel_, cc / rel_)
    os.symlink(v / 'visuals/backgrounds', cc / 'visuals/backgrounds')
    (cc / 'visuals/spec.py').write_text(f'# CHECK COPY made by scripts/spec_join.py: never edit, never commit (content/zz-* is git-ignored)\n'
                                       f'HOOK_PARAGRAPHS = {ns0["HOOK_PARAGRAPHS"]}\nSPEC = {spec!r}\n')
    return cc


def timings(cc, estimate):
    if estimate or not (cc / 'voice/sentences.json').exists():
        subprocess.run([sys.executable, str(ROOT / 'pipeline/qa/stills_prep.py'), 'timings', str(cc)], check=True, capture_output=True, text=True)
        return 'estimated (2.6 words a second)'
    return 'the real voice'


def para_spans(cc, hook):
    """-> {script paragraph: (t0, t1)} on the body clock, from the copy's sentences.json."""
    rows = json.load(open(cc / 'voice/sentences.json')); body = [r for r in rows if r['p'] >= hook]
    t00 = min(r['t0'] for r in body); sp = {}
    for r in body:
        a, b = r['t0'] - t00, r['t0'] - t00 + r['dur']
        lo, hi = sp.get(r['p'], (a, b)); sp[r['p']] = (min(lo, a), max(hi, b))
    return sp


def cmd_check(v, nn):
    ns0, _, joined = header_ns(v)
    if joined: die('spec.py is already joined: check the whole plan with python3 pipeline/qa/contract_check.py instead')
    hook = ns0['HOOK_PARAGRAPHS']; cnt = counts(v, hook); f = part_file(v, nn); nn = f.name[:2]
    rng, ents, own, err = run_part(ns0, f)
    res = [('FAIL', err)] if err else structure(f, rng, ents, cnt, hook, v) + own_names(f, own, nn)
    if not err and not any(l == 'FAIL' and ('RANGE' in m or 'entries for RANGE' in m) for l, m in res):
        a, b = rng; mine = set(range(hook + a, hook + b + 1))
        cc = check_copy(v, nn, full_spec(v, ns0, cnt, only=f), ns0)
        sys.path.insert(0, str(ROOT / 'pipeline/qa')); import contract_check, plan_holds
        spoken, _, raw = contract_check.read_script(cc / 'script.md')
        got = []; contract_check.check_pictures(cc, spoken, raw, lambda lvl, msg: got.append((lvl, msg)))
        for lvl, msg in got:
            m = re.search(r'paragraph (\d+)', msg)
            if lvl == 'FAIL' and m and int(m.group(1)) in mine: res.append((lvl, msg))
        how = timings(cc, True)
        sp = para_spans(cc, hook)
        full = runpy.run_path(str(cc / 'visuals/spec.py'))
        for h in plan_holds.holds(full['SPEC'], json.load(open(cc / 'voice/sentences.json')), hook):
            p = next((q for q, (lo, hi) in sp.items() if lo - 1e-3 <= h['t0'] < hi), None)
            if p in mine and h['level'] in ('FAIL', 'WARN'):
                res.append(('WARN', f"HOLDS (timings {how}): paragraph {p} holds one picture {h['span']} s{' into the chapter break' if h['into_chapter'] else ''}: add a step or a frac reveal"))
        shutil.rmtree(cc, ignore_errors=True)
    fails = [m for l, m in res if l == 'FAIL']
    for l, m in res: print(f'{l:4}  {m}')
    if not res: print(f'PASS  {f.name}: RANGE {rng}, {len(ents)} entries, every check above passed')
    elif not fails: print(f'PASS  {f.name}: nothing failed (WARNs above are estimates: look at them in the stills)')
    sys.exit(1 if fails else 0)


def cmd_stills(v, nn, estimate):
    ns0, _, joined = header_ns(v)
    if joined: die('spec.py is already joined: film stills with render_video.py ... --stills')
    hook = ns0['HOOK_PARAGRAPHS']; cnt = counts(v, hook); f = part_file(v, nn); nn = f.name[:2]
    rng, ents, own, err = run_part(ns0, f)
    if err: die(err)
    bad = [m for l, m in structure(f, rng, ents, cnt, hook, v) if l == 'FAIL']
    if bad: die('fix these first (python3 scripts/spec_join.py check):\n  ' + '\n  '.join(bad))
    a, b = rng
    cc = check_copy(v, nn, full_spec(v, ns0, cnt, only=f), ns0); how = timings(cc, estimate)
    work = cc / 'work'; eng = ROOT / 'pipeline/render/engine'
    subprocess.run([sys.executable, str(eng / 'build.py'), str(cc), str(work)], check=True)
    paras = json.loads(re.search(r', PARAS=(\[.*?\]), FACE=', (work / 'page.html').read_text(), re.S).group(1))
    ts = [round(p['t0'] + (p['t1'] - p['t0']) * fr, 2) for p in paras[a:b + 1] for fr in (.35, .9)]
    subprocess.run([sys.executable, str(eng / 'shoot.py'), str(work / 'page.html'), str(work / 'stills'), '--stills', *map(str, ts)], check=True)
    from PIL import Image, ImageDraw, ImageFont
    out = cc / 'sheets'; out.mkdir(exist_ok=True)
    font = ImageFont.load_default(size=34) if hasattr(ImageFont, 'load_default') else None
    items = []
    for j, p in enumerate(paras[a:b + 1]):
        for fr, wh in ((.35, 'early'), (.9, 'late')):
            t = round(p['t0'] + (p['t1'] - p['t0']) * fr, 2); items.append((f'P{hook + a + j} {wh}', work / 'stills' / f'still_{t}.jpg'))
    sheets = []
    for n in range(0, len(items), 6):
        W, H = 640, 360; img = Image.new('RGB', (W * 2, H * 3), 'white')
        for k, (lab, fp) in enumerate(items[n:n + 6]):
            if fp.exists(): img.paste(Image.open(fp).resize((W, H)), ((k % 2) * W, (k // 2) * H))
            ImageDraw.Draw(img).text(((k % 2) * W + 10, (k // 2) * H + 8), lab, fill='red', font=font, stroke_width=3, stroke_fill='white')
        s = out / f'p{nn}_{n // 6:02d}.jpg'; img.save(s, quality=88); sheets.append(s)
    print(f'stills of {f.name} (paragraphs {hook + a}-{hook + b}; timings {how}); full-size frames in {work / "stills"}:')
    for s in sheets: print('  ' + str(s))
    print('Look at every sheet (the Read tool shows a picture). The check copy is git-ignored; delete it when done: rm -rf ' + str(cc))


def rename_tokens(text, mapping):
    """Rename top-level NAME tokens (ENTRIES, RANGE) without touching strings or comments."""
    toks = [t for t in tokenize.generate_tokens(io.StringIO(text).readline) if t.type == tokenize.NAME and t.string in mapping]
    lines = text.splitlines(keepends=True)
    for t in sorted(toks, key=lambda t: t.start, reverse=True):
        (r, c), (_, c2) = t.start, t.end; ln = lines[r - 1]; lines[r - 1] = ln[:c] + mapping[t.string] + ln[c2:]
    return ''.join(lines)


def cmd_join(v, dry):
    sp = v / 'visuals/spec.py'; ns0, header, joined = header_ns(v)
    if joined: die('spec.py is already joined (it holds the joined plan): edit spec.py directly')
    hook = ns0['HOOK_PARAGRAPHS']; cnt = counts(v, hook); fs = parts_of(v)
    if not fs: die('no part files in visuals/parts/')
    errs, got = [], []
    for f in fs:
        nn = f.name[:2]; rng, ents, own, err = run_part(ns0, f)
        if err: errs.append(err); continue
        errs += [m for l, m in structure(f, rng, ents, cnt, hook, v) + own_names(f, own, nn) if l == 'FAIL']
        got.append((f, nn, rng, ents, own))
    seen = {}
    for f, nn, rng, ents, own in got:
        for n in own:
            if n in seen: errs.append(f'{f.name} and {seen[n]} both define {n}')
            seen[n] = f.name
    if not errs:
        ranges = sorted((rng, f.name) for f, nn, rng, ents, own in got); nxt = 0
        for (a, b), name in ranges:
            if a != nxt: errs.append(f'{name} starts at body index {a}, but the parts before it end at {nxt - 1}: ' + ('a gap' if a > nxt else 'an overlap'))
            nxt = max(nxt, b + 1)
        if nxt != len(cnt): errs.append(f'the parts end at body index {nxt - 1}, but the body has {len(cnt)} paragraphs (0-{len(cnt) - 1}): a part is missing')
    if errs: die('not joined; fix these first:\n  ' + '\n  '.join(errs), 1)
    got.sort(key=lambda g: g[2][0]); day = clock.today().isoformat()
    body = [f'{MARK} on {day} from visuals/parts/ ({len(got)} parts, {len(cnt)} entries). Edit this file from now on;',
            '#      the part files are in git history (git log --diff-filter=D -- visuals/parts/). ====', '']
    for f, nn, (a, b), ents, own in got:
        body.append(f'# ---- part {f.name}: body indexes {a}-{b} (script paragraphs {hook + a}-{hook + b})')
        body.append(rename_tokens(f.read_text(), {'ENTRIES': f'_PART_{nn}', 'RANGE': f'_RANGE_{nn}'}).rstrip('\n')); body.append('')
    body.append('SPEC = ' + ' + '.join(f'_PART_{nn}' for _, nn, _, _, _ in got)); body.append('')
    new = header.rstrip('\n') + '\n\n' + '\n'.join(body)
    tmp = sp.with_name('.spec_join_tmp.py'); tmp.write_text(new)
    try:
        ran = runpy.run_path(str(tmp))
        whole = [e for _, _, _, ents, _ in got for e in ents]
        if len(ran.get('SPEC', [])) != len(cnt) or repr(ran['SPEC']) != repr(whole): die('the joined spec.py does not reproduce the parts (nothing written): ' + str(len(ran.get('SPEC', []))) + ' entries', 1)
        if ran.get('HOOK_PARAGRAPHS') != hook: die('the joined spec.py lost HOOK_PARAGRAPHS (nothing written)', 1)
    except SystemExit: tmp.unlink(); raise
    except Exception as e: tmp.unlink(); die(f'the joined spec.py does not run (nothing written): {type(e).__name__}: {e}', 1)
    if dry:
        tmp.unlink(); print(f'DRY RUN: would join {len(got)} parts into {len(cnt)} entries ({len(new.splitlines())} lines in spec.py) and remove ' + ', '.join(f.name for f, *_ in got)); return
    os.replace(tmp, sp)
    for f, *_ in got: f.unlink()          # files only: the join never writes the git index, which other agents share (19 Dec 2026 review, finding 4)
    rd = v / 'visuals/parts/README.md'
    if rd.exists() and not rd.read_text().startswith('JOINED'): rd.write_text(f'JOINED into visuals/spec.py on {day} by scripts/spec_join.py ({len(cnt)} entries): edit spec.py from now on; the notes below are history.\n\n' + rd.read_text())
    print(f'JOINED {len(got)} parts into visuals/spec.py: SPEC has {len(cnt)} entries (one per body paragraph). The part files are removed (not yet committed).')
    print(f'Commit it (the showrunner): bash scripts/step_done.sh "joined the picture parts into spec.py" --add content/{v.name}/visuals/spec.py --add content/{v.name}/visuals/parts --agent art-director')
    print(f'Then: python3 pipeline/qa/contract_check.py content/{v.name} --stage render, the stills (render_video.py ... --stills) and the pictures review.')


def cmd_status(v):
    ns0, _, joined = header_ns(v); hook = ns0['HOOK_PARAGRAPHS']; cnt = counts(v, hook)
    literal = not joined and not parts_of(v) and not re.search(r'^def build_spec\b', (v / 'visuals/spec.py').read_text(), re.M)
    if literal: print(f'{v.name}: spec.py is one plan written in a single file (no parts): nothing to join; check it with python3 pipeline/qa/contract_check.py content/{v.name} --stage render'); return
    print(f'{v.name}: {len(cnt)} body paragraphs (script paragraphs {hook}-{hook + len(cnt) - 1}); spec.py ' + ('JOINED' if joined else 'not joined yet'))
    have = set()
    for f in parts_of(v):
        rng, ents, own, err = run_part(ns0, f)
        if err: print(f'  {f.name}: does not run ({err})'); continue
        ok = isinstance(rng, tuple) and len(rng) == 2 and isinstance(ents, list)
        print(f'  {f.name}: RANGE {rng}, {len(ents) if isinstance(ents, list) else "?"} entries' + ('' if ok else ' (malformed: run check)'))
        if ok: have |= set(range(rng[0], rng[1] + 1))
    left = [i for i in range(len(cnt)) if i not in have]
    if not joined: print('  body indexes with no part yet: ' + (', '.join(map(str, left)) if left else 'none (ready to join: python3 scripts/spec_join.py join content/' + v.name + ')'))


if __name__ == '__main__':
    a = sys.argv[1:]
    if not a or a[0] in ('-h', '--help') or a[0] not in ('status', 'check', 'stills', 'join') or len(a) < 2: print(__doc__); sys.exit(0 if a[:1] in (['-h'], ['--help']) else 2)
    v = folder_of(a[1])
    if a[0] == 'status': cmd_status(v)
    elif a[0] == 'join': cmd_join(v, '--dry-run' in a)
    elif len(a) < 3: die(f'{a[0]} needs the part number, e.g. python3 scripts/spec_join.py {a[0]} content/{v.name} 02')
    elif a[0] == 'check': cmd_check(v, a[2])
    else: cmd_stills(v, a[2], '--estimate' in a)
