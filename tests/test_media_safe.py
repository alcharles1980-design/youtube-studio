"""media_safe.py and chunks.py (21 Dec 2026, SpaceX v4 repair): nothing is cached or copied from a file that was not decoded and counted, and a rewrite never
truncates a file that another process is reading. Real ffmpeg on tiny films.  Run: python3 tests/test_media_safe.py"""
import os, sys, pathlib, subprocess, tempfile
ROOT = pathlib.Path(__file__).resolve().parent.parent; ENG = ROOT / 'pipeline/render/engine'
sys.path.insert(0, str(ENG)); import chunks, media_safe

def film(out, n=30):
    subprocess.run(['ffmpeg', '-nostdin', '-loglevel', 'error', '-y', '-f', 'lavfi', '-i', 'testsrc=size=160x90:rate=30', '-frames:v', str(n),
                    '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', str(out)], check=True)

def damage(f):
    """garbage in the middle of the video data; the index (and so the frame count) stays whole, as in the failure"""
    b = bytearray(pathlib.Path(f).read_bytes()); i = b.index(b'mdat') + 4; mid = i + (len(b) - i) // 2
    b[mid:mid + 600] = b'\xff' * 600; pathlib.Path(f).write_bytes(bytes(b))

def refused(fn, word):
    try: fn()
    except (RuntimeError, subprocess.CalledProcessError) as e: assert word in str(e), e; return
    raise AssertionError('not refused: ' + word)

def test_a_damaged_chunk_with_the_right_frame_count_is_not_cached():
    d = pathlib.Path(tempfile.mkdtemp()); c = dict(i=0, key='a' * 20, a=0, z=30, n=30)
    def shoot(page, out, a, z): film(out); damage(out); assert media_safe.nframes(out) == 30
    refused(lambda: chunks.film_chunk('p', d, c, shoot=shoot), 'does not decode')
    assert not list(d.iterdir()), list(d.iterdir())
    f = chunks.film_chunk('p', d, c, shoot=lambda pg, out, a, z: film(out)); assert f.exists() and media_safe.stamped(f)

def test_a_cached_chunk_is_reused_only_when_it_is_still_good():
    d = pathlib.Path(tempfile.mkdtemp()); f = d / 'k.mp4'
    film(f); assert chunks.usable(f, 30) and chunks.usable(f, 31) and media_safe.stamped(f)       # no stamp yet: decoded, then stamped
    damage(f); assert not chunks.usable(f, 30) and not f.exists(), 'a chunk changed after its check must be decoded again and deleted'
    film(f, 12); assert not chunks.usable(f, 30) and not f.exists(), 'a short chunk must not be padded into a paragraph'

def test_make_checks_before_the_final_name_and_resumes():
    d = pathlib.Path(tempfile.mkdtemp()); src, out = d / 'src.mp4', d / 'out.mp4'; film(src)
    args = ['-i', src, '-c', 'copy']
    media_safe.make(out, args, [src], frames=30, decode=True); t = out.stat().st_mtime_ns
    media_safe.make(out, args, [src], frames=30, decode=True); assert out.stat().st_mtime_ns == t, 'an unchanged, checked output is not made again'
    refused(lambda: media_safe.make(d / 'o2.mp4', args, [src], frames=99), 'expected 99')
    damage(src)                                                                                     # the master is damaged: no copy of it is accepted
    refused(lambda: media_safe.make(out, args, [src], frames=30, decode=True), 'not kept')
    refused(lambda: media_safe.make(d / 'phone.mp4', ['-i', src, '-c:v', 'libx264'], [src], frames=30), 'ffmpeg')
    assert sorted(p.name for p in d.iterdir()) == ['src.mp4'], sorted(p.name for p in d.iterdir())

def test_a_reader_keeps_the_whole_old_file_while_it_is_rewritten():
    d = pathlib.Path(tempfile.mkdtemp()); a, b, out = d / 'a.mp4', d / 'b.mp4', d / 'master.mp4'; film(a); film(b, 45)
    media_safe.make(out, ['-i', a, '-c', 'copy'], [a], frames=30); old = out.read_bytes()
    with open(out, 'rb') as reader:
        media_safe.make(out, ['-i', b, '-c', 'copy'], [b], frames=45)
        assert reader.read() == old, 'the reader saw the file change under it'

def test_temp_files_of_dead_processes_are_swept():
    d = pathlib.Path(tempfile.mkdtemp()); dead = d / 'x.999999999.part.mp4'; live = d / f'x.{os.getpid()}.part.mp4'; dead.touch(); live.touch()
    media_safe.sweep(d); assert not dead.exists() and live.exists()

def test_the_render_writes_no_output_in_place():
    s = (ENG / 'render_video.py').read_text(); tail = s[s.index("_prog('join the hook and the body'"):]
    assert "run('ffmpeg'" not in tail and "mux('master-1080p.mp4', '256k', True)" in tail

if __name__ == '__main__':
    for n, f in list(globals().items()):
        if n.startswith('test_'): f(); print('ok', n)
