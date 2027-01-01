#!/usr/bin/env python3
"""The chief of staff: decides routine matters for Albert inside his written mandate, never as him (Albert, 31 Dec 2026 23:57 ET: "Build out option 2"; docs/CHIEF_OF_STAFF.md).

  python3 scripts/chief.py queue                                   what waits: what the chief may decide now, and what is Albert's
  python3 scripts/chief.py may <kind|ask-id> [--usd N] [--video content/<folder>]     may it decide this? (exit 0 yes, 3 Albert's)
  python3 scripts/chief.py decide (--ask ID | --kind K --about "<the question>") --choice "..." --why "..." --evidence "<file or command and its result>" --undo "<how to take it back>"
                                  [--usd N] [--video content/<folder>] [--sure high|medium] [--review cold|viewer|pictures|opening --answer accept|another-round]
                                  with --review the engine goes by it: the work moves on, or one more round may be launched
  python3 scripts/chief.py reverse D-NNN --words "<Albert's exact words>" --source "<where and when>"      his word wins; the question is open again or settled by him
  python3 scripts/chief.py brief [--days 1]                        the one daily message: decided, his to decide, track record
  python3 scripts/chief.py record                                  how often it was right, by kind
  python3 scripts/chief.py off "<why>"                             every decision goes back to Albert at once (only his words switch it on again)
  python3 scripts/chief.py check                                   the mandate, the log and the sorting are sound

Three things it can never do, whatever the mandate says: write or tick in Albert's name; anything public, past a limit, legal, about keys, or not undoable; change its own mandate.
ops/chief_log.jsonl only grows. Each row says "decided under mandate CS1", the reason, the evidence and the way back."""
import json, pathlib, re, subprocess, sys
import yaml
ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'scripts'))
import clock

MANDATE, LOG, BACKTEST = ROOT / 'ops/mandate.yaml', ROOT / 'ops/chief_log.jsonl', ROOT / 'ops/chief_backtest.json'
# These stay Albert's even if the mandate file is edited to say otherwise.
ALWAYS_HIS = ('publish', 'over_limit', 'accounts_keys', 'legal_rights', 'rule_change', 'delete_forever', 'only_he_knows', 'final_watch')
# A choice that says it will do one of these is refused under any kind: the wrong kind was picked.
HIS_ACTS = re.compile(r"\b(?:publish|upload(?!ed)|go(?:es)? live|make (?:it )?public|delete|purge|erase|sign (?:in|up)|create (?:an? |the )?(?:account|channel)|accept (?:the )?terms|"
                      r"(?:raise|lift|increase) (?:the )?(?:limit|cap|budget)|switch off (?:the )?check|loosen|place (?:an? )?order|buy|sell)\b", re.I)
NOT_HIM = re.compile(r'\bAlbert (?:said|says|approved?|agreed|confirmed|decided|accepted)\b|\*\*Albert \(', re.I)


class No(Exception):
    """not the chief's to decide, or not decided well enough"""


def mandate():
    try: m = yaml.safe_load(MANDATE.read_text())
    except (OSError, yaml.YAMLError) as e: raise No(f'ops/mandate.yaml cannot be read ({type(e).__name__}): everything is Albert\'s')
    if not isinstance(m, dict) or not all(m.get(k) for k in ('id', 'status', 'words', 'said', 'kinds')): raise No('ops/mandate.yaml is not complete: everything is Albert\'s')
    return m


def his_words_on_record(m):
    f = ROOT / 'memory/DECISIONS.md'
    return f.is_file() and m['words'] in f.read_text()


def log():
    out = []
    for n, l in enumerate(LOG.read_text().splitlines() if LOG.is_file() else [], 1):
        try: out.append(json.loads(l))
        except ValueError: raise No(f'ops/chief_log.jsonl line {n} cannot be read: mend it first, nothing is decided on a broken log')
    return out


