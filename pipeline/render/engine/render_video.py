"""Render a whole video from its folder: hook + body pictures, narration, final files.
usage: python render_video.py VIDEO_DIR WORK_DIR [--stills | --opening | --chunks] [--allow-plan-holds] [--draft] [--for-albert-review "<reason>"]
       python render_video.py --help
       python render_video.py --stop WORK_DIR    end the render running on WORK_DIR and every process it started (16 Dec 2026)
  One render per work folder (render_lock.py, PILOT_LESSONS 70): a second run on the same WORK_DIR refuses while the first
  is running; stop a render with --stop, never by killing render_video.py alone (its children keep writing).
  Before filming the body of a full render, pipeline/qa/plan_holds.py reads the plan and the timings (PILOT_LESSONS 71) and
  stops on a picture held 4.5 s+ into a chapter break (--allow-plan-holds films anyway, and says so).
  Also before filming the body (17 Dec 2026): `contract_check.py --stage render` runs first. A LISTEN-BODY FAIL refuses always. A ROUNDS-* or PICTURES-REVIEW FAIL refuses
  unless --for-albert-review "<reason, 15+ characters>" is given: the film is then for his own review only, and a dated line is printed for the showrunner to write
  into status.md section 6. Not run for --stills or --opening.
  --draft   (20 Dec 2026, PILOT_LESSONS 117) a DRAFT of the full video for a look before the real render: filmed straight at 1280x720 (shoot.py --draft dsf, measured ~16% faster a frame than 1080p
            and ffmpeg 'ultrafast'), in its OWN folder WORK_DIR/draft720/ (own page, own chunk cache whose keys carry 'draft720', own lock on WORK_DIR), so the 1080p chunk cache is never touched.
            Output WORK_DIR/draft720/draft-720p.mp4 only: no master, no upload copy, no final_check, no voice record, so a draft can never be delivered as a cut. The same
            contract gates run; the preview-sent gate is not asked of a draft. Final renders stay 1080p (run without --draft).
  --stills  only build the pages and save check stills (two per scene) to WORK_DIR/stills: always look at these first.
  --opening the opening test (gate 9): the first 45 s that R1 measures: the hook plus the first body paragraphs when the body
            page exists (WORK_DIR/page.html) and its narration is on disk (VIDEO_DIR/voice/body.wav or WORK_DIR/voice/body.wav);
            otherwise the hook only, and it says so ("HOOK ONLY"). -> WORK_DIR/opening-test.mp4 (+ opening-test-phone.mp4).
            Then it runs pipeline/qa/opening_check.py on it: pace_check --opening (25+ a minute, no 4 s gap), loudness
            (-16 LUFS +/- 1) and a contact sheet, a still every second -> WORK_DIR/opening-test-contact.jpg, and EXITS 1 if pace
            or loudness fails (process audit rows 2, 14). Narration (the SAME files the full render uses, chosen by
            pipeline/qa/voice_check.py pick_narration, no manual copy): VIDEO_DIR/voice/hook_mix.wav (punches and effects) if it
            exists, else voice/hook.wav, else WORK_DIR/voice/hook.wav, else Hugging Face (media.json). Its length must agree
            with the timing files (voice_check, 0.5 s) or the render stops. A few minutes on 2 CPUs.
  --path local|cloud  where the body chunks are filmed. A full render, with or without --chunks, takes ops/engine.json default_path = cloud (switched on 22 Dec 2026,
            docs/PIPELINE.md; a missing key is cloud too), and the cloud path always films by chunks. --draft, --stills and --opening are local. cloud: pipeline/render/cloud_render.py films the missing chunks on Hugging Face CPU Jobs, then everything below runs here. A cloud failure, or
            paid jobs switched off ("paid_jobs" in ops/engine.json, or YS_PAID_JOBS=off), stops the render, names the chunks and prints the command that retries in the cloud; there is NO automatic fallback
            (Albert, 21 Dec 2026), and a cloud failure is fixed and retried in the cloud until it works (Albert, 22 Dec 2026). --path local is used only when a person asks for it.
  --chunks  film the body one paragraph at a time and reuse every unchanged paragraph from WORK_DIR/chunks/ (chunks.py):
            a fix to a few lines re-films only their paragraphs. Seed the cache from the last render first (chunks.py seed).
Afterwards it runs the final-file check (pipeline/qa/final_check.py) on the master: read WORK_DIR/final_check.md.
Needs: VIDEO_DIR/visuals/{spec.py,hook_page.py,backgrounds/}, VIDEO_DIR/voice/{sentences.json,hook_durs.json};
narration: voice_check.pick_narration (VIDEO_DIR/voice, then WORK_DIR/voice, then Hugging Face from media.json); the sha256 of each is printed.
Outputs in WORK_DIR: master-1080p.mp4 (video copied, best quality), upload-1080p.mp4 (under 400 MB), phone-720p.mp4.
Time: the default (cloud) films the missing chunks on Hugging Face; --path local on 2 CPUs takes ~80 min for a 15-minute video."""
import json, os, sys, subprocess, pathlib, re, shlex, shutil, atexit
HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
if any(x in ('-h', '--help') for x in sys.argv[1:2]): print(__doc__); sys.exit(0)
if len(sys.argv) < 3 and sys.argv[1:2] != ['--stop']: sys.exit('usage: python render_video.py VIDEO_DIR WORK_DIR [--stills | --opening | --chunks] [--allow-plan-holds] [--draft] [--path local|cloud] [--for-albert-review "<reason>"]   (--help for the rest)')
import render_lock, diskcheck, heavylock, media_safe
_why = sys.argv[sys.argv.index('--for-albert-review') + 1] if '--for-albert-review' in sys.argv and sys.argv.index('--for-albert-review') + 1 < len(sys.argv) else ''
if _why.startswith('-'): sys.exit(f'RENDER: --for-albert-review needs a reason in words, and "{_why[:40]}" looks like another option (write --for-albert-review "<reason>" and put the other flags after it); nothing was filmed')   # 17 Dec 2026 review
if sys.argv[1:2] == ['--stop']:
    if len(sys.argv) < 3: sys.exit('usage: python render_video.py --stop WORK_DIR')
    render_lock.stop(pathlib.Path(sys.argv[2]).resolve()); sys.exit(0)
