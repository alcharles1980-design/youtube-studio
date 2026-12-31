"""Capital Unwrapped research tool (free: yt-dlp + Google Trends, no API keys).

Commands:
  python3 ytr.py channel @Handle [--n 40]        outlier scan of one channel
  python3 ytr.py channels @A @B @C [--n 40]      scan several, one combined table
  python3 ytr.py search "query" [--n 40]         find videos for a query, scored vs their own channel
  python3 ytr.py trends "kw1" "kw2" ...          YouTube-search interest, last 3 months (0-100, relative)

Outlier score  = views / median views of the 9 videos before it on the same channel.
Pace score     = views per day / median views per day of those 9 videos (fair to new videos).
Earnings       = views x RPM range (assumption, default $6-$14 per 1,000 views for finance).
Results also saved to out/<name>.csv
"""
import argparse, csv, datetime as dt, json, os, statistics, subprocess, sys
import pathlib
try:    # the repo's one clock (US Eastern, scripts/clock.py); a copy outside the repo (the skill's) uses the same zone
    sys.path.insert(0, next(str(p / 'scripts') for p in pathlib.Path(__file__).resolve().parents if (p / 'scripts/clock.py').is_file())); import clock
except StopIteration:
    import zoneinfo
    class clock: today = staticmethod(lambda: dt.datetime.now(zoneinfo.ZoneInfo('America/New_York')).date())
from concurrent.futures import ThreadPoolExecutor

RPM_LOW, RPM_HIGH = 6.0, 14.0
TODAY = clock.today()
OUT = os.environ.get("YTR_OUT", os.path.join(os.path.dirname(os.path.abspath(__file__)), "out"))
os.makedirs(OUT, exist_ok=True)


def ytdlp_json(args, timeout=240):
    r = subprocess.run(["yt-dlp", "--no-warnings", "-J", *args], capture_output=True, text=True, timeout=timeout)
    return json.loads(r.stdout) if r.stdout.strip() else None


def upload_date(vid):
    try:
        r = subprocess.run(["yt-dlp", "--no-warnings", "--skip-download", "--print", "%(upload_date)s|%(view_count)s",
                            f"https://www.youtube.com/watch?v={vid}"], capture_output=True, text=True, timeout=90)
        d, v = r.stdout.strip().split("|")
        return dt.datetime.strptime(d, "%Y%m%d").date(), int(v)
    except Exception:
        return None, None


def channel_videos(handle, n=40, dates=True):
    if handle.startswith("UC") and len(handle) == 24:
        handle = "channel/" + handle
    handle = handle if handle.startswith(("@", "channel/")) else "@" + handle
    d = ytdlp_json(["--flat-playlist", "--playlist-end", str(n), "--extractor-args", "youtubetab:approximate_date",
                    f"https://www.youtube.com/{handle}/videos"])
    if not d:
        return None, []
    vids = [{"id": e["id"], "title": e.get("title"), "views": e.get("view_count") or 0,
             "mins": round((e.get("duration") or 0) / 60, 1),
             "date": dt.datetime.fromtimestamp(e["timestamp"], dt.timezone.utc).date() if e.get("timestamp") else None}
            for e in d.get("entries") or [] if e and e.get("id")]
    # dates are approximate ("3 weeks ago"); view counts rounded by YouTube (e.g. 1.5M)
    meta = {"channel": d.get("channel") or handle, "handle": handle, "subs": d.get("channel_follower_count")}
    return meta, vids[::-1]  # oldest first


def score(meta, vids):
    rows = []
    for i, v in enumerate(vids):
        prev = vids[max(0, i - 9):i]
        if len(prev) < 5:
            continue
        med = statistics.median(p["views"] for p in prev) or 1
        age = max((TODAY - v["date"]).days, 1) if v.get("date") else None
        pace = None
        if age and all(p.get("date") for p in prev):
            pv = [p["views"] / max((TODAY - p["date"]).days, 1) for p in prev]
            pace = round((v["views"] / age) / (statistics.median(pv) or 1), 1)
        rows.append({"channel": meta["channel"], "subs": meta["subs"], "title": v["title"], "views": v["views"],
                     "outlier": round(v["views"] / med, 1), "pace": pace, "age_days": age, "mins": v["mins"],
                     "date": v.get("date"), "earn_low": round(v["views"] / 1000 * RPM_LOW),
                     "earn_high": round(v["views"] / 1000 * RPM_HIGH), "url": f"https://youtu.be/{v['id']}"})
    return rows


