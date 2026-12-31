"""Pre-video research (skill yt-video-research): pick the topic, then study the winning titles, thumbnails and lengths.

  python3 pipeline/research/prevideo.py topics "nvidia" "spacex ipo" "madoff" ...
      Step 1, topic: demand (videos over 500K in the top 15 results) + YouTube search interest (4-week change)
      for each candidate, ranked. Writes research/data/<date>_topics.csv.

  python3 pipeline/research/prevideo.py study <slug> "query 1" "query 2" ... [--n 30] [--top 8]
      Steps 2-4, for the chosen topic: searches each query, scores every video against its own channel, tags its
      title formula, and saves into content/<slug>/research/:
        winners.csv          every video found, ranked by views x outlier
        thumbnails.jpg       contact sheet of the top thumbnails, labelled with views and outlier
        watchlist.json       the top videos to study for structure (Gemini / vidIQ / NexLev; see SKILL.md step 5)
        research.md          the brief skeleton with the tables filled in; the agent completes the rest

No API keys. Uses yt-dlp list pages and Google Trends (trendspy). Views are rounded by YouTube; see README.md.
"""
import argparse, csv, datetime as dt, json, os, re, statistics, subprocess, sys
import pathlib
try:    # the repo's one clock (US Eastern, scripts/clock.py); a copy outside the repo (the skill's) uses the same zone
    sys.path.insert(0, next(str(p / 'scripts') for p in pathlib.Path(__file__).resolve().parents if (p / 'scripts/clock.py').is_file())); import clock
except StopIteration:
    import zoneinfo
    class clock: today = staticmethod(lambda: dt.datetime.now(zoneinfo.ZoneInfo('America/New_York')).date())
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
# Where outputs go: $YTR_REPO, else the youtube-studio repo this file sits in (pipeline/research/), else the
# current folder. Bundled in the account skill (scripts/), so it also works outside the repo.
_up2 = os.path.abspath(os.path.join(HERE, "..", ".."))
REPO = os.environ.get("YTR_REPO") or (_up2 if os.path.isdir(os.path.join(_up2, "channel")) else os.getcwd())
sys.path.insert(0, HERE)
import ytr  # noqa: E402

TODAY = clock.today().isoformat()
FORMULAS = [  # (tag, pattern) checked in order; a title can carry several
    ("ELI5", r"explained like you'?re 5|explained like i'?m 5|\beli5\b"),
    ("ENTIRE-history", r"\bentire history\b|\bhistory of .+ in \d+ minutes\b"),
    ("rise-and-fall", r"\brise\b|\bfall\b|\bcollapse\b|\bdownfall\b|\bfell apart\b|\breckoning\b"),
    ("how-built", r"^how .+ (built|grew|became|turned|went)\b"),
    ("how-X-makes-money", r"\bmakes? (its )?money\b|\bbusiness model\b"),
    ("lost/stole-$", r"\b(lost|stole|burned|wiped)\b.*\$\s?\d"),
    ("secret/truth", r"\bsecret(ly)?\b|\bdark (truth|side)\b|\breal reason\b|\bnobody (talks|knows)\b"),
    ("question", r"\?\s*$|^(why|how|what|who|is|are|can|will) "),
    ("dollar-figure", r"\$\s?\d"),
]


def tag_title(t):
    low = (t or "").lower()
    return [k for k, p in FORMULAS if re.search(p, low)] or ["other"]


def flat(args, timeout=240):
    """yt-dlp's JSON for a search or channel page, or {} when the request failed (no network, a block, a timeout,
    yt-dlp missing). An empty result is read by the callers as NO DATA, never as zero demand."""
    try:
        r = subprocess.run(["yt-dlp", "--no-warnings", "--flat-playlist", "-J", *args],
                           capture_output=True, text=True, timeout=timeout)
        d = json.loads(r.stdout) if r.stdout.strip() else {}
    except (subprocess.TimeoutExpired, json.JSONDecodeError, OSError):
        return {}
    return d if isinstance(d, dict) else {}


def found(d):
    """The videos of one yt-dlp answer that have a view count. No "entries", null, or holes in the list = nothing found."""
    return [e for e in d.get("entries") or [] if e and e.get("view_count")]


# ---------- step 1: topic ----------
def demand(q):
    es = []
    for _ in range(2):  # an empty result is usually a failed request, not zero demand: retry once
        es = found(flat([f"ytsearch15:{q}"]))
        if es:
            break
    es.sort(key=lambda e: e["view_count"], reverse=True)
    top = es[0] if es else {}
    return {"topic": q, "results": len(es), "videos_500k_plus": sum(e["view_count"] >= 500_000 for e in es),
            "top_views": top.get("view_count", 0), "top_title": top.get("title", ""), "top_channel": top.get("channel", "")}


def trends_group(names):
    try:
        from trendspy import Trends
        df = Trends().interest_over_time(names[:5], timeframe="today 3-m", gprop="youtube")
        return {k: (float(df[k].mean()), float(df[k][-28:].mean()), float(df[k][-56:-28].mean()))
                for k in names[:5] if k in df.columns}
    except Exception as e:
        print(f"  (trends skipped for {names}: {e})")
        return {}


