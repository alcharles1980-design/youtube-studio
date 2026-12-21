"""Combined QA report for one render (gate 10d in channel/QUALITY_STANDARD.md): one list, one severity scale, one fix list.
Merges what the machine checks found in the finished file:
  --final   final_check.py's JSON (measured on the file: holds, freezes, black, silence, loudness, format)
  --listen  listen_check.py's JSON, as FILE@OFFSET where OFFSET (seconds) turns its times into video times
            (body_sentences times start at the body: OFFSET = the hook's length, e.g. 45.233 for the pilot's v5)
  --gemini  gemini_review.py's JSON (Gemini watching and listening: its own confidence)
usage: python pipeline/qa/qa_report.py OUT_PREFIX [--final F.json] [--listen L.json@45.233 ...] [--gemini G.json] [--title T]
Writes OUT_PREFIX.md and OUT_PREFIX.json, normally content/<video>/audits/<date>_qa_report_<version>.*
Severity: CRITICAL (the file is broken), HIGH (a viewer will notice: fix before Albert sees it), MEDIUM (likely noticed:
fix or say why not), LOW (listen or look once). Two sources reporting the same kind of fault (sound, or picture) within 3 s raise an item one level, up to HIGH.
Every item is a lead to check at its time, not a verdict; and a clean report does not replace Albert's watch-through."""
import json, sys, pathlib

SEV = ['CRITICAL', 'HIGH', 'MEDIUM', 'LOW']
mmss = lambda t: f'{int(max(0, t) // 60)}:{max(0, t) % 60:04.1f}'


def from_final(path):
    r = json.load(open(path)); out = []
    for i in r['items']:
        out.append(dict(sev=i['level'], t0=i['t0'], t1=i['t1'], kind=i['kind'], source='file', conf='measured',
                        what=i['what'], fix=i['fix']))
    return out


def from_listen(spec):
    path, _, off = spec.partition('@'); off = float(off or 0); out = []
    for i in json.load(open(path)):
        f, sim = i['flags'], i['sim']
        if not i['heard'].strip(): sev, kind = 'LOW', 'NOT TRANSCRIBED'      # Whisper heard nothing (sound effects, a cut start)
        elif 'NUMBER?' in f or sim < 0.6: sev, kind = 'HIGH', 'WRONG WORDS' if sim < 0.6 and 'NUMBER?' not in f else 'NUMBER'
        elif 'FORM?' in f: sev, kind = 'MEDIUM', 'SPOKEN FORM'      # 17 Dec 2026: a date or a name not heard as written (listen_check --close)
        elif 'UNCLEAR?' in f: sev, kind = 'MEDIUM', 'UNCLEAR WORD'
        elif 'RUSHED END?' in f: sev, kind = 'MEDIUM', 'RUSHED END'
        elif 'ENDS RISING?' in f: sev, kind = 'MEDIUM', 'ENDS RISING'
        elif 'ENDS FLAT?' in f: sev, kind = 'LOW', 'ENDS FLAT'
        else: sev, kind = 'LOW', 'WORDS DIFFER'
        out.append(dict(sev=sev, t0=round(i['t0'] + off, 1), t1=round(i['t0'] + off, 1), kind=kind, source='whisper',
                        conf=f'match {sim:.2f}', what=f"{f or 'heard differently'}: script \"{i['text']}\" / heard \"{i['heard'].strip()}\"",
                        fix='listen; re-voice the line from the other takes (pick_takes.py) if it is really there'))
    return out


def from_gemini(path):
    out = []
    for i in json.load(open(path))['items']:
        c = float(i.get('confidence') or 0); k = i.get('kind', 'OTHER')
        sev = 'HIGH' if c >= 0.7 and k in ('SLURRED', 'SLIP', 'MISMATCH', 'SEAM', 'OTHER') else 'MEDIUM' if c >= 0.5 else 'LOW'
        what = i.get('heard_or_seen', '') + (f" (script: \"{i['script_says']}\")" if i.get('script_says') else '') + (f" - {i['why']}" if i.get('why') else '')
        out.append(dict(sev=sev, t0=i['t0'], t1=i.get('t1', i['t0']), kind=k, source='gemini', conf=f'{c:.2f}', what=what, fix=i.get('fix', '')))
    return out


