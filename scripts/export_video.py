"""Export videos as self-contained folders that can be copied to any storage (Google Drive, Dropbox, OneDrive, a disk).
The repo keeps each video's text and small images in content/<folder>/ and its big media on Hugging Face (media.json).
This script puts both together in one professional, portable layout (Albert, 13 Dec 2026):

  Capital Unwrapped - Master Library/
    README.txt                      what is where, and how it was made
    01 Brand Assets/                logos, icon, banner, watermark, sample thumbnails, the Analyst's 15 faces, style guide
    02 Videos/
      2026-12 December/
        2026-12-12 The Real Engine Behind Warren Buffetts Fortune/
          README.txt                status, length, version, where the source lives
          01 Final/                 Final_Video_1080p.mp4, Thumbnail.png (+ Thumbnail_B.png when there is one)
          02 Publish/               Title.txt, Description.txt, Tags.txt, Chapters.txt, Pinned_Comment.txt,
                                    Publishing_Instructions.md, metadata.json
          03 Script/                script.md, brief.md, outline.md, drafts/
          04 Voice/                 lines and timings (+ narration audio with --media full)
          05 Visuals/               spec.py, hook_page.py, backgrounds/, thumbnail maker
          06 Research/              the research gate's output (content/<folder>/research/)
          07 Quality/               status.md (checklist) and every review and check (audits/)
          08 Media Extras/          only with --media full: master, phone previews, opening tests, raw clips
          MANIFEST.csv              every file with its size and SHA-256, to check a copy is complete
    03 Channel Guides/              the standard, benchmark, content guide, rules and checklists (read-only copies)

usage:
  python3 scripts/export_video.py video <folder> OUT [--media none|light|full] [--zip]
  python3 scripts/export_video.py library OUT [--media none|light|full] [--zip]
  python3 scripts/export_video.py index          (rewrites content/INDEX.md: every video, its state and where its files are)
--media light (default): the upload file and thumbnail from Hugging Face (~400 MB a video). none: text only (seconds).
full: everything in media.json (masters ~2 GB a video). Needs the Hugging Face token (~/.cache/huggingface/token).
File names use only letters, digits, spaces and . _ - (safe on every storage)."""
import csv, hashlib, json, os, pathlib, re, shutil, subprocess, sys, zipfile

ROOT = pathlib.Path(__file__).resolve().parent.parent
CONTENT = ROOT / 'content'
MONTHS = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December']
LIGHT = ('final/upload-1080p.mp4', 'final/thumbnail.png', 'final/thumbnail-b.png')
SKIP_DIRS = {'__pycache__'}


def safe(name):
    name = name.replace('&', 'and').replace("'", '').replace('’', '')
    return re.sub(r'\s+', ' ', re.sub(r'[^\w .\-]', '', name)).strip()


def videos():
    return sorted(p for p in CONTENT.iterdir() if p.is_dir() and re.match(r'\d{4}-\d{2}-\d{2}-', p.name) and not p.name.startswith('zz'))


# What a finished video folder holds (content/README.md "A video folder"). Missing items are listed in INDEX.md and the export README.
STANDARD = [('research/research.md', 'research gate (yt-video-research)'), ('brief.md', 'brief'), ('outline.md', 'story outline'),
            ('script.md', 'script with Sources'), ('voice/lines.json', 'voice lines'), ('voice/sentences.json', 'voice timings'),
            ('visuals/spec.py', 'picture plan'), ('visuals/hook_page.py', 'hook scenes'), ('thumbnail/thumbnail.png', 'thumbnail A'),
            ('thumbnail/thumbnail-b.png', 'thumbnail B (A/B test)'), ('metadata.json', 'title, description, tags, chapters'),
            ('UPLOAD.md', 'publishing instructions'), ('status.md', 'checklist'), ('audits/*qa_report*', 'QA report'),
            ('media.json:final/upload-1080p.mp4', 'final video on Hugging Face')]


