"""Shared paths for the render engine. Everything is relative to the repo, so any machine or AI can run it."""
import hashlib, pathlib, sys
REPO = pathlib.Path(__file__).resolve().parents[3]
BRAND = REPO / '.claude/skills/capital-unwrapped-brand/scripts'
sys.path.insert(0, str(BRAND))

def prep_backgrounds(video_dir, work_dir):
    """Upscale the video's backgrounds to the 2112 px width the pages expect, into WORK/bg/, plus the paper-grain texture."""
    from PIL import Image
    import numpy as np
    src = pathlib.Path(video_dir) / 'visuals/backgrounds'; dst = pathlib.Path(work_dir) / 'bg'; dst.mkdir(parents=True, exist_ok=True)
    for f in sorted(src.glob('*.jpg')):
        out = dst / f.name; stamp = dst / (f.name + '.sha')
        src_sha = hashlib.sha256(f.read_bytes()).hexdigest()      # content, never modification time: a replaced picture with an older mtime (tar, cp -p, a download) must be filmed (review 05 #19)
        if not out.exists() or not stamp.exists() or stamp.read_text() != src_sha:
            im = Image.open(f).convert('RGB'); w, h = im.size
            im.resize((2112, int(2112 * h / w)), Image.LANCZOS).save(out, quality=92); stamp.write_text(src_sha)
    noise = pathlib.Path(work_dir) / 'noise.png'
    if not noise.exists():
        rng = np.random.default_rng(7); Image.fromarray((rng.random((540, 960)) * 255).astype('uint8')).save(noise)
