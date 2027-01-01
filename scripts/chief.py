#!/usr/bin/env python3
"""The chief of staff: decides routine matters for Albert inside his written mandate, never as him (Albert, 31 Dec 2026 23:57 ET: "Build out option 2"; docs/CHIEF_OF_STAFF.md).

  python3 scripts/chief.py queue                     what waits: what the chief may decide now, and what is Albert's
  python3 scripts/chief.py may <ask-id | kind>       may it decide this? (exit 0 yes, 3 Albert's)

Three ways to decide, and no other. Each also needs --why "..." --evidence "<a file or command, and what it says>" --undo "<how to take it back>" [--sure high|medium]
  1. decide --ask ID                                                            a question of ops/asks.yaml that the mandate sorts to the chief: our written suggestion, word for word
  2. decide --video content/<folder> --review cold|viewer|pictures --answer accept|another-round       a review that used up its rounds (an opening: another-round only)
  3. decide --video content/<folder> --kind pictures --options "A || B" --pick 1                        one of two or more picture files of the video (never a title or a thumbnail: those are Albert's)
     decide --kind work_order --options "A || B" --pick 2                                              which branch or video folder goes first

  python3 scripts/chief.py reverse D-xxxx --words "<Albert's exact words>" --source "<where and when>"      his word wins; the matter is his again
  python3 scripts/chief.py brief [--sent]            the one daily message: decided since the last one sent, his to decide, track record (--sent: it has gone out)
  python3 scripts/chief.py list | record | check     every standing decision | how often it was right | the mandate, the log and the sorting are sound
  python3 scripts/chief.py off "<why>"               every decision goes back to Albert at once in this copy, and everywhere once merged (only his words switch it on again)

Where its authority comes from: ops/mandate.yaml AS IT STANDS ON origin/main, after a fresh review. An edit here can only take authority away. Spending is no decision here: the paid launcher
holds the limits. Each decision is one file, ops/chief/D-xxxx.json: "decided under mandate", the reason, the evidence and the way back. Files are only ever added. What is READ (by the engine, the
pages, the guards) is this copy's own files, so a fetch changes nothing here; what is DECIDED is checked against main as well."""
import hashlib, json, os, pathlib, re, subprocess, sys, time
ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'scripts'))
import clock

MANDATE, LOG, BACKTEST, TRUSTED = 'ops/mandate.yaml', 'ops/chief', 'ops/chief_backtest.json', 'refs/remotes/origin/main'
WORDS = 'Build out option 2'                    # what he said; also in memory/DECISIONS.md, or there is no mandate
CHIEF = ('review_round', 'script_accept', 'pictures', 'work_order', 'housekeeping', 'process_fix')      # every other kind is Albert's, whatever a file says
REVERSE_AFTER, EXAM_MIN, EXAM_OF = 2, .8, 5     # floors: two of a kind's last ten reversed, or under 80% of five or more past answers, and the kind is his again
NOT_HIM = re.compile(r"\bAlbert(?:'s| has| had)?(?: \w+){0,2} (?:said|says|approve[sd]?|agree[sd]?|confirm(?:ed|s)|decide[sd]?|accept(?:ed|s)|yes)\b|\bhe (?:\w+ ){0,2}(?:approved|agreed|confirmed|accepted)\b|on behalf of|\*\*Albert", re.I)
NO_WAY_BACK = re.compile(r"can(?:no| no|')t be (?:undone|taken back|reversed|restored)|no way back|irreversibl|not reversible|impossible|^\s*(?:none|nothing|n/a)\b", re.I)


class No(Exception):
    """not the chief's to decide, or not decided well enough"""


def git(*a):
    try: r = subprocess.run(['git', *a], cwd=ROOT, capture_output=True, text=True)
    except OSError: return None
    return r.stdout if r.returncode == 0 else None


def on_main(rel): return git('show', f'{TRUSTED}:{rel}')


def here(rel): return (ROOT / rel).read_text() if (ROOT / rel).is_file() else None


