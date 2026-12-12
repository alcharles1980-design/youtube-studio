#!/usr/bin/env python3
"""Provenance for every output: which data, which code, which parameters produced it.

Use from Python:
    from scripts.manifest import write_manifest
    write_manifest("out/backtest.csv", feeds=["alpaca_bars_1min"], params={"pt": 0.1},
                   rows={"alpaca_bars_1min": 390*20}, experiment="EXP-0262")

Or from the shell:
    python scripts/manifest.py out/backtest.csv --feeds alpaca_bars_1min --experiment EXP-0262

Writes <output>.manifest.json next to the output. Any agent or LLM can then reproduce the result or audit it.
"""
import hashlib, json, subprocess, sys
from datetime import datetime, timezone
from pathlib import Path

def _git(*a):
    try: return subprocess.check_output(["git", *a], text=True, stderr=subprocess.DEVNULL).strip()
    except Exception: return ""

def write_manifest(output, feeds=(), params=None, rows=None, experiment="", notes="", model=""):
    out = Path(output)
    sha = hashlib.sha256(out.read_bytes()).hexdigest() if out.exists() else ""
    m = {
        "output": str(out), "sha256": sha,
        "created_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "commit": _git("rev-parse", "--short", "HEAD"), "branch": _git("branch", "--show-current"),
        "dirty": bool(_git("status", "--porcelain")),
        "command": " ".join(sys.argv), "feeds": list(feeds), "rows_fetched": rows or {},
        "params": params or {}, "experiment": experiment, "cost_per_share_round_trip": 0.005,
        "produced_by": model, "notes": notes,
    }
    p = out.with_name(out.name + ".manifest.json")
    p.write_text(json.dumps(m, indent=2))
    return p

if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("output"); ap.add_argument("--feeds", nargs="*", default=[])
    ap.add_argument("--experiment", default=""); ap.add_argument("--notes", default=""); ap.add_argument("--model", default="")
    a = ap.parse_args()
    print(write_manifest(a.output, a.feeds, experiment=a.experiment, notes=a.notes, model=a.model))
