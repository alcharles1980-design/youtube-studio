#!/usr/bin/env python3
"""scripts/deliver.py (17 Dec 2026, audit of video 2): a preview reaches Albert only through it. Hugging Face and pre_albert.py are mocked; nothing is uploaded.
 - the name must be full-vN-... / opening-vN-...; a missing file is refused; a name already listed with other bytes is refused (new cut = new version);
 - the file is uploaded to <folder>previews/<name> and listed in media.json as {what, sha256, size} (sha256 of the real bytes);
 - pre_albert PASS: the Hugging Face path is printed; FAIL: exit 1 and NO path; FAIL with --for-albert-review: the path AND a dated line for the showrunner (status.md is not written);
 - a non-video file (final_check.md) is stored and listed, and pre_albert is not run.
Run: python3 tests/test_deliver.py"""
import hashlib, json, pathlib, shutil, sys, tempfile
ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'scripts'))
import deliver
fails = []
def expect(c, m):
    if not c: fails.append(m)

with tempfile.TemporaryDirectory() as d:
    d = pathlib.Path(d); v = d / 'content/2026-01-01-case'; v.mkdir(parents=True)
    (v / 'media.json').write_text(json.dumps({'repo_id': 'Greattests/youtube-studio-media', 'folder': 'videos/2026-01-01-case/', 'files': {}}, indent=2) + '\n')
    (v / 'status.md').write_text('# status\n'); st0 = (v / 'status.md').read_text()
    f = d / 'cut.mp4'; f.write_bytes(b'film bytes' * 100); sha = hashlib.sha256(f.read_bytes()).hexdigest()
    ups, pres = [], []
    def up(local, repo, path): ups.append((str(local), repo, path))
    def pre_ok(folder, video, opening): pres.append((str(video), opening)); return 0, 'PRE-ALBERT: PASS\n'
    def pre_bad(folder, video, opening): pres.append((str(video), opening)); return 1, 'MEDIA: ok\nPACE: FAIL (see above)\nPRE-ALBERT: FAIL\n'
    run = lambda *a, **k: deliver.deliver(v, f, *a, upload=up, pre=k.pop('pre', pre_ok), **k)

    rc, out = run('v3-cut.mp4'); expect(rc == 2 and not ups, f'a name that is not full-vN-... was accepted: {out}')
    rc, out = run('full-3-cut.mp4'); expect(rc == 2 and not ups, 'a name with no v before the number was accepted')
    rc, out = deliver.deliver(v, d / 'nothing.mp4', 'full-v3-cut.mp4', upload=up, pre=pre_ok); expect(rc == 2 and not ups, 'a missing file was accepted')
    # PASS
    rc, out = run('full-v3-cut.mp4'); text = '\n'.join(out)
    mj = json.loads((v / 'media.json').read_text())
    expect(rc == 0 and ups == [(str(f), 'Greattests/youtube-studio-media', 'videos/2026-01-01-case/previews/full-v3-cut.mp4')], f'wrong upload on PASS: {ups}')
    e = mj['files'].get('previews/full-v3-cut.mp4', {})
    expect(e.get('sha256') == sha and e.get('size') == f.stat().st_size and e.get('what'), f'media.json entry is not {{what, sha256, size}} of the real bytes: {e}')
    expect('videos/2026-01-01-case/previews/full-v3-cut.mp4' in text and 'PASS' in text and pres == [(str(f), False)], f'PASS did not print the Hugging Face path or ran pre_albert wrongly: {text} {pres}')
    # the same name again with the same bytes is fine; with other bytes it is refused
    f2 = d / 'other.mp4'; f2.write_bytes(b'different'); n = len(ups)
    rc, out = deliver.deliver(v, f2, 'full-v3-cut.mp4', upload=up, pre=pre_ok); expect(rc == 2 and len(ups) == n and 'new version' in '\n'.join(out), f'an overwrite of a listed version was allowed: {out}')
    # FAIL: refused, no path
    rc, out = run('full-v4-cut.mp4', pre=pre_bad); text = '\n'.join(out)
    expect(rc == 1 and 'previews/full-v4-cut.mp4' not in text.replace('listed it in', '') .split('NOT delivered')[-1] and 'NOT delivered' in text and 'Hugging Face Greattests' not in text, f'a pre_albert FAIL still printed a path or exited 0: rc={rc}\n{text}')
    # FAIL with a reason: path and the dated line
    rc, out = run('full-v5-cut.mp4', pre=pre_bad, for_review='he asked to see the pictures round open'); text = '\n'.join(out)
    expect(rc == 0 and 'Hugging Face Greattests/youtube-studio-media videos/2026-01-01-case/previews/full-v5-cut.mp4' in text and '(Dated line,' in text and 'he asked to see' in text and 'section 6' in text and 'PACE' in text, f'--for-albert-review gave no path plus dated line: {text}')
    rc, out = run('full-v6-cut.mp4', pre=pre_bad, for_review='short'); expect(rc == 2, 'a reason under 15 characters was accepted')
    expect((v / 'status.md').read_text() == st0, 'deliver.py wrote status.md (the showrunner writes that line)')
    # the opening goes through --opening; a non-video skips pre_albert
    pres.clear(); rc, out = run('opening-v5-hook.mp4'); expect(pres == [(str(f), True)], f'an opening-vN name did not run pre_albert --opening: {pres}')
    md = d / 'final_check.md'; md.write_text('x'); pres.clear()
    rc, out = deliver.deliver(v, md, 'full-v5-final_check.md', upload=up, pre=pre_bad); expect(rc == 0 and not pres and 'not a video' in '\n'.join(out), f'a non-video file ran pre_albert or was refused: {out}')
    # the CLI refuses without --file
    import subprocess
    p = subprocess.run([sys.executable, str(ROOT / 'scripts/deliver.py'), 'content/2026-12-14-nvidia-jensen-huang', '--name', 'full-v3-x.mp4'], capture_output=True, text=True, timeout=60)
    expect(p.returncode == 2 and 'usage' in p.stderr, f'deliver.py without --file did not say usage: {p.stderr[-200:]}')

# the real media.json of video 2 lists the uploaded v2 files with their real hashes
mj = json.loads((ROOT / 'content/2026-12-14-nvidia-jensen-huang/media.json').read_text())['files']
for k, size in (('previews/full-v2-upload-1080p.mp4', 390210559), ('previews/full-v2-phone-720p.mp4', 50852290)):
    expect(mj.get(k, {}).get('size') == size and len(mj.get(k, {}).get('sha256', '')) == 64, f'media.json does not list {k} with its size and sha256')
for k in ('previews/full-v2-final_check.md', 'voice/body.wav', 'voice/picks/v2/'): expect(k in mj and len(mj[k].get('sha256', '')) == 64, f'media.json does not list {k}')
print('\n'.join(fails) if fails else 'deliver test: all good'); sys.exit(1 if fails else 0)
