#!/usr/bin/env python3
"""The opening Albert approved, pinned (1 Jan 2027). The opening has its own gate (checks, fresh review, his word). Once he has said yes to an opening film, that film's
own parts are pinned for the video: hook_v.mp4 (the frames he watched), the built hook.html they were filmed from, its hook_meta.json and the hook's narration.
The render then uses the pinned hook_v.mp4 and never films the hook again, and the checks read the pinned page. What they judge is what he watched, so the push-in of
MOTION, UNIQUE and the v5 rules of SHOTS print their findings about hook pictures alone as a NOTE. Page: docs/PICTURE_CHECKS.md.

  python3 pipeline/qa/opening_pin.py pin content/<folder> --film <sha256> --from <dir>   after his yes. <sha256>: the film he was sent, as its PASS record of
        `pre_albert.py --opening` names it. <dir> holds that film, hook_v.mp4, hook_v.html.last, hook.html and hook_meta.json (the WORK folder that made it).
        Uploads hook_v.mp4 to Hugging Face and writes content/<folder>/visuals/opening_pin/ (commit it; the mp4 stays out of git).
  python3 pipeline/qa/opening_pin.py fetch content/<folder>      download the pinned hook_v.mp4 (a fresh clone has none)
  python3 pipeline/qa/opening_pin.py unpin content/<folder>      to change the opening: it then needs a new film and a new yes

A pin stands only while his yes of that date and wording stands (`approve.py record`; a topic-message yes does not count), the page and meta are the pinned bytes,
the plan's hook pictures are the ones on that page and the hook's voice timings are the same length. Otherwise the checks are strict and the render refuses."""
import hashlib, json, os, pathlib, re, shutil, subprocess, sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
for _d in ('scripts', 'pipeline/voice', 'pipeline/qa', 'pipeline/render/engine', 'pipeline/imagery'):
    if str(ROOT / _d) not in sys.path: sys.path.append(str(ROOT / _d))
MARK = 'opening approved by Albert'
BOX = 'approved the opening'
REPO = 'Greattests/youtube-studio-media'
SSIM_MIN = 0.90      # every frame of the named film against hook_v.mp4: his phone copies measure 0.94 or more, another take of an opening 0.55 or less (2 Jan 2027)
SOUNDS = ('voice/hook_mix.wav', 'voice/hook.wav')


class PinError(Exception): pass


def sha(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''): h.update(b)
    return h.hexdigest()


def real(video):
    """A check copy (zz-<folder>-pics / -prefilm) is judged as the video beside it that it copies (as scene_plan.advisory does)."""
    v = pathlib.Path(video).resolve(); m = re.fullmatch(r'zz-(.+)-(?:pics|prefilm)', v.name)
    return v.parent / m[1] if m and (v.parent / m[1]).is_dir() else v


def folder(video): return real(video) / 'visuals/opening_pin'


def his_yes(name):
    """-> his standing yes to this video's opening FILM, else raises."""
    import approve
    mine = [r for r in approve.in_force(approve.ledger_rows()) if r['video'] == name and r['yn'] == 'yes' and BOX in r['box'] and not r['source'].startswith(approve.TOPIC_SOURCE)]
    if not mine or approve.row_problem(mine[-1]): raise PinError('no standing yes of Albert on the opening recorded with `approve.py record` (a topic-message yes does not count)')
    return mine[-1]


def beats_of(page):
    s = pathlib.Path(page).read_text(); i = s.index('const BEATS=')
    return {str(b['id']): b for b in json.JSONDecoder().raw_decode(s[i + len('const BEATS='):])[0]}


def check_plan(video, page):
    """the pictures the plan names for the hook are the ones on the page: -> (number of hook paragraphs, the beat ids)."""
    import scene_plan
    from hookcount import hook_count
    n = hook_count(video); beats = beats_of(page)
    plan = {f'{sc.get("scene")}.{i}': pathlib.Path(str(p.get('file'))).stem for sc, i, p, _ in scene_plan.pictures(video) if sc['paragraph'] < n}
    odd = sorted(set(plan) ^ set(beats)) or [k for k, f in plan.items() if f not in [e.get('img') for e in beats[k]['add'] if e.get('k') == 'bgm']]
    if not plan or odd: raise PinError(f'visuals/SCENES.yaml does not name the hook pictures that are on the page ({", ".join(odd[:4]) or "no hook picture"})')
    return n, set(beats)


def durs_s(video): return round(float(sum(json.loads((video / 'voice/hook_durs.json').read_text())['durs'])), 3)


class Pin:
    def __init__(self, video):
        """Raises when the video's pin cannot be used."""
        video = real(video); self.video = video; self.dir = folder(video); d = json.loads((self.dir / 'pin.json').read_text()); self.data = d
        y = his_yes(video.name)
        if (y['date'], y['words']) != (d['date'], d['words']): raise PinError('Albert\'s standing yes is not the one the pin was made from')
        self.page, self.meta = self.dir / 'hook.html', self.dir / 'hook_meta.json'
        for f, want in ((self.page, d['hook_html']), (self.meta, d['hook_meta'])):
            if sha(f) != want: raise PinError(f'{f.name} in visuals/opening_pin/ is not the pinned file')
        self.paras, self.ids = check_plan(video, self.page)
        self.end = durs_s(video)
        if abs(self.end - d['durs_s']) > 0.001: raise PinError(f'voice/hook_durs.json gives {self.end:g} s, the pinned opening is {d["durs_s"]:g} s: the body would not start where it ends')
        self.said = f'{MARK} {d["date"]}, film {d["film"][:12]}'

    def hook(self, ids): return bool(ids) and all(str(i) in self.ids for i in ids)

    def note(self, finding): return f'NOTE {self.said}: {finding}'


