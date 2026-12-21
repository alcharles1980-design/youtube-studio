#!/usr/bin/env python3
"""archive_fetch.py: SKELETON (a STUB, 20 Dec 2026, R18b). Searches NASA's Image and Video Library API (https://images-api.nasa.gov, no key) and writes CANDIDATES with
draft licence rows for a video's visuals/sources.yaml (schema: channel/SOURCES_YAML.md). It downloads NOTHING.

  python3 scripts/archive_fetch.py search "<query>" content/<folder> [--media image|video] [--limit 10] [--out FILE]

Writes content/<folder>/visuals/archive_candidates.yaml (or --out): one row per hit with id, url, title, author, licence (the NASA draft licence), credit_line,
date_fetched and `status: candidate`. A candidate becomes an archive item only when an agent LOOKS at it, copies its row into visuals/sources.yaml (status removed) and
puts the file at visuals/archive/<id>.<ext>. Not built yet (the next step): downloading the original file, a contact sheet of candidates, rights checks beyond the
NASA draft licence (the library also holds third-party images: check the item's own credit), logo detection, and Hugging Face storage of the originals.
Rules this feeds: R18b; licences channel/licences_allowed.yaml; never use a NASA logo or insignia, never imply endorsement. Network: the search call only (GET)."""
import json, pathlib, sys, urllib.parse, urllib.request
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import clock

API = 'https://images-api.nasa.gov/search'
LICENCE = 'NASA public domain'
SKIP_WORDS = ('logo', 'insignia', 'meatball', 'worm', 'emblem', 'seal')


def fetch_json(url):
    req = urllib.request.Request(url, headers={'User-Agent': 'capital-unwrapped-archive-fetch/0.1'})
    with urllib.request.urlopen(req, timeout=30) as r: return json.load(r)


def search(query, media='image', limit=10, fetch=None):
    """-> the API's item list (at most `limit`). `fetch(url)` is injectable so tests never touch the network."""
    url = API + '?' + urllib.parse.urlencode({'q': query, 'media_type': media, 'page_size': max(1, min(limit, 100))})
    return ((fetch or fetch_json)(url).get('collection', {}).get('items') or [])[:limit]


def candidate(item, today=None):
    d = (item.get('data') or [{}])[0]; nid = d.get('nasa_id') or ''
    author = d.get('photographer') or d.get('secondary_creator') or d.get('center') or 'NASA'
    title = d.get('title') or nid
    return {'id': ('nasa_' + ''.join(c if c.isalnum() else '_' for c in nid)).lower(), 'url': f'https://images.nasa.gov/details/{urllib.parse.quote(nid)}', 'title': title,
            'author': str(author), 'licence': LICENCE, 'credit_line': f'Image: NASA / {author}', 'date_fetched': today or clock.today().isoformat(),
            'kind': d.get('media_type', 'image'), 'date_created': d.get('date_created', ''), 'preview': next((l.get('href') for l in item.get('links', []) if l.get('rel') == 'preview'), ''),
            'status': 'candidate', 'verify': 'look at it; confirm no third-party credit, no logo or insignia, no implied endorsement'}


def candidates(items, today=None):
    rows = [candidate(i, today) for i in items if (i.get('data') or [{}])[0].get('nasa_id')]
    for r in rows:
        if any(w in r['title'].lower() for w in SKIP_WORDS): r['status'] = 'rejected: logo or insignia (R18b)'
    return rows


def main(a):
    if len(a) < 3 or a[0] != 'search': sys.exit(__doc__)
    flag = lambda k, d=None: a[a.index(k) + 1] if k in a else d
    v = pathlib.Path(a[2]); out = pathlib.Path(flag('--out') or v / 'visuals/archive_candidates.yaml')
    import yaml
    rows = candidates(search(a[1], flag('--media', 'image'), int(flag('--limit', 10))))
    out.parent.mkdir(parents=True, exist_ok=True); out.write_text(yaml.safe_dump({'query': a[1], 'candidates': rows}, sort_keys=False, allow_unicode=True))
    print(f'{len(rows)} candidate(s) written to {out} (nothing downloaded; STUB: copy a row into visuals/sources.yaml only after looking at the picture)')


if __name__ == '__main__': main(sys.argv[1:])