def show(rows, name, top=15, key="outlier"):
    rows = sorted(rows, key=lambda r: (r[key] or 0), reverse=True)
    if rows:
        with open(os.path.join(OUT, f"{name}.csv"), "w", newline="") as f:
            w = csv.DictWriter(f, fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)
        # same rows in the yt-viral swipe.py input format
        with open(os.path.join(OUT, f"{name}.swipe.json"), "w") as f:
            json.dump([{"channel": r["channel"], "title": r["title"], "views": r["views"], "url": r["url"],
                        "duration": int(r["mins"] * 60)} for r in rows], f, indent=0)
    print(f"{'out':>5} {'pace':>5} {'views':>10} {'days':>5} {'min':>5} {'est $':>13}  channel | title")
    for r in rows[:top]:
        print(f"{r['outlier']:5.1f} {r['pace'] or 0:5.1f} {r['views']:>10,} {r['age_days'] or 0:>5} {r['mins']:>5} "
              f"{r['earn_low']:>5,}-{r['earn_high']:<7,} {r['channel'][:18]} | {r['title'][:70]}")
    print(f"saved {os.path.join(OUT, name)}.csv ({len(rows)} rows)")


def channel_summary(meta, vids):
    recent = [v for v in vids if v.get("date") and (TODAY - v["date"]).days <= 90]
    views90 = sum(v["views"] for v in recent)
    med = statistics.median(v["views"] for v in vids) if vids else 0
    print(f"\n== {meta['channel']} ({meta['handle']}) · {f"{meta['subs']:,}" if meta['subs'] else '?'} subs · {len(vids)} videos scanned · "
          f"median {med:,.0f} views/video")
    print(f"   videos posted last 90 days: {len(recent)} · their views {views90:,} · "
          f"est. ad earnings ${views90/1000*RPM_LOW:,.0f}-${views90/1000*RPM_HIGH:,.0f} (RPM ${RPM_LOW:.0f}-{RPM_HIGH:.0f})")


def cmd_channels(handles, n):
    allrows = []
    for h in handles:
        meta, vids = channel_videos(h, n)
        if not vids:
            print(f"\n== {h}: no videos found"); continue
        channel_summary(meta, vids)
        allrows += score(meta, vids)
    name = "channels_" + "_".join(h.strip("@") for h in handles)[:60]
    print(); show(allrows, name, top=25)


def cmd_search(query, n):
    d = ytdlp_json(["--flat-playlist", f"ytsearch{n}:{query}"])
    hits = [e for e in (d or {}).get("entries") or [] if e and e.get("id")]
    chans = {e.get("uploader_id") or e.get("channel_id") for e in hits}
    base = {}
    def baseline(h):
        if not h: return h, None
        h2 = h if h.startswith("@") else "channel/" + h
        _, vids = channel_videos(h2, 15, dates=False)
        return h, (statistics.median(v["views"] for v in vids) if vids else None)
    with ThreadPoolExecutor(6) as ex:
        base = dict(ex.map(baseline, chans))
    rows = []
    for e in hits:
        b = base.get(e.get("uploader_id") or e.get("channel_id"))
        v = e.get("view_count") or 0
        rows.append({"channel": (e.get("channel") or "?") + " " + (e.get("uploader_id") or ""), "subs": None, "title": e.get("title"), "views": v,
                     "outlier": round(v / b, 1) if b else 0, "pace": None, "age_days": None,
                     "mins": round((e.get("duration") or 0) / 60, 1), "date": None,
                     "earn_low": round(v / 1000 * RPM_LOW), "earn_high": round(v / 1000 * RPM_HIGH),
                     "url": f"https://youtu.be/{e['id']}"})
    print(f'Search "{query}" — {len(rows)} videos; outlier = views / median of channel\'s last 15 uploads')
    show(rows, "search_" + "".join(c if c.isalnum() else "_" for c in query)[:50], top=25)


def cmd_trends(kws):
    from trendspy import Trends
    df = Trends().interest_over_time(kws[:5], timeframe="today 3-m", gprop="youtube")
    df = df.drop(columns=[c for c in df.columns if c == "isPartial"])
    print("YouTube search interest, last 3 months (0-100, relative to the top keyword)")
    print("average:", {k: float(round(df[k].mean(), 1)) for k in df.columns})
    print("last 4 weeks vs previous 4:", {k: f"{(df[k][-28:].mean() / max(df[k][-56:-28].mean(), 0.1) - 1) * 100:+.0f}%" for k in df.columns})


if __name__ == "__main__":
    p = argparse.ArgumentParser(); p.add_argument("cmd"); p.add_argument("args", nargs="+")
    p.add_argument("--n", type=int, default=40); p.add_argument("--rpm", type=str, default=None)
    a = p.parse_args()
    if a.rpm:
        RPM_LOW, RPM_HIGH = map(float, a.rpm.split("-"))
    {"channel": lambda: cmd_channels(a.args[:1], a.n), "channels": lambda: cmd_channels(a.args, a.n),
     "search": lambda: cmd_search(" ".join(a.args), a.n), "trends": lambda: cmd_trends(a.args)}[a.cmd]()
