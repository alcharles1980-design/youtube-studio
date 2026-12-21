"""fonts.py: copy the bundled fonts (env/fonts, OFL) into a work folder as WORK/fonts, where every page loads them (PILOT_LESSONS 205; R20n, 21 Dec 2026).
  python3 pipeline/render/engine/fonts.py install WORK      copy env/fonts/* to WORK/fonts/ (idempotent)
  python3 pipeline/render/engine/fonts.py hashes            sha256 of each bundled file (recorded in render_env.json)"""
import hashlib, pathlib, shutil, sys
SRC = pathlib.Path(__file__).resolve().parents[3] / 'env/fonts'


def install(work):
    dst = pathlib.Path(work) / 'fonts'; dst.mkdir(parents=True, exist_ok=True)
    for f in sorted(SRC.glob('*')):
        if f.is_file() and not (dst / f.name).exists() or (f.is_file() and (dst / f.name).read_bytes() != f.read_bytes()): shutil.copy2(f, dst / f.name)
    return dst


def hashes(): return {f.name: hashlib.sha256(f.read_bytes()).hexdigest() for f in sorted(SRC.glob('*')) if f.is_file()}


if __name__ == '__main__':
    a = sys.argv[1:]
    if a[:1] == ['install'] and len(a) == 2: print(install(a[1]))
    elif a[:1] == ['hashes']: [print(h[:16], n) for n, h in hashes().items()]
    else: sys.exit(__doc__)