_kept = {}
def _yaml(text):
    if text not in _kept:
        try: import yaml; m = yaml.safe_load(text)
        except Exception as e: raise No(f'ops/mandate.yaml cannot be read ({type(e).__name__}): everything is Albert\'s')
        if not isinstance(m, dict) or not all(isinstance(m.get(k), t) for k, t in (('id', str), ('status', str), ('words', str), ('kinds', dict), ('asks', dict))): raise No('ops/mandate.yaml is not complete: everything is Albert\'s')
        _kept[text] = m
    return _kept[text]


def _ours(m):
    """-> {kind} and {ask: kind} a mandate gives the chief; a kind the code does not know is Albert's"""
    kinds = {k: v for k, v in m['kinds'].items() if k in CHIEF and isinstance(v, dict) and v.get('lane') == 'chief'}
    return kinds, {i: k for i, k in m['asks'].items() if k in kinds}


def _sound(m):
    if m['status'] != 'on': raise No('the mandate is off: everything is Albert\'s')
    if m['words'] != WORDS or WORDS not in (here('memory/DECISIONS.md') or ''): raise No('his words that gave the mandate are not in memory/DECISIONS.md: it does not count')


def here_mandate():
    """this copy's mandate: what the engine and the pages read (they must not change when only origin/main moves)"""
    t = here(MANDATE)
    if t is None: raise No('ops/mandate.yaml is not in this copy: everything is Albert\'s')
    m = _yaml(t); _sound(m); kinds, asks = _ours(m); return dict(m, kinds=kinds, asks=asks)


def mandate():
    """-> the mandate to DECIDE under: main's, minus whatever this copy has taken away"""
    t = on_main(MANDATE)
    if t is None: raise No('there is no mandate on main: everything is Albert\'s until it is merged after a review')
    b = here_mandate(); a = _yaml(t); _sound(a); kinds, asks = _ours(a)
    return dict(a, kinds={k: v for k, v in kinds.items() if k in b['kinds']}, asks={i: k for i, k in asks.items() if b['asks'].get(i) == k})


def _read(name, text):
    try:
        r = json.loads(text); r['what'], r['at']
        if r['what'] == 'decide': r['id'], r['kind'], r['key'], r['choice']
        if r['what'] == 'reverse': r['of'], r['key'], r['kind'], r['words']
        return r
    except (ValueError, KeyError, TypeError): raise No(f'ops/chief/{name} cannot be read: mend it first, nothing is decided on a broken log')


def rows(main=False):
    """every decision, reversal and sent message of this copy; main=True adds what main holds (so a file deleted here still counts when deciding)"""
    out = {f.name: f.read_text() for f in sorted((ROOT / LOG).glob('*.json'))} if (ROOT / LOG).is_dir() else {}
    if main:
        for p in (git('ls-tree', '--name-only', TRUSTED, LOG + '/') or '').split():
            if p.endswith('.json'): out.setdefault(pathlib.Path(p).name, on_main(p) or '')
    return [_read(n, t) for n, t in sorted(out.items())]


def reversed_keys(rs): return {r['key']: r for r in rs if r['what'] == 'reverse'}


def in_order(rs): return sorted(rs, key=lambda r: (r.get('ns', 0), r['at'], r.get('id', '')))      # oldest first: a file's name says nothing about when it was written


def same_matter(a, b):
    """do two rows speak about one matter? The same key; picks of one video (or of the order of work) that share a thing; the same review box of one video"""
    return a['key'] == b['key'] or bool((a.get('video'), a['kind']) == (b.get('video'), b['kind']) and set(a.get('options') or []) & set(b.get('options') or [])) or bool(a.get('sec') and (a.get('video'), a['sec']) == (b.get('video'), b.get('sec')))


def taken_back(r, rs):
    """-> the reversal that covers this decision, or None. On a review box it covers every later decision until EVERY review that had run then has run again."""
    for b in rs:
        if b['what'] == 'reverse' and same_matter(r, b) and not (r.get('sec') and r['key'] != b['key'] and all(r['counts'].get(k, 0) > n for k, n in (b.get('counts') or {}).items() if n)): return b
    return None


