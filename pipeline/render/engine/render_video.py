"""Render a whole video from its folder: hook + body pictures, narration, final files.
usage: python render_video.py VIDEO_DIR WORK_DIR [--stills | --opening | --chunks]
  --stills  only build the pages and save check stills (two per scene) to WORK_DIR/stills: always look at these first.
  --opening the opening test (gate 9): the first 45 s that R1 measures: the hook plus the first body paragraphs when the body
            page exists (WORK_DIR/page.html) and its narration is on disk (VIDEO_DIR/voice/body.wav or WORK_DIR/voice/body.wav);
            otherwise the hook only, and it says so ("HOOK ONLY"). -> WORK_DIR/opening-test.mp4 (+ opening-test-phone.mp4).
            Then it runs pipeline/qa/opening_check.py on it: pace_check --opening (25+ a minute, no 4 s gap), loudness
            (-16 LUFS +/- 1) and a contact sheet, a still every second -> WORK_DIR/opening-test-contact.jpg, and EXITS 1 if pace
            or loudness fails (process audit rows 2, 14). Narration: VIDEO_DIR/voice/hook_mix.wav (with punches and effects)
            if it exists, else WORK_DIR/voice/hook.wav, else voice/hook.wav from media.json storage. A few minutes on 2 CPUs.
  --chunks  film the body one paragraph at a time and reuse every unchanged paragraph from WORK_DIR/chunks/ (chunks.py):
            a fix to a few lines re-films only their paragraphs. Seed the cache from the last render first (chunks.py seed).
Afterwards it runs the final-file check (pipeline/qa/final_check.py) on the master: read WORK_DIR/final_check.md.
Needs: VIDEO_DIR/visuals/{spec.py,hook_page.py,backgrounds/}, VIDEO_DIR/voice/{sentences.json,hook_durs.json};
narration WORK_DIR/voice/{hook.wav,body.wav} (downloaded from VIDEO_DIR/media.json storage when missing).
Outputs in WORK_DIR: master-1080p.mp4 (video copied, best quality), upload-1080p.mp4 (under 400 MB), phone-720p.mp4.
Time on 2 CPUs: ~80 min for a 15-minute video (two body parts filmed in parallel)."""
import json, sys, subprocess, pathlib, re, shutil
HERE = pathlib.Path(__file__).resolve().parent
video, work = pathlib.Path(sys.argv[1]).resolve(), pathlib.Path(sys.argv[2]).resolve(); work.mkdir(parents=True, exist_ok=True)
py = sys.executable
def run(*a): print('>', ' '.join(map(str, a))[:160], flush=True); subprocess.run(list(map(str, a)), check=True)
def dur(f): return float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f], capture_output=True, text=True).stdout)

run(py, video / 'visuals/hook_page.py', video, work)
body_built = not ('--opening' in sys.argv and not (video / 'voice/sentences.json').exists())      # an opening test can come before the body voice
if body_built and '--opening' in sys.argv:       # for the opening test a body page that will not build (spec and voice disagree) is no reason to lose the hook test
    print('>', 'build.py', flush=True); body_built = subprocess.run([py, str(HERE / 'build.py'), str(video), str(work)]).returncode == 0
    if not body_built: print('the body page did not build (see above): the opening test is the hook only')
elif body_built: run(py, HERE / 'build.py', video, work)
else: print('no voice/sentences.json yet: the body page is not built (the opening test is the hook only)')
(work / 'voice').mkdir(exist_ok=True)   # the hook's length, for seam_stills.py (gate 7b) to place the body in video time
if (video / 'voice/hook_durs.json').exists(): shutil.copy(video / 'voice/hook_durs.json', work / 'voice/hook_durs.json')
if '--stills' in sys.argv:
    hook_d = sum(json.load(open(video / 'voice/hook_durs.json'))['durs'])
    paras = json.loads(re.search(r', PARAS=(\[.*?\]), FACE=', (work / 'page.html').read_text(), re.S).group(1))
    run(py, HERE / 'shoot.py', work / 'hook.html', work / 'stills/hook', '--stills', *[round(x, 2) for x in (2, hook_d * .3, hook_d * .6, hook_d - .5)])
    ts = [round(p['t0'] + (p['t1'] - p['t0']) * f, 2) for p in paras for f in (.35, .9)]
    run(py, HERE / 'shoot.py', work / 'page.html', work / 'stills/body', '--stills', *ts)
    print('stills in', work / 'stills'); sys.exit()

