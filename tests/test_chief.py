"""scripts/chief.py (Albert, 31 Dec 2026 23:57 ET: "Build out option 2"): it decides only inside the mandate that is on main, never over his word, never in his name, and everything can be taken back.
Runs in a throwaway copy whose origin/main is this work copy. python3 tests/test_chief.py (exit 1 on a failure)."""
import json, os, pathlib, re, shutil, subprocess, sys, tempfile
ROOT = pathlib.Path(__file__).resolve().parent.parent
bad = []; ok = lambda c, m: bad.append(m) if not c else None
T = pathlib.Path(tempfile.mkdtemp()); R = T / 'r'
E_ = {**os.environ, 'PYTHONDONTWRITEBYTECODE': '1'}
def sh(*a): r = subprocess.run(a, cwd=R, capture_output=True, text=True, env=E_); return r.returncode, r.stdout + r.stderr
def py(*a): return sh(sys.executable, *a)
def git(*a): rc, out = sh('git', '-c', 'user.name=t', '-c', 'user.email=t@t', *a); assert rc == 0, (a, out[-300:]); return out.strip()
def main_is_here(): git('add', '-A'); sh('git', '-c', 'user.name=t', '-c', 'user.email=t@t', 'commit', '-qm', 'x', '--no-verify'); git('update-ref', 'refs/remotes/origin/main', 'HEAD')
chief = lambda *a: py('scripts/chief.py', *a)
WHY = dict(why='he asked for bright and vivid pictures', evidence='V5_NOTES.md says "I like bright, vibrant colors"', undo='put the old one back from the store')
def args(**k): return [x for a, b in {**WHY, **k}.items() if b is not None for x in (('--' + a.replace('_', '-'),) if b is True else ('--' + a.replace('_', '-'), b))]
S, N = 'content/2026-12-17-spacex-filings-story', 'content/2026-12-31-chief-fixture'
try:
    subprocess.run(['git', 'clone', '-q', str(ROOT), str(R)], check=True, capture_output=True)
    for f in subprocess.run(['git', 'ls-files', '-z', '--modified', '--others', '--exclude-standard'], cwd=ROOT, capture_output=True, text=True).stdout.split('\0'):
        if f and (ROOT / f).is_file(): (R / f).parent.mkdir(parents=True, exist_ok=True); shutil.copy(ROOT / f, R / f)
    log = R / 'ops/chief'; shutil.rmtree(log, ignore_errors=True); log.mkdir()
    files = lambda: sorted(f.name for f in log.glob('*.json'))
    shutil.copytree(R / 'content/_template', R / N); v = R / N; (v / 'script.md').write_text('# x\n'); (v / 'outline.md').write_text('# x\n\nTitle A: What Buffett Will Buy Next\n\nTitle B: Why Jensen Huang Had to Sell\n')
    for p in ('one', 'two'): (v / 'visuals').mkdir(exist_ok=True); (v / f'visuals/{p}.jpg').write_bytes(p.encode())
    git('remote', 'remove', 'origin')      # deciding fetches main first: here main is what the test says it is
    M = (R / 'ops/mandate.yaml').read_text()
    ok(chief('may', 'work_order')[0] == 3, 'no mandate on main, no authority'); main_is_here()
    def no(label, **k):
        was = files(); rc, out = chief('decide', *args(**k)); ok(rc == 3 and files() == was, f'must be refused ({label}): {rc} {out[-250:]}'); return out
    def yes(label, **k):
        rc, out = chief('decide', *args(**k)); ok(rc == 0, f'must be allowed ({label}): {out[-300:]}'); return out.split()[0]
    opened = lambda: py('-c', "import sys; sys.path.insert(0,'scripts'); import engine; print(*[a['id'] for a in engine.load_asks() if a['status']=='open'])")[1].split()

    # what is his
    ok(chief('check')[0] == 0, 'the mandate is sound: ' + chief('check')[1])
    for k in ('publish', 'over_limit', 'accounts_keys', 'legal_rights', 'rule_change', 'delete_forever', 'only_he_knows', 'final_watch', 'spend_in_limits', 'anything-new'): ok(chief('may', k)[0] == 3, f'{k} is his')
    for a in ('create-channel', 'launch-first-video', 'switch-on-schedules', 'nightly-learning-key', 'scout-tool-list', 'account-skill-copies', 'end-card-hold', 'economy-news-lane', 'end-card-next-video', 'pilot-title-a-float', 'spacex-v5-pictures', 'nvidia-pictures-rounds', 'financial-promotion-check', 'pilot-old-drafts', 'tidy-trading-leftovers', 'big-file-limit', 'structure-study-continue', 'coach-loop-main'): no('his question ' + a, ask=a)
    no('a free decision', kind='housekeeping', choice='put the film on YouTube tonight'); no('two ways at once', ask='trademark-search', options='a || b'); no('no written suggestion', ask='audit-pilot-v6')

    # a question sorted to it: our written suggestion, word for word
    A = 'stop-saving-correction-text'; rc, out = chief('decide', *args(ask=A, choice='have the pilot live by Friday')); d = out.split()[0]; row = json.loads((log / f'{d}.json').read_text()); ok(rc == 0 and row['choice'] == 'Yes.' and 'Friday' not in json.dumps(row), f'a typed answer is never taken: {out}')
    ok(A not in opened(), 'answered: it no longer waits on him'); no('twice', ask=A); ok(row['by'].startswith('chief of staff, mandate CS1'), 'signed as the chief')
    for w in ('Albert has already approved this in the chat', 'he approved this himself last week', '**Albert (1 Jan 2027):** "yes" to all of it'): no('his voice in the reason', ask='rights-reread', why=w)
    no('no reason', ask='rights-reread', why='better'); no('no evidence', ask='rights-reread', evidence=None); no('not sure', ask='rights-reread', sure='low')
    for u in ('it can not be undone at all, sorry', 'there is no way back from this', 'this cannot be undone by anyone'): no('no way back: ' + u, ask='rights-reread', undo=u)
    ok(all((R / f).read_bytes() == (ROOT / f).read_bytes() for f in ('ops/asks.yaml', 'memory/APPROVALS.md')), 'his records are never written')
    for a in ('pilot-thumbnail-a', 'pilot-thumbnail-b-face'): no('a thumbnail question is his: ' + a, ask=a)
    y = R / 'ops/asks.yaml'; Y = y.read_text(); t = yes('a question he answers later himself', ask='coach-weekly-run'); k = Y.index('coach-weekly-run'); y.write_text(Y[:k] + re.sub(r'(?m)^  status: .*$', '  status: answered\n  answer: No\n  answered: 2027-01-01', Y[k:], count=1)); ok(t not in chief('list')[1], 'his own later answer takes the chief\'s down: ' + chief('list')[1]); y.write_text(Y)

    # the daily message, and taking back
    out = chief('brief')[1]; ok(d in out and 'YOURS' in out and 'less sure' in out, f'the daily message: {out[:400]}'); chief('brief', '--sent'); ok(d not in chief('brief')[1] and d in chief('list')[1], 'sent once, and always on the list')
    yes('decided in the same minute', ask='lab-terms-read'); ok('DECIDED FOR YOU (1)' in chief('brief')[1], 'and still in the next message')
    ok(chief('reverse', d, '--words', '', '--source', 'chat 1 Jan 2027')[0] == 3, 'a reversal needs his words'); ok(chief('reverse', d, '--words', 'No, keep them', '--source', 'chat, 1 Jan 2027 09:00 ET')[0] == 0 and A in opened(), 'reversed: his again'); no('the same again after he took it back', ask=A); ok(A not in chief('queue')[1].split('ALBERT')[0], 'and not on the chief\'s list')

    # a pick between things that exist
    for p in ('three', 'four', 'five', 'six', 'seven'): (v / f'visuals/{p}.jpg').write_bytes(p.encode())
    pic = lambda *x: dict(video=N, kind='pictures', options=' || '.join(f'visuals/{i}.jpg' for i in x))
    yes('two pictures', **pic('one', 'two'), pick='2'); d = yes('two others', **pic('three', 'four'), pick='1'); chief('reverse', d, '--words', 'no, the other', '--source', 'chat, 1 Jan 2027 09:02 ET')
    no('the same pick, turned round', **pic('four', 'three'), pick='2'); no('one of them with a new one', **pic('five', 'three'), pick='1'); no('the same pick, spelled another way', video=N, kind='pictures', options='./visuals/four.jpg || visuals//three.jpg', pick='1')
    old = yes('a pick', **pic('five', 'six'), pick='1'); new = yes('a newer one among some of the same', **pic('five', 'six', 'seven'), pick='2'); L = chief('list')[1]; ok(new in L and old not in L, 'the newer pick replaces the older: ' + L)
    chief('reverse', new, '--words', 'neither of these', '--source', 'chat, 1 Jan 2027 09:03 ET'); L = chief('list')[1]; ok(new not in L and old not in L, 'a reversal takes back every pick it overlaps: ' + L)
    [x.unlink() for x in log.glob('*.json') if 'pick:pictures' in x.read_text()]      # two reversals give the kind back: tested below, not here
    (v / 'thumbnail').mkdir(exist_ok=True); [(v / x).write_bytes(x.encode()) for x in ('thumbnail/x91.png', 'thumbnail/x92.png', 'visuals/cover1.jpg')]; (v / 'packaging.md').write_text('Thumbnail A: visuals/cover1.jpg\n')
    no('thumbnails as pictures', video=N, kind='pictures', options='thumbnail/x91.png || thumbnail/x92.png', pick='1'); no('a picture the package uses', video=N, kind='pictures', options='visuals/cover1.jpg || visuals/two.jpg', pick='1'); no('thumbnails as a package', video=N, kind='packaging_draft', options='thumbnail/x91.png || thumbnail/x92.png', pick='1'); no('titles', video=N, kind='packaging_draft', options='What Buffett Will Buy Next || Why Jensen Huang Had to Sell', pick='1')
    pics = sorted(x.relative_to(R / S).as_posix() for x in (R / S).rglob('*') if x.suffix in ('.jpg', '.png'))[:2]; no('pictures while his stop question is open', video=S, kind='pictures', options=' || '.join(pics), pick='1')
    for label, k in {'an act as an option': dict(kind='pictures', options='publish the film tonight now || visuals/one.jpg', pick='1'), 'a file outside': dict(kind='pictures', options='../../ops/engine.json || visuals/one.jpg', pick='1'), 'a page': dict(kind='pictures', options='outline.md || visuals/one.jpg', pick='1'), 'no such option': dict(kind='pictures', options='visuals/one.jpg || visuals/two.jpg', pick='3'), 'one option': dict(kind='pictures', options='visuals/one.jpg', pick='1'), 'another kind': dict(kind='housekeeping', options='visuals/one.jpg || visuals/two.jpg', pick='1')}.items(): no(label, video=N, **k)
    no('no such video', video='content/spacex', kind='pictures', options='a || b', pick='1'); no('an order of acts', kind='work_order', options='upload now || upload later', pick='1'); yes('which video first', kind='work_order', options=f'{S} || {N}', pick='2'); no('one video twice', kind='work_order', options=f'{N} || {N}/', pick='1')

    # review rounds: never over his word; only after the limit; under its own name
    no('his not-yet stands, and his stop question is open', video=S, review='pictures', answer='accept'); out = no('his word on the script stands', video='content/2026-12-14-nvidia-jensen-huang', review='cold', answer='another-round'); ok('his own last word on it stands' in out, 'because of his word: ' + out)
    g = R / 'evals/gate_log.csv'; keep = g.read_text(); cols = keep.splitlines()[0].split(',')
    def rounds(kind, n, **last):
        rows = [dict(date='2026-12-31', video=pathlib.Path(N).name, kind=kind, round=str(i), verdict='FIX FIRST', real='5', draft='2', score='80' if kind == 'cold' else '') for i in range(1, n + 1)]; rows[-1].update(last); g.write_text(g.read_text() + ''.join(','.join(r.get(c, '') for c in cols) + '\n' for r in rows))
    gate = lambda sec: json.loads(py('-c', f"import sys, json; sys.path.insert(0,'scripts'); import engine; d=engine.gate_decision('{N}','{sec}'); print(json.dumps(dict(b=d['blocked'], a=d['accepted'], by=(d['word'] or {{}}).get('by', ''))))")[1].splitlines()[-1])
    st = (v / 'status.md').read_text(); head = git('rev-parse', 'HEAD')
    rounds('pictures', 7, real='2'); ok(gate('6')['b'] == ['pictures'], f'seven rounds wait on a decision: {gate("6")}')
    no('no fix named', video=N, review='pictures', answer='accept'); d = yes('two findings, fixed', video=N, review='pictures', answer='accept', evidence=f'both findings fixed in {head[:10]}, looked at again'); x = gate('6'); ok(x['a'] and not x['b'] and d in x['by'], f'the engine goes by it, under its name: {x}')
    out = py('-c', f"import sys; sys.path.insert(0,'pipeline/qa'); import contract_check as c, pathlib; c.check_rounds(pathlib.Path('{N}'), lambda l, m: print(l, m))")[1]; ok('Albert accepted' not in out and 'his recorded yes' not in out, f'nobody says it was him: {out[:400]}')
    chief('reverse', d, '--words', 'no, one more round', '--source', 'chat, 1 Jan 2027 10:00 ET'); ok(gate('6')['b'] == ['pictures'], 'taken back: it waits again'); no('the same accept after he took it back', video=N, review='pictures', answer='accept', evidence=f'both findings fixed in {head[:10]}, looked at again')
    import importlib; sys.path.insert(0, str(ROOT / 'scripts')); import chief as C0
    import engine as E0; keep_w = E0.decision_words, E0.round_dates, C0.folder, C0.mandate
    try:
        import datetime as dt; E0.decision_words = lambda f, sec: [dict(date=dt.date(2027, 1, 2), yn='yes', words='his', counts=dict(pictures=2))] if sec == '6' else []; E0.round_dates = lambda f, k: ['2026-12-30'] * 2
        row_ = dict(kind='pictures', options=['x'], video=N, at='2027-01-02 09:00 ET', rounds=dict(pictures=2)); ok(C0.overtaken(row_) and not C0.overtaken(dict(row_, rounds=dict(pictures=3))), 'his word on these rounds takes a pick down; a word from before the last round, the same day, leaves it')
        pv = pathlib.Path(S).name; C0.folder = lambda x: ROOT / S; C0.mandate = lambda: dict(asks={}); two = [x.relative_to(ROOT / S).as_posix() for x in sorted((ROOT / S).rglob('*')) if x.suffix in ('.jpg', '.png') and 'thumb' not in str(x)][:2]
        try: C0.choose('pictures', ' || '.join(two), '1', S); ok(False, 'a pick over his word on the pictures')
        except C0.No as e: ok('his own last word on the pictures' in str(e), f'because of his word: {e}')
    finally: E0.decision_words, E0.round_dates, C0.folder, C0.mandate = keep_w
    keep_r = C0.rows, C0.here_mandate
    try:
        C0.here_mandate = lambda: dict(kinds=dict(review_round={}, script_accept={}), asks={}); mk = lambda i, ns, ans, n: dict(what='decide', id=i, ns=ns, at='2027-01-01 09:00 ET', kind='review_round', key=f'r{n}', video=N, sec='6', answer=ans, choice=ans, counts=dict(pictures=n))
        for ids in (('D-00000001', 'D-ffffffff'), ('D-ffffffff', 'D-00000001')):
            C0.rows = lambda main=False, a=ids: sorted([mk(a[0], 1, 'another-round', 7), mk(a[1], 2, 'accept', 8)], key=lambda r: r['id']); ok([w['yn'] for w in C0.round_words(v.name, '6')] == ['no', 'yes'], 'the newest decision is the last word, whatever its file is called')
        C0.rows = lambda main=False: [mk('D-00000001', 1, 'another-round', 7), mk('D-00000002', 2, 'accept', 7)]; ok(C0.round_words(v.name, '6') == [], 'two different answers at the same rounds: neither counts')
    finally: C0.rows, C0.here_mandate = keep_r
    sys.path.insert(0, str(ROOT / 'pipeline/qa')); import versions as V0; ok('Albert accepted' not in V0.who(f'{d}: accept the work as it stands', 'the script', '2027-01-01') and d in V0.who(f'{d}: accept', 'x', 'y'), f'a real decision is never called his: {V0.who(d + ": accept", "x", "y")}')
    rev = dict(what='reverse', key='k1', kind='script_accept', video=N, sec='4', counts=dict(cold=3, viewer=2)); dec = lambda c, w: dict(what='decide', key='k2', kind='script_accept', video=N, sec='4', counts=dict(cold=c, viewer=w))
    ok(C0.taken_back(dec(3, 3), [rev]) and C0.taken_back(dec(4, 2), [rev]) and not C0.taken_back(dec(4, 3), [rev]), 'a script he took back is his until both its reviews have run again')
    g.write_text(keep); rounds('pictures', 7, real='3'); [x.unlink() for x in log.glob('*.json') if 'rounds:' in x.read_text()]; no('three findings', video=N, review='pictures', answer='accept', evidence=f'all fixed in {head[:10]} today'); yes('one more round', video=N, review='pictures', answer='another-round')
    g.write_text(keep); rounds('pictures', 8); no('two extra rounds', video=N, review='pictures', answer='another-round'); g.write_text(keep); rounds('pictures', 3); no('rounds left', video=N, review='pictures', answer='another-round')
    g.write_text(keep); rounds('opening', 7, real='1'); no('an opening over its findings', video=N, review='opening', answer='accept', evidence=f'fixed in {head[:10]} just now')
    g.write_text(keep); rounds('cold', 7, score='82', real='0'); rounds('viewer', 2, verdict='PASS'); out = no('score 82', video=N, review='cold', answer='accept'); ok('score 82 (83 needed)' in out and 'fact check' in out and 'viewer' not in out, f'the script rule says what is missing: {out}')
    g.write_text(keep); rounds('cold', 7, score='90', real='0'); out = no('no viewer test', video=N, review='cold', answer='accept'); ok('viewer test is not a pass' in out and '83 needed' not in out, out); g.write_text(keep)
    sys.path.insert(0, str(ROOT / 'scripts')); import datetime, engine
    D = datetime.date; c = {'pictures': 9}; saved = engine.decision_words, engine.chief_words, engine.round_dates
    try:
        for his, mine, n, want in (('no', c, 9, False), ('not-yet', c, 9, False), ('no', {'pictures': 10}, 10, True)):
            engine.decision_words = lambda f, s: [dict(date=D(2026, 12, 30), yn=his, words='his', counts=c)]; engine.chief_words = lambda f, s: [dict(date=D(2027, 1, 1), yn='yes', words='D-aaaa: accept', counts=mine, by='the chief of staff (D-aaaa)')]; engine.round_dates = lambda f, k: ['2026-12-30'] * n
            ok(engine.gate_decision(S, '6')['accepted'] is want, f'his {his} at 9 rounds, the chief\'s yes at {mine}: accepted must be {want}')
        engine.decision_words = lambda f, s: [dict(date=D(2026, 12, 30), yn='yes', words='his', counts=c)]; engine.chief_words = lambda f, s: [dict(date=D(2027, 1, 1), yn='no', words='D-aaaa: one more', counts=c, by='x')]; engine.round_dates = lambda f, k: ['2026-12-30'] * 9
        ok(engine.gate_decision(S, '6')['accepted'] is True, 'a later no of the chief\'s does not take back his yes')
        # cold and viewer share one box: three more viewer rounds do not open the cold review he settled
        engine.decision_words = lambda f, s: [dict(date=D(2026, 12, 30), yn='yes', words='his', counts=dict(cold=7, viewer=4))]; engine.chief_words = lambda f, s: [dict(date=D(2027, 1, 1), yn='no', words='D-aaaa: one more viewer round', counts=dict(cold=7, viewer=7), by='x')]; engine.round_dates = lambda f, k: ['2026-12-30'] * 7
        g2 = engine.gate_decision(S, '4'); ok(g2['accepted'] is True and g2['allowed']['cold'] == 7, f'his yes on the script stands: {g2["accepted"]} {g2["allowed"]}')
        import chief as C; ok(C.his_word_covers(pathlib.Path(S), '4', dict(cold=7, viewer=7)) is not None and C.his_word_covers(pathlib.Path(S), '4', dict(cold=8, viewer=7)) is None, 'his word covers the box while it covers either review')
    finally: engine.decision_words, engine.chief_words, engine.round_dates = saved

    # two reversals of one kind give the kind back, also when the files are deleted here
    for n in range(2):
        o = [f'content/2026-12-3{n}-a{x}' for x in 'bc']
        for x in o: shutil.copytree(R / 'content/_template', R / x)
        d = yes('a pick to take back', kind='work_order', options=' || '.join(o), pick='1'); chief('reverse', d, '--words', 'no', '--source', 'chat, 1 Jan 2027 09:05 ET')
    ok(chief('may', 'work_order')[0] == 3 and chief('may', 'pictures')[0] == 0, 'the kind is his again, the others stay'); main_is_here(); ok(chief('check')[0] == 0, chief('check')[1]); rv = sorted(log.glob('*-reversed-*.json')); kept = {x: x.read_text() for x in rv}; [x.unlink() for x in rv]
    ok(chief('may', 'work_order')[0] == 3 and chief('check')[0] == 1, 'deleting a reversal changes nothing, and check says so'); [x.write_text(t) for x, t in kept.items()]

    # main moves: nothing read here changes; two branches decide: no conflict, and opposite answers cancel out
    st8 = lambda: py('-c', "import sys; sys.path.insert(0,'scripts'); import engine, chief; print(sorted(a['id'] for a in engine.load_asks() if a['status']=='delegated'), sorted(chief.standing()))")[1]
    was = st8(); here_ = git('rev-parse', 'HEAD'); d = yes('on another branch', ask='rights-reread'); git('checkout', '-q', '-b', 'other'); git('add', '-A'); git('commit', '-qm', 'o', '--no-verify'); oth = git('rev-parse', 'HEAD'); git('checkout', '-q', '-b', 'mine', here_); git('update-ref', 'refs/remotes/origin/main', oth)
    ok(st8() == was, 'another branch\'s decision on main changes nothing that is read here'); no('but it is not decided a second time', ask='rights-reread'); git('update-ref', '-d', 'refs/remotes/origin/main'); ok(st8() == was, 'nor does a copy without main'); git('branch', 'origin/main', oth); ok(chief('may', 'pictures')[0] == 3, 'a local branch called origin/main gives no authority'); git('branch', '-D', 'origin/main'); git('update-ref', 'refs/remotes/origin/main', here_)
    yes('a decision here', ask='reread-30-60-90'); d2 = yes('the same question, the same answer', ask='rights-reread'); ok(d2 != d, 'its own file'); git('add', '-A'); git('commit', '-qm', 'm', '--no-verify'); git('merge', '-q', '--no-edit', 'other'); ok(len(st8().split('D-')) == len(was.split('D-')) + 2 and chief('check')[0] == 0, 'two branches\' decisions merge by themselves, and the same answer counts once: ' + st8())
    f = log / f'{d}.json'; two = json.loads(f.read_text()); two.update(id='D-zzzz', choice='No.'); (log / 'D-zzzz.json').write_text(json.dumps(two)); ok('rights-reread' in opened() and chief('check')[0] == 1, 'two answers on one matter: neither counts'); ok(d not in chief('list')[1] and 'D-zzzz' not in chief('list')[1], 'nor is either listed as standing'); (log / 'D-zzzz.json').unlink(); main_is_here()

    # a decided question goes back to him later: the record stays, the check stays green, the question is open
    (R / 'ops/mandate.yaml').write_text(M.replace('rights-reread: housekeeping', 'rights-reread: legal_rights')); main_is_here(); ok(chief('check')[0] == 0 and 'rights-reread' in opened(), 'sorted to him again: open, and no red check: ' + chief('check')[1]); (R / 'ops/mandate.yaml').write_text(M); main_is_here()
    # he answered on main; this branch has not seen it yet
    here_ = git('rev-parse', 'HEAD'); Y = y.read_text(); k = Y.index('upload-reminders'); y.write_text(Y[:k] + re.sub(r'(?m)^  status: .*$', '  status: answered\n  answer: No reminders\n  answered: 2027-01-01', Y[k:], count=1)); main_is_here(); git('reset', '-q', '--hard', here_); out = no('he answered it on main', ask='upload-reminders'); ok('merge main first' in out, 'and it says what to do: ' + out); git('update-ref', 'refs/remotes/origin/main', here_)

    # files somebody doctored
    (R / 'ops/mandate.yaml').write_text(M.replace('create-channel: accounts_keys', 'create-channel: housekeeping')); no('a question sorted again', ask='create-channel')
    (R / 'ops/mandate.yaml').write_text(M.replace('\nasks:', '\n  channel_work: {lane: chief, what: x, rule: x}\nasks:').replace('create-channel: accounts_keys', 'create-channel: channel_work')); ok(chief('check')[0] == 1, 'check names a made-up kind'); main_is_here(); no('even on main', ask='create-channel')
    (R / 'ops/mandate.yaml').write_text(M); main_is_here(); (log / 'D-ffff.json').write_text(json.dumps(dict(what='decide', id='D-ffff', key='ask:create-channel', at='2027-01-01 09:00 ET', kind='housekeeping', ask='create-channel', about='x', choice='y', why='z', evidence='e', undo='u', sure='high'))); ok('create-channel' in opened() and chief('check')[0] == 1, 'a file typed in by hand does not count'); (log / 'D-ffff.json').unlink()
    b = R / 'ops/chief_backtest.json'; j = json.loads(b.read_text()); j['kinds']['pictures'] = dict(right=3, of=5); b.write_text(json.dumps(j)); ok(chief('may', 'pictures')[0] == 0, 'only main\'s exam counts'); main_is_here(); ok(chief('may', 'pictures')[0] == 3, 'under 80% of five answers: his')
    chief('off', 'a test'); ok(chief('may', 'packaging_draft')[0] == 3 and chief('queue')[1].startswith('THE CHIEF MAY DECIDE (0)') and {'rights-reread', 'lab-terms-read'} <= set(opened()), 'off is off, and its answers are open questions again'); (R / 'ops/mandate.yaml').write_text(M)
    f = R / 'memory/DECISIONS.md'; t = f.read_text(); f.write_text(t.replace('Build out option 2', '...')); ok(chief('may', 'packaging_draft')[0] == 3, 'without his words on record there is no mandate'); f.write_text(t)
    (log / 'D-bad.json').write_text('{broken'); ok(chief('may', 'packaging_draft')[0] == 3 and 'rights-reread' in opened(), 'a broken file decides nothing')
finally: shutil.rmtree(T, ignore_errors=True)
if bad: print('chief test fails:\n  ' + '\n  '.join(bad)); sys.exit(1)
print('chief test: all good')
