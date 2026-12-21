"""PILOT_LESSONS 97 (20 Dec 2026): pictures start only on a script Albert accepted. pictures_pack.guard_accepted refuses (exit 2) on a video from 2026-12-17 on whose gate 4 is not closed
(no recorded yes, no current passing cold review and viewer test); --allow-unaccepted "<15+ characters>" goes ahead with a printed warning; an older video is not judged; contract_check
gives a SCRIPT-ACCEPTED line. Run: python3 tests/test_script_accepted.py"""
import io, json, pathlib, subprocess, sys, tempfile, contextlib
ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'pipeline/qa')); sys.path.insert(0, str(ROOT / 'pipeline/voice')); sys.path.insert(0, str(ROOT / 'pipeline/render/engine'))
import pictures_pack as pp, contract_check as cc
fails = []
def expect(c, m):
    if not c: fails.append(m)
def exits(fn, *a):
    err = io.StringIO()
    try:
        with contextlib.redirect_stderr(err), contextlib.redirect_stdout(io.StringIO()): r = fn(*a)
        return None, r, err.getvalue()
    except SystemExit as e: return e.code, None, err.getvalue()
with tempfile.TemporaryDirectory() as d:
    d = pathlib.Path(d); new = d / 'content/2099-01-01-t'; old = d / 'content/2026-12-14-t'
    for v in (new, old): (v / 'audits').mkdir(parents=True); (v / 'script.md').write_text('x')
    code, _, err = exits(pp.guard_accepted, new); expect(code == 2 and 'refused' in err and 'PILOT_LESSONS 97' in err, f'unaccepted must exit 2: {code} {err[:200]}')
    code, _, err = exits(pp.guard_accepted, new, 'short'); expect(code == 2 and '15+' in err, f'short reason must exit 2: {code} {err}')
    code, r, _ = exits(pp.guard_accepted, new, 'opening test only, no script yet'); expect(code is None and r is False, f'long reason goes ahead: {code} {r}')
    code, r, _ = exits(pp.guard_accepted, old); expect(code is None and r is True, f'an older video is not judged: {code} {r}')
    ok, why = cc.script_accepted(new); expect(not ok and 'COLD' in why.upper() or 'SCORECARD' in why.upper(), f'script_accepted: {ok} {why}')
    out = []; cc.check_script_accepted(new, lambda l, m: out.append((l, m))); expect(out and out[0][0] == 'FAIL' and out[0][1].startswith('SCRIPT-ACCEPTED'), f'contract line: {out}')
    out = []; cc.check_script_accepted(old, lambda l, m: out.append((l, m))); expect(not out, f'older video silent: {out}')
# the real SpaceX video: Albert accepted the script (19 Dec 2026), so the guard passes
v = ROOT / 'content/2026-12-17-spacex-filings-story'
if v.exists():
    ok, why = cc.script_accepted(v); expect(ok, f'SpaceX should be accepted: {why}')
print('\n'.join(fails) if fails else 'script_accepted test: all good'); sys.exit(1 if fails else 0)