sys.path.insert(0, str(HERE.parent.parent / 'qa')); import voice_check
if '--draft' in sys.argv and ('--opening' in sys.argv or '--stills' in sys.argv): sys.exit('RENDER: --draft is for the full render only (the opening test and the stills are not drafts)')
video, work = pathlib.Path(sys.argv[1]).resolve(), pathlib.Path(sys.argv[2]).resolve()
DRAFT = '--draft' in sys.argv
_path = None
if any(x.startswith('--path=') for x in sys.argv): sys.exit('RENDER: write --path local or --path cloud as two words; nothing was filmed')      # an unread --path=local must not send paid jobs
if sys.argv.count('--path') > 1: sys.exit('RENDER: --path given more than once; give it once (local or cloud). Nothing was filmed')      # cloud review 2, D1: the first one won, and a retry that appended --path cloud filmed locally
if '--path' in sys.argv:
    _k = sys.argv.index('--path'); _path = sys.argv[_k + 1] if _k + 1 < len(sys.argv) else ''
elif not DRAFT and '--stills' not in sys.argv and '--opening' not in sys.argv:      # every full render takes the default, --chunks written or not (R20z: local only when asked)
    try: _path = json.loads((HERE.parents[2] / 'ops/engine.json').read_text()).get('default_path', 'cloud')      # a missing key is cloud, never a quiet local film
    except (OSError, ValueError): _path = 'cloud'      # unreadable settings: the paid-job switch below refuses and says so; never a quiet switch to local
