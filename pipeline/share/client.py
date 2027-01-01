"""Thin client of the download-page Worker (worker.js), used by scripts/share_page.py. Standard library only.

Settings come from the environment, else ~/.config/cu/share.env (mode 600, never in git): SHARE_PAGE_URL, SHARE_UPLOAD_TOKEN, SHARE_PAGE_PASSWORD.
No error message holds an address, a token or a password: they are secrets (the address holds the page id)."""
import hashlib, http.client, json, os, pathlib, time, urllib.error, urllib.parse, urllib.request

PART = 40 * 1024 * 1024          # under the free plan's 100 MB request limit; every part but the last must be the same size
UA = 'capital-unwrapped-share/1.0'   # Python's own User-Agent gets a 403 from Cloudflare
TRIES = 5


class ShareError(Exception):
    pass


def config_path():
    return pathlib.Path(os.environ.get('SHARE_ENV_FILE') or pathlib.Path.home() / '.config/cu/share.env')


def settings():
    out = {}
    p = config_path()
    if p.is_file():
        for line in p.read_text().splitlines():
            if '=' in line and not line.lstrip().startswith('#'):
                k, v = line.split('=', 1); out[k.strip()] = v.strip()
    for k in ('SHARE_PAGE_URL', 'SHARE_UPLOAD_TOKEN', 'SHARE_PAGE_PASSWORD'):
        if os.environ.get(k): out[k] = os.environ[k]
    return out


class _NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *a, **k): return None      # the token never follows a redirect


def urlopen(req, timeout):
    return urllib.request.build_opener(_NoRedirect).open(req, timeout=timeout)


def web(url, method='GET', data=None, headers=None):
    """A visitor's request, redirects not followed. -> (status, headers, response to read). The caller sees any status."""
    try: r = urlopen(urllib.request.Request(url, data=data, headers={'User-Agent': UA, **(headers or {})}, method=method), 600)
    except urllib.error.HTTPError as e: return e.code, e.headers, e
    except (urllib.error.URLError, TimeoutError, OSError, ValueError, http.client.HTTPException) as e: raise ShareError(f'a request to the page failed: {type(e).__name__}')
    return r.status, r.headers, r


class Client:
    def __init__(self, base, token, opener=None, sleep=time.sleep):
        u = urllib.parse.urlsplit(base)      # plain http only to this machine itself, never with a user part in front of another host
        if not (u.scheme == 'https' or (u.scheme == 'http' and u.hostname == '127.0.0.1' and u.username is None)): raise ShareError('SHARE_PAGE_URL must start with https://')
        self.base, self.token, self.opener, self.sleep = base.rstrip('/'), token, opener or urlopen, sleep

    def call(self, method, path, data=None, headers=None, missing_ok=False):
        h = {'Authorization': 'Bearer ' + self.token, 'User-Agent': UA, **(headers or {})}
        for attempt in range(1, TRIES + 1):
            try:
                with self.opener(urllib.request.Request(self.base + path, data=data, headers=h, method=method), 600) as r:
                    return json.load(r)
            except urllib.error.HTTPError as e:
                if e.code == 404 and missing_ok: return None
                why, again = f'HTTP {e.code}', e.code == 429 or e.code >= 500
            except (urllib.error.URLError, TimeoutError, ConnectionError, OSError, ValueError, http.client.HTTPException) as e:
                why, again = type(e).__name__, True
            if not again or attempt == TRIES:
                hint = ' (wrong upload token, or the Worker is not this one)' if why == 'HTTP 404' else ''
                raise ShareError(f'{method} to the download-page Worker failed: {why}{hint}')
            self.sleep(2 ** attempt)

    def usage(self):
        return self.call('GET', '/api/usage')['bytes']

    def head(self, page, name):
        return self.call('GET', f'/api/v/{page}/{name}', missing_ok=True)

    def names(self, page):
        """-> every stored name under the page, or None when the Worker cannot list."""
        got = self.call('GET', f'/api/v/{page}', missing_ok=True)
        return None if got is None else got['names']

    def take_down(self, page):
        return self.call('DELETE', f'/api/v/{page}')['deleted']

    def remove(self, page, name):
        return self.call('DELETE', f'/api/v/{page}/{name}')

    def put_bytes(self, page, name, data):
        got = self.call('PUT', f'/api/v/{page}/{name}', data=data, headers={'x-sha256': hashlib.sha256(data).hexdigest(), 'Content-Type': 'application/octet-stream'})
        if got.get('size') != len(data): raise ShareError(f'{name}: stored size differs from the file')

    def put_file(self, page, name, path, sha, part=PART):
        """Upload one file in parts. -> parts sent. Aborts the upload on any failure."""
        path = pathlib.Path(path); size = path.stat().st_size
        if size <= part:
            self.put_bytes(page, name, path.read_bytes()); return 1
        base = f'/api/v/{page}/{name}'
        uid = urllib.parse.quote(self.call('POST', base + '?uploads', data=b'', headers={'x-sha256': sha})['uploadId'], safe='')
        expected = -(-size // part)
        try:
            done, sent = [], 0
            with open(path, 'rb') as f:
                for n in range(1, expected + 1):
                    chunk = f.read(part)
                    done.append(self.call('PUT', f'{base}?uploadId={uid}&part={n}', data=chunk, headers={'Content-Type': 'application/octet-stream'}))
                    sent += len(chunk)
            if len(done) != expected or sent != size: raise ShareError(f'{name}: sent {len(done)} of {expected} parts, {sent} of {size} bytes')
            got = self.call('POST', f'{base}?uploadId={uid}', data=json.dumps({'parts': done}).encode(), headers={'Content-Type': 'application/json'})
            if got.get('size') != size: raise ShareError(f'{name}: stored {got.get("size")} of {size} bytes')
        except BaseException:
            try: self.call('DELETE', f'{base}?uploadId={uid}')
            except ShareError: pass
            raise
        return expected