def gate(video):
    """-> the video's usable Pin, else None (fail closed: no pin, or anything unreadable or changed, means no exception)."""
    try: return Pin(video)
    except (Exception, SystemExit): return None


def notes(warns): return [w for w in warns if MARK in w]


def place(video, work, film):
    """The render's step after hook_page.py: -> False without a pin; else put the pinned page in WORK (and with film=True the pinned hook_v.mp4) and -> True.
    A pin that cannot be used refuses (SystemExit): it is never silently passed over."""
    if not (folder(video) / 'pin.json').exists(): return False
    video_, work = pathlib.Path(video), pathlib.Path(work); unpin = f'python3 pipeline/qa/opening_pin.py unpin content/{real(video).name}'
    try:
        p = Pin(video_)
        hv = p.dir / 'hook_v.mp4'
        if film:
            if not hv.is_file() or sha(hv) != p.data['hook_v']['sha256']:
                sys.exit(f'RENDER: the pinned hook_v.mp4 is {"not here" if not hv.is_file() else "not the file that was pinned"}. Nothing was filmed. Fetch it: python3 pipeline/qa/opening_pin.py fetch content/{p.video.name}')
            import voice_check
            wav = voice_check.pick_narration(video_, work, 'hook')
            if sha(wav) != p.data['sound']: raise PinError(f'{pathlib.Path(wav).name} is not the narration of the pinned opening')
    except (Exception, SystemExit) as e:
        if str(e).startswith('RENDER:'): raise
        sys.exit(f'RENDER: the opening is pinned and the pin cannot be used: {e}. Nothing was filmed. Put that back, or to change the opening: {unpin}  (it then needs a new film and a new yes)')
    work.mkdir(parents=True, exist_ok=True)
    copies = [(p.page, 'hook.html'), (p.meta, 'hook_meta.json')] + ([(hv, 'hook_v.mp4')] if film else [])
    for src, name in copies:
        tmp = work / f'.{name}.{os.getpid()}'; shutil.copyfile(src, tmp); os.replace(tmp, work / name)
    if film: (work / 'hook_v.html.last').unlink(missing_ok=True)      # so that after an unpin the hook is filmed again
    print(f'opening pinned ({p.said}): the {"film of the hook and its page are" if film else "hook page is"} his, not built anew; changes to the hook\'s plan or drawing have no effect until: {unpin}', flush=True)
    return True


def same_pictures(film, hook_v):
    """every frame of the film's first len(hook_v) frames shows what hook_v.mp4 shows (scaled to the film's size): -> (True/False, the lowest SSIM)."""
    import tempfile
    probe = lambda f, k: subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', f'stream={k}', '-of', 'csv=p=0', str(f)], capture_output=True, text=True, check=True).stdout.strip()
    n, W, H = int(probe(hook_v, 'nb_frames')), probe(film, 'width'), probe(film, 'height')
    with tempfile.TemporaryDirectory() as t:
        subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-i', str(film), '-i', str(hook_v), '-filter_complex',
                        f'[0:v]trim=end_frame={n},setpts=N/30/TB[a];[1:v]scale={W}:{H},setpts=N/30/TB[b];[a][b]ssim=stats_file=ssim.log', '-f', 'null', '-'], cwd=t, check=True)
        got = [float(x) for x in re.findall(r'All:([\d.]+)', (pathlib.Path(t) / 'ssim.log').read_text())]
    low = min(got, default=0.0)
    return int(probe(film, 'nb_frames')) >= n and len(got) >= n and low >= SSIM_MIN, low


def upload(path, dest):
    from huggingface_hub import HfApi
    HfApi().upload_file(path_or_fileobj=str(path), path_in_repo=dest, repo_id=REPO, repo_type='dataset')


def download(dest):
    from huggingface_hub import hf_hub_download
    return hf_hub_download(REPO, dest, repo_type='dataset')


def record_of(video, film):
    """-> (date of the record, {input: sha256}) of the PASS record of `pre_albert.py --opening` that names this film."""
    for f in sorted((video / 'audits').glob('*_pre_albert_opening.md'), reverse=True):
        t = f.read_text(); head = re.match(r'# pre_albert opening: PASS \((\d{4}-\d\d-\d\d) ', t)
        if head and re.search(rf'^- sha256: {film}$', t, re.M): return head[1], dict(re.findall(r'^- input (\S+): ([0-9a-f]{64})$', t, re.M))
    raise PinError(f'no PASS record of pre_albert.py --opening in {video.name}/audits/ names film {film[:12]}')


