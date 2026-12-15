#!/usr/bin/env python3
"""Feed and integration health check.

    python scripts/check_feeds.py            # check every feed in data/feeds.yaml
    python scripts/check_feeds.py --dry-run  # list the feeds, no network
    python scripts/check_feeds.py --only alpaca_bars_1min

Reads keys from the environment (see .env.example). Never prints key values.
Prints OK / STALE / FAIL / SKIP (missing key) per feed. Exit code 1 if anything is STALE or FAIL.
"""
import json, os, re, sys, time, urllib.request
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

def load_feeds():
    path = ROOT / "data" / "feeds.yaml"
    try:
        import yaml  # pip install pyyaml
    except ImportError:
        sys.exit("pyyaml is needed: pip install pyyaml")
    return yaml.safe_load(path.read_text())["feeds"]

def expand(s):
    """Replace {DAYS_AGO_n} with an RFC3339 date and $VARS from the environment. Returns (value, missing vars)."""
    from datetime import timedelta
    s = re.sub(r"\{DAYS_AGO_(\d+)\}", lambda m: (datetime.now(timezone.utc) - timedelta(days=int(m.group(1)))).strftime("%Y-%m-%dT00:00:00Z"), str(s))
    missing = []
    def sub(m):
        v = os.environ.get(m.group(1))
        if not v: missing.append(m.group(1))
        return v or ""
    return re.sub(r"\$([A-Z_][A-Z0-9_]*)", sub, str(s)), missing

def dig(obj, path):
    for part in path.split("."):
        obj = obj[int(part)] if isinstance(obj, list) else obj[part]
    return obj

def to_dt(v):
    if isinstance(v, (int, float)):  # epoch s or ms
        return datetime.fromtimestamp(v / 1000 if v > 1e11 else v, tz=timezone.utc)
    dt = datetime.fromisoformat(str(v).replace("Z", "+00:00"))
    return dt if dt.tzinfo else dt.replace(tzinfo=timezone.utc)   # a bare date (2026-12-10) is read as UTC

def age_h(dt):
    return (datetime.now(timezone.utc) - dt).total_seconds() / 3600

def check(f):
    kind = f.get("kind")
    if kind == "file":
        p = ROOT / f["path"]
        if not p.exists(): return "SKIP", "file not in this repo"
        h = (time.time() - p.stat().st_mtime) / 3600
        return ("OK" if h <= f["max_age_hours"] else "STALE"), f"{h:.1f}h old"
    if kind == "supabase":
        # RLS blocks anon reads on internal tables (e.g. claude_reference has no anon policy), so a
        # server-side read key is needed. Never use it in client code. Kept in GitHub Actions secrets / local .env only.
        base, m1 = expand("$SUPABASE_URL"); key, m2 = expand("$SUPABASE_READ_KEY")
        if m1 or m2: return "SKIP", "missing SUPABASE_URL/SUPABASE_READ_KEY"
        url = f"{base}/rest/v1/{f['table']}?select={f['timestamp_column']}&{f.get('filter','')}&order={f['timestamp_column']}.desc&limit=1"
        req = urllib.request.Request(url, headers={"apikey": key, "Authorization": f"Bearer {key}"})
        rows = json.load(urllib.request.urlopen(req, timeout=20))
        if not rows: return "FAIL", "no rows"
        h = age_h(to_dt(rows[0][f["timestamp_column"]]))
        return ("OK" if h <= f["max_age_hours"] else "STALE"), f"{h:.1f}h old"
    if kind == "http":
        url, miss = expand(f["url"])
        headers = {}
        for k, v in (f.get("headers") or {}).items():
            val, m = expand(v); miss += m; headers[k] = val
        if miss: return "SKIP", f"missing env {sorted(set(miss))}"
        req = urllib.request.Request(url, headers=headers)
        with urllib.request.urlopen(req, timeout=20) as r:
            body = json.load(r)
        if "timestamp_path" not in f: return "OK", "reachable"
        h = age_h(to_dt(dig(body, f["timestamp_path"])))
        return ("OK" if h <= f["max_age_hours"] else "STALE"), f"{h:.1f}h old"
    return "FAIL", f"unknown kind {kind}"

def main(argv):
    if "-h" in argv or "--help" in argv:                 # help first: it must never run the checks (they call live APIs)
        print(__doc__); return 0
    unknown = [a for i, a in enumerate(argv) if a.startswith("-") and a not in ("--dry-run", "--only")]
    if unknown:
        print(f"check_feeds: unknown option {unknown[0]}. Options: --dry-run, --only FEED_ID, --help", file=sys.stderr); return 2
    feeds = load_feeds()
    if "--only" in argv:
        i = argv.index("--only")
        if i + 1 >= len(argv) or argv[i + 1].startswith("-"):
            print("check_feeds: --only needs a feed id (python3 scripts/check_feeds.py --dry-run lists them)", file=sys.stderr); return 2
        want = argv[i + 1]; feeds = [f for f in feeds if f["id"] == want]
        if not feeds:
            print(f"check_feeds: no feed with id {want} in data/feeds.yaml (python3 scripts/check_feeds.py --dry-run lists them)", file=sys.stderr); return 2
    if "--dry-run" in argv:
        for f in feeds: print(f"{f['id']:<22} {f['kind']:<9} max {f['max_age_hours']}h  {f['what']}")
        return 0
    bad = 0
    for f in feeds:
        try: status, note = check(f)
        except Exception as e: status, note = "FAIL", type(e).__name__ + ": " + str(e)[:120]
        bad += status in ("STALE", "FAIL")
        print(f"{status:<6} {f['id']:<22} {note}")
    return 1 if bad else 0

if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