def overtaken(r):
    """Albert has answered the same matter himself since: his answer is the one in force"""
    import engine
    if r['kind'] == 'pictures' and r.get('options'): return bool(his_word_covers(ROOT / r['video'], '6', r['rounds']))      # a word from before the last round leaves the pick standing
    if r.get('ask'): return any(a['id'] == r['ask'] and a['status'] == 'answered' for a in engine.load_asks(chief=False))
    if r.get('sec'): return bool(his_word_covers(ROOT / r['video'], r['sec'], r['counts']))
    return False


def standing():
    """-> {id: decision} in force in this copy: inside its mandate, not reversed (taken_back), not answered by Albert since, and not replaced by a newer pick among some of the same things"""
    m = here_mandate(); rs = rows()
    ok = lambda r: r['kind'] in m['kinds'] and (not r.get('ask') or m['asks'].get(r['ask']) == r['kind']) and (not r.get('sec') or r['kind'] in ('review_round', 'script_accept'))
    live = [r for r in in_order(rs) if r['what'] == 'decide' and ok(r) and not taken_back(r, rs)]
    split = {r['key'] for r in live if any(x['key'] == r['key'] and x['choice'] != r['choice'] for x in live)}      # two branches decided the same matter differently: neither counts
    newest = lambda n, r: not any(same_matter(r, x) for x in live[n + 1:]) if r.get('options') else not any(x['key'] == r['key'] for x in live[:n])      # a pick: the newest; the same answer given on two branches: once
    return {r['id']: r for n, r in enumerate(live) if r['key'] not in split and newest(n, r) and not overtaken(r)}


def delegated_asks():
    """-> {ask id: decision} the chief has answered. engine.load_asks reads this; no mandate, or a broken log, gives none (the question is Albert's again)."""
    try:
        m = here_mandate(); rs = rows(); gone = reversed_keys(rs); got = {}
        for r in rs:
            if r['what'] == 'decide' and r.get('ask') and r['key'] not in gone and m['asks'].get(r['ask']) == r['kind']: got.setdefault(r['ask'], []).append(r)
        return {i: v[0] for i, v in got.items() if len({r['choice'] for r in v}) == 1}
    except No: return {}


def round_words(video, sec):
    """for engine.gate_decision: this video's decisions on one rounds box, in its own shape and under the chief's own name (the engine itself leaves out what Albert's word covers)"""
    import datetime
    try: m = here_mandate(); rs = rows()
    except No: return []
    mine = [r for r in in_order(rs) if r['what'] == 'decide' and r.get('sec') == sec and not taken_back(r, rs) and r['kind'] in m['kinds'] and pathlib.Path(r.get('video') or '').name == video]
    mine = [r for r in mine if not any(x['key'] == r['key'] and x['choice'] != r['choice'] for x in mine)]      # two different answers on one matter: neither counts
    return [dict(date=datetime.date.fromisoformat(r['at'][:10]), yn='yes' if r['answer'] == 'accept' else 'no', words=f'{r["id"]}: {r["choice"]}', counts=r['counts'], by=f'the chief of staff ({r["id"]})')
            for r in mine]


def record():
    """-> {kind: (decided, reversed among its last 10)}"""
    rs = rows(main=True); gone = reversed_keys(rs); by = {}
    for r in sorted({r['key']: r for r in rs if r['what'] == 'decide'}.values(), key=lambda r: r['at']): by.setdefault(r['kind'], []).append(r['key'] in gone)
    return {k: (len(v), sum(v[-10:])) for k, v in by.items()}


def tested():
    try: return {k: (v['right'], v['of']) for k, v in json.loads(on_main(BACKTEST) or '')['kinds'].items()}
    except (ValueError, KeyError, TypeError): return {}


def may(kind):
    """-> the mandate, or raises No with the reason it is Albert's."""
    m = mandate()
    if kind not in m['kinds']: raise No(f'{kind or "what is not sorted in the mandate"} is Albert\'s')
    n, back = record().get(kind, (0, 0))
    if back >= REVERSE_AFTER: raise No(f'{kind} went back to Albert: he reversed {back} of its last {min(n, 10)} decisions')
    right, of = tested().get(kind, (0, 0))
    if of >= EXAM_OF and right / of < EXAM_MIN: raise No(f'{kind} is Albert\'s for now: it guessed only {right} of {of} of his past answers')
    return m