def missing_items(v):
    out = []
    for item, label in STANDARD:
        if item.startswith('media.json:'):
            mj = json.load(open(v / 'media.json')) if (v / 'media.json').exists() else {}
            ok = item.split(':', 1)[1] in mj.get('files', {})
        else: ok = any(v.glob(item))
        if not ok: out.append(label)
    return out


def meta(v):
    m = json.load(open(v / 'metadata.json')) if (v / 'metadata.json').exists() else {}
    status = (v / 'status.md').read_text() if (v / 'status.md').exists() else ''
    now = re.search(r'\*\*Now:\*\*\s*(.+)', status)
    return m, (now.group(1).strip() if now else '')


def copy(src, dst):
    if not src.exists(): return
    if src.is_dir():
        for f in src.rglob('*'):
            if f.is_file() and not (set(f.relative_to(src).parts) & SKIP_DIRS) and f.suffix not in ('.pyc', '.wav'):
                copy(f, dst / f.relative_to(src))
        return
    dst.parent.mkdir(parents=True, exist_ok=True); shutil.copy2(src, dst)


def section(md, title):
    m = re.search(rf'^## {re.escape(title)}.*?\n(.*?)(?=^## |\Z)', md, re.S | re.M)
    return m.group(1).strip() if m else ''


def fetch(repo, path, dst):
    from huggingface_hub import hf_hub_download
    dst.parent.mkdir(parents=True, exist_ok=True)
    p = hf_hub_download(repo, path, repo_type='dataset')
    shutil.copyfile(p, dst); os.chmod(dst, 0o644)   # the download cache is read-only


def export_video(v, out_root, media='light'):
    v = pathlib.Path(v) if pathlib.Path(v).is_absolute() else CONTENT / v
    m, now = meta(v)
    date = v.name[:10]; y, mo = int(date[:4]), int(date[5:7])
    title = m.get('title') or v.name[11:].replace('-', ' ').title()
    out = pathlib.Path(out_root) / f'{y}-{mo:02d} {MONTHS[mo - 1]}' / safe(f'{date} {title}')
    if out.exists(): shutil.rmtree(out)
    up = (v / 'UPLOAD.md').read_text() if (v / 'UPLOAD.md').exists() else ''
    # 02 Publish: copy-ready text, straight from metadata.json and UPLOAD.md (no second source to drift)
    pub = out / '02 Publish'; pub.mkdir(parents=True)
    if m:
        (pub / 'Title.txt').write_text(m.get('title', '') + '\n')
        (pub / 'Description.txt').write_text(m.get('description', '') + '\n')
        (pub / 'Tags.txt').write_text(', '.join(m.get('tags', [])) + '\n')
        (pub / 'Chapters.txt').write_text(''.join(f"{c['time']} {c['title']}\n" for c in m.get('chapters', [])))
        copy(v / 'metadata.json', pub / 'metadata.json')
    pin = section(up, 'Pinned comment')
    if pin: (pub / 'Pinned_Comment.txt').write_text(pin + '\n')
    copy(v / 'UPLOAD.md', pub / 'Publishing_Instructions.md')
    # source folders
    for f in ('script.md', 'brief.md', 'outline.md'): copy(v / f, out / '03 Script' / f)
    copy(v / 'drafts', out / '03 Script' / 'drafts')
    copy(v / 'voice', out / '04 Voice')
    for f in ('spec.py', 'hook_page.py', 'background_prompts.py'): copy(v / 'visuals' / f, out / '05 Visuals' / f)
    copy(v / 'visuals' / 'backgrounds', out / '05 Visuals' / 'backgrounds')
    copy(v / 'thumbnail', out / '05 Visuals' / 'thumbnail')
    copy(v / 'research', out / '06 Research')
    copy(v / 'status.md', out / '07 Quality' / 'status.md'); copy(v / 'audits', out / '07 Quality' / 'audits')
    # 01 Final + media from Hugging Face
    fin = out / '01 Final'; fin.mkdir()
    for t in sorted((v / 'thumbnail').glob('thumbnail*.png')):
        copy(t, fin / ('Thumbnail.png' if t.stem == 'thumbnail' else f'Thumbnail_{t.stem.split("-")[-1].upper()}.png'))
    mj = json.load(open(v / 'media.json')) if (v / 'media.json').exists() else {'files': {}}
    names = {'final/upload-1080p.mp4': fin / 'Final_Video_1080p.mp4', 'final/thumbnail.png': None, 'final/thumbnail-b.png': fin / 'Thumbnail_B.png'}
    got, missing = [], []
    if media != 'none' and mj.get('files'):
        for path in mj['files']:
            if media == 'light' and path not in LIGHT: continue
            dst = names.get(path, out / '08 Media Extras' / path)
            if dst is None or dst.exists(): continue
            try: fetch(mj['repo_id'], mj['folder'] + path, dst); got.append(path)
            except Exception as e: missing.append(f'{path} ({type(e).__name__})')
    # README and manifest
    length = re.search(r'(\d+:\d\d)\)', up)
    lines = [f'{title}', '=' * len(title), '', f'Folder in the repo: content/{v.name}/  (git: alcharles1980-design/youtube-studio)',
             f'State: {now or "see 07 Quality/status.md"}', f'Length: {length.group(1) if length else "n/a"}', '',
             'Folders: 01 Final (upload file, thumbnails) | 02 Publish (copy-ready title, description, tags, chapters, instructions)',
             '         03 Script | 04 Voice | 05 Visuals | 06 Research | 07 Quality (checklist, reviews, checks) | 08 Media Extras',
             '', f'Media included: {media}.' + (f' Fetched: {", ".join(got)}.' if got else '') +
             (f' Not available: {"; ".join(missing)}.' if missing else ''),
             'Big media also kept in the private Hugging Face dataset ' + mj.get('repo_id', '-') + ', ' + mj.get('folder', '-'),
             'Check a copy: every file and its SHA-256 is in MANIFEST.csv.',
             'Not in this video folder (yet): ' + (', '.join(missing_items(v)) or 'nothing, complete') + '.', '', 'Educational content only. Not investment advice.']
    (out / 'README.txt').write_text('\n'.join(lines) + '\n')
    manifest(out)
    return out, got, missing


