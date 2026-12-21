#!/usr/bin/env python3
"""archive_pull.py: pull NASA archive pictures for a video (R18b; Albert, 20 Dec 2026). Extends scripts/archive_fetch.py (search, candidate rows); this tool DOWNLOADS.

  python3 pipeline/imagery/archive_pull.py pull "<query>" content/<folder> [--limit 8] [--max-px 2000]
      search NASA (images-api.nasa.gov, no key), skip what must not be used, download the rest (longest side at most max-px) to visuals/archive_pending/<id>.jpg
      and write visuals/archive_pending/PENDING.yaml (one row each, status pending-review) plus a contact sheet visuals/archive_pending/contact_<n>.jpg to LOOK at.
  python3 pipeline/imagery/archive_pull.py accept <id> content/<folder> --chapter N [--kind photo] [--looked "what I saw"]
      after an agent LOOKED at the picture: move it to visuals/archive/<id>.jpg and add its row to visuals/sources.yaml (schema: channel/SOURCES_YAML.md).
  python3 pipeline/imagery/archive_pull.py reject <id> content/<folder> --why "..."     delete the pending file and note why

Skipped automatically (reason printed): a credit, photographer, description or keyword naming SpaceX or any other third party (licences_allowed.yaml third_party_credit_words, e.g. "Photo courtesy SpaceX"),
a title or keyword with logo / insignia / meatball / worm / emblem / seal (imagery_targets.json archive.forbidden_title_words), a picture over 2000 px is resized, a picture under 900 px wide is skipped.
Accepting is a human (agent) act: nothing is written to sources.yaml until `accept`. Nothing may mislead about date or subject: the row's `looked` line says what the picture shows.
Network: GET only (search, the item's collection.json, the image file)."""
import io, json, pathlib, re, sys, urllib.parse, urllib.request
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'scripts')); sys.path.insert(0, str(ROOT / 'pipeline/qa'))
import archive_fetch, clock
import imagery_plan as ip

UA = {'User-Agent': 'capital-unwrapped-archive-pull/1.0'}
MIN_W = 900


def http(url, binary=False):
    req = urllib.request.Request(url.replace(' ', '%20'), headers=UA)
    with urllib.request.urlopen(req, timeout=60) as r: return r.read() if binary else json.load(r)


def third_party_words(): return [w.lower() for w in (ip.load_yaml(ROOT / 'channel/licences_allowed.yaml') or {}).get('third_party_credit_words', [])]


def skip_reason(d, words=None, forbidden=None):
    """d: the item's data[0]. -> why it must not be used, or ''. Pure (tests feed it dicts)."""
    words = words if words is not None else third_party_words()
    forbidden = forbidden if forbidden is not None else ip.targets()['archive']['forbidden_title_words']
    credit = ' '.join(str(d.get(k) or '') for k in ('photographer', 'secondary_creator', 'description', 'description_508', 'title')).lower()
    kw = ' '.join(d.get('keywords') or []).lower()
    for w in words:
        if re.search(r'\b' + re.escape(w) + r'\b', ' '.join(str(d.get(k) or '') for k in ('photographer', 'secondary_creator')).lower()): return f'credited to a third party ({w})'
        if re.search(r'(courtesy|credit|copyright|photo by|image by|©)[^.]{0,40}\b' + re.escape(w) + r'\b', credit): return f'credit line names a third party ({w})'
    title = (d.get('title') or '').lower()
    for w in forbidden:
        if re.search(r'\b' + re.escape(w) + r'\b', title) or re.search(r'\b' + re.escape(w) + r'\b', kw): return f'logo or insignia ({w})'
    if re.search(r'artist.s (concept|rendering|illustration)|illustration|animation', title + ' ' + (d.get('description') or '')[:200].lower()): return 'an artist concept or illustration (could mislead about what exists)'
    return ''


def best_file(links):
    """links: the item's collection.json list of urls. -> the largest jpg that is not a thumb."""
    jp = [u for u in links if re.search(r'\.jpe?g$', u, re.I) and '~thumb' not in u]
    for tag in ('~large', '~orig', '~medium', '~small'):
        for u in jp:
            if tag in u: return u
    return jp[0] if jp else ''


def pull(query, video, limit=8, max_px=2000, fetch=None, get=None):
    """Search, filter, download. -> (rows, skipped [(nasa_id, reason)])."""
    from PIL import Image
    fetch = fetch or http; get = get or (lambda u: http(u, True))
    video = pathlib.Path(video); pend = video / 'visuals/archive_pending'; pend.mkdir(parents=True, exist_ok=True)
    items = archive_fetch.search(query, 'image', limit * 3, fetch=fetch); rows, skipped = [], []
    have = {r['id'] for r in (ip.load_yaml(pend / 'PENDING.yaml') or {}).get('pending', [])}
    for it in items:
        if len(rows) >= limit: break
        d = (it.get('data') or [{}])[0]; nid = d.get('nasa_id')
        if not nid: continue
        why = skip_reason(d)
        if why: skipped.append((nid, why)); continue
        c = archive_fetch.candidate(it)
        if c['id'] in have: continue
        try:
            links = fetch(it['href']) if it.get('href') else []
            url = best_file([l if isinstance(l, str) else '' for l in links])
            if not url: skipped.append((nid, 'no jpg file')); continue
            im = Image.open(io.BytesIO(get(url))).convert('RGB')
        except Exception as e: skipped.append((nid, f'download failed ({type(e).__name__})')); continue
        if im.width < MIN_W: skipped.append((nid, f'only {im.width} px wide')); continue
        if max(im.size) > max_px: k = max_px / max(im.size); im = im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS)
        out = pend / f'{c["id"]}.jpg'; im.save(out, quality=92)
        c.update(file=str(out.relative_to(video)), px=list(im.size), status='pending-review', query=query, description=(d.get('description') or '')[:300], file_url=url)
        c.pop('verify', None); rows.append(c)
    allrows = (ip.load_yaml(pend / 'PENDING.yaml') or {}).get('pending', []) + rows
    import yaml; (pend / 'PENDING.yaml').write_text(yaml.safe_dump({'pending': allrows}, sort_keys=False, allow_unicode=True))
    return rows, skipped