def last(video, kind):
    """the newest counted round of this review kind, or None"""
    import engine
    rows = engine.kind_rows(pathlib.Path(video).name, kind); return rows[-1] if rows else None


def script_ready(video):
    """his standing rule of 31 Dec 2026: 83 or more, this draft's facts PASS, the viewer test PASS"""
    v = pathlib.Path(video)
    if not (v / 'script.md').is_file(): raise No(f'{v.name} has no script.md')
    sys.path.insert(0, str(ROOT / 'pipeline/qa')); import versions
    cold, view, fact = last(v, 'cold'), last(v, 'viewer'), versions.review_status(v, 'fact_review'); bad = []
    score = str((cold or {}).get('score') or '')
    if not score.isdigit() or int(score) < 83: bad.append(f'score {score or "unknown"} (83 needed)')
    if fact['state'] not in ('current', 'stalescreen') or fact['verdict'] is not True: bad.append('no passing fact check of this draft')
    if (view or {}).get('verdict') != 'PASS': bad.append('the viewer test is not a pass')
    if bad: raise No('the script does not meet his standard: ' + '; '.join(bad))


def his_word_covers(v, sec, counts):
    """Albert's last word on this rounds box when it was said with as many rounds behind it as `counts`, for ANY review the box holds (cold and viewer share one): then it stands. -> it, or None"""
    import engine
    words = engine.decision_words(v, sec)
    if not words: return None
    w = words[-1]
    for k, n in counts.items():
        if n and w['counts'].get(k, sum(1 for x in engine.round_dates(v, k) if x <= w['date'].isoformat())) >= n: return w
    return None


def his_question(v, m, about):
    """an open question of his about this video that the chief may not go round -> its id, or None"""
    import engine
    for a in engine.load_asks(chief=False):
        if a['status'] == 'open' and a.get('video') == v.name and a['id'] not in m['asks'] and (a.get('stop') or about(a)): return a['id']
    return None


def round_rule(video, review, answer, evidence):
    """What must be true before the chief accepts a reviewed piece, or allows one more round. -> (kind, section, counts now)"""
    import engine
    if review not in engine.ROUNDS_BOX or answer not in ('accept', 'another-round'): raise No(f'--review {"|".join(engine.ROUNDS_BOX)} and --answer accept|another-round')
    v = folder(video); sec = engine.ROUNDS_BOX[review][0]; d = engine.gate_decision(v, sec); n = d['rounds'][review]
    w = his_word_covers(v, sec, d['rounds']); box = engine.decision_text(v, sec) or ''
    if w: raise No(f'his own last word on it stands ({w["date"]}, {w["yn"]}): "{w["words"][:60]}"')
    q = his_question(v, mandate(), lambda a: a.get('covers') and a['covers'] in box)
    if q: raise No(f'he has an open question about it: {q}')
    if answer == 'another-round':
        if n < d['limit']: raise No(f'the {review} review has used {n} of {d["limit"]} rounds: run the next one, no decision is needed')
        if n > d['limit']: raise No(f'{n} rounds are used and the limit is {d["limit"]}: more than one extra is his call')
        return 'review_round', sec, engine.rounds_snapshot(v, sec)
    if review == 'opening': raise No('an opening is passed by a fresh review or by Albert, never accepted over its findings')
    if review in ('cold', 'viewer'): script_ready(v); return 'script_accept', sec, engine.rounds_snapshot(v, sec)
    if n < d['limit']: raise No(f'the {review} review has used {n} of {d["limit"]} rounds: a review passes it, not a decision')
    r = last(v, review) or {}; real = str(r.get('real') or '')
    if r.get('verdict') != 'PASS':
        if not real.isdigit() or int(real) > 2: raise No(f'the last {review} review found {real or "an unknown number of"} REAL problems: at most 2, all fixed, can be accepted without another look')
        if not any(subprocess.run(['git', 'cat-file', '-e', x + '^{commit}'], cwd=ROOT, capture_output=True).returncode == 0 for x in re.findall(r'\b[0-9a-f]{7,40}\b', evidence or '')): raise No('--evidence must name the commit that fixed what the last review found')
    return 'review_round', sec, engine.rounds_snapshot(v, sec)


