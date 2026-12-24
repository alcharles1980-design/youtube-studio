"""render_tail.py: everything after the body film exists: join the hook and the body, mux the master, encode the phone copy, the checks of the FINISHED file (final_check, the P27 number holds,
pace), and LAST the upload copy (only publishing needs it; the first version he watches is the phone copy and the check results: 23 Dec 2026, plan P1). One function, run by render_video.py on this machine (--path local) and by the cloud tail job (pipeline/render/cloud_tail.py), so the frames, the check lines and the
exit code are made by the same code in both places. Moved out of render_video.py on 23 Dec 2026 (stage 4 of the cloud plan)."""
import json, os, pathlib, subprocess, sys
HERE = pathlib.Path(__file__).resolve().parent
QA = HERE.parents[1] / 'qa'
sys.path.insert(0, str(HERE)); sys.path.insert(0, str(QA))
import media_safe

X264_THREADS = 8      # pinned: x264's own default follows the machine's cores (3 here, 96 on a cloud host that shows 64 CPUs), and another thread count gives other bytes


def dur(f): return float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f], capture_output=True, text=True).stdout)


def finish(video, work, hook_wav, body_wav, draft=False, py=sys.executable, prog=lambda note, n: None, have=lambda name: None, made=lambda name, path: None, step=lambda name: None, parts='abc'):
    """WORK/parts.txt (the hook film and the body film) + the two narration files -> the outputs in WORK; -> the exit code of the checks (0 pass, 1 a check failed, 3 a check did not run).
    have(name) -> the path of an output that an earlier run already made and checked (the cloud job's second try), else None; made(name, path): called as soon as an output is finished.
    step(name): a part is starting. parts: which pieces of the tail this call makes, so the cloud can run them as three jobs at once (the local render makes all): a = master, final_check and
    number holds; b = the upload copy; c = the phone copy and pace. Each makes the master it works from (same commands, same bytes); only a decodes it from end to end to check it."""
    def make(name, args, inputs, **k):
        step(name)
        got = have(name)
        if got: print(f'kept {name}: made and checked by an earlier run of this same job', flush=True); return got
        out = media_safe.make(work / name, args, inputs, **k); made(name, out); return out
    prog('join the hook and the body', 1)
    # 21 Dec 2026: every output below goes through media_safe.make (temp name, checked, then renamed; skipped when already made from the same inputs)
    pieces = [pathlib.Path(l.split("'")[1]) for l in (work / 'parts.txt').read_text().splitlines()]
    frames = sum(media_safe.nframes(p) for p in pieces)
    media_safe.make(work / 'all_v.mp4', ['-f', 'concat', '-safe', '0', '-i', work / 'parts.txt', '-c', 'copy'], pieces, frames=frames)
    hd = dur(work / 'hook_v.mp4'); total = dur(work / 'all_v.mp4')
    media_safe.make(work / 'all_a.wav', ['-i', hook_wav, '-i', body_wav, '-filter_complex',
        f'[0:a]aresample=48000,apad,atrim=0:{hd}[h];[1:a]aresample=48000,apad[b];[h][b]concat=n=2:v=0:a=1,atrim=0:{total}[a]', '-map', '[a]'], [hook_wav, body_wav])
    def mux(name, rate, decode):
        return make(name, ['-i', work / 'all_v.mp4', '-i', work / 'all_a.wav', '-map', '0:v', '-map', '1:a', '-c:v', 'copy',
            '-c:a', 'aac', '-b:a', rate, '-movflags', '+faststart'], [work / 'all_v.mp4', work / 'all_a.wav'], frames=frames, decode=decode)
    if draft:
        mux('draft-720p.mp4', '128k', True)
        print('DRAFT done (1280x720, a look only, never to be delivered as a cut):', work / 'draft-720p.mp4'); return 0
    master = mux('master-1080p.mp4', '256k', 'a' in parts)      # decoded from end to end BEFORE the copies are made from it (in the cloud: by the job that checks the master)
    if 'c' in parts: make('phone-720p.mp4', ['-i', master, '-vf', 'scale=1280:-2,hqdn3d=2:2:4:4', '-c:v', 'libx264', '-threads', X264_THREADS,
        '-preset', 'veryfast', '-crf', '28', '-c:a', 'aac', '-b:a', '128k', '-movflags', '+faststart'], [master], frames=frames)
    prog('phone copy done; final_check running', 3)
    rc = 0
    qa = QA / 'final_check.py'
    import chunks   # chapter starts in video time, from this render's own pages (the hook comes first)
    hook_s = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', work / 'hook_v.mp4'], capture_output=True, text=True).stdout)
    json.dump([round(hook_s, 2)] + [round(hook_s + q['t0'], 2) for q in chunks.page_data(work / 'page.html')[1] if q.get('chapter')], open(work / 'chapters.json', 'w'))
    made('chapters.json', work / 'chapters.json')
    if 'a' in parts:
        step('final_check')
        rc = subprocess.run([py, qa, work / 'master-1080p.mp4', work / 'final_check', '--chapters', work / 'chapters.json']).returncode
        step('number holds')
        rc_holds = subprocess.run([py, QA / 'opening_check.py', work / 'master-1080p.mp4', '--holds-only', '--video-dir', video]).returncode   # P27: declared number holds in the hook
        if rc_holds == 3: print('NUMBER HOLDS NOT RUN on the finished render (heavy lock or disk floor): do not deliver until `opening_check.py --holds-only` has run.')
        rc = rc or rc_holds
        for f_ in ('final_check.json', 'final_check.md'):
            if (work / f_).exists(): made(f_, work / f_)
    if 'c' in parts:
        # PILOT_LESSONS 163 (21 Dec 2026): the pace of the FINISHED render, body only, so a delivered cut that still has a 5 s+ stretch is flagged here, before delivery
        _end = None
        try: _end = max(float(r_['t0']) + float(r_['dur']) for r_ in json.load(open(video / 'voice/sentences.json'))) + 0.3
        except (OSError, ValueError, KeyError): pass
        import pace_probe
        step('pace')
        _fail, _txt = pace_probe.finished_pace(work / 'phone-720p.mp4', hook_s, _end); print(_txt)
        if _fail is None: print('PACE NOT RUN on the finished render (heavy lock or disk floor): do not deliver until `pace_probe.py finished` has run.'); rc = rc or 3
        if _fail: print('PACE FAIL on the finished render (PILOT_LESSONS 163): still stretches over the limit, see above; do not deliver. Fix visuals/, film the paragraph with shoot.py --probe 6 --range, check with pace_check, render again.'); rc = rc or 1
    sys.stdout.flush()
    if 'b' not in parts: return rc
    kbps = int(380 * 8 * 1024 / total) - 200          # keep the upload copy under ~380 MB (chat limit 400 MB)
    make('upload-1080p.mp4', ['-i', master, '-vf', 'hqdn3d=2:2:4:4', '-c:v', 'libx264', '-threads', X264_THREADS, '-preset', 'fast',
        '-b:v', f'{min(kbps, 6000)}k', '-maxrate', f'{min(kbps, 6000) * 3 // 2}k', '-bufsize', f'{min(kbps, 6000) * 3}k', '-pix_fmt', 'yuv420p',
        '-movflags', '+faststart', '-c:a', 'aac', '-b:a', '192k'], [master], frames=frames)
    return rc


def verdict_line(rc):
    return 'done:' if rc == 0 else 'FINISHED BUT A CHECK DID NOT RUN (above): do not send.' if rc == 3 else 'FINISHED BUT A CHECK FAILED (final_check CRITICAL/HIGH or P27 number holds, above): do not send.'