def trends(names):
    """YouTube search interest on ONE scale: names go in groups of 4 plus the first name as an anchor in every group,
    and each group is rescaled by the anchor. Returns {name: (interest, 4-week change % or None)}."""
    import time
    anchor, rest = names[0], names[1:]
    groups = [rest[i:i + 4] for i in range(0, len(rest), 4)] or [[]]
    out, base = {}, None
    for k, g in enumerate(groups):
        if k:
            time.sleep(4)  # Google Trends rate limit
        res = trends_group([anchor] + g)
        if anchor not in res:
            continue
        a = res[anchor][0] or 0.01
        base = base or a
        scale = base / a
        for n, (mean, last4, prev4) in res.items():
            if n in out:
                continue
            interest = round(mean * scale, 1)
            change = round((last4 / prev4 - 1) * 100) if prev4 >= 1 and mean >= 0.5 else None
            out[n] = (interest, change)
    return out


def cmd_topics(cands):
    with ThreadPoolExecutor(5) as ex:
        rows = list(ex.map(demand, [c if " " in c else c + " explained" for c in cands]))
    tr = trends(cands)
    for c, r in zip(cands, rows):
        interest, change = tr.get(c, (None, None))
        r.update({"name": c, "yt_interest": interest, "yt_4wk_change_pct": change})
        n = r["videos_500k_plus"]
        crowd = "unproven" if n == 0 else ("open" if n <= 3 else ("proven" if n <= 8 else "crowded"))
        rising = change is not None and change >= 20
        if not r["results"]:
            r["verdict"], r["crowding"] = "NO DATA (rerun)", "unknown"
            continue
        r["verdict"] = {"open": "GO" if rising or n else "CHECK", "proven": "GO", "crowded": "NEW ANGLE ONLY",
                        "unproven": "RISKY" if not rising else "CHECK"}[crowd] + (" (rising)" if rising else "")
        r["crowding"] = crowd
    order = {"GO (rising)": 0, "GO": 1, "CHECK (rising)": 2, "CHECK": 3, "NEW ANGLE ONLY (rising)": 4,
             "NEW ANGLE ONLY": 5, "RISKY (rising)": 6, "RISKY": 7, "NO DATA (rerun)": 8}
    rows.sort(key=lambda r: (order.get(r["verdict"], 9), -(r["yt_4wk_change_pct"] or -999), -r["top_views"]))
    os.makedirs(os.path.join(REPO, "research", "data"), exist_ok=True)
    path = os.path.join(REPO, "research", "data", f"{TODAY}_topics.csv")
    with open(path, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)
    print(f"{'verdict':<22}{'500K+':>6} {'top views':>11} {'interest':>9} {'4wk':>6}  topic")
    for r in rows:
        print(f"{r['verdict']:<22}{r['videos_500k_plus']:>6} {r['top_views']:>11,} {str(r['yt_interest'] or '-'):>9} "
              f"{(str(r['yt_4wk_change_pct']) + '%') if r['yt_4wk_change_pct'] is not None else '-':>6} "
              f" {r['name']}")
    print(f"saved {os.path.relpath(path, REPO)}  (interest: YouTube search, one scale anchored on '{cands[0]}'; - = too low to measure)")


# ---------- steps 2-4: study the chosen topic ----------
def channel_median(cid):
    if not cid:
        return None
    h = cid if cid.startswith("@") else "channel/" + cid
    d = flat(["--playlist-end", "15", f"https://www.youtube.com/{h}/videos"], timeout=120)
    v = [e["view_count"] for e in found(d)]
    return statistics.median(v) if len(v) >= 4 else None


