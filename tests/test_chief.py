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

    # which goes first: two or more that exist; the newest order stands; a reversal takes back every order that shares one of them
    F = [f'content/2026-12-31-f{x}' for x in 'abc']
    for x in F: shutil.copytree(R / 'content/_template', R / x)
    order = lambda *x: ' || '.join(x)
    old = yes('two videos', options=order(F[0], F[1]), pick='1'); new = yes('a newer order with one of the same', options=order(F[0], F[1], F[2]), pick='2'); L = chief('list')[1]; ok(new in L and old not in L, 'the newer order replaces the older: ' + L)
    no('the same order, turned round', options=order(F[1], F[0]), pick='2'); no('the same order, spelled another way', options=order('./' + F[1], F[0] + '/'), pick='1')
    chief('reverse', new, '--words', 'neither of these', '--source', 'chat, 1 Jan 2027 09:03 ET'); L = chief('list')[1]; ok(new not in L and old not in L, 'taken back: both are gone: ' + L); no('one of them with a new one', options=order(F[2], N), pick='1')
    [x.unlink() for x in log.glob('*.json') if '"first:' in x.read_text()]      # two reversals give the kind back: tested below, not here
    for label, k in {'an order of acts': dict(options='upload now || upload later', pick='1'), 'pictures': dict(options='visuals/one.jpg || visuals/two.jpg', pick='1'), 'titles': dict(options='What Buffett Will Buy Next || Why Jensen Huang Had to Sell', pick='1'), 'one video twice': dict(options=order(N, N + '/'), pick='1'), 'one option': dict(options=N, pick='1'), 'no such option': dict(options=order(S, N), pick='3')}.items(): no(label, **k)
    for k in ('review_round', 'script_accept', 'pictures', 'packaging_draft'): ok(chief('may', k)[0] == 3, f'{k} is not in this version')
    no('a review box', video=N, review='pictures', answer='accept'); no('a review box by its question', ask='nvidia-pictures-rounds')

    # two reversals of one kind give the kind back, also when the files are deleted here
    for n in range(2):
        o = [f'content/2026-12-3{n}-a{x}' for x in 'bc']
        for x in o: shutil.copytree(R / 'content/_template', R / x)
        d = yes('an order to take back', options=' || '.join(o), pick='1'); chief('reverse', d, '--words', 'no', '--source', 'chat, 1 Jan 2027 09:05 ET')
    ok(chief('may', 'work_order')[0] == 3 and chief('may', 'housekeeping')[0] == 0, 'the kind is his again, the others stay'); main_is_here(); ok(chief('check')[0] == 0, chief('check')[1]); rv = sorted(log.glob('*-reversed-*.json')); kept = {x: x.read_text() for x in rv}; [x.unlink() for x in rv]
    ok(chief('may', 'work_order')[0] == 3 and chief('check')[0] == 1, 'deleting a reversal changes nothing, and check says so'); [x.write_text(t) for x, t in kept.items()]

    # main moves: nothing read here changes; two branches decide: no conflict, and opposite answers cancel out
    st8 = lambda: py('-c', "import sys; sys.path.insert(0,'scripts'); import engine, chief; print(sorted(a['id'] for a in engine.load_asks() if a['status']=='delegated'), sorted(chief.standing()))")[1]
    was = st8(); here_ = git('rev-parse', 'HEAD'); d = yes('on another branch', ask='rights-reread'); git('checkout', '-q', '-b', 'other'); git('add', '-A'); git('commit', '-qm', 'o', '--no-verify'); oth = git('rev-parse', 'HEAD'); git('checkout', '-q', '-b', 'mine', here_); git('update-ref', 'refs/remotes/origin/main', oth)
    ok(st8() == was, 'another branch\'s decision on main changes nothing that is read here'); no('but it is not decided a second time', ask='rights-reread'); git('update-ref', '-d', 'refs/remotes/origin/main'); ok(st8() == was, 'nor does a copy without main'); git('branch', 'origin/main', oth); ok(chief('may', 'housekeeping')[0] == 3, 'a local branch called origin/main gives no authority'); git('branch', '-D', 'origin/main'); git('update-ref', 'refs/remotes/origin/main', here_)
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
    b = R / 'ops/chief_backtest.json'; j = json.loads(b.read_text()); j['kinds']['housekeeping'] = dict(right=3, of=5); b.write_text(json.dumps(j)); ok(chief('may', 'housekeeping')[0] == 0, 'only main\'s exam counts'); main_is_here(); ok(chief('may', 'housekeeping')[0] == 3, 'under 80% of five answers: his')
    chief('off', 'a test'); ok(chief('may', 'housekeeping')[0] == 3 and chief('queue')[1].startswith('THE CHIEF MAY DECIDE (0)') and {'rights-reread', 'lab-terms-read'} <= set(opened()), 'off is off, and its answers are open questions again'); (R / 'ops/mandate.yaml').write_text(M)
    f = R / 'memory/DECISIONS.md'; t = f.read_text(); f.write_text(t.replace('Build out option 2', '...')); ok(chief('may', 'housekeeping')[0] == 3, 'without his words on record there is no mandate'); f.write_text(t)
    (log / 'D-bad.json').write_text('{broken'); ok(chief('may', 'housekeeping')[0] == 3 and 'rights-reread' in opened(), 'a broken file decides nothing')
finally: shutil.rmtree(T, ignore_errors=True)
if bad: print('chief test fails:\n  ' + '\n  '.join(bad)); sys.exit(1)
print('chief test: all good')