def folder(video):
    p = pathlib.PurePosixPath(str(video or '').strip('/')); v = ROOT / p
    if len(p.parts) != 2 or p.parts[0] != 'content' or p.parts[1].startswith('_') or not (v / 'status.md').is_file(): raise No('--video content/<folder> of a real video is needed')
    return v


def things(options):
    """one spelling for one thing: ./a/b.jpg is a/b.jpg, origin/x is x"""
    return [os.path.normpath(' '.join(x.split())).removeprefix('origin/') for x in str(options or '').split('||') if x.strip()]


def choose(kind, options, pick, video):
    """One of two or more things that already exist. -> (what it was about, the choice)"""
    opts = things(options)
    if len(opts) < 2 or len(set(opts)) != len(opts): raise No('--options "A || B": two or more different things')
    if not str(pick).isdigit() or not 1 <= int(pick) <= len(opts): raise No(f'--pick 1 to {len(opts)}')
    if kind == 'work_order':
        refs = set((git('for-each-ref', '--format=%(refname:short)', 'refs/heads', 'refs/remotes/origin') or '').split())
        bad = [o for o in opts if not (o in refs or f'origin/{o}' in refs or (re.fullmatch(r'content/[^_/][^/]*', o) and (ROOT / o / 'status.md').is_file()))]
        if bad: raise No(f'not a branch or a video folder: {bad[0]}')
        return 'what goes first: ' + ' or '.join(opts), opts[int(pick) - 1]
    import engine
    v = folder(video); names = ('metadata.json', 'UPLOAD.md', 'packaging.md'); pages = ' '.join((v / n).read_text(errors='replace') for n in names if (v / n).is_file())
    for o in opts:
        p = v / o
        if p.suffix.lower() not in ('.jpg', '.jpeg', '.png', '.webp', '.mp4') or not p.is_file() or not p.resolve().is_relative_to(v.resolve()): raise No(f'not a picture file of {v.name}: {o[:80]}')
        if 'thumb' in str(p.resolve().relative_to(v.resolve())).lower() or p.name in pages: raise No(f'{o[:80]} belongs to the package: titles and thumbnails are his')
    w = his_word_covers(v, '6', engine.rounds_snapshot(v, '6'))
    if w: raise No(f'his own last word on the pictures stands ({w["date"]}, {w["yn"]}): "{w["words"][:60]}"')
    q = his_question(v, mandate(), lambda a: re.search(r'picture|image|look|portrait|visual', a['ask'], re.I))
    if q: raise No(f'he has an open question about it: {q}')
    return f'{v.name}: ' + ' or '.join(opts), opts[int(pick) - 1]


def up_to_date():
    """Never decide what he has answered on main already: his questions, his answers and his decisions there must be in this copy first"""
    try: subprocess.run(['git', 'fetch', '-q', 'origin', 'main'], cwd=ROOT, capture_output=True, timeout=30)      # no network: main as last fetched
    except (OSError, subprocess.TimeoutExpired): pass
    base = (git('merge-base', 'HEAD', TRUSTED) or '').strip()
    behind = git('diff', '--name-only', base, TRUSTED, '--', 'ops/asks.yaml', 'memory/APPROVALS.md', 'memory/DECISIONS.md') if base else 'its history'
    if behind is None or behind.strip(): raise No(f'main has words of his that this copy lacks ({", ".join((behind or "unknown").split(chr(10))).strip(", ")}): merge main first (bash scripts/merge_main.sh)')


