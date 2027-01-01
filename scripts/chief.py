#!/usr/bin/env python3
"""The chief of staff: decides routine matters for Albert inside his written mandate, never as him (Albert, 31 Dec 2026 23:57 ET: "Build out option 2"; docs/CHIEF_OF_STAFF.md).

  python3 scripts/chief.py queue                     what waits: what the chief may decide now, and what is Albert's
  python3 scripts/chief.py may <ask-id | kind>       may it decide this? (exit 0 yes, 3 Albert's)

Three ways to decide, and no other. Each also needs --why "..." --evidence "<a file or command, and what it says>" --undo "<how to take it back>" [--sure high|medium]
  1. decide --ask ID (--as-suggested | --choice "...")                          a question of ops/asks.yaml that the mandate sorts to the chief
  2. decide --video content/<folder> --review cold|viewer|pictures --answer accept|another-round       a review that used up its rounds (an opening: another-round only)
  3. decide --video content/<folder> --kind pictures|packaging_draft --options "A || B" --pick 1       one of two or more things that exist: files of the video, or titles written in its pages
     decide --kind work_order --options "A || B" --pick 2                                              which branch or video folder goes first

  python3 scripts/chief.py reverse D-xxxx --words "<Albert's exact words>" --source "<where and when>"      his word wins; the matter is his again
  python3 scripts/chief.py brief [--sent]            the one daily message: decided since the last one sent, his to decide, track record (--sent: it has gone out)
  python3 scripts/chief.py list | record | check     every standing decision | how often it was right | the mandate, the log and the sorting are sound
  python3 scripts/chief.py off "<why>"               every decision goes back to Albert at once in this copy, and everywhere once merged (only his words switch it on again)

Where its authority comes from: ops/mandate.yaml AS IT STANDS ON origin/main, after a fresh review. An edit here can only take authority away. Spending is no decision here: the paid launcher
holds the limits. ops/chief_log.jsonl only grows; each row says "decided under mandate", the reason, the evidence and the way back."""
import hashlib, json, pathlib, re, subprocess, sys
ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'scripts'))
import clock

MANDATE, LOG, BACKTEST, TRUSTED = 'ops/mandate.yaml', 'ops/chief_log.jsonl', 'ops/chief_backtest.json', 'origin/main'
WORDS = 'Build out option 2'                    # what he said; also in memory/DECISIONS.md, or there is no mandate
CHIEF = ('review_round', 'script_accept', 'pictures', 'packaging_draft', 'work_order', 'housekeeping', 'process_fix')      # every other kind is Albert's, whatever a file says
REVERSE_AFTER, EXAM_MIN, EXAM_OF = 2, .8, 5     # floors: two of a kind's last ten reversed, or under 80% of five or more past answers, and the kind is his again
# The second net, on words a person typed. The first is that only the three ways above exist.
_NOT = r"(?<!not )(?<!n't )(?<!never )(?<!after )(?<!after each )(?<!after every )(?<!before )(?<!before each )(?<!until )(?<!without )"
HIS_ACTS = re.compile(_NOT + r"\b(?:(?:publish|upload|post|schedule|release)(?:ing)?\s+(?:\w+\s+){0,3}(?:films?|videos?|it|them|shorts?|thumbnails?|cuts?)|(?:put|set|push)(?:ting)?\s+(?:\w+\s+){0,4}(?:on youtube|live|public)|go(?:es|ing)? (?:live|public)|make\s+(?:\w+\s+){0,3}public"
                      r"|(?:delete|purge|erase|wipe|destroy)|remove\s+(?:\w+\s+){0,5}for good|(?:raise|lift|increase|drop|change|set)\s+(?:\w+\s+){0,3}(?:limits?|caps?|budgets?|\w*limit_usd|\w*budget_usd)"
                      r"|(?:add|buy|get|create|open|make|store|share|replace)\s+(?:\w+\s+){0,4}(?:keys?|tokens?|accounts?|channels?|subscriptions?|plans?)|paid|sign (?:in|up)|accept\s+(?:\w+\s+){0,2}terms"
                      r"|(?:switch|turn)(?:ing)?\s+(?:\w+\s+){0,4}off|loosen|skip\s+(?:\w+\s+){0,2}(?:checks?|reviews?)|place (?:an? )?orders?)\b|\$\s?\d|\b\d+ dollars?\b", re.I)
