#!/usr/bin/env python3
"""retime.py: put the hook's pictures on the voice's timings, and fill hook_page.py NUMBER_HOLDS from the built page.
  python3 content/2026-12-30-anthropic/visuals/retime.py              the REAL voice: voice/hook_words.json + hook_mix.wav -> WORK/anthropic-hook/hook.html
  python3 content/2026-12-30-anthropic/visuals/retime.py --estimate   before the voice: a check copy content/zz-anthropic-hookest/ (git-ignored) with word times
                                                                     estimated over 70 s and a silent track; the real voice/ is never written"""
import difflib, json, pathlib, re, shutil, subprocess, sys, wave
V = pathlib.Path(__file__).resolve().parents[1]; ROOT = V.parents[1]; TOTAL = 70.0
norm = lambda s: re.sub(r'[^a-z0-9]', '', s.lower())

def estimate():
    c = ROOT / 'content/zz-anthropic-hookest'; shutil.rmtree(c, ignore_errors=True)
    shutil.copytree(V, c, ignore=shutil.ignore_patterns('voice', 'backgrounds', 'depth', 'versions', 'archive', '__pycache__'))
    (c / 'visuals/backgrounds').symlink_to(V / 'visuals/backgrounds'); (c / 'visuals/archive').symlink_to(V / 'visuals/archive'); (c / 'voice').mkdir()
    shutil.copy(V / 'voice/lines.json', c / 'voice/lines.json')
    rows = [r for r in json.loads((V / 'voice/lines.json').read_text()) if r['sec'] == 'Hook']
    weight = [len(r['say']) for r in rows]; per = (TOTAL - 0.3 * len(rows)) / sum(weight); words, t = [], 0.1
    for r, w in zip(rows, weight):
        parts = r['text'].split(); said = r['say'].split(); dur = w * per
        # a figure takes longer to say than to write: the spoken form's letters are shared out over the written words
        size = [len(x) + (2 + 3 * len(x) if re.search(r'\d', x) else 0) for x in parts]; at = t
        for x, n in zip(parts, size):
            d = dur * n / sum(size); words.append([x, round(at, 3), round(at + d, 3), r['p']]); at += d
        t += dur + 0.3
    (c / 'voice/hook_words.json').write_text(json.dumps({'words': words}))
    with wave.open(str(c / 'voice/hook_mix.wav'), 'w') as f: f.setnchannels(1); f.setsampwidth(2); f.setframerate(24000); f.writeframes(b'\0\0' * int(TOTAL * 24000))
    return c

def covered(v):
    """share of the hook's written words that the voice's word list holds, in order"""
    mine = [norm(m) for r in json.loads((v / 'voice/lines.json').read_text()) if r['sec'] == 'Hook' for m in r['text'].split()]
    W = json.loads((v / 'voice/hook_words.json').read_text())['words']
    return sum(b.size for b in difflib.SequenceMatcher(a=mine, b=[norm(w[0]) for w in W], autojunk=False).get_matching_blocks()) / len(mine)

def main(a):
    est = '--estimate' in a; v = estimate() if est else V
    if not est and (covered(v) < 0.9 or not (v / 'voice/hook_mix.wav').exists()):
        sys.exit(f'RETIME: voice/hook_words.json holds {covered(v):.0%} of the new hook (or hook_mix.wav is missing): the voice of this draft is not in yet')
    work = ROOT / ('WORK/anthropic-hook-est' if est else 'WORK/anthropic-hook'); py = sys.executable
    subprocess.run([py, str(v / 'visuals/hook_page.py'), str(v), str(work)], check=True)
    subprocess.run([py, str(v / 'visuals/v5/holds.py'), str(work)], check=True)
    if est:      # the estimated stretches are declared in the real page too, so the checks have them until the voice overwrites them
        shutil.copy(v / 'visuals/hook_page.py', V / 'visuals/hook_page.py')
    shutil.copy(work / 'hook.html', work / 'page.html')      # cloud_render.py films page.html
    print(f'page: {work}/page.html   video folder: {v}')

if __name__ == '__main__': main(sys.argv[1:])
