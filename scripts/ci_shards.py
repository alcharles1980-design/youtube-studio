#!/usr/bin/env python3
"""Which CI job runs which test file (22 Dec 2026, docs/SHIPPING.md).
    python3 scripts/ci_shards.py plan   --shards 7              print the slices
    python3 scripts/ci_shards.py verify --shards 7 <folder>     the folder holds the shard-*.json each job wrote (the files it RAN):
                                                                exit 1 if a shard is missing, or a test file (or one of its parts) ran in none or in two;
                                                                a "::warning::" line names every stored duration that is off by more than 2x
    python3 scripts/ci_shards.py refresh <CI log> [...]         store the measured seconds ("dur tests/x.py 1.2") in tests/ci_durations.json
tests/check_repo.py takes its slice from shard(). The durations only balance the slices; they never decide whether a file runs.
PARTS: a file that declares `CI_PARTS = n` at module level (tests/ci_part.py) is planned as n units "test_x.py#1of3" (no "/": pipeline/cloud_checks.py takes a report name as a file name), in different shards where
there are enough. Each part reports how many of its cases it ran; verify wants parts 1 to n once each and the case counts adding up to the total."""
import json, pathlib, re, subprocess, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
STORE = ROOT / 'tests/ci_durations.json'
ALONE = ('test_c9_clean_tree.py', 'test_cloud_states.py')       # the two that set the floor: each gets a job to itself while it is one unit
DEFAULT = 6.0                                                   # seconds assumed for a file never measured
LOUD = 30.0                                                     # a stored figure is only reported as stale when the measured time is over this
KEY = re.compile(r'(test_[^#@]*\.py)(?:#(\d+)of(\d+)(?:@(\d+):(\d+))?)?')      # a unit: file, part i of n; in a shard report also "@ran:total" cases


def weights():
    return json.loads(STORE.read_text()) if STORE.exists() else {}


def file_of(unit):
    return unit.split('#')[0].split('@')[0]


def parts_of(f, root=ROOT):
    """The number of parts the file declares (`CI_PARTS = n` on a line of its own), else 1."""
    p = pathlib.Path(root) / 'tests' / f
    m = re.search(r'(?m)^CI_PARTS = (\d+)\s*(?:#.*)?$', p.read_text(errors='replace')) if p.is_file() else None
    return max(1, int(m.group(1))) if m else 1


def units(files, root=ROOT):
    out = []
    for f in sorted(set(files)):
        n = parts_of(f, root)
        out += [f] if n == 1 else [f'{f}#{i}of{n}' for i in range(1, n + 1)]
    return out


def seconds(unit, w):
    """The weight of a unit: its own stored time, else its share of the file's."""
    unit = unit.split('@')[0]
    if unit in w: return w[unit]
    f = file_of(unit)
    return w[f] / int(unit.rsplit('of', 1)[1]) if unit != f and f in w else w.get(f, DEFAULT)


def plan(files, n, w=None, root=ROOT):
    """-> n lists covering every unit once: an unsplit ALONE file in its own list, the rest longest-first into the lightest of the others
    that does not yet hold another part of the same file."""
    w = weights() if w is None else w
    todo = units(files, root)
    alone = [f for f in ALONE if f in todo]
    named = [f for f in ALONE if f in files]      # split or not: cloud_checks counts on this many shards at least
    if n <= len(named): raise ValueError(f'{n} shards are too few: {len(named)} files run alone or in parts')
    bins = [[f] for f in alone] + [[] for _ in range(n - len(alone))]
    load = [0.0] * len(bins)
    for u in sorted((u for u in todo if u not in alone), key=lambda u: (-seconds(u, w), u)):
        i = min(range(len(alone), len(bins)), key=lambda i: (file_of(u) in map(file_of, bins[i]), load[i], i))
        bins[i].append(u); load[i] += seconds(u, w)
    return bins


def shard(files, spec, w=None, root=ROOT):
    """spec "i/n" (i from 1) -> the units of slice i. Anything else raises: never a silent empty run."""
    m = re.fullmatch(r'(\d+)/(\d+)', spec or '')
    if not m or not 1 <= int(m.group(1)) <= int(m.group(2)): raise ValueError(f'bad shard {spec!r}: give i/n with 1 <= i <= n')
    return plan(files, int(m.group(2)), w, root)[int(m.group(1)) - 1]


def test_files(root=ROOT):
    """The files tests/check_repo.py runs: tests/test_*.py that git holds (tracked, or new and not ignored)."""
    out = subprocess.run(['git', 'ls-files', '--cached', '--others', '--exclude-standard', 'tests'], cwd=root, capture_output=True, text=True, check=True).stdout
    return sorted({p.split('/', 1)[1] for p in out.split('\n') if re.fullmatch(r'tests/test_[^/]*\.py', p) and (pathlib.Path(root) / p).exists()})


def reports(folder):
    return [json.loads(p.read_text()) for p in sorted(pathlib.Path(folder).glob('shard-*.json'))]