NOT_HIM = re.compile(r"\bAlbert(?:'s| has| had)?(?: \w+){0,2} (?:said|says|approve[sd]?|agree[sd]?|confirm(?:ed|s)|decide[sd]?|accept(?:ed|s)|yes)\b|\bhe (?:\w+ ){0,2}(?:approved|agreed|confirmed|accepted)\b|on behalf of|\*\*Albert", re.I)
NO_WAY_BACK = re.compile(r"can(?:no| no|')t be (?:undone|taken back|reversed|restored)|no way back|irreversibl|not reversible|impossible|^\s*(?:none|nothing|n/a)\b", re.I)


class No(Exception):
    """not the chief's to decide, or not decided well enough"""


def on_main(rel):
    r = subprocess.run(['git', 'show', f'{TRUSTED}:{rel}'], cwd=ROOT, capture_output=True, text=True)
    return r.stdout if r.returncode == 0 else None


def here(rel): return (ROOT / rel).read_text() if (ROOT / rel).is_file() else None


_kept = {}
def _yaml(text):
    if text not in _kept:
        try: import yaml; m = yaml.safe_load(text)
        except Exception as e: raise No(f'ops/mandate.yaml cannot be read ({type(e).__name__}): everything is Albert\'s')
        if not isinstance(m, dict) or not all(isinstance(m.get(k), t) for k, t in (('id', str), ('status', str), ('words', str), ('kinds', dict), ('asks', dict))): raise No('ops/mandate.yaml is not complete: everything is Albert\'s')
        _kept[text] = m
    return _kept[text]


def mandate():
    """-> the mandate in force: origin/main's, minus whatever this copy has taken away"""
    a, b = on_main(MANDATE), here(MANDATE)
    if a is None: raise No(f'there is no mandate on {TRUSTED}: everything is Albert\'s until it is merged after a review')
    if b is None: raise No('ops/mandate.yaml is not in this copy: everything is Albert\'s')
    a, b = _yaml(a), _yaml(b)
    if 'off' in (a['status'], b['status']) or a['status'] != 'on': raise No('the mandate is off: everything is Albert\'s')
    if a['words'] != WORDS or WORDS not in (here('memory/DECISIONS.md') or ''): raise No('his words that gave the mandate are not in memory/DECISIONS.md: it does not count')
    kinds = {k: v for k, v in a['kinds'].items() if k in CHIEF and v.get('lane') == 'chief' and (b['kinds'].get(k) or {}).get('lane') == 'chief'}
    return dict(a, kinds=kinds, asks={i: k for i, k in a['asks'].items() if k in kinds and b['asks'].get(i) == k})


def log():
    """every row of origin/main's log and of this copy's: a row deleted here still counts"""
    out, seen = [], set()
    for where, text in ((TRUSTED, on_main(LOG)), ('this copy', here(LOG))):
        for n, l in enumerate((text or '').splitlines(), 1):
            try: r = json.loads(l); r['what'], r['id' if r['what'] == 'decide' else 'at']
            except (ValueError, KeyError, TypeError): raise No(f'ops/chief_log.jsonl line {n} ({where}) cannot be read: mend it first, nothing is decided on a broken log')
            if l not in seen: seen.add(l); out.append(r)
    return out


def counts_for(r, m):
    """a row counts only when the mandate in force would let the chief make it: a row typed in by hand for a matter of his does not"""
    return r.get('kind') in m['kinds'] and (not r.get('ask') or m['asks'].get(r['ask']) == r['kind']) and (not r.get('sec') or r['kind'] in ('review_round', 'script_accept'))


def standing():
    """-> {id: decision} not reversed, and inside the mandate in force"""
    m = mandate(); rows = log(); gone = {r['of'] for r in rows if r['what'] == 'reverse'}
    return {r['id']: r for r in rows if r['what'] == 'decide' and r['id'] not in gone and counts_for(r, m)}


def delegated_asks():
    """-> {ask id: decision} the chief has answered and Albert has not taken back. engine.load_asks reads this; no mandate, or a broken log, gives none (the question is Albert's again)."""
    try: return {r['ask']: r for r in standing().values() if r.get('ask')}
    except No: return {}