def contact_sheet(rows, path):
    from PIL import Image, ImageDraw
    tiles = []
    for r in rows:
        tmp = f"/tmp/_thumb_{r['id']}.jpg"
        subprocess.run(["curl", "-s", "-o", tmp, f"https://i.ytimg.com/vi/{r['id']}/hqdefault.jpg"], timeout=60)
        try:
            im = Image.open(tmp).convert("RGB").resize((480, 360))
        except Exception:
            continue
        d = ImageDraw.Draw(im)
        label = f"#{r['rank']}  {r['views']:,} views  {r['outlier'] or '-'}x"
        d.rectangle([0, 330, 480, 360], fill=(0, 0, 0)); d.text((8, 338), label, fill=(255, 255, 255))
        tiles.append(im)
    if not tiles:
        return False
    cols = 2; sheet = Image.new("RGB", (480 * cols, 360 * ((len(tiles) + 1) // cols)), "white")
    for k, im in enumerate(tiles):
        sheet.paste(im, ((k % cols) * 480, (k // cols) * 360))
    sheet.save(path, quality=80)
    return True


def cmd_study(slug, queries, n, top):
    out = os.path.join(REPO, "content", slug, "research"); os.makedirs(out, exist_ok=True)
    seen, hits = set(), []
    for q in queries:
        es = found(flat([f"ytsearch{n}:{q}"]))
        if not es: print(f'  no videos for "{q}" (NO DATA: a failed request or an empty search)')
        for e in es:
            if e.get("id") and e["id"] not in seen:
                seen.add(e["id"]); e["_query"] = q; hits.append(e)
    if not hits: sys.exit(f"NO DATA: none of the {len(queries)} search(es) returned a video, so nothing was written. Check the network and yt-dlp, change the queries, and run again.")
    chans = {e.get("uploader_id") or e.get("channel_id") for e in hits}
    with ThreadPoolExecutor(6) as ex:
        med = dict(zip(chans, ex.map(channel_median, chans)))
    rows = []
    for e in hits:
        m = med.get(e.get("uploader_id") or e.get("channel_id"))
        v = e["view_count"]
        rows.append({"id": e["id"], "title": e.get("title", ""), "channel": e.get("channel", ""),
                     "handle": e.get("uploader_id") or "", "views": v, "outlier": round(v / m, 1) if m else None,
                     "minutes": round((e.get("duration") or 0) / 60, 1), "formulas": " ".join(tag_title(e.get("title"))),
                     "query": e["_query"], "url": f"https://youtu.be/{e['id']}"})
    # rank: big views AND beat its own channel (outlier capped so tiny channels don't dominate)
    for r in rows:
        r["score"] = round(r["views"] * min(r["outlier"] or 1, 20) ** 0.5)
    rows.sort(key=lambda r: r["score"], reverse=True)
    for i, r in enumerate(rows, 1):
        r["rank"] = i
    with open(os.path.join(out, "winners.csv"), "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)
    best = rows[:top]
    sheet_ok = contact_sheet(best, os.path.join(out, "thumbnails.jpg"))
    json.dump([[f"{slug}_{r['rank']:02d}", r["id"], int(r["minutes"] * 60), r["title"], r["channel"]] for r in best[:3]],
              open(os.path.join(out, "watchlist.json"), "w"), indent=1)
    # formula and length summary over the top 20
    t20 = rows[:20]
    fcount = {}
    for r in t20:
        for f in r["formulas"].split():
            fcount[f] = fcount.get(f, 0) + 1
    lens = [r["minutes"] for r in t20 if r["minutes"]]
    lines = [f"# Pre-video research: {slug} ({TODAY})", "",
             "Skill: `.claude/skills/yt-video-research/SKILL.md`. Tool output below; sections marked TODO are filled by the agent.", "",
             "## 1. Topic demand", "TODO: paste the `prevideo.py topics` row(s) for this topic and the verdict.", "",
             f"## 2. Winning titles (queries: {'; '.join(queries)})", "",
             "| # | Views | Outlier | Min | Formula | Channel | Title |", "|---|---|---|---|---|---|---|"]
    lines += [f"| {r['rank']} | {r['views']:,} | {r['outlier'] or '-'} | {r['minutes']} | {r['formulas']} | {r['channel']} | [{r['title'].replace('|', '/')}]({r['url']}) |" for r in rows[:15]]
    lines += ["", f"Formulas in the top 20: " + ", ".join(f"{k} {v}" for k, v in sorted(fcount.items(), key=lambda x: -x[1])),
              f"Length of the top 20: median {statistics.median(lens) if lens else '-'} min, range {min(lens) if lens else '-'}-{max(lens) if lens else '-'} min.",
              "", "TODO: the 3 title patterns that win here, and our 3-5 title options (lint each with yt-package/title.py).", "",
              "## 3. Winning thumbnails", "",
              "![top thumbnails](thumbnails.jpg)" if sheet_ok else "(thumbnails could not be downloaded)", "",
              "TODO: open thumbnails.jpg and write the common features (style, hero, words, colours, symbols, background), then our A and B thumbnail briefs.", "",
              "## 4. Structure of the winners", "",
              "TODO: study the videos in watchlist.json (SKILL.md step 5) and fill the beat table: hook (first 30 s), promise, chapters and turns, twist, ending, pace.", "",
              "## 5. Our version", "",
              "TODO: blueprint, the one question, our angle (what the winners missed or got wrong), title pick, thumbnail A and B, beats we keep and beats we change.", ""]
    open(os.path.join(out, "research.md"), "w").write("\n".join(lines))
    print(f"{len(rows)} videos from {len(queries)} queries; top {len(best)}:")
    for r in best:
        print(f"  #{r['rank']} {r['views']:>11,} {str(r['outlier'] or '-'):>6}x {r['minutes']:>5} min  [{r['formulas']}] {r['channel'][:18]} | {r['title'][:60]}")
    print(f"saved content/{slug}/research/: winners.csv, research.md, watchlist.json" + (", thumbnails.jpg" if sheet_ok else ""))


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("cmd", choices=["topics", "study"]); p.add_argument("args", nargs="+")
    p.add_argument("--n", type=int, default=30); p.add_argument("--top", type=int, default=8)
    a = p.parse_args()
    if a.cmd == "topics":
        cmd_topics(a.args)
    else:
        cmd_study(a.args[0], a.args[1:], a.n, a.top)