hook_html = (work / 'hook.html').read_bytes(); hk = work / 'hook_v.html.last'
if '--opening' in sys.argv:
    if not ((work / 'hook_v.mp4').exists() and hk.exists() and hk.read_bytes() == hook_html):
        run(py, HERE / 'shoot.py', work / 'hook.html', work / 'hook_v.mp4'); hk.write_bytes(hook_html)
    aud = video / 'voice/hook_mix.wav'
    if not aud.exists(): aud = work / 'voice/hook.wav'
    if not aud.exists():
        from huggingface_hub import hf_hub_download
        m = json.load(open(video / 'media.json'))
        aud = pathlib.Path(hf_hub_download(m['repo_id'], m['folder'] + 'voice/hook.wav', repo_type='dataset', local_dir=work / 'hf'))
    hd = dur(work / 'hook_v.mp4'); OPEN_S = 45.0
    body_wav = next((f for f in (video / 'voice/body.wav', work / 'voice/body.wav') if f.exists()), None)
    page = work / 'page.html'
    if body_built and page.exists() and body_wav and hd < OPEN_S:        # the hook plus the first body paragraphs, 45 s in all
        n = int((OPEN_S - hd) * 30); bv = work / 'opening_body_v.mp4'; bk = work / 'opening_body_v.html.last'; key = page.read_bytes() + str(n).encode()
        if not (bv.exists() and bk.exists() and bk.read_bytes() == key):
            run(py, HERE / 'shoot.py', page, bv, '--range', 0, n); bk.write_bytes(key)
        (work / 'opening_parts.txt').write_text(f"file '{work}/hook_v.mp4'\nfile '{bv}'\n")
        run('ffmpeg', '-loglevel', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', work / 'opening_parts.txt', '-c', 'copy', work / 'opening_v.mp4')
        vid, total, scope = work / 'opening_v.mp4', dur(work / 'opening_v.mp4'), f'hook {hd:.1f} s + first body paragraphs to {OPEN_S:g} s'
        run('ffmpeg', '-loglevel', 'error', '-y', '-i', vid, '-i', aud, '-i', body_wav, '-filter_complex',
            f'[1:a]aresample=48000,apad,atrim=0:{hd}[h];[2:a]aresample=48000,atrim=0:{total - hd}[b];[h][b]concat=n=2:v=0:a=1,apad,atrim=0:{total}[a]',
            '-map', '0:v', '-map', '[a]', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '256k', '-movflags', '+faststart', work / 'opening-test.mp4')
    else:
        why = 'no body page (WORK/page.html)' if not (body_built and page.exists()) else 'no body narration (voice/body.wav)' if not body_wav else f'the hook already fills the {OPEN_S:g} s'
        print(f'HOOK ONLY ({why}): this test is {hd:.1f} s' + (f', shorter than the {OPEN_S:g} s that R1 measures; judge the rest on the full render' if hd < OPEN_S else ''))
        scope = f'hook only, {hd:.1f} s'
        run('ffmpeg', '-loglevel', 'error', '-y', '-i', work / 'hook_v.mp4', '-i', aud, '-map', '0:v', '-map', '1:a', '-c:v', 'copy',
            '-af', f'apad,atrim=0:{hd}', '-c:a', 'aac', '-b:a', '256k', '-movflags', '+faststart', work / 'opening-test.mp4')
    run('ffmpeg', '-loglevel', 'error', '-y', '-i', work / 'opening-test.mp4', '-vf', 'scale=1280:-2', '-c:v', 'libx264', '-preset',
        'veryfast', '-crf', '26', '-c:a', 'aac', '-b:a', '128k', '-movflags', '+faststart', work / 'opening-test-phone.mp4')
    print(f'opening test ({scope}, narration {aud.name}):', work / 'opening-test.mp4', work / 'opening-test-phone.mp4')
    rc = subprocess.run([py, HERE.parent.parent / 'qa' / 'opening_check.py', work / 'opening-test.mp4', '--sheet', work / 'opening-test-contact.jpg']).returncode
    sys.exit(rc)

vo = work / 'voice'; vo.mkdir(exist_ok=True)
media = json.load(open(video / 'media.json'))
for name in ('hook.wav', 'body.wav'):
    if not (vo / name).exists():
        from huggingface_hub import hf_hub_download
        p = hf_hub_download(media['repo_id'], media['folder'] + 'voice/' + name, repo_type='dataset', local_dir=work / 'hf')
        (vo / name).write_bytes(pathlib.Path(p).read_bytes())

if not ((work / 'hook_v.mp4').exists() and '--chunks' in sys.argv and hk.exists() and hk.read_bytes() == hook_html):
    run(py, HERE / 'shoot.py', work / 'hook.html', work / 'hook_v.mp4'); hk.write_bytes(hook_html)
if '--chunks' in sys.argv:
    run(py, HERE / 'chunks.py', 'render', video, work)
    (work / 'parts.txt').write_text(f"file '{work}/hook_v.mp4'\nfile '{work}/body_v.mp4'\n")
else:
    procs = [subprocess.Popen([py, HERE / 'shoot.py', work / 'page.html', work / f'part{i}.mp4', '--part', str(i), '2']) for i in (0, 1)]
    assert all(p.wait() == 0 for p in procs), 'body render failed'
    (work / 'parts.txt').write_text(f"file '{work}/hook_v.mp4'\nfile '{work}/part0.mp4'\nfile '{work}/part1.mp4'\n")
run('ffmpeg', '-loglevel', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', work / 'parts.txt', '-c', 'copy', work / 'all_v.mp4')
hd = dur(work / 'hook_v.mp4'); total = dur(work / 'all_v.mp4')
run('ffmpeg', '-loglevel', 'error', '-y', '-i', vo / 'hook.wav', '-i', vo / 'body.wav', '-filter_complex',
    f'[0:a]aresample=48000,apad,atrim=0:{hd}[h];[1:a]aresample=48000,apad[b];[h][b]concat=n=2:v=0:a=1,atrim=0:{total}[a]', '-map', '[a]', work / 'all_a.wav')
run('ffmpeg', '-loglevel', 'error', '-y', '-i', work / 'all_v.mp4', '-i', work / 'all_a.wav', '-map', '0:v', '-map', '1:a', '-c:v', 'copy',
    '-c:a', 'aac', '-b:a', '256k', '-movflags', '+faststart', work / 'master-1080p.mp4')
kbps = int(380 * 8 * 1024 / total) - 200          # keep the upload copy under ~380 MB (chat limit 400 MB)
run('ffmpeg', '-loglevel', 'error', '-y', '-i', work / 'master-1080p.mp4', '-vf', 'hqdn3d=2:2:4:4', '-c:v', 'libx264', '-preset', 'fast',
    '-b:v', f'{min(kbps, 6000)}k', '-maxrate', f'{min(kbps, 6000) * 3 // 2}k', '-bufsize', f'{min(kbps, 6000) * 3}k', '-pix_fmt', 'yuv420p',
    '-movflags', '+faststart', '-c:a', 'aac', '-b:a', '192k', work / 'upload-1080p.mp4')
run('ffmpeg', '-loglevel', 'error', '-y', '-i', work / 'master-1080p.mp4', '-vf', 'scale=1280:-2,hqdn3d=2:2:4:4', '-c:v', 'libx264',
    '-preset', 'veryfast', '-crf', '28', '-c:a', 'aac', '-b:a', '128k', work / 'phone-720p.mp4')
qa = HERE.parent.parent / 'qa' / 'final_check.py'
sys.path.insert(0, str(HERE)); import chunks   # chapter starts in video time, from this render's own pages (the hook comes first)
hook_s = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', work / 'hook_v.mp4'], capture_output=True, text=True).stdout)
json.dump([round(hook_s, 2)] + [round(hook_s + q['t0'], 2) for q in chunks.page_data(work / 'page.html')[1] if q.get('chapter')], open(work / 'chapters.json', 'w'))
subprocess.run([py, qa, work / 'master-1080p.mp4', work / 'final_check', '--chapters', work / 'chapters.json'])
print('done:', work / 'master-1080p.mp4', work / 'upload-1080p.mp4', work / 'phone-720p.mp4', '| check:', work / 'final_check.md')