def standing(rows=None):
    """-> {id: decision} not reversed."""
    rows = log() if rows is None else rows; gone = {r['of'] for r in rows if r['what'] == 'reverse'}
    return {r['id']: r for r in rows if r['what'] == 'decide' and r['id'] not in gone}


def delegated_asks():
    """-> {ask id: decision} the chief has answered and Albert has not taken back. engine.load_asks reads this; a broken log or a mandate that is off gives none (the question is Albert's again)."""
    try:
        if mandate()['status'] != 'on': return {}
        return {r['ask']: r for r in standing().values() if r.get('ask')}
    except No: return {}


def round_words(video, sec):
    """for engine.gate_decision: this video's standing decisions on one rounds box, in its own shape and under the chief's own name"""
    import datetime
    try:
        if mandate()['status'] != 'on': return []
        rows = [r for r in standing().values() if r.get('sec') == sec and pathlib.Path(r.get('video') or '').name == video]
    except No: return []
    return [dict(date=datetime.date.fromisoformat(r['at'][:10]), yn='yes' if r['answer'] == 'accept' else 'no', words=f'{r["id"]}: {r["choice"]}', counts=r['counts'], by=f'the chief of staff ({r["id"]})') for r in rows]


def record():
    """-> {kind: (decided, reversed among its last 10)}"""
    rows = log(); gone = {r['of'] for r in rows if r['what'] == 'reverse'}; by = {}
    for r in rows:
        if r['what'] == 'decide': by.setdefault(r['kind'], []).append(r['id'] in gone)
    return {k: (len(v), sum(v[-10:])) for k, v in by.items()}


def tested():
    try: return {k: (v['right'], v['of']) for k, v in json.loads(BACKTEST.read_text())['kinds'].items()}
    except (OSError, ValueError, KeyError): return {}


def may(kind, usd=None, video=None, bare=False):
    """-> the mandate, or raises No with the reason it is Albert's."""
    m = mandate()
    if m['status'] != 'on': raise No('the mandate is off: everything is Albert\'s')
    if not his_words_on_record(m): raise No('his words that gave the mandate are not in memory/DECISIONS.md: it does not count')
    k = m['kinds'].get(kind)
    if k is None: raise No(f'"{kind}" is not in the mandate, so it is Albert\'s')
    if kind in ALWAYS_HIS or k.get('lane') != 'chief': raise No(f'{kind} is always Albert\'s: {k.get("what", "")}')
    n, back = record().get(kind, (0, 0))
    if back >= m.get('reverse_after', 2): raise No(f'{kind} went back to Albert: he reversed {back} of its last {min(n, 10)} decisions')
    right, of = tested().get(kind, (0, 0))
    if of >= 5 and right / of < m.get('backtest_min', .8): raise No(f'{kind} is Albert\'s for now: it guessed only {right} of {of} of his past answers')
    if bare: return m      # the kind alone, for the list of what waits
    if usd is not None:
        try: money(float(usd), video)
        except ValueError: raise No('--usd must be a number')
    elif kind == 'spend_in_limits': raise No('a spend needs --usd with its worst case')
    if kind == 'script_accept': script_ready(video)
    return m


def money(usd, video):
    """inside the run, video and month limits, by the repo's own one counting rule (engine.month_spend, engine.video_spend), or No"""
    import engine
    if not usd > 0: raise No('--usd is the worst case in dollars, above 0')
    s = engine.load_settings(); run, month = s.get('run_limit_usd'), s.get('month_budget_usd')
    if not all(isinstance(x, (int, float)) for x in (run, month)): raise No('a limit cannot be read in ops/engine.json')
    if usd > run: raise No(f'${usd:.2f} is past the ${run} a run')
    spent = engine.month_spend(clock.now().strftime('%Y-%m'))[1]
    if spent + usd > month: raise No(f'${usd:.2f} on top of ${spent:.2f} this month is past ${month}')
    if video:
        name = pathlib.Path(video).name; cap = (s.get('video_budgets', {}).get(name) or {}).get('usd', s.get('video_budget_usd')); had = engine.video_spend(name)
        if not isinstance(cap, (int, float)) or had + usd > cap: raise No(f'${usd:.2f} on top of ${had:.2f} is past ${cap} for this video')


