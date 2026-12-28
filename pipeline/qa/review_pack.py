#!/usr/bin/env python3
"""The review pack (on trial, 13 Dec 2026; channel/TEAM.md section 5): a short film of the moments most likely to be
wrong, cut from a finished render, so the owner's first look takes about three minutes.

It is an ADDITION to Albert's full watch (approval 3), not a replacement: only he can change that.

usage: python3 pipeline/qa/review_pack.py content/<folder> VIDEO.mp4 [--out DIR] [--clips 11] [--opening 45]
                                          [--clip-seconds 10] [--qa REPORT.json] [--plan-only]

What goes in:
  1. the opening (45 s by default), whole;
  2. one clip from every chapter, at its riskiest moment;
  3. the riskiest moments left;
  4. the end card.
--clips N = N short clips after the opening, the end card being the last of them (default 11: 12 clips with the opening).
What makes a moment risky (each adds to its score):
  seam      a chapter starts (the picture and the line must change together)          3
  flag      the listen-back or the file check flagged it (the newest audits/*_qa_report_*.json)   HIGH 4, MEDIUM 2
  number    a number is drawn on screen (it must be the script's number)              2
  person    a real person is named or quoted on screen                                2
  new look  the first time a background is used                                        1
Every clip carries a label (its number, its time in the full video, why it was chosen).
Writes DIR/review-pack.mp4 and content/<folder>/audits/<today>_review_pack.md (the list, so any clip can be found in
the full video). The film is media: it is not committed to git."""
import argparse, datetime, json, pathlib, re, runpy, subprocess, sys, tempfile
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / 'scripts')); import clock  # the repo's one clock (US Eastern), scripts/clock.py

W = dict(seam=3, number=2, person=2, newlook=1)
WHY = dict(seam='chapter starts', number='number on screen', person='person named or quoted', newlook='new background', flag='flagged by the checks', end='end card')
FONT = next((p for p in ('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', '/usr/share/fonts/dejavu/DejaVuSans-Bold.ttf') if pathlib.Path(p).exists()), None)


def mmss(t):
    return f'{int(t) // 60}:{int(t) % 60:02d}'


def timeline(folder):
    """Every sentence with its start in VIDEO time: the hook film first, then the body (the same rule as
    pipeline/publish/publish_prep.py timings(): voice/sentences.json alone is in voice time)."""
    vd = folder / 'voice'
    missing = [n for n in ('hook_durs.json', 'hook_sentences.json', 'body_sentences.json') if not (vd / n).exists()]
    if missing: sys.exit(f'review pack: voice/{", voice/".join(missing)} missing. Without them the times are voice times, not video times, and every clip would be cut in the wrong place (pipeline/voice/assemble.py writes them)')
    hook_s = sum(json.loads((vd / 'hook_durs.json').read_text())['durs'])
    return json.loads((vd / 'hook_sentences.json').read_text()) + [dict(r, t0=round(hook_s + r['t0'], 3)) for r in json.loads((vd / 'body_sentences.json').read_text())]


def events(folder, qa_path=None):
    """-> (sentences, [(time, kind, weight, note)]) from the timings, the picture plan and the newest QA report."""
    sents = timeline(folder)
    ev = []
    for a, b in zip(sents, sents[1:]):
        if a['sec'] != b['sec']: ev.append((b['t0'], 'seam', W['seam'], b['sec']))
    spec_file = folder / 'visuals/spec.py'
    import scene_plan
    if scene_plan.has(folder):      # where the film's new looks, people and numbers are: from the scene file
        ev += [(t, kind, W[kind], note) for t, kind, note in scene_plan.review_events(folder)]
    elif spec_file.exists():
        ns = runpy.run_path(str(spec_file)); spec, hook = ns.get('SPEC', []), ns.get('HOOK_PARAGRAPHS', 0)
        seen_bg = set()
        for s in sents:
            i = s['p'] - hook
            if not 0 <= i < len(spec): continue
            e = spec[i]; steps = e.get('steps') or [[]]
            if s['s'] == 0 and e.get('bg') not in seen_bg:
                seen_bg.add(e.get('bg')); ev.append((s['t0'], 'newlook', W['newlook'], str(e.get('bg'))))
            if s['s'] >= len(steps): continue
            for o in steps[s['s']]:
                words = ' '.join(str(v) for k, v in o.items() if k not in ('k', 'x', 'y', 'r', 'c', 'frac', 'w', 'h') and isinstance(v, (str, int, float, list)) and not isinstance(v, bool))
                t = s['t0'] + s['dur'] * float(o.get('frac', 0.2))
                if o.get('k') in ('name', 'quote'): ev.append((t, 'person', W['person'], words[:60]))
                elif o.get('k') not in ('chap', 'src') and re.search(r'\d', words): ev.append((t, 'number', W['number'], words[:60]))
    qa = pathlib.Path(qa_path) if qa_path else next(iter(sorted((folder / 'audits').glob('*_qa_report_*.json'), reverse=True)), None)
    if qa and qa.exists():
        for it in json.loads(qa.read_text()).get('items', []):
            w = dict(CRITICAL=6, HIGH=4, MEDIUM=2).get(it.get('sev'))
            if w and it.get('t0') is not None: ev.append((float(it['t0']), 'flag', w, str(it.get('kind', ''))))
    return sents, sorted(ev), (qa.name if qa and qa.exists() else None)


