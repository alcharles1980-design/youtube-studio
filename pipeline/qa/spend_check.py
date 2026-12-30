#!/usr/bin/env python3
"""SPEND: R18g models and spend, R18h cloud render (Albert, 20 Dec 2026). Numbers: channel/imagery_targets.json "spend" and "cloud"; models: channel/models_allowed.yaml.

  python3 pipeline/qa/spend_check.py content/<folder> [--costs sessions/costs.csv] [--quiet]

The video's visuals/jobs.yaml lists every GPU or cloud job (`jobs:` each: id, kind image|depth|clip|cloud-render, model, hardware, est_usd, actual_usd; a cloud-render also final_check: PASS).
  FAIL  a job with a model not in channel/models_allowed.yaml; a job with no row in sessions/costs.csv (its id in the row's 'what')
  FAIL  a costs.csv row for this video (its folder name or slug in branch or what) over max_run_usd ($3), or the video's total over max_video_usd ($5), unless Albert's word is
        recorded: approved_by names Albert on that row, or status.md holds his word in the one written form with a $ amount (**Albert (D Mon YYYY):** "..."). 
  FAIL  R18h: a cloud-render job on hardware outside cloud.allowed_hardware, or without final_check: PASS (the cloud result must equal a local render's checks: the same final_check)
Not checked (stub): that the cloud result byte-equals a local render; only the recorded final_check result is read."""
import csv, pathlib, re, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import imagery_plan as ip
import spend as _spend
import clips_check


def money(r):
    for k in ('actual_usd', 'est_usd'):
        try:
            if str(r.get(k, '')).strip(): return float(r[k])
        except ValueError: pass
    return 0.0


def video_rows(rows, name):
    slug = re.sub(r'^\d{4}-\d{2}-\d{2}-', '', name)
    pat = re.compile(r'(?<![\w-])(' + re.escape(name) + '|' + re.escape(slug) + r')(?![\w-])')
    return [r for r in rows if pat.search(r.get('branch', '') + ' ' + r.get('what', ''))]


def albert_spend_word(status_text):
    """His recorded word allows spend past the limits when the dollar amount is in his words, or (20 Dec 2026: he answered "yes you can
    spend more" to a question naming the amount) on the spend box that carries his word, written by scripts/approve.py record."""
    return albert_spend_cap(status_text) is not None


def albert_spend_cap(status_text):
    """-> the highest dollar amount his recorded spend word allows (from his words, or from the spend box his word sits on), or None.
    20 Dec 2026: a word with an amount is a cap, not a blank cheque (SpaceX: "up to $8.50")."""
    caps = []
    sys.path.insert(0, str(ip.ROOT / 'scripts')); import engine
    for line in (status_text or '').splitlines():
        m = re.search(r'\*\*Albert \(\d{1,2} \w+ \d{4}\):\*\*\s*["\u201c][^"\u201d]+["\u201d]', engine.standing_yes(line))      # a later no / not yet takes the word back
        if not m: continue
        label = line.split('**Albert (')[0]
        own = re.findall(r'\$\s*(\d+(?:\.\d+)?)', m.group(0))
        box = re.findall(r'\$\s*(\d+(?:\.\d+)?)', label) if re.search(r'(?i)\bspend\b', label) else []
        if own or box: caps.append(max(float(x) for x in (own or box)))
    return max(caps) if caps else None


def job_id(r):
    m = re.match(r'\s*(\S+)\s+(ESTIMATE|ACTUAL)\b', r.get('what', '') or '')
    return (m.group(1), m.group(2)) if m else (None, None)


def counted(rows):
    """One counting rule for all of it: pipeline/qa/spend.py (21 Dec 2026)."""
    return _spend.counted(rows)


def analyse(jobs, rows, status_text='', t=None, allowed=None, own=None):
    """own: this video's own figure from scripts/engine.py video_budget() (or None): the total may reach it. It never excuses a run over max_run_usd."""
    T = t or ip.targets(); s = T['spend']; c = T['cloud']; allowed = allowed if allowed is not None else clips_check.models(); fails = []
    for j in jobs:
        nm = j.get('id') or '(no id)'
        if not j.get('id'): fails.append('SPEND: a job has no id')
        if not str(j.get('model') or '').strip() and j.get('kind') != 'cloud-render': fails.append(f'SPEND: job {nm} records no model')
        elif clips_check.denied_reason(j.get('model')): fails.append(f'SPEND: job {nm} uses model "{j["model"]}", which is explicitly DENIED ({clips_check.denied_reason(j["model"])})')
        elif j.get('model') and str(j['model']).strip().lower() not in allowed: fails.append(f'SPEND: job {nm} uses model "{j["model"]}", which is not in channel/models_allowed.yaml')
        if j.get('id') and not any(str(j['id']) in r.get('what', '') for r in rows): fails.append(f'SPEND: job {nm} has no row in sessions/costs.csv (log every GPU or cloud job)')
        if j.get('kind') == 'cloud-render':
            if j.get('hardware') not in c['allowed_hardware']: fails.append(f'SPEND: cloud render {nm} ran on "{j.get("hardware")}"; allowed: Hugging Face CPU Jobs {c["allowed_hardware"]}')
            if str(j.get('final_check', '')).upper() != 'PASS': fails.append(f'SPEND: cloud render {nm} has no final_check: PASS (its result must equal {c["must_equal"]})')
    rows = counted(rows); cap = albert_spend_cap(status_text); word = cap is not None; total = _spend.spend(rows=rows)
    for r in rows:
        if money(r) > s['max_run_usd'] and 'albert' not in r.get('approved_by', '').lower() and not word:
            fails.append(f'SPEND: a run cost ${money(r):.2f} ("{r.get("what", "")[:50]}"), over the ${s["max_run_usd"]:g} a run, with no word of Albert recorded')
    lim = max(cap or 0, s['max_video_usd'], own or 0)
    if total > lim and not word and not own: fails.append(f'SPEND: this video has cost ${total:.2f}, over ${lim:g}, with no word of Albert recorded in status.md')
    elif total > lim: fails.append(f'SPEND: this video has cost ${total:.2f}, over the ${lim:g} his recorded word allows')
    return fails, [], f'SPEND: {len(rows)} costs row(s), ${total:.2f} of ${lim:g}; {len(jobs)} job(s)'


def run(video, costs=None):
    v = pathlib.Path(video); s = ip.targets()['spend']
    cf = pathlib.Path(costs) if costs else ip.ROOT / s['costs_csv']
    rows = list(csv.DictReader(cf.open())) if cf.exists() else []
    d = ip.load_yaml(v / 'visuals/jobs.yaml') or {}; st = (v / 'status.md').read_text() if (v / 'status.md').exists() else ''
    sys.path.insert(0, str(ip.ROOT / 'scripts')); import engine
    cap, _, own = engine.video_budget(v, s['max_video_usd'])
    return analyse(d.get('jobs') or [], video_rows(rows, v.name), st, own=cap if own else None)


if __name__ == '__main__':
    a = sys.argv[1:]; costs = a[a.index('--costs') + 1] if '--costs' in a else None
    sys.exit(ip.run_cli('spend_check', lambda v: run(v, costs), [x for x in a if x not in ('--costs', costs)]))

# Holds PILOT_LESSONS PL154 (channel/PILOT_LESSONS.md row 154; rule R18, 20 Dec 2026): this file is that lesson's check.
# Holds PILOT_LESSONS 184 (channel/PILOT_LESSONS.md row 184, 20 Dec 2026): estimates superseded by actuals; a word with an amount is a cap.