def last(video, kind):
    """the newest counted round of this review kind, or None"""
    import engine
    rows = engine.kind_rows(pathlib.Path(video).name, kind); return rows[-1] if rows else None


def script_ready(video):
    """his standing rule of 31 Dec 2026: 83 or more, this draft's facts PASS, the viewer test PASS"""
    if not video: raise No('--video is needed: the tool reads the reviews itself')
    v = (ROOT / video).resolve()
    if not (v / 'script.md').is_file(): raise No(f'{video} has no script.md')
    sys.path.insert(0, str(ROOT / 'pipeline/qa')); import versions
    cold, view, fact = last(v, 'cold'), last(v, 'viewer'), versions.review_status(v, 'fact_review'); bad = []
    score = str((cold or {}).get('score') or '')
    if not score.isdigit() or int(score) < 83: bad.append(f'score {score or "unknown"} (83 needed)')
    if fact['state'] not in ('current', 'stalescreen') or fact['verdict'] is not True: bad.append('no passing fact check of this draft')
    if (view or {}).get('verdict') != 'PASS': bad.append('the viewer test is not a pass')
    if bad: raise No('the script does not meet his standard: ' + '; '.join(bad))


def round_rule(video, review, answer, kind):
    """What must be true before the chief accepts a reviewed piece, or allows one more round. -> (section, counts now)"""
    import engine
    if review not in engine.ROUNDS_BOX or answer not in ('accept', 'another-round'): raise No(f'--review {"|".join(engine.ROUNDS_BOX)} and --answer accept|another-round')
    v = ROOT / (video or ''); sec = engine.ROUNDS_BOX[review][0]
    if not video or not (v / 'status.md').is_file(): raise No('--video content/<folder> with a status page is needed')
    d = engine.gate_decision(v, sec); n = d['rounds'][review]
    if n < d['limit'] and answer == 'another-round': raise No(f'the {review} review has used {n} of {d["limit"]} rounds: run the next one, no decision is needed')
    if n < d['limit'] and sec != '4': raise No(f'the {review} review has used {n} of {d["limit"]} rounds: a review passes it, not a decision')
    if answer == 'another-round':
        if n >= d['limit'] + 1: raise No(f'{n} rounds are used and the limit is {d["limit"]}: one more than one extra is his call')
        return sec, engine.rounds_snapshot(v, sec)
    if review in ('cold', 'viewer'):
        if kind != 'script_accept': raise No('accepting a script is --kind script_accept')
        script_ready(video)
    else:
        r = last(v, review); real = str((r or {}).get('real') or '')
        if not (r and r.get('verdict') == 'PASS') and not (real.isdigit() and int(real) <= 2): raise No(f'the last {review} review found {real or "an unknown number of"} REAL problems: at most 2, all fixed, can be accepted without another look')
    return sec, engine.rounds_snapshot(v, sec)