def plan(sents, ev, total, n_clips, opening, clip):
    """Pick the clips: the opening, the best window in each chapter, then the best of the rest, then the end card."""
    def chapter(t):
        return next((s['sec'] for s in reversed(sents) if s['t0'] <= t), sents[0]['sec'])

    def score(start):
        inside = [e for e in ev if start <= e[0] < start + clip]
        return sum(e[2] for e in inside), inside

    end_start = max(opening, total - clip)
    cands = []
    for e in ev:                                    # a window that puts the event 40% of the way in (a seam: half way)
        start = round(min(max(opening, e[0] - clip * (0.5 if e[1] == 'seam' else 0.4)), end_start - clip), 1)
        if start >= opening: cands.append((score(start)[0], start))
    cands = sorted(set(cands), key=lambda c: (-c[0], c[1]))
    picked = []

    def free(start):
        return all(abs(start - p) >= clip * 1.5 for p in picked)

    def centred(start):
        # A chapter start inside the clip must have room on both sides: move the clip so it sits near the middle.
        seam = next((e[0] for e in ev if e[1] == 'seam' and start <= e[0] < start + clip), None)
        if seam is None or start + 0.3 * clip <= seam <= start + 0.7 * clip: return start
        return round(min(max(opening, seam - clip / 2), end_start - clip), 1)

    for sec in dict.fromkeys(s['sec'] for s in sents):                  # one from every chapter
        if len(picked) >= n_clips - 1: break
        best = next((c for c in cands if chapter(c[1] + clip / 2) == sec and free(centred(c[1]))), None)
        if best: picked.append(centred(best[1]))
    for c in cands:                                                      # then the riskiest left
        if len(picked) >= n_clips - 1: break
        if free(centred(c[1])): picked.append(centred(c[1]))
    out = [dict(start=0.0, dur=float(opening), why=['the opening, whole'], sec=sents[0]['sec'])] if opening > 0 else []
    for start in sorted(picked):
        sc, inside = score(start)
        kinds = list(dict.fromkeys(e[1] for e in sorted(inside, key=lambda e: -e[2])))
        notes = [f'{WHY[e[1]]}: {e[3]}' for e in sorted(inside, key=lambda e: -e[2])][:4]
        a, b = chapter(start), chapter(start + clip - 0.01)
        out.append(dict(start=start, dur=float(clip), why=[WHY[k] for k in kinds], notes=notes, sec=a if a == b else f'{a[:18]} -> {b}', score=sc))
    out.append(dict(start=round(end_start, 1), dur=round(total - end_start, 1), why=[WHY['end']], sec=sents[-1]['sec']))
    return out