def decide(o):
    import engine
    mandate(); up_to_date()
    ways = [k for k in ('ask', 'review', 'options') if o.get(k)]
    if len(ways) != 1: raise No('one way at a time: --ask, --review or --options. Anything else is a question for ops/asks.yaml, and Albert\'s until the mandate sorts it')
    extra = {}
    if o.get('ask'):
        a = next((x for x in engine.load_asks() if x['id'] == o['ask']), None)
        if a is None: raise No(f'no question "{o["ask"]}" in ops/asks.yaml')
        if a['status'] != 'open': raise No(f'"{a["id"]}" is {a["status"]} already')
        if a.get('stop'): raise No(f'"{a["id"]}" lifts a stop on a video: only his own words do')
        kind = mandate()['asks'].get(a['id']); may(kind); about, choice, key = ' '.join(a['ask'].split()), suggestion(a), f'ask:{a["id"]}'
        if not choice: raise No('it has no written suggestion to follow, so it is his')
        extra['ask'] = a['id']
    elif o.get('review'):
        kind, sec, counts = round_rule(o.get('video'), o['review'], o.get('answer'), o.get('evidence')); may(kind); v = folder(o['video'])
        about = f'{v.name}: the {o["review"]} review has used {counts[o["review"]]} rounds'; choice = 'accept the work as it stands' if o['answer'] == 'accept' else f'one more {o["review"]} round'
        key = f'rounds:{v.name}:{sec}:' + ' '.join(f'{k}={n}' for k, n in sorted(counts.items())); r = last(v, o['review']) or {}
        extra.update(video=f'content/{v.name}', review=o['review'], answer=o['answer'], sec=sec, counts=counts, read=f'draft {r.get("draft") or "?"}, round {r.get("round") or "?"}, score {r.get("score") or "none"}, REAL {r.get("real") or "?"}')
    else:
        kind = o.get('kind')
        if kind not in ('pictures', 'work_order'): raise No('--options goes with --kind pictures or work_order; a title or a thumbnail is his')
        may(kind); about, choice = choose(kind, o['options'], o.get('pick'), o.get('video')); opts = sorted(things(o['options']))
        if kind != 'work_order': extra.update(video=f'content/{folder(o["video"]).name}', rounds=engine.rounds_snapshot(folder(o['video']), '6'))
        extra['options'] = opts; key = f'pick:{kind}:{extra.get("video", "")}:' + ' || '.join(opts)
    rs = rows(main=True); back = taken_back(dict(key=key, kind=kind, **extra), rs)
    if back: raise No(f'he took back a decision on this very matter ({back["at"][:10]}): "{back["words"][:60]}"')
    if any(r['what'] == 'decide' and r['key'] == key for r in rs): raise No('it is decided already: python3 scripts/chief.py list')
    fields = dict(about=about, choice=choice, why=o.get('why'), evidence=o.get('evidence'), undo=o.get('undo'))
    for k in ('why', 'evidence', 'undo'):
        if len(str(fields[k] or '').split()) < 4: raise No(f'--{k} needs a full line: a decision nobody can check or take back is not made')
    if any(NOT_HIM.search(str(t)) or engine.WORD_FORM.search(str(t)) for t in (fields['why'], fields['undo'])): raise No('it may not speak for Albert: say what the chief decides and why; quote him only under --evidence')
    if NO_WAY_BACK.search(fields['undo']): raise No('it cannot be undone, so it is Albert\'s')
    sure = o.get('sure', 'high')
    if sure not in ('high', 'medium'): raise No('not sure means it is Albert\'s')
    if tested().get(kind, (0, 0))[1] < EXAM_OF: sure = 'medium'      # a kind hardly tested on his past answers is shown to him first in the daily message
    row = dict(what='decide', at=clock.stamp(), ns=time.time_ns(), by=f'chief of staff, mandate {mandate()["id"]}', kind=kind, key=key, **fields, sure=sure, **extra)
    row['id'] = 'D-' + own_name(row); write(row['id'], row); return row


def own_name(row):
    """a file name no other branch can make: the row, the branch and the moment are all in it, so two branches never write one file"""
    return hashlib.sha1(json.dumps([row, git('rev-parse', '--abbrev-ref', 'HEAD'), time.time_ns()], ensure_ascii=False).encode()).hexdigest()[:8]


def suggestion(a):
    """our own written suggestion beside the question, or '' when it has none"""
    t = re.sub(r'^\(ours\)\s*', '', ' '.join(a['default'].split())); return '' if re.match(r'no suggestion|either\b', t, re.I) else t


def write(name, row):
    d = ROOT / LOG; d.mkdir(parents=True, exist_ok=True); f = d / f'{name}.json'
    if f.exists(): raise No(f'{f.name} exists already')
    f.write_text(json.dumps(row, ensure_ascii=False, indent=1) + '\n')