else: _path = 'local'
if _path not in ('local', 'cloud'): sys.exit(f'RENDER: --path is local or cloud, not {_path!r}')
if _path == 'cloud' and (DRAFT or '--stills' in sys.argv or '--opening' in sys.argv): sys.exit('RENDER: --path cloud films the body chunks of a full render: not with --draft, --stills or --opening')
CHUNKED = '--chunks' in sys.argv or _path == 'cloud'      # the cloud films chunks, so a cloud render is a chunked render
if _path == 'cloud':
    _rest = sys.argv[3:]
    if '--path' in _rest: del _rest[_rest.index('--path'):_rest.index('--path') + 2]
    if '--chunks' not in _rest: _rest.append('--chunks')
    CLOUD_CMD = shlex.join(['python3', str(HERE.relative_to(HERE.parents[2]) / 'render_video.py'), str(video), str(work), *_rest, '--path', 'cloud'])
    sys.path.insert(0, str(HERE.parents[1])); import paidjob
    _off = paidjob.off_reason()      # asked before the lock and before any filming
    if _off: sys.exit(f'RENDER: cloud render refused: {_off}. Nothing was launched or filmed. Switch paid jobs on again, then run it in the cloud: {CLOUD_CMD}'
                      + (f'   (a cloud run record is in {work}: python3 pipeline/render/cloud_render.py status --work {shlex.quote(str(work))})' if (work / 'cloud_run.json').exists() else ''))
_heavy = heavylock.acquire(f'render_video {video.name}')      # Q12: one heavy job on the machine at a time, released at exit (and for the length of the cloud step)
diskcheck.preflight(work, 'RENDER')      # 19 Dec 2026: refuse under 6 GB free, before anything is written in WORK (the heavy lock, taken above, checks the floor too)
work.mkdir(parents=True, exist_ok=True)
render_lock.acquire(work); atexit.register(render_lock.release, work)      # a draft locks the parent folder too: one render per work folder, draft or not
if DRAFT:      # PILOT_LESSONS 117: a draft lives in WORK/draft720 with its own cache; the 1080p chunks, hook film and page are never touched
    import os; os.environ['YS_DRAFT'] = 'dsf'
    work = work / 'draft720'; work.mkdir(exist_ok=True)
    if (work.parent / 'voice').is_dir() and not (work / 'voice').exists(): (work / 'voice').symlink_to(work.parent / 'voice')
py = sys.executable      # builds the pages (no browser)
import fingerprint; film_py = fingerprint.require_render_env()      # the python that FILMS: the pinned render venv, the same as the chunks, so the hook key and the film match (review 8 row A)
sys.path.insert(0, str(HERE.parents[2] / 'scripts')); import progress as _progress      # PROGRESS.json steps of the whole render (PILOT_LESSONS 212, review 12)
def _prog(note, n): _progress.write(work, 'render', n, 4, note)
_prog('started', 0)
def run(*a): print('>', ' '.join(map(str, a))[:160], flush=True); subprocess.run(list(map(str, a)), check=True)
def dur(f): return float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f], capture_output=True, text=True).stdout)

sys.path.insert(0, str(HERE)); import fonts; fonts.install(work)      # the hook page loads fonts/fonts.css from the work folder (PILOT_LESSONS 205)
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
    run(film_py, HERE / 'shoot.py', work / 'hook.html', work / 'stills/hook', '--stills', *[round(x, 2) for x in (2, hook_d * .3, hook_d * .6, hook_d - .5)])
    ts = [round(p['t0'] + (p['t1'] - p['t0']) * f, 2) for p in paras for f in (.35, .9)]
    run(film_py, HERE / 'shoot.py', work / 'page.html', work / 'stills/body', '--stills', *ts)
    print('stills in', work / 'stills'); sys.exit()