def manifest(out):
    rows = []
    for f in sorted(out.rglob('*')):
        if f.is_file() and f.name != 'MANIFEST.csv':
            h = hashlib.sha256()
            with open(f, 'rb') as fh:
                for chunk in iter(lambda: fh.read(1 << 20), b''): h.update(chunk)
            rows.append((str(f.relative_to(out)), f.stat().st_size, h.hexdigest()))
    with open(out / 'MANIFEST.csv', 'w', newline='') as fh:
        w = csv.writer(fh); w.writerow(['path', 'bytes', 'sha256']); w.writerows(rows)


def export_brand(out):
    b = out / '01 Brand Assets'
    for f in sorted((ROOT / 'channel/brand/kit').glob('*.png')):
        sub = 'Sample Thumbnails' if f.name.startswith('thumb-') else 'Logos and Channel Art'
        copy(f, b / sub / f.name)
    copy(ROOT / 'channel/character/faces', b / 'The Analyst - 15 Faces')
    copy(ROOT / 'channel/STYLE.md', b / 'Style_Guide.md')
    skill = ROOT / '.claude/skills/capital-unwrapped-brand'
    copy(skill / 'SKILL.md', b / 'Brand_Kit_Guide.md'); copy(skill / 'scripts', b / 'Scripts to rebuild the kit')
    (b / 'README.txt').write_text('Capital Unwrapped brand assets. Colours: Newsprint #F7F5F0, Ink #121212, Press red #C8322A, '
                                  'Highlighter #FFD23F, Chart blue #2F6FB3. Fonts: Anton (headlines, thumbnails), Inter (body), both free '
                                  'from Google Fonts. Full guide: Brand_Kit_Guide.md and Style_Guide.md.\n')
    g = out / '03 Channel Guides'
    for f in ('QUALITY_STANDARD', 'BENCHMARK', 'FIRST_CUT', 'PILOT_LESSONS', 'CONTENT_GUIDE', 'RULES', 'SCRIPT_FLAWS', 'CHECKLIST',
              'POLICY', 'STRUCTURE', 'CHANNEL'):
        copy(ROOT / f'channel/{f}.md', g / f'{f}.md')
    copy(ROOT / 'channel/blueprints', g / 'blueprints')
    copy(ROOT / 'content/topics', g / 'topics')