def contact(video, ids=None, n=0):
    from PIL import Image, ImageDraw
    video = pathlib.Path(video)
    pend = pathlib.Path(video) / 'visuals/archive_pending'; rows = (ip.load_yaml(pend / 'PENDING.yaml') or {}).get('pending', [])
    rows = [r for r in rows if not ids or r['id'] in ids]
    if not rows: return None
    cols = 3; W, H = 640, 400; sheet = Image.new('RGB', (cols * W, ((len(rows) + cols - 1) // cols) * H), 'white')
    for i, r in enumerate(rows):
        im = Image.open(video / r['file']).convert('RGB'); im.thumbnail((W - 8, H - 50)); x, y = (i % cols) * W, (i // cols) * H
        sheet.paste(im, (x + 4, y + 4)); ImageDraw.Draw(sheet).text((x + 6, y + H - 44), f'{r["id"][:50]}\n{r["title"][:70]}', fill='black')
    f = pend / f'contact_{n}.jpg'; sheet.save(f, quality=85); return f


def accept(id_, video, chapter, kind='photo', looked=''):
    import yaml, shutil
    video = pathlib.Path(video); pend = video / 'visuals/archive_pending'; rows = (ip.load_yaml(pend / 'PENDING.yaml') or {}).get('pending', [])
    r = next((x for x in rows if x['id'] == id_), None)
    if not r: raise SystemExit(f'archive_pull: {id_} is not pending')
    if not looked.strip(): raise SystemExit('archive_pull: accept needs --looked "what the picture shows" (you must LOOK at it first)')
    arch = video / 'visuals/archive'; arch.mkdir(parents=True, exist_ok=True)
    shutil.move(str(video / r['file']), arch / f'{id_}.jpg')
    row = {k: r[k] for k in ('id', 'url', 'title', 'author', 'licence', 'credit_line', 'date_fetched')}
    row['credit_line'] = re.sub(r'^Image: NASA / NASA\s*/?\s*', 'Image: NASA / ', row['credit_line'])      # "NASA / NASA/Kim Shiflett" -> "NASA / Kim Shiflett"
    row.update(chapter=chapter, kind=kind, looked=looked.strip(), file_url=r.get('file_url', ''), date_created=str(r.get('date_created', ''))[:10])
    sf = video / 'visuals/sources.yaml'; d = ip.load_yaml(sf) or {}; d.setdefault('items', []).append(row)
    sf.write_text(yaml.safe_dump(d, sort_keys=False, allow_unicode=True))
    (pend / 'PENDING.yaml').write_text(yaml.safe_dump({'pending': [x for x in rows if x['id'] != id_]}, sort_keys=False, allow_unicode=True))
    return row


def reject(id_, video, why):
    import yaml
    video = pathlib.Path(video); pend = video / 'visuals/archive_pending'; rows = (ip.load_yaml(pend / 'PENDING.yaml') or {}).get('pending', [])
    r = next((x for x in rows if x['id'] == id_), None)
    if r: (video / r['file']).unlink(missing_ok=True)
    (pend / 'PENDING.yaml').write_text(yaml.safe_dump({'pending': [x for x in rows if x['id'] != id_]}, sort_keys=False, allow_unicode=True))
    with (pend / 'REJECTED.txt').open('a') as f: f.write(f'{id_}\t{why}\n')


def main(a):
    if len(a) < 3 or a[0] not in ('pull', 'accept', 'reject'): sys.exit(__doc__)
    flag = lambda k, d=None: a[a.index(k) + 1] if k in a else d
    if a[0] == 'pull':
        rows, sk = pull(a[1], a[2], int(flag('--limit', 8)), int(flag('--max-px', 2000)))
        for nid, w in sk: print(f'skip {nid}: {w}')
        for r in rows: print(f'pending {r["id"]} {r["px"]} {r["title"][:70]} [{r["author"]}]')
        f = contact(a[2], [r['id'] for r in rows], int(flag('--sheet', 0))); print('contact sheet:', f)
    elif a[0] == 'accept': print('accepted', accept(a[1], a[2], flag('--chapter'), flag('--kind', 'photo'), flag('--looked', ''))['id'])
    else: reject(a[1], a[2], flag('--why', '')); print('rejected', a[1])


if __name__ == '__main__': main(sys.argv[1:])