def round_words(video, sec):
    """for engine.gate_decision: this video's standing decisions on one rounds box, in its own shape and under the chief's own name"""
    import datetime
    try: rows = [r for r in standing().values() if r.get('sec') == sec and pathlib.Path(r.get('video') or '').name == video]
    except No: return []
    return [dict(date=datetime.date.fromisoformat(r['at'][:10]), yn='yes' if r['answer'] == 'accept' else 'no', words=f'{r["id"]}: {r["choice"]}', counts=r['counts'], by=f'the chief of staff ({r["id"]})') for r in rows]


def record():
    """-> {kind: (decided, reversed among its last 10)}"""
    rows = log(); gone = {r['of'] for r in rows if r['what'] == 'reverse'}; by = {}
    for r in sorted((r for r in rows if r['what'] == 'decide'), key=lambda r: r['at']): by.setdefault(r['kind'], []).append(r['id'] in gone)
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


def his_word_stands(v, sec, review):
    """Albert's own last word on this rounds box, when no round of this review has been counted since; or an open question of his about the same box. -> the reason, or None"""
    import engine
    words = engine.decision_words(v, sec); d = engine.round_dates(v, review)
    if words:
        w = words[-1]; seen = w['counts'].get(review, sum(1 for x in d if x <= w['date'].isoformat()))
        if seen >= len(d): return f'his own last word on it stands ({w["date"]}, {w["yn"]}): "{w["words"][:60]}"'
    m = mandate(); box = engine.decision_text(v, sec) or ''
    for a in engine.load_asks():
        if a['status'] == 'open' and a.get('video') == v.name and (a.get('stop') or (a.get('covers') and a['covers'] in box and a['id'] not in m['asks'])): return f'he has an open question about it: {a["id"]}'
    return None


def round_rule(video, review, answer, evidence):
    """What must be true before the chief accepts a reviewed piece, or allows one more round. -> (kind, section, counts now)"""
    import engine
    if review not in engine.ROUNDS_BOX or answer not in ('accept', 'another-round'): raise No(f'--review {"|".join(engine.ROUNDS_BOX)} and --answer accept|another-round')
    v = folder(video); sec = engine.ROUNDS_BOX[review][0]; d = engine.gate_decision(v, sec); n = d['rounds'][review]
    why = his_word_stands(v, sec, review)
    if why: raise No(why)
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


def choose(kind, options, pick, video):
    """One of two or more things that already exist. -> (what it was about, the choice)"""
    opts = [' '.join(x.split()) for x in str(options or '').split('||') if x.strip()]
    if len(opts) < 2 or len(set(opts)) != len(opts): raise No('--options "A || B": two or more different things')
    if not str(pick).isdigit() or not 1 <= int(pick) <= len(opts): raise No(f'--pick 1 to {len(opts)}')
    if kind == 'work_order':
        refs = set(subprocess.run(['git', 'for-each-ref', '--format=%(refname:short)', 'refs/heads', 'refs/remotes/origin'], cwd=ROOT, capture_output=True, text=True).stdout.split())
        bad = [o for o in opts if not (o in refs or f'origin/{o}' in refs or (o.startswith('content/') and (ROOT / o / 'status.md').is_file()))]
        if bad: raise No(f'not a branch or a video folder: {bad[0]}')
        return 'what goes first: ' + ' or '.join(opts), opts[int(pick) - 1]
    v = folder(video); pages = ' '.join(' '.join(f.read_text(errors='replace').split()) for f in [*v.glob('*.md'), *v.glob('*.json'), *v.glob('research/*.md'), *v.glob('thumbnail/*.md')])
    def there(o):
        if (v / o).is_file() and (v / o).resolve().is_relative_to(v.resolve()): return True
        return kind == 'packaging_draft' and 3 <= len(o.split()) <= 20 and o in pages
    bad = [o for o in opts if not there(o)]
    if bad: raise No(f'not a file of {v.name}' + (', and not a title or line written in its pages' if kind == 'packaging_draft' else '') + f': {bad[0][:80]}')
    return f'{v.name}: ' + ' or '.join(opts), opts[int(pick) - 1]