def verify(files, n, folder):
    """-> fault lines from what the n jobs say they ran."""
    faults, seen, shards = [], {}, set()
    for d in reports(folder):
        if d['shard'] in shards: faults.append(f'shard {d["shard"]} reported twice')
        shards.add(d['shard'])
        for u in d['ran']:
            m = KEY.fullmatch(u)
            if not m: faults.append(f'a report names something that is no test file or part: {u!r}'); continue
            seen.setdefault(m.group(1), []).append((d['shard'], *m.groups()[1:]))
    want = {f'{i}/{n}' for i in range(1, n + 1)}
    faults += [f'no report from shard {s}' for s in sorted(want - shards)]
    faults += [f'a report from a shard that is not in the plan: {s}' for s in sorted(shards - want)]
    faults += [f'tests/{f} ran in NO shard' for f in files if f not in seen]
    for f, got in sorted(seen.items()):
        whole = [s for s, i, *_ in got if i is None]
        parts = [g for g in got if g[1] is not None]
        if len(whole) > 1 or (whole and parts): faults.append(f'tests/{f} ran in {len(got)} shards: {", ".join(g[0] for g in got)}'); continue
        if not parts: continue
        if len({g[2] for g in parts}) != 1: faults.append(f'tests/{f}: the shards split it into different numbers of parts'); continue
        total = int(parts[0][2])
        for i in range(1, total + 1):
            where = [g[0] for g in parts if int(g[1]) == i]
            if not where: faults.append(f'tests/{f} part {i}/{total} ran in NO shard')
            elif len(where) > 1: faults.append(f'tests/{f} part {i}/{total} ran in {len(where)} shards: {", ".join(where)}')
        faults += [f'tests/{f} has a part {g[1]}/{total} that does not exist' for g in parts if not 1 <= int(g[1]) <= total]
        if any(g[3] is None for g in parts): faults.append(f'tests/{f}: a part did not say how many cases it ran'); continue
        if len({g[4] for g in parts}) != 1: faults.append(f'tests/{f}: the parts count different numbers of cases: {sorted({g[4] for g in parts})}')
        elif sum(int(g[3]) for g in parts) != int(parts[0][4]) and len(parts) == total:
            faults.append(f'tests/{f}: the parts ran {sum(int(g[3]) for g in parts)} cases of {parts[0][4]}')
        faults += [f'tests/{f} part {g[1]}/{total} ran no case' for g in parts if int(g[3]) == 0]
    faults += [f'tests/{f} ran but is not a test file of this commit' for f in sorted(set(seen) - set(files))]
    if not files: faults.append('no test file found at all')
    return faults


def stale(folder, w=None):
    """-> one line for each unit whose stored duration is off by more than 2x from what the jobs just measured. Never a fault: a time never fails the check."""
    w = weights() if w is None else w
    out = []
    for d in reports(folder):
        for u, s in d['ran'].items():
            u = u.split('@')[0]; f = file_of(u)
            have = seconds(u, w) if u in w or f in w else None
            if s > LOUD and (have is None or s > 2 * have or have > 2 * s):
                out.append(f'stale duration: tests/{u} took {s:.0f} s, stored: {"nothing" if have is None else format(have, ".0f") + " s"}')
    if out: out.append('refresh: save the logs of this run and run  python3 scripts/ci_shards.py refresh <logs>, then commit tests/ci_durations.json')
    return sorted(out[:-1]) + out[-1:]


def refresh(logs, store=STORE, files=None):
    got = {}
    for log in logs:
        for u, s in re.findall(r'\bdur tests/(test_\w+\.py(?:#\d+of\d+)?) ([0-9]+(?:\.[0-9]+)?)', pathlib.Path(log).read_text(errors='replace')):
            got[u] = float(s)
    if not got: raise ValueError('no "dur tests/..." line in the logs given: nothing was written')
    old = json.loads(store.read_text()) if store.exists() else {}
    redone = {file_of(u) for u in got}      # a file measured now replaces all of its older figures (whole or parts)
    old = {u: s for u, s in old.items() if file_of(u) not in redone}
    old.update(got)
    keep = set(test_files() if files is None else files)
    tmp = store.with_name(store.name + '.tmp')      # a run that is cut off never leaves half a file
    tmp.write_text(json.dumps({u: s for u, s in sorted(old.items()) if file_of(u) in keep}, indent=1) + '\n'); tmp.replace(store)
    return len(got)


def main(argv):
    try:
        if argv[:1] == ['refresh'] and len(argv) > 1:
            print(f'{refresh(argv[1:])} durations written to {STORE.relative_to(ROOT)}'); return 0
        if len(argv) >= 3 and argv[1] == '--shards':
            n, files = int(argv[2]), test_files()
            if argv[0] == 'plan' and len(argv) == 3:
                w = weights()
                for i, b in enumerate(plan(files, n, w), 1): print(f'{i}/{n}: {len(b)} files or parts, about {sum(seconds(u, w) for u in b):.0f} s: {" ".join(b)}')
                return 0
            if argv[0] == 'verify' and len(argv) == 4:
                faults = verify(files, n, argv[3])
                print('\n'.join(faults) if faults else f'every one of {len(files)} test files ran in exactly one of {n} shards')
                for line in stale(argv[3]): print(f'::warning::{line}')      # an annotation on the GitHub run; a time never turns it red
                return 1 if faults else 0
    except (ValueError, OSError, KeyError) as e:
        print(f'ci_shards: {e}', file=sys.stderr); return 1
    print(__doc__, file=sys.stderr); return 2


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
