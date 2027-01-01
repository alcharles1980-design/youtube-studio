"""Export videos as self-contained folders that can be copied to any storage (Google Drive, Dropbox, OneDrive, a disk).
The repo keeps each video's text and small images in content/<folder>/ and its big media on Hugging Face (media.json).
This script puts both together in one professional, portable layout (Albert, 13 Dec 2026):

  Capital Unwrapped - Master Library/
    README.txt                      what is where, and how it was made
    01 Brand Assets/                logos and channel art, fonts, templates (thumbnail, title slide; why no intro/outro),
                                    sample thumbnails, the Analyst's 15 faces, style guide, scripts to rebuild the kit
    02 Videos/
      2026-12 December/
        2026-12-12 How Warren Buffett Turned Insurance Into 176 Billion/
          README.txt                status, length, version, where the source lives
          01 Final/                 Final_Video_1080p.mp4, Thumbnail.png + .jpg (+ Thumbnail_B), Title_Slide.png,
                                    Supporting_Graphics/ (a still of every chapter opening)
          02 Publish/               YouTube_Title_Description.txt, Title.txt, Description.txt, Tags_and_Hashtags.txt,
                                    Tags.txt, Chapters.txt, Pinned_Comment.txt, Captions_English.srt, Publishing_Instructions.pdf + .md, metadata.json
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
            ('UPLOAD.md', 'publishing instructions'), ('packaging.md', 'packaging log (titles, thumbnails, A/B result)'), ('captions.srt', 'captions file (publish_prep.py)'), ('status.md', 'checklist'), ('audits/*qa_report*', 'QA report'),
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
    p = pathlib.Path(v)
    v = p.resolve() if (p.is_absolute() or p.exists()) else CONTENT / p.name   # "content/<folder>" or "<folder>" both work
    if not (v / 'script.md').exists() and not (v / 'metadata.json').exists():
        sys.exit(f'not a video folder: {v}')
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
        desc = m.get('description', '')
        tags = m.get('tags', []); hashtags = re.findall(r'(?<!\w)#\w+', desc)
        (pub / 'YouTube_Title_Description.txt').write_text(f"TITLE\n{m.get('title', '')}\n\n" + (f"TITLE B (A/B test)\n{m['title_b']}\n\n" if m.get('title_b') else '')
                                                          + f"DESCRIPTION\n{desc}\n")
        (pub / 'Tags_and_Hashtags.txt').write_text(
            'TAGS (paste into YouTube Studio > Tags; comma-separated)\n' + ', '.join(tags) + '\n\n'
            'HASHTAGS (already at the end of the description; YouTube shows the first three above the title)\n'
            + (' '.join(hashtags) or '(none)') + '\n')
    pin = section(up, 'Pinned comment')
    if pin and not re.fullmatch(r'\s*<[^>]*>\s*', pin):   # skip an unfilled <placeholder>
        (pub / 'Pinned_Comment.txt').write_text(pin + '\n')
    copy(v / 'UPLOAD.md', pub / 'Publishing_Instructions.md')
    if (v / 'UPLOAD.md').exists():
        r = subprocess.run(['pandoc', str(v / 'UPLOAD.md'), '-o', str(pub / 'Publishing_Instructions.pdf'), '--pdf-engine=wkhtmltopdf',
                            '--metadata', f'title=Publishing instructions: {title}'],
                           capture_output=True, text=True)
        if r.returncode: print('pdf not made (pandoc + wkhtmltopdf needed):', r.returncode)
    # source folders
    copy(v / 'packaging.md', pub / 'packaging.md'); copy(v / 'captions.srt', pub / 'Captions_English.srt')
    for f in ('script.md', 'brief.md', 'outline.md'): copy(v / f, out / '03 Script' / f)
    copy(v / 'drafts', out / '03 Script' / 'drafts')
    copy(v / 'voice', out / '04 Voice')
    for f in ('spec.py', 'hook_page.py', 'background_prompts.py'): copy(v / 'visuals' / f, out / '05 Visuals' / f)
    sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'pipeline/qa')); import versions
    for f in versions.scene_screen_files(v): copy(v / f, out / '05 Visuals' / f.removeprefix('visuals/'))
    copy(v / 'visuals' / 'backgrounds', out / '05 Visuals' / 'backgrounds')
    copy(v / 'thumbnail', out / '05 Visuals' / 'thumbnail')
    copy(v / 'research', out / '06 Research')
    copy(v / 'status.md', out / '07 Quality' / 'status.md'); copy(v / 'audits', out / '07 Quality' / 'audits')
    copy(v / 'README.md', out / '07 Quality' / 'Folder_README.md'); copy(v / 'media.json', out / '08 Media Extras' / 'media.json')
    # 01 Final + media from Hugging Face
    fin = out / '01 Final'; fin.mkdir()
    for t in sorted((v / 'thumbnail').glob('thumbnail*.png')):
        copy(t, fin / ('Thumbnail.png' if t.stem == 'thumbnail' else f'Thumbnail_{t.stem.split("-")[-1].upper()}.png'))
    mj = json.load(open(v / 'media.json')) if (v / 'media.json').exists() else {'files': {}}
    names = {'final/upload-1080p.mp4': fin / 'Final_Video_1080p.mp4', 'final/thumbnail.png': None, 'final/thumbnail-b.png': fin / 'Thumbnail_B.png'}
    got, missing = [], []
    if media != 'none' and mj.get('files'):
        sys.path.insert(0, str(ROOT / 'pipeline/qa')); from voice_check import media_folder
        mj['folder'] = media_folder(v / 'media.json')    # stops on the template's placeholder folder
        for path in mj['files']:
            if media == 'light' and path not in LIGHT: continue
            dst = names.get(path, out / '08 Media Extras' / path)
            if dst is None or dst.exists(): continue
            try: fetch(mj['repo_id'], mj['folder'] + path, dst); got.append(path)
            except Exception as e: missing.append(f'{path} ({type(e).__name__})')
    finish_final(v, fin, m, title)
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


def finish_final(v, fin, m, title):
    """01 Final extras: Thumbnail.jpg (some storage and phones preview jpg only), Title_Slide.png (brand title card), and
    Supporting_Graphics/ (a still of every chapter opening, from the final video, for community posts and socials)."""
    from PIL import Image
    for t in sorted(fin.glob('Thumbnail*.png')):
        Image.open(t).convert('RGB').save(t.with_suffix('.jpg'), quality=92)
    title_slide(title, m.get('thumbnail_text', ''), fin / 'Title_Slide.png')
    vid = fin / 'Final_Video_1080p.mp4'
    sg = fin / 'Supporting_Graphics'
    if vid.exists() and m.get('chapters'):
        sg.mkdir(exist_ok=True)
        for i, c in enumerate(m['chapters'], 1):
            t = sum(float(x) * 60 ** k for k, x in enumerate(reversed(c['time'].split(':')))) + 1.2   # the chapter band is on screen 0.4-2.5 s in
            subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-ss', f'{t:.2f}', '-i', str(vid), '-frames:v', '1', '-q:v', '2',
                            str(sg / f'Chapter_{i:02d}_{safe(c["title"])[:50]}.jpg')], check=False)
    elif not vid.exists():
        (fin / 'Supporting_Graphics_README.txt').write_text('Chapter stills are made from the final video: export with --media light or full.\n')


def title_slide(title, sub, out):
    """A 1920x1080 brand title card (newsprint, the label logo, the title in Anton, a red band, the Analyst)."""
    import asyncio, html as H
    sys.path.insert(0, str(ROOT / '.claude/skills/capital-unwrapped-brand/scripts'))
    import brand
    sub = sub.replace(' / ', ' ').strip()
    body = (f'<div style="width:1920px;height:1080px;position:relative;overflow:hidden;background:#F7F5F0">'
            f'<div style="position:absolute;left:110px;top:90px">{brand.logo(0.8)}</div>'
            f'<p style="position:absolute;left:110px;top:330px;width:1180px;margin:0;font-family:Anton,sans-serif;font-size:118px;line-height:1.05;color:#121212">{H.escape(title.upper())}</p>'
            f'<div style="position:absolute;left:0;right:0;bottom:120px;height:120px;background:#C8322A"></div>'
            f'<p style="position:absolute;left:110px;bottom:150px;margin:0;font-family:Anton,sans-serif;font-size:56px;line-height:1;color:#fff;letter-spacing:2px">{H.escape(sub.upper())}</p>'
            f'<div style="position:absolute;right:90px;bottom:60px">{brand.face(7, 520)}</div></div>')
    try: asyncio.run(brand.render([(body, 1920, 1080, out, False)]))
    except Exception as e: print('title slide not made:', type(e).__name__, e)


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
    fonts = b / 'Fonts'; fonts.mkdir(parents=True, exist_ok=True)
    for f in ('Inter-SemiBold.otf', 'Inter-Regular.otf', 'Inter-Bold.otf'):
        if pathlib.Path('/usr/share/fonts/opentype/inter', f).exists(): copy(pathlib.Path('/usr/share/fonts/opentype/inter', f), fonts / f)
    (fonts / 'Fonts.txt').write_text('Anton (headlines, thumbnails): https://fonts.google.com/specimen/Anton\n'
                                     'Inter (body, labels): https://fonts.google.com/specimen/Inter (files included here)\n'
                                     'Both are free under the SIL Open Font License.\n')
    tpl = b / 'Templates'; tpl.mkdir(exist_ok=True)
    (tpl / 'README.txt').write_text(
        'Thumbnail template: layout 6 (highlighter bar; the old look, see channel/PACKAGING.md section 2) is code: Scripts to rebuild the kit/brand.py thumb "LEAD" "KEY WORDS" <face 1-15> out.png\n'
        'Title slide: made for every video by scripts/export_video.py (01 Final/Title_Slide.png).\n'
        'Intros and outros: none on purpose. Every video opens straight on its hook (rule R2) and closes on the end-card scene\n'
        'drawn by the render engine (pipeline/render/engine, scene kind "endcard"), so there is no separate intro or outro file.\n'
        'Video scene templates: the render engine scene library (pipeline/render/engine/page_tmpl.html in the repo).\n')
    title_slide('Capital Unwrapped', 'How money really works', tpl / 'Title_Slide_Template.png')
    g = out / '03 Channel Guides'
    for f in ('PRODUCTION_PROCESS', 'QUALITY_STANDARD', 'PACKAGING', 'BENCHMARK', 'FIRST_CUT', 'PILOT_LESSONS', 'CONTENT_GUIDE', 'RULES', 'SCRIPT_FLAWS', 'CHECKLIST',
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
    import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'pipeline', 'render', 'engine')); import heavylock
    if sys.argv[1:2] in (['video'], ['library']): heavylock.acquire('export_video')      # Q12: these two decode video; index only rewrites text
    a = sys.argv[1:]
    opt = lambda k, d: a[a.index(k) + 1] if k in a else d
    media = opt('--media', 'light')
    if not a: print(__doc__); sys.exit()
    if a[0] == 'index': index()
    elif a[0] == 'video':
        out, got, miss = export_video(a[1], pathlib.Path(a[2]) / 'Capital Unwrapped - Master Library' / '02 Videos', media)
        print('exported', out, '| media fetched:', got or 'none', '| media not fetched:', miss or 'none')
        gaps = missing_items(pathlib.Path(a[1]) if pathlib.Path(a[1]).exists() else CONTENT / pathlib.Path(a[1]).name)
        print('missing from the standard folder:', ', '.join(gaps) if gaps else 'none')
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
