"""Reads `python3 scripts/engine.py check --json` and says whether the repo check passes (contract C1, 15 Dec 2026).

The engine prints ONE JSON object and its process exit code equals the object's "exit_code":
  {"exit_code": 0|1|3, "stop": <int>, "warn": <int>,
   "items": [{"level": "STOP"|"WARN", "code": "<kebab-code>", "video": "<folder or ''>", "box": "<first 80 characters or ''>",
              "message": "<plain words>", "listed": true|false, "ask": "<id in ops/asks.yaml or ''>"}]}
Exit 0: no STOP.  3: every STOP is listed (an open ask in ops/asks.yaml names that video and covers that box).  1: a STOP that is not listed.
2: the engine itself failed (the reason is on stderr).  The repo check PASSES on 0 and 3 and FAILS on 1 and 2.
Nothing here reads a message's wording, falls back to text lines, or calls `engine.py next --json`. Anything that is not this JSON is a
failure with the plain reason: a check that cannot read the engine must never pass."""
import json

FIELDS = {'level': str, 'code': str, 'video': str, 'box': str, 'message': str, 'listed': bool, 'ask': str}


def faults(returncode, stdout, stderr=''):
    """-> list of fault lines for the repo check (empty = pass)."""
    tail = (stderr or '').strip()[-400:]
    if returncode == 2:
        return [f'scripts/engine.py check --json: the engine itself failed (exit 2): {tail or "no reason on stderr"}']
    try:
        data = json.loads(stdout)
    except (ValueError, TypeError):
        return [f'scripts/engine.py check --json printed something that is not the JSON of the contract (exit {returncode}): {(stdout or tail)[-300:]!r}']
    if not isinstance(data, dict) or not isinstance(data.get('items'), list) or not all(isinstance(data.get(k), int) and not isinstance(data.get(k), bool) for k in ('exit_code', 'stop', 'warn')):
        return ['scripts/engine.py check --json: the JSON lacks exit_code / stop / warn / items']
    bad = []
    for n, it in enumerate(data['items']):
        if not isinstance(it, dict):
            bad.append(f'item {n} is not an object'); continue
        for k, typ in FIELDS.items():
            if not isinstance(it.get(k), typ): bad.append(f'item {n} has no {typ.__name__} field "{k}"')
        if it.get('level') not in ('STOP', 'WARN'): bad.append(f'item {n} has level {it.get("level")!r}')
    if bad:
        return ['scripts/engine.py check --json breaks the contract: ' + '; '.join(bad[:5])]
    if data['exit_code'] != returncode:
        return [f'scripts/engine.py check --json: the process exited {returncode} but the JSON says exit_code {data["exit_code"]}']
    stops = [it for it in data['items'] if it['level'] == 'STOP']
    unlisted = [it for it in stops if not it['listed']]
    if returncode not in (0, 1, 3):
        return [f'scripts/engine.py check --json exited {returncode}, which the contract does not have (0, 1, 2 or 3)']
    if data['stop'] != len(stops): return [f'scripts/engine.py check --json: "stop" says {data["stop"]} but {len(stops)} STOP items are listed']
    if returncode == 0 and stops: return ['scripts/engine.py check --json: exit 0 but the JSON lists STOP items']
    if returncode == 3 and (unlisted or not stops): return ['scripts/engine.py check --json: exit 3 means every STOP is listed, but the JSON disagrees']
    if returncode == 1:
        out = [f'engine STOP that nobody is waiting on: [{it["code"]}] {it["video"] or "(no video)"}: {it["message"][:200]}' for it in unlisted]
        return (out or ['scripts/engine.py check --json exited 1 but lists no unlisted STOP']) + ['  (see: python3 scripts/engine.py check)']
    return []