PICTURE = {'HELD PICTURE', 'HELD PICTURE INTO CHAPTER', 'FROZEN PICTURE', 'STILL AND SILENT', 'BLACK', 'SEAM', 'HELD', 'MISMATCH'}
domain = lambda i: 'picture' if i['kind'] in PICTURE else 'other' if i['kind'] in ('FORMAT', 'OTHER') else 'sound'


def merge(items):
    items.sort(key=lambda x: x['t0'])
    raise_ = []
    for a in items:   # corroboration: another source saw the same kind of fault (sound or picture) at the same moment
        near = {b['source'] for b in items if b is not a and b['source'] != a['source'] and domain(b) == domain(a) != 'other'
                and b['t0'] - 3 <= a['t1'] and a['t0'] - 3 <= b['t1']}
        if near: raise_.append((a, near))
    for a, near in raise_:
        if a['sev'] not in ('CRITICAL', 'HIGH'): a['sev'] = SEV[SEV.index(a['sev']) - 1]
        a['agrees'] = sorted(near)
    items.sort(key=lambda x: (SEV.index(x['sev']), x['t0']))
    return items


def write(out, items, title, inputs):
    out = pathlib.Path(out)
    counts = {k: sum(i['sev'] == k for i in items) for k in SEV}
    out.with_suffix('.json').write_text(json.dumps(dict(title=title, inputs=inputs, counts=counts, items=items), indent=1))
    L = [f'# QA report: {title}', '', 'Sources: ' + ', '.join(f'{k} = {v}' for k, v in inputs.items()), '',
         '**' + ', '.join(f'{n} {k}' for k, n in counts.items()) + '**', '',
         'Every item is a time to check, not a verdict. Fix CRITICAL and HIGH before Albert watches; answer each MEDIUM.', '',
         '## Fix list (in order)', '']
    groups = {}   # one line per severity and fix, with every time it applies to
    for i in items:
        if i['sev'] in ('CRITICAL', 'HIGH', 'MEDIUM'): groups.setdefault((i['sev'], i['kind'], i['fix']), []).append(mmss(i['t0']))
    L += [f"{n}. **{sev}** {kind} at {', '.join(ts)}: {fix}" for n, ((sev, kind, fix), ts) in enumerate(groups.items(), 1)] or ['(nothing above LOW)']
    L += ['', '## All items', '', '| Sev. | Time | Kind | Source | Conf. | What |', '|---|---|---|---|---|---|']
    L += [f"| {i['sev']} | {mmss(i['t0'])}{'-' + mmss(i['t1']) if i['t1'] - i['t0'] >= 1 else ''} | {i['kind']} | {i['source']}"
          f"{' + ' + '+'.join(i['agrees']) if i.get('agrees') else ''} | {i['conf']} | {i['what'].replace('|', '/')} |" for i in items]
    out.with_suffix('.md').write_text('\n'.join(L) + '\n')
    return counts


if __name__ == '__main__':
    a = sys.argv[1:]
    if a and a[0] in ("-h", "--help"): print(__doc__); sys.exit(0)   # 17 Dec 2026 review: --help prints the usage and exits 0
    if not a or a[0].startswith("-"): sys.exit(__doc__ or "usage: qa_report.py OUT_BASE inputs...")   # 17 Dec 2026: "--help" was taken as the output name and wrote --help.md
    out = a[0]; items, inputs = [], {}
    k = 1
    while k < len(a):
        flag, val = a[k], a[k + 1]; k += 2
        if flag == '--final': items += from_final(val); inputs['file check'] = pathlib.Path(val).name
        elif flag == '--listen': items += from_listen(val); inputs.setdefault('listen-back', []); inputs['listen-back'].append(pathlib.Path(val.split('@')[0]).name)
        elif flag == '--gemini': items += from_gemini(val); inputs['Gemini'] = pathlib.Path(val).name
        elif flag == '--title': inputs['_title'] = val
    title = inputs.pop('_title', pathlib.Path(out).name)
    print(write(out, merge(items), title, inputs))