def index():
    L = ['# Video library index', '', 'Generated by `python3 scripts/export_video.py index` (run it after any video changes state).',
         'Each video is one self-contained folder: text and small images in git, big media on Hugging Face (its `media.json`).',
         'To copy one or all to another storage: `python3 scripts/export_video.py video <folder> OUT` or `library OUT`.', '',
         '| Date | Video | State | Length | Big media on Hugging Face | Missing from the standard folder |', '|---|---|---|---|---|---|']
    for v in videos():
        m, now = meta(v)
        up = (v / 'UPLOAD.md').read_text() if (v / 'UPLOAD.md').exists() else ''
        length = re.search(r'(\d+:\d\d)\)', up)
        mj = json.load(open(v / 'media.json')) if (v / 'media.json').exists() else {}
        n = len(mj.get('files', {}))
        L.append(f"| {v.name[:10]} | [{m.get('title', v.name)}]({v.name}/) | {(now or '-')[:140]} | {length.group(1) if length else '-'} | "
                 f"{n} files, `{mj.get('folder', '-')}` | {', '.join(missing_items(v)) or 'none'} |")
    arch = sorted(p for p in (CONTENT / '_archive').glob('*') if p.is_dir()) if (CONTENT / '_archive').exists() else []
    if arch: L += ['', 'Archived (tests, not channel videos): ' + ', '.join(f'`_archive/{a.name}`' for a in arch)]
    (CONTENT / 'INDEX.md').write_text('\n'.join(L) + '\n')
    print('wrote content/INDEX.md')


def zipped(folder):
    z = folder.with_suffix('.zip')
    with zipfile.ZipFile(z, 'w', zipfile.ZIP_STORED) as zf:   # videos are already compressed
        for f in folder.rglob('*'):
            if f.is_file(): zf.write(f, f.relative_to(folder.parent))
    return z


if __name__ == '__main__':
    a = sys.argv[1:]
    opt = lambda k, d: a[a.index(k) + 1] if k in a else d
    media = opt('--media', 'light')
    if not a: print(__doc__); sys.exit()
    if a[0] == 'index': index()
    elif a[0] == 'video':
        out, got, miss = export_video(a[1], pathlib.Path(a[2]) / 'Capital Unwrapped - Master Library' / '02 Videos', media)
        print('exported', out, '| media:', got or 'none', '| missing:', miss or 'none')
        if '--zip' in a: print('zip', zipped(out))
    elif a[0] == 'library':
        lib = pathlib.Path(a[1]) / 'Capital Unwrapped - Master Library'
        export_brand(lib)
        for v in videos():
            out, got, miss = export_video(v, lib / '02 Videos', media); print('exported', out.name, '| missing:', miss or 'none')
        (lib / 'README.txt').write_text(
            'Capital Unwrapped - Master Library\n==================================\n\n01 Brand Assets: logos, channel art, the Analyst, '
            'style guide.\n02 Videos: one folder per video, by month. Each has its own README.txt and MANIFEST.csv.\n03 Channel Guides: '
            'how every video is made and checked (read-only copies; the live versions are in the git repo '
            'alcharles1980-design/youtube-studio).\n\nBuilt by scripts/export_video.py. Rebuild it rather than editing it by hand.\n')
        manifest(lib)
        print('library at', lib)
        if '--zip' in a: print('zip', zipped(lib))
    else: print(__doc__)
