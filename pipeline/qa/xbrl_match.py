#!/usr/bin/env python3
"""XBRL-MATCH (PILOT_LESSONS 218; anti-hallucination H4, 21 Dec 2026): a filing number in the ledger equals the company's XBRL fact, where an XBRL source is saved.

  python3 pipeline/qa/xbrl_match.py content/<folder> [--quiet]

XBRL sources: research/data/*.csv with tag, period_end, value columns (pipeline/facts/facts.py company) and saved companyfacts JSON (research/data or research/sources).
A primary or secondary row with a `value` is held to them when it cites XBRL: its `saved` is one of those files, or it has `xbrl: "us-gaap:Concept,YYYY-MM-DD"`, or
its source line says XBRL / company facts / "tag us-gaap:...". Its value must equal a fact of that tag (when named) whose period ends on `as_of`.
NOT checkable, and counted as such: rows that rest on a filing's prose or tables only (a company with no XBRL yet, such as a pre-IPO prospectus): quote_ground holds those.
Strict (FAIL, exit 1) for videos dated 2026-12-21 or later; older videos WARN."""
import csv, json, pathlib, re, sys

HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HERE))
import quote_ground as qg

TAG = re.compile(r'\b((?:us-gaap|dei|ifrs-full|srt):[A-Za-z0-9]+)\b')
CITES = re.compile(r'xbrl|company ?facts|\b(?:us-gaap|dei|ifrs-full):', re.I)


def facts_of(video):
    """-> {relative file name: [(tag, period end, value)]}"""
    v = pathlib.Path(video); out = {}
    for f in sorted((v / 'research/data').glob('*.csv')) if (v / 'research/data').is_dir() else []:
        with f.open(newline='') as fh:
            rd = csv.DictReader(fh)
            if not {'tag', 'period_end', 'value'} <= set(rd.fieldnames or []): continue
            rows = []
            for r in rd:
                try: rows.append((r['tag'], r['period_end'], float(r['value'])))
                except (TypeError, ValueError): continue
        out[f'research/data/{f.name}'] = rows
    for d in ('research/data', 'research/sources'):
        for f in sorted((v / d).glob('*.json')) if (v / d).is_dir() else []:
            if f.name.endswith('.manifest.json'): continue
            try: doc = json.loads(f.read_text(errors='replace'))
            except ValueError: continue
            if not isinstance(doc, dict) or not isinstance(doc.get('facts'), dict): continue
            out[f'{d}/{f.name}'] = [(f'{tax}:{name}', e['end'], float(e['val'])) for tax, tags in doc['facts'].items() for name, t in tags.items()
                                    for es in (t.get('units') or {}).values() for e in es if e.get('end') and isinstance(e.get('val'), (int, float))]
    return out


def same(a, b): return abs(a - b) <= 1e-9 * max(abs(a), abs(b), 1)


def check(video):
    """-> [(FAIL|WARN|PASS, message)]."""
    v = pathlib.Path(video).resolve(); bad = 'FAIL' if qg.strict(v) else 'WARN'; out = []
    files = facts_of(v); held = other = 0
    for c in qg.rows_of(v):
        val = c.get('value')
        if c.get('kind') not in ('primary', 'secondary') or not isinstance(val, (int, float)) or isinstance(val, bool): continue
        cid = c.get('id', '?'); saved = str(c.get('saved') or ''); key = str(c.get('xbrl') or '')
        if not (key or saved in files or CITES.search(str(c.get('source') or ''))): other += 1; continue
        if not files: out.append((bad, f'XBRL-MATCH: {cid} cites XBRL but no XBRL source is saved in research/data/')); continue
        held += 1
        m = TAG.search(key) or TAG.search(str(c.get('source') or '')); tag = m.group(1) if m else None
        d = re.search(r'\d{4}-\d{2}-\d{2}', key); end = d.group(0) if d else str(c.get('as_of') or '')
        rows = [r for r in (files.get(saved) or [x for rs in files.values() for x in rs]) if r[1] == end and (tag is None or r[0] == tag)]
        if not rows: out.append((bad, f'XBRL-MATCH: {cid} value {val:,}: the saved XBRL has no {tag or "fact"} for the period ending {end or "(no as_of)"}'))
        elif not any(same(val, r[2]) for r in rows):
            near = sorted(rows, key=lambda r: abs(r[2] - val))[0]
            out.append((bad, f'XBRL-MATCH: {cid} says {val:,} but the filing\'s XBRL ({near[0]}, period ending {near[1]}) says {near[2]:,.0f}' if abs(near[2]) >= 100 else
                        f'XBRL-MATCH: {cid} says {val:,} but the filing\'s XBRL ({near[0]}, period ending {near[1]}) says {near[2]:,}'))
    if not any(s == bad for s, _ in out):
        out.append(('PASS', f'XBRL-MATCH: {held} row(s) equal to the saved XBRL facts; {other} filing or source number(s) with no XBRL behind them (not checked here); {len(files)} XBRL file(s) saved'))
    return out


if __name__ == '__main__':
    a = sys.argv[1:]; pos = [x for x in a if not x.startswith('--')]
    if len(pos) != 1 or not pathlib.Path(pos[0]).is_dir(): print(__doc__); sys.exit(2)
    sys.exit(qg.report(check(pos[0]), 'XBRL-MATCH', '--quiet' in a))

# Holds PILOT_LESSONS PL218 (channel/PILOT_LESSONS.md row 218; rule R20y, 21 Dec 2026): this file is that lesson's check.
