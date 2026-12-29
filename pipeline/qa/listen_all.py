#!/usr/bin/env python3
"""Every sound check of a finished directed narration, as one list (29 Dec 2026: on SpaceX v6 the listen-back took 90 minutes on the 2-core workstation).
The cloud job (pipeline/cloud_checks.py listen content/<folder>) runs exactly this list and brings the reports to audits/.

  listen_body / listen_close            voice/body.wav, voice/body_sentences.json        (contract_check --stage render, LISTEN-BODY)
  listen_hook / listen_hook_close       voice/hook_mix.wav, voice/hook_sentences.json
  scrap_check                           voice/narration.wav, voice/sentences.json        (rule V18)
  quotes_joins                          voice/narration.wav, sentences.json, v<N>_direction.json
  monotony                              voice/body.wav, voice/body_sentences.json        (MONOTONY)

The sound is the newest version media.json records, by sha256, and every report names that sha256. A check that did not run is NOT RUN: it has no report and it never passes.
usage: python3 pipeline/qa/listen_all.py plan content/<folder> OUT [YYYY-MM-DD]     prints the list and each command (runs nothing)"""
import hashlib, json, pathlib, re, sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'pipeline/imagery'))
sys.path.insert(0, str(ROOT / 'scripts'))
import clock, media_sync

# name -> (sound, sentences, report name after the date; {v} = the narration's version); longest first
CHECKS = dict(
    quotes_joins=('narration.wav', 'sentences.json', '{v}_quotes_joins.md'),
    listen_close=('body.wav', 'body_sentences.json', 'listen_close.md'),
    listen_body=('body.wav', 'body_sentences.json', 'listen_body.md'),
    scrap_check=('narration.wav', 'sentences.json', '{v}_scrap_check.md'),
    monotony=('body.wav', 'body_sentences.json', 'monotony_body.md'),
    listen_hook=('hook_mix.wav', 'hook_sentences.json', 'listen_hook.md'),
    listen_hook_close=('hook_mix.wav', 'hook_sentences.json', 'listen_hook_close.md'),
)
NAMES = list(CHECKS)


def recorded(video, sound):
    """-> (media.json key, sha256, version 'v6' or '') of the newest recorded cut of this sound, or (None, None, '')"""
    try: files = json.loads((pathlib.Path(video) / 'media.json').read_text()).get('files') or {}
    except (OSError, ValueError): return None, None, ''
    key = media_sync.newest_voice(files, sound)
    want = files.get(key, {}).get('sha256') if isinstance(files.get(key), dict) else None
    g = re.match(r'voice/(v\d+)/', key)
    return (key, want, g[1] if g else '') if want else (None, None, '')


def command(name, video, sound, rows, report, version):
    v = f'{video}/voice'
    if name.startswith('listen_'): return ['python3', 'pipeline/qa/listen_check.py', f'{v}/{sound}', f'{v}/{rows}', report] + (['--close'] if name.endswith('close') else [])
    if name == 'scrap_check': return ['python3', 'pipeline/voice/scrap_check.py', f'{v}/{sound}', f'{v}/{rows}', '--out', report]
    if name == 'monotony': return ['python3', 'pipeline/qa/monotony_gate.py', f'{v}/{sound}', f'{v}/{rows}', '--out', report]
    return ['python3', 'pipeline/qa/quote_join_check.py', f'{v}/{sound}', f'{v}/{rows}', f'{v}/{version}_direction.json', '--out', report]


def plan(video, out, date=None):
    """-> one dict a check: name, sound, sha, report, cmd, why_not (set: the check cannot run; it reads NOT RUN)"""
    video = pathlib.Path(video); date = date or clock.today().isoformat(); todo = []
    for name, (sound, rows, rep) in CHECKS.items():
        key, sha, version = recorded(video, sound)
        report = f"{out}/{date}_{rep.format(v=version or 'v1')}"
        why = None
        if not sha: why = f'media.json records no sha256 for voice/{sound}'
        elif not (video / 'voice' / rows).is_file(): why = f'voice/{rows} is not there'
        elif name == 'quotes_joins' and not (video / 'voice' / f'{version}_direction.json').is_file(): why = f'voice/{version or "v?"}_direction.json is not there, so the quotes are not known'
        todo.append(dict(name=name, sound=sound, key=key, sha=sha, report=report, why_not=why, cmd=command(name, video.as_posix(), sound, rows, report, version)))
    return todo


def judge(c, rc, heard_sha=None):
    """one finished command -> (DONE | FOUND | NOT RUN, why). heard_sha: the sha256 of the file on the disk the check read.
    DONE/FOUND need the report to name the recorded sound. FOUND (a red) is scrap_check's own verdict only: a crash is never one."""
    if heard_sha != c['sha']: return 'NOT RUN', f"voice/{c['sound']} on the disk is not the recorded sound"
    if rc is None: return 'NOT RUN', 'stopped before it ended'
    p = pathlib.Path(c['report']); text = p.read_text() if p.is_file() else ''
    ok_codes = (0, 1) if c['name'] in ('scrap_check', 'monotony') else (0,)      # monotony 1 = flat: a WARN in the voice stage, the check ran
    if rc not in ok_codes: return 'NOT RUN', f'the program ended with exit {rc}'
    if not text: return 'NOT RUN', 'no report was written'
    if c['sha'] not in text: return 'NOT RUN', 'the report does not name the sha256 of the sound'
    if c['name'] == 'scrap_check' and rc == 1:
        if not text.startswith('SCRAP CHECK: FAIL'): return 'NOT RUN', 'the program ended with exit 1 and no verdict'
        return 'FOUND', text.split('\n')[0]
    return 'DONE', result_of(c['name'], text)


def result_of(name, text):
    """the check's own result in one line, for the summary (listen_review1:L2): FLAT or VARIED, how many are under 1.00 or flagged"""
    lines = [l.strip() for l in text.split('\n') if l.strip()]
    if name == 'monotony': pick = [l for l in lines if l.startswith('Result:')]
    elif name == 'quotes_joins': pick = [l.lstrip('# ') for l in lines if l.startswith('## ')]
    else: pick = lines[:1]
    return ('; '.join(pick) or 'no result line in the report: read it').lstrip('# ')[:200]


if __name__ == '__main__':
    a = sys.argv[1:]
    if len(a) not in (3, 4) or a[0] != 'plan': sys.exit(__doc__)
    for c in plan(*a[1:]): print(c['name'], 'NOT RUN: ' + c['why_not'] if c['why_not'] else ' '.join(c['cmd']))