def decide(kind, about, choice, why, evidence, undo, ask=None, usd=None, video=None, sure='high', review=None, answer=None):
    import engine
    m = mandate()
    if ask:
        a = next((x for x in engine.load_asks() if x['id'] == ask), None)
        if a is None: raise No(f'no question "{ask}" in ops/asks.yaml')
        if a['status'] != 'open': raise No(f'"{ask}" is {a["status"]} already')
        if a.get('stop'): raise No(f'"{ask}" lifts a stop on a video: only his own words do')
        kind, about = m.get('asks', {}).get(ask), ' '.join(a['ask'].split())
        if not kind: raise No(f'"{ask}" is not sorted in ops/mandate.yaml, so it is Albert\'s')
    may(kind, usd, video); extra = {}
    if review or answer:
        if kind not in ('review_round', 'script_accept'): raise No('--review goes with --kind review_round or script_accept')
        extra['sec'], extra['counts'] = round_rule(video, review, answer, kind); extra.update(review=review, answer=answer)
    fields = dict(about=about, choice=choice, why=why, evidence=evidence, undo=undo)
    for k, v in fields.items():
        if len(str(v or '').split()) < (2 if k == 'choice' else 4): raise No(f'--{k} needs a full line: a decision nobody can check or take back is not made')
    if HIS_ACTS.search(choice): raise No(f'the choice says "{HIS_ACTS.search(choice).group(0)}": that act is always Albert\'s')
    if any(NOT_HIM.search(str(v)) for v in (choice, why)): raise No('it may not speak for Albert: say what the chief decides, and quote him only under --evidence')
    if re.match(r'\s*(?:cannot|can\'t|no way|impossible|none)\b', undo, re.I): raise No('it cannot be undone, so it is Albert\'s')
    if sure not in ('high', 'medium'): raise No('not sure means it is Albert\'s')
    if tested().get(kind, (0, 0))[1] < 5: sure = 'medium'      # a kind hardly tested on his past answers is shown to him first in the daily message
    rows = log(); i = f'D-{sum(r["what"] == "decide" for r in rows) + 1:03d}'
    row = dict(what='decide', id=i, at=clock.stamp(), by=f'chief of staff, mandate {m["id"]}', kind=kind, **fields, sure=sure, **extra, **{k: v for k, v in dict(ask=ask, usd=usd, video=video).items() if v is not None})
    write(row); return row


def write(row):
    with open(LOG, 'a') as f: f.write(json.dumps(row, ensure_ascii=False) + '\n')


def reverse(i, words, source):
    d = standing().get(i)
    if d is None: raise No(f'{i} is not a standing decision')
    if not words.strip() or len(source.split()) < 3: raise No('his exact words and where and when he said them')
    write(dict(what='reverse', of=i, at=clock.stamp(), words=words, source=source, kind=d['kind'])); return d


def short(t, n=22): w = str(t).split(); return ' '.join(w[:n]) + (' ...' if len(w) > n else '')


def queue():
    import engine
    m = mandate(); mine, his = [], []
    for a in engine.load_asks():
        if a['status'] != 'open': continue
        k = m.get('asks', {}).get(a['id'])
        try:
            if a.get('stop'): raise No('it lifts a stop: only his words do')
            may(k, bare=True)
            mine.append((a, k))
        except No as e: his.append((a, k or 'not sorted', str(e)))
    return mine, his


def brief(days=1):
    import datetime, engine
    m = mandate(); edge = (clock.now() - datetime.timedelta(days=days)).strftime('%Y-%m-%d %H:%M'); S = standing(); new = [r for r in S.values() if r['at'] >= edge]; mine, his = queue()
    order = {b: n for n, b in enumerate(('now', 'first-upload', 'later'))}; his.sort(key=lambda x: (order.get(x[0]['blocks'], 9), x[0]['since']))
    out = [f'CHIEF OF STAFF, {clock.stamp()} (mandate {m["id"]}, {m["status"]})', '', f'DECIDED FOR YOU ({len(new)}). Say "reverse D-..." and it is undone.']
    for r in sorted(new, key=lambda r: r['sure'] != 'medium'): out.append(f'- {r["id"]}{" (less sure: please look)" if r["sure"] == "medium" else ""}: {short(r["about"])} -> {r["choice"]}. Why: {short(r["why"])}')
    now = [x for x in his if x[0]['blocks'] == 'now']
    out += ['', f'YOURS ({len(his)}; {len(now)} hold up work now)'] + [f'- {short(a["ask"])} Suggested: {short(re.sub(r"^[(]ours[)] *", "", a["default"]), 14)}' for a, k, e in his[:5]] + ([f'- and {len(his) - 5} that can wait: python3 scripts/chief.py queue'] if len(his) > 5 else [])
    if mine: out += ['', f'STILL WITH THE CHIEF: {len(mine)}']
    rec = record(); n = sum(a for a, _ in rec.values()); back = sum(r['what'] == 'reverse' for r in log())
    return '\n'.join(out + ['', f'TRACK RECORD: {n} decided, {back} reversed by you'])