def reverse(i, words, source):
    rs = rows(main=True); d = next((r for r in rs if r['what'] == 'decide' and r['id'] == i), None)
    if d is None or taken_back(d, rs): raise No(f'{i} is not a standing decision')
    if not words.strip() or len(source.split()) < 3: raise No('his exact words and where and when he said them')
    row = {**{k: d[k] for k in ('key', 'kind', 'video', 'options', 'sec', 'counts') if k in d}, 'what': 'reverse', 'of': i, 'at': clock.stamp(), 'words': words, 'source': source}
    write(f'{i}-reversed-{own_name(row)}', row); return d


def short(t, n=22): w = str(t).split(); return ' '.join(w[:n]) + (' ...' if len(w) > n else '')


def queue():
    import engine
    mine, his, taken = [], [], set()
    try: taken = set(reversed_keys(rows(main=True)))
    except No: pass
    for a in engine.load_asks():
        if a['status'] != 'open': continue
        try:
            if a.get('stop'): raise No('it lifts a stop: only his words do')
            k = mandate()['asks'].get(a['id']); may(k)
            if not suggestion(a): raise No('it has no written suggestion to follow')
            if f'ask:{a["id"]}' in taken: raise No('he took the chief\'s answer back')
            mine.append((a, k))
        except No as e: his.append((a, str(e)))
    return mine, his


def line(r): return f'- {r["id"]}{" (less sure: please look)" if r["sure"] == "medium" else ""}: {short(r["about"])} -> {short(r["choice"], 30)}. Why: {short(r["why"])}'


def brief(sent=False):
    mine, his = queue(); new, state, rs = [], '', []
    try: rs = rows(); told = {i for r in rs if r['what'] == 'brief' for i in r['ids']}; new = [r for r in standing().values() if r['id'] not in told]; state = f'mandate {here_mandate()["id"]}, on'
    except No as e: state = f'NOT AT WORK: {e}'
    order = {b: n for n, b in enumerate(('now', 'first-upload', 'later'))}; his.sort(key=lambda x: (order.get(x[0]['blocks'], 9), x[0]['since']))
    out = [f'CHIEF OF STAFF, {clock.stamp()} ({state})', '', f'DECIDED FOR YOU ({len(new)}). Say "reverse D-..." and it is undone.'] + [line(r) for r in sorted(new, key=lambda r: r['sure'] != 'medium')]
    out += ['', f'YOURS ({len(his)}; {sum(a["blocks"] == "now" for a, _ in his)} hold up work now)'] + [f'- {short(a["ask"])} Suggested: {short(re.sub(r"^[(]ours[)] *", "", a["default"]), 14)}' for a, _ in his[:5]] + ([f'- and {len(his) - 5} that can wait: python3 scripts/chief.py queue'] if len(his) > 5 else [])
    if mine: out += ['', f'STILL WITH THE CHIEF: {len(mine)}']
    out += ['', f'TRACK RECORD: {sum(r["what"] == "decide" for r in rs)} decided, {sum(r["what"] == "reverse" for r in rs)} reversed by you']
    if sent and new: row = dict(what='brief', at=clock.stamp(), ids=sorted(r['id'] for r in new)); write('brief-' + own_name(row), row)
    return '\n'.join(out)


