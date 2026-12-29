#!/usr/bin/env python3
"""plan_gate.py: the cheap plan checks, run BEFORE any long film (PILOT_LESSONS 207; R20c, 21 Dec 2026).

  python3 pipeline/qa/plan_gate.py content/<folder> [--work WORK]       exit 1 when a strict check FAILs; nothing is filmed, no browser starts (text_fit is not run here)
  --work: a folder holding the page already built (render_video.py passes its own): a scene video's UNIQUE times and MOTION are read from it; without it they are estimates / not yet measured, and it says so

Before this, the variety, layout, unique, info and near-copy checks ran only after the 50-minute stills film of the pictures pack, so a repeated picture cost an hour.
The gate runs, in order: VOICE (scene_facts.py: a scene plan against the voice as it is now, PROBLEMS P109), UNIQUE (unique_images), COUNT/LAYOUT (layout_variety), VARIETY (variety_check), INFO (info_check), NEARCOPY (near_copy), SCENES (scene_similarity,
cached embeddings), SPEND (spend_check, which reads the one spend() figure), and a link check (ARCHIVE-LINK: the pack's check copy must link visuals/archive as well as
backgrounds, or archive pictures are downloaded or missed). Each check is the tool's own run(); a tool that cannot run is a WARN, never a silent pass.
pictures_pack.py runs it first (before make_copy's stills film) and render_video.py --chunks runs it before filming; both refuse on a FAIL.
Strict scope is the video's own (imagery_plan.r18_video / r19_video); older videos get WARN lines."""
import pathlib, sys, time
HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE))


def _info(video):
    """info_check has a command line only: run it and read its verdict (exit code and its FAIL lines)."""
    import subprocess
    r = subprocess.run([sys.executable, str(HERE / 'info_check.py'), str(video), '--quiet'], capture_output=True, text=True)
    out = [l for l in (r.stdout + r.stderr).splitlines() if l.strip()]
    return ([l for l in out if 'FAIL' in l][:5] if r.returncode else []), [], (out[-1] if out else 'INFO: no output')


R19_LABELS = ('COUNT', 'NEARCOPY', 'SCENES', 'SHOTS')


def checks(work=None):
    import unique_images, layout_variety, variety_check, near_copy, scene_similarity, spend_check, scene_facts
    return [('VOICE', scene_facts.run_voice), ('UNIQUE', lambda v: unique_images.run(v, at='plan', work=work)), ('LAYOUT', layout_variety.run), ('VARIETY', lambda v: variety_check.run(v, at='plan', work=work)), ('INFO', _info),
            ('NEARCOPY', near_copy.run), ('SCENES', scene_similarity.run), ('SPEND', spend_check.run)]


def archive_link_problem(pack_py=None):
    """pictures_pack.make_copy must link visuals/archive next to visuals/backgrounds (PILOT_LESSONS 207)."""
    t = pathlib.Path(pack_py or HERE / 'pictures_pack.py').read_text()
    return None if "visuals/archive" in t[t.index('def make_copy'):t.index('def run(')] else 'ARCHIVE-LINK: pictures_pack.make_copy does not link visuals/archive into the check copy'


def gate(video, work=None, run_checks=None, real=None):
    """-> (ok, lines). real: the real video folder when `video` is a check copy (zz-<folder>-pics): strict scope and spend are read from the real folder (review 5). run_checks: [(label, fn(video) -> (fails, warns, info))] (a test replaces them)."""
    import imagery_plan
    video = pathlib.Path(video); real = pathlib.Path(real) if real else video; strict = imagery_plan.r18_video(real) or imagery_plan.r19_video(real); lines, bad = [], False
    t0 = time.time()
    for label, fn in (run_checks if run_checks is not None else checks(work)):
        # each check is judged by ITS OWN rule's scope (21 Dec 2026): R19 checks by r19_video, the rest by r18_video (which is also true for any R19 video). One flag for all made SpaceX v4 (R18 strict, R19 not) FAIL on R19 checks.
        strict = imagery_plan.r19_video(real) if label in R19_LABELS else imagery_plan.r18_video(real)
        try:
            r = fn(real if label == 'SPEND' else video); f, w, i = r if len(r) == 3 else (r[0], r[1], '')
        except Exception as e: f, w, i = ([f'{label}: could not run ({type(e).__name__}: {str(e)[:100]})'] if strict else []), ([] if strict else [f'{label}: could not run ({type(e).__name__}: {str(e)[:100]})']), f'{label}: skipped'      # a strict check that crashes FAILs (review 19)
        verdict = 'FAIL' if f and strict else 'WARN' if (f or w) else 'PASS'
        bad |= verdict == 'FAIL'
        lines.append(f'{label:9} {verdict} ({len(f)} finding(s)): ' + ((f or w or [i])[0][:170]))
    prob = archive_link_problem() if run_checks is None else None
    if prob: lines.append(f'ARCHIVE-LINK FAIL: {prob}'); bad = True
    strict = imagery_plan.r18_video(real)
    lines.append(f'PLAN GATE: {"FAIL" if bad else "PASS"} in {time.time() - t0:.1f} s (nothing filmed; {"strict" if strict else "advisory"} scope)')
    return not bad, lines


if __name__ == '__main__':
    a = sys.argv[1:]
    if not a or a[0] in ('-h', '--help'): sys.exit(__doc__)
    ok, lines = gate(a[0], a[a.index('--work') + 1] if '--work' in a else None); print('\n'.join(lines)); sys.exit(0 if ok else 1)