def pin(video, film, src):
    import approve, heavylock
    video, src = real(video), pathlib.Path(src).resolve(); film = film.lower()
    if not re.fullmatch(r'[0-9a-f]{64}', film): raise PinError('--film is the 64-character sha256 of the film he was sent (the "- sha256:" line of its pre_albert record)')
    y = his_yes(video.name); day, had = record_of(video, film)
    if day > approve.day_of(y['date']).isoformat(): raise PinError(f'that film passed on {day}, after his yes of {y["date"]}: he did not see it')
    parts = {n: src / n for n in ('hook_v.mp4', 'hook.html', 'hook_meta.json', 'hook_v.html.last')}
    for n, f in parts.items():
        if not f.is_file(): raise PinError(f'{n} is not in {src}')
    named = next((f for f in sorted(src.glob('*.mp4')) if sha(f) == film), None)
    if named is None: raise PinError(f'the film {film[:12]} itself is not in {src}')
    page = parts['hook.html'].read_bytes(); key = parts['hook_v.html.last'].read_bytes()
    if key != page and key.split(b'\n')[0] != hashlib.sha256(page).hexdigest().encode(): raise PinError('hook_v.mp4 was not filmed from this hook.html (hook_v.html.last says another page)')
    for n in ('voice/hook_durs.json',):
        if had.get(n) != sha(video / n): raise PinError(f'{n} is not what the film was made from')
    wav = next((n for n in SOUNDS if (video / n).is_file()), None)      # the one the render picks (voice_check.pick_narration)
    if wav is None or had.get(wav) != sha(video / wav): raise PinError(f'the hook narration here ({wav or "none"}) is not what the film was made from')
    check_plan(video, parts['hook.html'])
    heavylock.acquire(f'opening_pin {video.name}')
    ok, low = same_pictures(named, parts['hook_v.mp4'])
    if not ok: raise PinError(f'{named.name} does not show the pictures of hook_v.mp4 (lowest frame match {low:.2f}): these are not the parts of that film')
    hv = sha(parts['hook_v.mp4']); dest = f'videos/{video.name}/opening_pin/{hv[:12]}_hook_v.mp4'
    upload(parts['hook_v.mp4'], dest)
    out = folder(video); out.mkdir(parents=True, exist_ok=True); (out / 'pin.json').unlink(missing_ok=True)      # no pin until every part is in place
    for n in ('hook_v.mp4', 'hook.html', 'hook_meta.json'):
        tmp = out / f'.{n}.part'; shutil.copyfile(parts[n], tmp); os.replace(tmp, out / n)
    doc = dict(date=y['date'], words=y['words'], film=film, hook_v=dict(sha256=hv, path=dest), hook_html=sha(out / 'hook.html'), hook_meta=sha(out / 'hook_meta.json'), sound=had[wav], durs_s=durs_s(video))
    tmp = out / '.pin.json.part'; tmp.write_text(json.dumps(doc, indent=1) + '\n'); os.replace(tmp, out / 'pin.json')
    Pin(video)      # usable, or say why now
    return f'pinned: film {film[:12]} (his yes of {y["date"]}). Commit content/{video.name}/visuals/opening_pin/ (pin.json, hook.html, hook_meta.json).'


def fetch(video):
    video = real(video); d = json.loads((folder(video) / 'pin.json').read_text()); want = d['hook_v']; out = folder(video) / 'hook_v.mp4'
    if out.is_file() and sha(out) == want['sha256']: return f'already here: {out}'
    got = download(want['path'])
    if sha(got) != want['sha256']: raise PinError('the file on Hugging Face is not the pinned hook_v.mp4')
    tmp = out.with_name('.hook_v.mp4.part'); shutil.copyfile(got, tmp); os.replace(tmp, out)
    return f'fetched: {out}'


def unpin(video):
    d = folder(video)
    if not (d / 'pin.json').exists(): return 'no pin: nothing to remove'
    for n in ('pin.json', 'hook.html', 'hook_meta.json', 'hook_v.mp4'): (d / n).unlink(missing_ok=True)
    return 'unpinned: the opening is filmed and checked like everything else. It needs a new film and a new yes of Albert (the box on status.md is not unticked by this).'


def main(a):
    if not a or a[0] in ('-h', '--help'): print(__doc__); return 0
    opt = {a[i]: a[i + 1] for i in range(len(a) - 1) if a[i] in ('--film', '--from')}
    if a[0] not in ('pin', 'fetch', 'unpin') or len(a) < 2 or (a[0] == 'pin') != (len(opt) == 2): print(__doc__, file=sys.stderr); return 2
    video = pathlib.Path(a[1]) if pathlib.Path(a[1]).is_dir() else ROOT / a[1]
    try: print('opening_pin: ' + (pin(video, opt['--film'], opt['--from']) if a[0] == 'pin' else {'fetch': fetch, 'unpin': unpin}[a[0]](video)))
    except (PinError, OSError, ValueError, KeyError, subprocess.SubprocessError) as e: print(f'opening_pin: REFUSED: {e}', file=sys.stderr); return 1
    return 0


if __name__ == '__main__': sys.exit(main(sys.argv[1:]))