hook_html = fingerprint.hook_fingerprint(work, os.environ.get('YS_DRAFT', ''), film_py); hk = work / 'hook_v.html.last'      # keyed like a chunk: pictures, fonts, noise, shoot.py, env (review 7 row 3)
if '--opening' in sys.argv:
    if not ((work / 'hook_v.mp4').exists() and hk.exists() and hk.read_bytes() == hook_html):
        run(film_py, HERE / 'shoot.py', work / 'hook.html', work / 'hook_v.mp4'); hk.write_bytes(hook_html)
    aud = voice_check.pick_narration(video, work, 'hook')
    body_wav = voice_check.pick_narration(video, work, 'body', download=False)
    ok, lines = voice_check.check(video, work, 'opening', hook=aud, body=body_wav); print('\n'.join(lines))
    if not ok: sys.exit('RENDER: the narration does not match its timing file (above): fix that before filming an opening')
    hd = dur(work / 'hook_v.mp4'); OPEN_S = 45.0
    page = work / 'page.html'
    if body_built and page.exists() and body_wav and hd < OPEN_S:        # the hook plus the first body paragraphs, 45 s in all
        n = int((OPEN_S - hd) * 30); bv = work / 'opening_body_v.mp4'; bk = work / 'opening_body_v.html.last'; key = fingerprint.body_film_key(work, n, film_py)
        if not (bv.exists() and bk.exists() and bk.read_bytes() == key):
            run(film_py, HERE / 'shoot.py', page, bv, '--range', 0, n); bk.write_bytes(key)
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
    nar = {'hook': aud, 'body': body_wav if (body_built and page.exists() and body_wav and hd < OPEN_S) else None}   # the narration files this film really used
    for f_ in ('opening-test.mp4', 'opening-test-phone.mp4'):       # one record per file, each named for its file and carrying that file's sha256 (pre_albert checks both)
        voice_check.write_record(work / f_, video, 'opening', nar, work)
    rc = subprocess.run([py, HERE.parent.parent / 'qa' / 'opening_check.py', work / 'opening-test.mp4', '--sheet', work / 'opening-test-contact.jpg', '--video-dir', video]).returncode
    sys.exit(rc)

import contract_check          # 17 Dec 2026: the gates a full render needs are checked BEFORE 40+ minutes of filming, not after (audit of video 2)
_refused, _gl, _line = contract_check.render_gate(video, _why, draft=DRAFT)
print('\n'.join(_gl), flush=True)
if _refused: sys.exit('RENDER: refused by contract_check --stage render (above); nothing was filmed')
import plan_gate; _gok, _gl2 = plan_gate.gate(video, work)      # PILOT_LESSONS 207: the cheap plan checks before any long film
print('\n'.join(_gl2), flush=True)
if not _gok: sys.exit('RENDER: the plan gate failed (above); nothing was filmed')
import plan_holds          # PILOT_LESSONS 71: a hold into a chapter break is visible in the plan; do not spend 40+ minutes filming to find it
_hs, _note = plan_holds.from_folder(video)
if _note: print(f'PLAN HOLDS NOT CHECKED: {_note}', flush=True)      # 17 Dec 2026 review: a spec that does not load was swallowed silently
for _l, _m in plan_holds.lines([h for h in _hs if h['level'] in ('FAIL', 'WARN')]): print(f'{_l:4}  {_m}', flush=True)
if any(h['level'] == 'FAIL' for h in _hs):
    if '--allow-plan-holds' not in sys.argv: sys.exit('RENDER: the plan holds a picture 4.5 s+ into a chapter break (above): fix visuals/spec.py, or film anyway with --allow-plan-holds')
    print('--allow-plan-holds: filming with the plan hold above', flush=True)