def decide(o):
    import engine
    ways = [k for k in ('ask', 'review', 'options') if o.get(k)]
    if len(ways) != 1: raise No('one way at a time: --ask, --review or --options. Anything else is a question for ops/asks.yaml, and Albert\'s until the mandate sorts it')
    extra, free = {}, []
    if o.get('ask'):
        a = next((x for x in engine.load_asks() if x['id'] == o['ask']), None)
        if a is None: raise No(f'no question "{o["ask"]}" in ops/asks.yaml')
        if a['status'] != 'open': raise No(f'"{a["id"]}" is {a["status"]} already')
        if a.get('stop'): raise No(f'"{a["id"]}" lifts a stop on a video: only his own words do')
        kind, about = mandate()['asks'].get(a['id']), ' '.join(a['ask'].split()); may(kind)
        if o.get('as-suggested'):
            choice = re.sub(r'^\(ours\)\s*', '', ' '.join(a['default'].split()))
            if re.match(r'no suggestion|either\b', choice, re.I): raise No('there is no suggestion to follow: --choice "..."')
        else: choice = ' '.join(str(o.get('choice') or '').split()); free.append(choice)
        extra['ask'] = a['id']
    elif o.get('review'):
        kind, sec, counts = round_rule(o.get('video'), o['review'], o.get('answer'), o.get('evidence')); may(kind)
        about = f'{pathlib.Path(o["video"]).name}: the {o["review"]} review has used {counts[o["review"]]} rounds'; choice = 'accept the work as it stands' if o['answer'] == 'accept' else 'one more round'
        r = last(ROOT / o['video'], o['review']) or {}; extra.update(video=o['video'].strip('/'), review=o['review'], answer=o['answer'], sec=sec, counts=counts, read=f'draft {r.get("draft") or "?"}, round {r.get("round") or "?"}, score {r.get("score") or "none"}, REAL {r.get("real") or "?"}')
    else:
        kind = o.get('kind')
        if kind not in ('pictures', 'packaging_draft', 'work_order'): raise No('--options goes with --kind pictures, packaging_draft or work_order')
        may(kind); about, choice = choose(kind, o['options'], o.get('pick'), o.get('video'))
        if kind != 'work_order': extra['video'] = o['video'].strip('/')
    fields = dict(about=about, choice=choice, why=o.get('why'), evidence=o.get('evidence'), undo=o.get('undo'))
    for k in ('choice', 'why', 'evidence', 'undo'):
        if len(str(fields[k] or '').split()) < (1 if k == 'choice' else 4): raise No(f'--{k} needs a full line: a decision nobody can check or take back is not made')
    for t in free:
        hit = HIS_ACTS.search(re.sub(r'"[^"]*"|\u201c[^\u201d]*\u201d', '', t))
        if hit: raise No(f'the choice says "{hit.group(0)}": that act is always Albert\'s')
    if any(NOT_HIM.search(str(t)) or engine.WORD_FORM.search(str(t)) for t in free + [fields['why'], fields['undo']]): raise No('it may not speak for Albert: say what the chief decides and why; quote him only under --evidence')
    if NO_WAY_BACK.search(fields['undo']): raise No('it cannot be undone, so it is Albert\'s')
    sure = o.get('sure', 'high')
    if sure not in ('high', 'medium'): raise No('not sure means it is Albert\'s')
    if tested().get(kind, (0, 0))[1] < EXAM_OF: sure = 'medium'      # a kind hardly tested on his past answers is shown to him first in the daily message
    at = clock.stamp(); i = 'D-' + hashlib.sha1(f'{about}{choice}{at}{len(log())}'.encode()).hexdigest()[:4]
    while any(r.get('id') == i for r in log()): i = 'D-' + hashlib.sha1((i + at).encode()).hexdigest()[:4]
    row = dict(what='decide', id=i, at=at, by=f'chief of staff, mandate {mandate()["id"]}', kind=kind, **fields, sure=sure, **extra); write(row); return row


def write(row):
    with open(ROOT / LOG, 'a') as f: f.write(json.dumps(row, ensure_ascii=False) + '\n')


def reverse(i, words, source):
    d = next((r for r in log() if r['what'] == 'decide' and r['id'] == i), None)
    if d is None or any(r['what'] == 'reverse' and r['of'] == i for r in log()): raise No(f'{i} is not a standing decision')
    if not words.strip() or len(source.split()) < 3: raise No('his exact words and where and when he said them')
    write(dict(what='reverse', of=i, at=clock.stamp(), words=words, source=source, kind=d['kind'])); return d


def short(t, n=22): w = str(t).split(); return ' '.join(w[:n]) + (' ...' if len(w) > n else '')