def cut(video, clips, out_file):
    """One encoded file per clip, all with the same settings, joined without encoding again."""
    tmp = pathlib.Path(tempfile.mkdtemp(prefix='reviewpack_')); parts = []
    for i, c in enumerate(clips, 1):
        label = f"{i}/{len(clips)}  {mmss(c['start'])}  {' + '.join(c['why'])[:70]}".replace('\\', '').replace(':', r'\:').replace("'", '').replace('%', r'\%')
        vf = 'scale=-2:720,pad=iw:ih+56:0:56:black,fps=30,format=yuv420p'       # the label sits on its own bar: it hides nothing
        if FONT: vf += f",drawtext=fontfile={FONT}:text='{label}':x=20:y=13:fontsize=30:fontcolor=white"
        part = tmp / f'c{i:02d}.mp4'; work = tmp / f'c{i:02d}.part.mp4'
        d = c['dur']
        r = subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', f"{c['start']:.2f}", '-i', str(video), '-t', f'{d:.2f}', '-vf', vf,
                            '-af', f'afade=t=in:d=0.15,afade=t=out:st={max(0, d - 0.2):.2f}:d=0.2', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '23',
                            '-c:a', 'aac', '-ar', '44100', '-ac', '2', '-b:a', '128k', '-video_track_timescale', '15360', str(work)], capture_output=True, text=True)
        if r.returncode: sys.exit(f'review pack: ffmpeg failed on clip {i}: {r.stderr[-300:]}')
        work.rename(part); parts.append(part)
    (tmp / 'list.txt').write_text(''.join(f"file '{p}'\n" for p in parts))
    work = out_file.with_suffix('.part.mp4')
    r = subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', str(tmp / 'list.txt'), '-c', 'copy', '-movflags', '+faststart', str(work)], capture_output=True, text=True)
    if r.returncode: sys.exit(f'review pack: joining failed: {r.stderr[-300:]}')
    work.rename(out_file)
    for p in tmp.iterdir(): p.unlink()
    tmp.rmdir()


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('folder'); ap.add_argument('video')
    ap.add_argument('--out'); ap.add_argument('--clips', type=int, default=11); ap.add_argument('--opening', type=float, default=45)
    ap.add_argument('--clip-seconds', type=float, default=10); ap.add_argument('--qa'); ap.add_argument('--plan-only', action='store_true')
    o = ap.parse_args()
    folder, video = pathlib.Path(o.folder), pathlib.Path(o.video)
    if not (folder / 'voice/sentences.json').exists(): sys.exit(f'review pack: {folder}/voice/sentences.json is missing (the timings); nothing to plan from')
    if not video.exists(): sys.exit(f'review pack: no video at {video}')
    if not 3 <= o.clips <= 30 or not 4 <= o.clip_seconds <= 30 or o.opening < 0: sys.exit('review pack: --clips 3-30, --clip-seconds 4-30, --opening 0 or more')
    p = subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', str(video)], capture_output=True, text=True)
    try: total = float(p.stdout.strip())
    except ValueError: sys.exit(f'review pack: cannot read the length of {video}')
    sents, ev, qa_name = events(folder, o.qa)
    planned = sents[-1]['t0'] + sents[-1]['dur']
    if abs(total - planned) > 30: sys.exit(f'review pack: the video is {total:.0f} s but the timings end at {planned:.0f} s; this is not the render these timings describe')
    if total < o.opening + 3 * o.clip_seconds: sys.exit('review pack: the video is too short for a pack; watch it whole')
    clips = plan(sents, ev, total, o.clips, o.opening, o.clip_seconds)
    length = sum(c['dur'] for c in clips)
    today = clock.today().isoformat()
    lines = [f'# Review pack: {folder.name} ({today})', '',
             f'Made by `pipeline/qa/review_pack.py` from `{video.name}` ({mmss(total)}). {len(clips)} clips, {mmss(length)} in all.',
             f'Flags read from: {qa_name or "no QA report found (seams, numbers, people and new backgrounds only)"}.',
             '**This is an addition to the full watch, not a replacement** (channel/TEAM.md section 5).', '',
             '| # | In the full video | Chapter | Why it is in the pack | What to look at |', '|---|---|---|---|---|']
    for i, c in enumerate(clips, 1):
        lines.append(f"| {i} | {mmss(c['start'])}-{mmss(c['start'] + c['dur'])} | {c['sec'][:60]} | {' + '.join(c['why'])} | {'; '.join(c.get('notes', []))[:200].replace('|', '/')} |")
    unseen = {s['sec'] for s in sents} - {s['sec'] for s in sents if any(s['t0'] < c['start'] + c['dur'] and c['start'] < s['t0'] + s['dur'] for c in clips)}
    lines += ['', f"Chapters with no clip: {', '.join(sorted(unseen)) or 'none'}.", '']
    print('\n'.join(lines[2:5])); print()
    for i, c in enumerate(clips, 1): print(f"  {i:2}. {mmss(c['start']):>5}  {c['dur']:4.0f}s  {' + '.join(c['why'])}")
    if o.plan_only: return 0
    out_dir = pathlib.Path(o.out) if o.out else video.parent
    out_dir.mkdir(parents=True, exist_ok=True)
    out_file = out_dir / 'review-pack.mp4'
    cut(video, clips, out_file)
    (folder / 'audits').mkdir(exist_ok=True)
    (folder / 'audits' / f'{today}_review_pack.md').write_text('\n'.join(lines))
    print(f'\nwrote {out_file} ({out_file.stat().st_size / 1e6:.0f} MB, {mmss(length)}) and {folder}/audits/{today}_review_pack.md')
    return 0


if __name__ == '__main__':
    import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'render', 'engine')); import heavylock
    if len(sys.argv) > 1 and not {'-h', '--help'} & set(sys.argv): heavylock.acquire('review_pack')      # Q12: it decodes or encodes a whole video
    sys.exit(main())