hook_wav = voice_check.pick_narration(video, work, 'hook'); body_wav = voice_check.pick_narration(video, work, 'body')   # one file each, the same ones the opening test used
ok, lines = voice_check.check(video, work, 'render', hook=hook_wav, body=body_wav); print('\n'.join(lines))
if not ok: sys.exit('RENDER: the narration does not match its timing file (above): voice the part again or restore the right wav')
if not ((work / 'hook_v.mp4').exists() and CHUNKED and hk.exists() and hk.read_bytes() == hook_html):
    run(film_py, HERE / 'shoot.py', work / 'hook.html', work / 'hook_v.mp4'); hk.write_bytes(hook_html)
if CHUNKED:
    # --path local|cloud (PILOT_LESSONS 209; Albert, 21 Dec 2026): a full render's default is ops/engine.json default_path ("cloud"). cloud films the missing chunks on Hugging Face CPU Jobs and
    # the join, the checks and the copies below run here as always. A cloud failure STOPS the render with the cloud retry command: it never falls back by itself.
    if _path == 'cloud':
        sys.path.insert(0, str(HERE.parent)); import cloud_render
        heavylock.release(_heavy)      # the cloud wait can last an hour and uses nothing here: other heavy work goes on (the launch and each decode take the lock themselves)
        cloud_render.render_step(video, work, CLOUD_CMD)      # returns only when every chunk is ok
        _heavy = cloud_render.acquire_waiting(f'render_video {video.name}', cloud_render.REGAIN_WAIT)      # the join and the checks below are heavy again
        os.environ['YS_NO_LOCAL_FILM'] = '1'
    run(py, HERE / 'chunks.py', 'render', video, work)
    (work / 'parts.txt').write_text(f"file '{work}/hook_v.mp4'\nfile '{work}/body_v.mp4'\n")
else:
    procs = [subprocess.Popen([film_py, HERE / 'shoot.py', work / 'page.html', work / f'part{i}.mp4', '--part', str(i), '2']) for i in (0, 1)]
    assert all(p.wait() == 0 for p in procs), 'body render failed'
    (work / 'parts.txt').write_text(f"file '{work}/hook_v.mp4'\nfile '{work}/part0.mp4'\nfile '{work}/part1.mp4'\n")
_prog('join the hook and the body', 1)
# 21 Dec 2026: every output below goes through media_safe.make (temp name, checked, then renamed; skipped when already made from the same inputs)
parts = [pathlib.Path(l.split("'")[1]) for l in (work / 'parts.txt').read_text().splitlines()]
frames = sum(media_safe.nframes(p) for p in parts)
media_safe.make(work / 'all_v.mp4', ['-f', 'concat', '-safe', '0', '-i', work / 'parts.txt', '-c', 'copy'], parts, frames=frames)
hd = dur(work / 'hook_v.mp4'); total = dur(work / 'all_v.mp4')
media_safe.make(work / 'all_a.wav', ['-i', hook_wav, '-i', body_wav, '-filter_complex',
    f'[0:a]aresample=48000,apad,atrim=0:{hd}[h];[1:a]aresample=48000,apad[b];[h][b]concat=n=2:v=0:a=1,atrim=0:{total}[a]', '-map', '[a]'], [hook_wav, body_wav])
def mux(name, rate, decode):
    return media_safe.make(work / name, ['-i', work / 'all_v.mp4', '-i', work / 'all_a.wav', '-map', '0:v', '-map', '1:a', '-c:v', 'copy',
        '-c:a', 'aac', '-b:a', rate, '-movflags', '+faststart'], [work / 'all_v.mp4', work / 'all_a.wav'], frames=frames, decode=decode)
if DRAFT:
    mux('draft-720p.mp4', '128k', True)
    print('DRAFT done (1280x720, a look only, never to be delivered as a cut):', work / 'draft-720p.mp4'); sys.exit(0)