def check():
    """-> [fault]: this copy's mandate and decisions, held against main's"""
    bad = []
    try: m = _yaml(here(MANDATE) or ''); rs = rows()
    except No as e: return [str(e)]
    if m['words'] != WORDS or WORDS not in (here('memory/DECISIONS.md') or ''): bad.append('the words that gave the mandate are not in memory/DECISIONS.md')
    bad += [f'{k} is marked the chief\'s in ops/mandate.yaml: it is always Albert\'s' for k, v in m['kinds'].items() if v.get('lane') == 'chief' and k not in CHIEF]
    bad += [f'ask {i}: no kind "{k}"' for i, k in m['asks'].items() if k not in m['kinds']]
    old = on_main(MANDATE); _, mine = _ours(m); main_asks = _ours(_yaml(old))[1] if old else {}
    if old and set(mine) - set(main_asks): print(f'NOTE: this copy gives the chief {len(set(mine) - set(main_asks))} question(s) more than main ({", ".join(sorted(set(mine) - set(main_asks))[:4])}): in force only after a review and a merge')
    base = (git('merge-base', 'HEAD', TRUSTED) or '').strip(); past = (git('ls-tree', '--name-only', base, LOG + '/') or '').split() if base else []
    for p in past:
        if here(p) != git('show', f'{base}:{p}'): bad.append(f'{p} was on main and is missing or changed here: files in ops/chief are only ever added')
    for f in sorted((ROOT / LOG).glob('*.json')) if (ROOT / LOG).is_dir() else []:      # only what is new here: a decision already on main is history, also when its question has gone back to Albert since
        r = _read(f.name, f.read_text())
        if f'{LOG}/{f.name}' in past or r['what'] != 'decide' or taken_back(r, rs): continue
        if r['kind'] not in CHIEF or (old and r.get('ask') and main_asks.get(r['ask']) != r['kind']): bad.append(f'{r["id"]}: {r["kind"]}{" on " + r["ask"] if r.get("ask") else ""} is not the chief\'s on main: take the file out')
    live = [r for r in rs if r['what'] == 'decide' and r['key'] not in reversed_keys(rs)]
    bad += sorted({f'two answers stand on one matter, so neither counts: {r["key"]}: reverse one' for r in live if any(x['key'] == r['key'] and x['choice'] != r['choice'] for x in live)})
    return bad


def main(a):
    if not a or a[0] in ('-h', '--help'): print(__doc__); return 0
    cmd, a, opt, pos = a[0], a[1:], {}, []
    while a:
        x = a.pop(0)
        if x in ('--sent',): opt[x[2:]] = True
        elif x.startswith('--'):
            if not a: print(f'chief: {x} needs a value', file=sys.stderr); return 2
            opt[x[2:]] = a.pop(0)
        else: pos.append(x)
    try:
        if cmd == 'queue':
            mine, his = queue(); print(f'THE CHIEF MAY DECIDE ({len(mine)})')
            for q, k in mine: print(f'- {q["id"]} [{k}] {short(q["ask"])} | suggested: {short(q["default"], 14)}')
            print(f'\nALBERT\'S ({len(his)})')
            for q, _ in his: print(f'- {q["id"]} [{q["blocks"]}] {short(q["ask"])}')
            return 0
        if cmd == 'may' and pos: k = pos[0] if pos[0] in CHIEF else mandate()['asks'].get(pos[0]); m = may(k); print(f'yes: {k} is the chief\'s. Rule: {m["kinds"][k]["rule"]}'); return 0
        if cmd == 'decide': r = decide(opt); print(f'{r["id"]} decided under mandate ({r["kind"]}, {r["sure"]}): {r["choice"]}'); return 0
        if cmd == 'reverse' and pos: d = reverse(pos[0], opt.get('words', ''), opt.get('source', '')); print(f'{pos[0]} reversed. Undo it now: {d["undo"]}'); return 0
        if cmd == 'brief': print(brief('sent' in opt)); return 0
        if cmd == 'list':
            for r in standing().values(): print(line(r))
            return 0
        if cmd == 'record':
            for k, (n, b) in sorted(record().items()): print(f'{k}: {n} decided, {b} of the last {min(n, 10)} reversed')
            for k, (r, n) in sorted(tested().items()): print(f'exam, {k}: {r} of {n} of his past answers')
            return 0
        if cmd == 'off' and pos:
            f = ROOT / MANDATE; f.write_text(re.sub(r"(?m)^status: .*$", lambda _: f"status: 'off'        # {' '.join(pos)} ({clock.stamp()})", f.read_text(), count=1)); print('The mandate is off in this copy. Commit and merge it: then it is off everywhere.'); return 0
        if cmd == 'check':
            bad = check()
            for b in bad: print('FAIL ' + b)
            print(f'CHIEF: {"FAIL" if bad else "PASS"}'); return 1 if bad else 0
    except No as e: print(f'ALBERT\'S: {e}'); return 3
    except BrokenPipeError: return 0
    print('chief: see python3 scripts/chief.py --help', file=sys.stderr); return 2


if __name__ == '__main__': sys.exit(main(sys.argv[1:]))
