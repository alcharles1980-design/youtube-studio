"""Held pictures estimated from the PLAN, before any filming (PILOT_LESSONS 71, P20; added 16 Dec 2026).

Video 2's full cut (16 Dec 2026): a picture held 9.4 s into the chapter break at 7:37 was found only by final_check.py on the
finished file, after a 40-minute render. This check needs no browser and no render: it reads the picture plan
(visuals/spec.py) and the voice timings (voice/sentences.json) and places every visible change the way build.py places
them: a new paragraph (new background), a step's objects at the start of their sentence, and a `frac` object that far into
its sentence. The gap from one change to the next is the estimated time a picture stays on screen.

  into a chapter break (the next change is a chapter's first paragraph): FAIL at 4.5 s or more, WARN at 3.5 s or more (17 Dec 2026: final_check marks HIGH at 5.0 s
  and the plan's estimate runs about 0.4 s off, so the old 8 s limit let a 5 s hold through)
  anywhere else: WARN at 8 s or more (final_check's MEDIUM); 5-8 s is listed as LOW (printed, not a warning)

Not counted as a change: a source line (`src`), the R1 pulse inside a long sentence, and an object drawn again where the
same object already sits in the same paragraph (same `k`, x, y and main words: a card re-drawn in place with only a new
kicker reads as the same picture). Calibrated on video 2 (16 Dec 2026): the plan before the n45 fix gives 10.0 s into the chapter break at
7:36.7 (final_check measured 9.4 s, HIGH); after the fix 7.6 s inside the chapter at 7:36.7-7:44.4 (final_check: 7.2 s LOW
at 7:37.0-7:44.2). What it still cannot see: how big a change looks on screen. seam_stills.py (a filmed probe) and
final_check.py (the file) stay the measures; this is the cheap first look.

usage: python3 pipeline/qa/plan_holds.py content/<folder>        exit 1 on a FAIL
Called by contract_check.py --stage render (HOLDS lines) and by render_video.py before it films the body."""
import json, pathlib, runpy, sys

FAIL_AT, WARN_AT, OTHER_WARN_AT = 4.5, 3.5, 5.0      # FAIL_AT / WARN_AT: into a chapter break. LOW_AT: the list of 5-8 s holds inside a chapter
# (20 Dec 2026, Albert 04:46 ET: body still limit 8 s -> 5 s; OTHER_WARN_AT follows pace_targets.json body.max_gap_s.)
LOW_AT = 5.0
MAIN = ('big', 't', 'a', 'v', 'q', 'n', 'title', 'items', 'pct')   # the words that make it a new picture (a new kicker alone does not)
WEAK = {'src'}                       # too small to read as a new picture
END_SKIP = 30.0                      # the end card is meant to hold (final_check skips the last 30 s too)
mmss = lambda t: f'{int(t // 60)}:{t % 60:04.1f}'


def changes(spec, rows, hook_p):
    """-> (sorted change times on the body clock, chapter start times, body end). The same placing as build.py."""
    body = sorted({r['p'] for r in rows if r['p'] >= hook_p})
    if not body: return [], [], 0.0
    t0_body = min(r['t0'] for r in rows if r['p'] == body[0])
    ev, chap, end = set(), [], 0.0
    for k, (e, p) in enumerate(zip(spec, body)):
        sents = [r for r in rows if r['p'] == p]
        if not sents: continue
        start = round(sents[0]['t0'] - t0_body, 3); ev.add(start)
        if e.get('chapter') and k > 0: chap.append(start)
        steps = list(e.get('steps', [])); placed = set()
        for i, r in enumerate(sents):
            t = r['t0'] - t0_body
            for o in (steps[i] if i < len(steps) else []):
                if not isinstance(o, dict) or o.get('k') in WEAK: continue
                spot = (o.get('k'), o.get('x'), o.get('y')) + tuple(str(o.get(f)) for f in MAIN)
                if spot[1] is not None and spot in placed: continue          # re-drawn in place with the same main words: the same picture
                placed.add(spot)
                ev.add(round(t + (o.get('frac') or 0) * r['dur'], 3))
            end = max(end, t + r['dur'])
    return sorted(ev), chap, end


def holds(spec, rows, hook_p, hook_s=0.0, found=None):
    """-> list of dict(level, t0, t1, span, into_chapter) in video time (hook_s added), worst first. found: (changes, chapter breaks, end) already worked out."""
    ev, chap, end = found or changes(spec, rows, hook_p)
    out = []
    for a, b in zip(ev, ev[1:] + [end]):
        if b > end - END_SKIP: continue
        span = b - a; into = any(abs(b - c) < 1e-3 for c in chap)
        lvl = ('FAIL' if span >= FAIL_AT else 'WARN' if span >= WARN_AT else None) if into else ('WARN' if span >= OTHER_WARN_AT else 'LOW' if span >= LOW_AT else None)
        if lvl: out.append(dict(level=lvl, t0=round(hook_s + a, 1), t1=round(hook_s + b, 1), span=round(span, 1), into_chapter=into))
    out.sort(key=lambda h: (['FAIL', 'WARN', 'LOW'].index(h['level']), -h['span']))
    return out


def from_folder(v):
    """-> (holds, note). note is None when the files are there; else why nothing was checked."""
    v = pathlib.Path(v)
    sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent)); import scene_plan
    if scene_plan.has(v):
        ev = scene_plan.events(v)
        return ([], 'no narration times for visuals/SCENES.yaml yet') if ev[2] is None else (holds([], [], 0, 0.0, ev), None)
    if not (v / 'visuals/spec.py').exists() or not (v / 'voice/sentences.json').exists(): return [], 'no visuals/spec.py or voice/sentences.json yet'
    try: sp = runpy.run_path(str(v / 'visuals/spec.py'))
    except Exception as e: return [], f'visuals/spec.py does not load ({type(e).__name__}: {str(e)[:80]})'
    rows = json.load(open(v / 'voice/sentences.json'))
    hd = v / 'voice/hook_durs.json'
    hook_s = sum(json.load(open(hd))['durs']) if hd.exists() else 0.0
    return holds(sp.get('SPEC', []), rows, sp.get('HOOK_PARAGRAPHS', 0), hook_s), None


def lines(hs):
    out = []
    for h in hs:
        where = 'into the chapter break' if h['into_chapter'] else 'inside a chapter'
        out.append((h['level'], f"HOLDS: the plan holds one picture {h['span']} s {where} ({mmss(h['t0'])}-{mmss(h['t1'])}): add a step or a `frac` reveal on the last line (P20)"))
    return out


if __name__ == '__main__':
    if len(sys.argv) < 2: sys.exit(__doc__)
    hs, note = from_folder(sys.argv[1])
    if note: print('SKIP  HOLDS: ' + note); sys.exit(0)
    for lvl, msg in lines(hs): print(f'{lvl:4}  {msg}')
    nf = sum(h['level'] == 'FAIL' for h in hs); nw = sum(h['level'] == 'WARN' for h in hs)
    print(f'{nf} FAIL, {nw} WARN, {len(hs) - nf - nw} LOW (plan holds: {FAIL_AT:g} s+ into a chapter break fails, {WARN_AT:g} s+ warns; {OTHER_WARN_AT:g} s+ elsewhere warns)')
    sys.exit(1 if nf else 0)