master = mux('master-1080p.mp4', '256k', True)      # decoded from end to end BEFORE the copies are made from it
kbps = int(380 * 8 * 1024 / total) - 200          # keep the upload copy under ~380 MB (chat limit 400 MB)
media_safe.make(work / 'upload-1080p.mp4', ['-i', master, '-vf', 'hqdn3d=2:2:4:4', '-c:v', 'libx264', '-preset', 'fast',
    '-b:v', f'{min(kbps, 6000)}k', '-maxrate', f'{min(kbps, 6000) * 3 // 2}k', '-bufsize', f'{min(kbps, 6000) * 3}k', '-pix_fmt', 'yuv420p',
    '-movflags', '+faststart', '-c:a', 'aac', '-b:a', '192k'], [master], frames=frames)
media_safe.make(work / 'phone-720p.mp4', ['-i', master, '-vf', 'scale=1280:-2,hqdn3d=2:2:4:4', '-c:v', 'libx264',
    '-preset', 'veryfast', '-crf', '28', '-c:a', 'aac', '-b:a', '128k', '-movflags', '+faststart'], [master], frames=frames)
_prog('copies done; final_check running', 3)
qa = HERE.parent.parent / 'qa' / 'final_check.py'
sys.path.insert(0, str(HERE)); import chunks   # chapter starts in video time, from this render's own pages (the hook comes first)
hook_s = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', work / 'hook_v.mp4'], capture_output=True, text=True).stdout)
json.dump([round(hook_s, 2)] + [round(hook_s + q['t0'], 2) for q in chunks.page_data(work / 'page.html')[1] if q.get('chapter')], open(work / 'chapters.json', 'w'))
rc = subprocess.run([py, qa, work / 'master-1080p.mp4', work / 'final_check', '--chapters', work / 'chapters.json']).returncode
rc_holds = subprocess.run([py, HERE.parent.parent / 'qa' / 'opening_check.py', work / 'master-1080p.mp4', '--holds-only', '--video-dir', video]).returncode   # P27: declared number holds in the hook
if rc_holds == 3: print('NUMBER HOLDS NOT RUN on the finished render (heavy lock or disk floor): do not deliver until `opening_check.py --holds-only` has run.')
rc = rc or rc_holds
# PILOT_LESSONS 163 (21 Dec 2026): the pace of the FINISHED render, body only, so a delivered cut that still has a 5 s+ stretch is flagged here, before delivery
_end = None
try: _end = max(float(r_['t0']) + float(r_['dur']) for r_ in json.load(open(video / 'voice/sentences.json'))) + 0.3
except (OSError, ValueError, KeyError): pass
sys.path.insert(0, str(HERE.parent.parent / 'qa')); import pace_probe
_fail, _txt = pace_probe.finished_pace(work / 'phone-720p.mp4', hook_s, _end); print(_txt)
if _fail is None: print('PACE NOT RUN on the finished render (heavy lock or disk floor): do not deliver until `pace_probe.py finished` has run.'); rc = rc or 3
if _fail: print('PACE FAIL on the finished render (PILOT_LESSONS 163): still stretches over the limit, see above; do not deliver. Fix visuals/, film the paragraph with shoot.py --probe 6 --range, check with pace_check, render again.'); rc = rc or 1
for f_ in ('master-1080p.mp4', 'upload-1080p.mp4', 'phone-720p.mp4'):
    voice_check.write_record(work / f_, video, 'render', {'hook': hook_wav, 'body': body_wav}, work)   # what each file was made from (pre_albert.py compares it by content)
_prog('render exited ' + str(rc), 4 if rc == 0 else 3)      # a failed final check is not FINISHED (review 7 row 9)
print(('done:' if rc == 0 else 'FINISHED BUT A CHECK DID NOT RUN (above): do not send.' if rc == 3 else 'FINISHED BUT A CHECK FAILED (final_check CRITICAL/HIGH or P27 number holds, above): do not send.'), work / 'master-1080p.mp4', work / 'upload-1080p.mp4', work / 'phone-720p.mp4', '| check:', work / 'final_check.md')
sys.exit(rc)