def queue():
    import engine
    mine, his = [], []
    for a in engine.load_asks():
        if a['status'] != 'open': continue
        try:
            if a.get('stop'): raise No('it lifts a stop: only his words do')
            k = mandate()['asks'].get(a['id']); may(k); mine.append((a, k))
        except No as e: his.append((a, str(e)))
    return mine, his


def line(r): return f'- {r["id"]}{" (less sure: please look)" if r["sure"] == "medium" else ""}: {short(r["about"])} -> {short(r["choice"], 30)}. Why: {short(r["why"])}'


def brief(sent=False):
    rows = log(); last_sent = max([r['at'] for r in rows if r['what'] == 'brief'] or ['']); mine, his = queue()
    try: new = [r for r in standing().values() if r['at'] > last_sent]; state = f'mandate {mandate()["id"]}, on'
    except No as e: new, state = [], f'NOT AT WORK: {e}'
    order = {b: n for n, b in enumerate(('now', 'first-upload', 'later'))}; his.sort(key=lambda x: (order.get(x[0]['blocks'], 9), x[0]['since']))
    out = [f'CHIEF OF STAFF, {clock.stamp()} ({state})', '', f'DECIDED FOR YOU ({len(new)}). Say "reverse D-..." and it is undone.'] + [line(r) for r in sorted(new, key=lambda r: r['sure'] != 'medium')]
    out += ['', f'YOURS ({len(his)}; {sum(a["blocks"] == "now" for a, _ in his)} hold up work now)'] + [f'- {short(a["ask"])} Suggested: {short(re.sub(r"^[(]ours[)] *", "", a["default"]), 14)}' for a, _ in his[:5]] + ([f'- and {len(his) - 5} that can wait: python3 scripts/chief.py queue'] if len(his) > 5 else [])
    if mine: out += ['', f'STILL WITH THE CHIEF: {len(mine)}']
    out += ['', f'TRACK RECORD: {sum(r["what"] == "decide" for r in rows)} decided, {sum(r["what"] == "reverse" for r in rows)} reversed by you']
    if sent: write(dict(what='brief', at=clock.stamp(), n=len(new)))
    return '\n'.join(out)


def check():
    """-> [fault]. The log and the mandate of this copy, whether or not it is in force yet."""
    bad = []
    try: m = _yaml(here(MANDATE) or ''); rows = log()
    except No as e: return [str(e)]
    if m['words'] != WORDS or WORDS not in (here('memory/DECISIONS.md') or ''): bad.append('the words that gave the mandate are not in memory/DECISIONS.md')
    bad += [f'{k} is marked the chief\'s in ops/mandate.yaml: it is always Albert\'s' for k, v in m['kinds'].items() if v.get('lane') == 'chief' and k not in CHIEF]
    bad += [f'ask {i}: no kind "{k}"' for i, k in m['asks'].items() if k not in m['kinds']]
    old = on_main(MANDATE)
    if old:
        o = _yaml(old); wider = [i for i, k in m['asks'].items() if (m['kinds'].get(k) or {}).get('lane') == 'chief' and (o['kinds'].get(o['asks'].get(i)) or {}).get('lane') != 'chief']
        if wider: print(f'NOTE: this copy gives the chief {len(wider)} question(s) more than {TRUSTED} ({", ".join(wider[:4])}): in force only after a review and a merge')
    mine = set((here(LOG) or '').splitlines()); gone = [l for l in (on_main(LOG) or '').splitlines() if l not in mine]
    if gone: bad.append(f'{len(gone)} row(s) of ops/chief_log.jsonl on {TRUSTED} are missing or changed here: the log only grows')
    ids = [r['id'] for r in rows if r['what'] == 'decide']
    if len(ids) != len(set(ids)): bad.append('two decisions carry one number')
    try: f = mandate(); bad += [f'{r["id"]}: {r["kind"]}{" on " + r["ask"] if r.get("ask") else ""} is not the chief\'s; the row does not count' for r in rows if r['what'] == 'decide' and not counts_for(r, f)]
    except No: pass
    return bad


def main(a):
    if not a or a[0] in ('-h', '--help'): print(__doc__); return 0
    cmd, a, opt, pos = a[0], a[1:], {}, []
    while a:
        x = a.pop(0)
        if x in ('--as-suggested', '--sent'): opt[x[2:]] = True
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