def check():
    """-> [fault]"""
    bad = []
    try: m = mandate()
    except No as e: return [str(e)]
    if not his_words_on_record(m): bad.append('the words that gave the mandate are not in memory/DECISIONS.md')
    bad += [f'{k} is marked the chief\'s in ops/mandate.yaml: it is always Albert\'s' for k in ALWAYS_HIS if (m['kinds'].get(k) or {}).get('lane') != 'albert']
    bad += [f'ask {i}: no kind "{k}"' for i, k in (m.get('asks') or {}).items() if k not in m['kinds']]
    try: rows = log()
    except No as e: return bad + [str(e)]
    ids = [r['id'] for r in rows if r['what'] == 'decide']
    if len(ids) != len(set(ids)): bad.append('two decisions carry one number')
    bad += [f'{r["id"]}: {r["kind"]} was never the chief\'s' for r in rows if r['what'] == 'decide' and r['kind'] in ALWAYS_HIS]
    return bad


def main(a):
    if not a or a[0] in ('-h', '--help'): print(__doc__); return 0
    cmd, a, opt, pos = a[0], a[1:], {}, []
    while a:
        x = a.pop(0)
        if x.startswith('--'):
            if not a: print(f'chief: {x} needs a value', file=sys.stderr); return 2
            opt[x[2:]] = a.pop(0)
        else: pos.append(x)
    try:
        if cmd == 'queue':
            mine, his = queue(); print(f'THE CHIEF MAY DECIDE ({len(mine)})'); [print(f'- {a_["id"]} [{k}] {short(a_["ask"])} | suggested: {short(a_["default"], 14)}') for a_, k in mine]
            print(f'\nALBERT\'S ({len(his)})'); [print(f'- {a_["id"]} [{k}; {a_["blocks"]}] {short(a_["ask"])}') for a_, k, _ in his]; return 0
        if cmd == 'may' and pos:
            k = mandate().get('asks', {}).get(pos[0], pos[0]); may(k, opt.get('usd'), opt.get('video')); print(f'yes: {k} is the chief\'s. Rule: {mandate()["kinds"][k]["rule"]}'); return 0
        if cmd == 'decide':
            r = decide(opt.get('kind'), opt.get('about'), opt.get('choice'), opt.get('why'), opt.get('evidence'), opt.get('undo'), opt.get('ask'), opt.get('usd'), opt.get('video'), opt.get('sure', 'high'), opt.get('review'), opt.get('answer'))
            print(f'{r["id"]} decided under mandate: {r["choice"]}'); return 0
        if cmd == 'reverse' and pos: d = reverse(pos[0], opt.get('words', ''), opt.get('source', '')); print(f'{pos[0]} reversed. Undo it now: {d["undo"]}'); return 0
        if cmd == 'brief': print(brief(float(opt.get('days', 1)))); return 0
        if cmd == 'record':
            for k, (n, b) in sorted(record().items()): print(f'{k}: {n} decided, {b} of the last {min(n, 10)} reversed')
            for k, (r, n) in sorted(tested().items()): print(f'back-test {k}: {r} of {n} of his past answers')
            return 0
        if cmd == 'off' and pos:
            s = MANDATE.read_text(); MANDATE.write_text(re.sub(r"(?m)^status: .*$", f"status: 'off'        # {' '.join(pos)} ({clock.stamp()})", s, count=1)); print('The mandate is off. Everything is Albert\'s again.'); return 0
        if cmd == 'check': bad = check(); [print('FAIL ' + b) for b in bad]; print(f'CHIEF: {"FAIL" if bad else "PASS"}'); return 1 if bad else 0
    except No as e: print(f'ALBERT\'S: {e}'); return 3
    except BrokenPipeError: return 0
    print('chief: see python3 scripts/chief.py --help', file=sys.stderr); return 2


if __name__ == '__main__': sys.exit(main(sys.argv[1:]))
