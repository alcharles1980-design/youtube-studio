#!/usr/bin/env python3
"""Which CI job runs which test file (22 Dec 2026, docs/SHIPPING.md).
    python3 scripts/ci_shards.py plan   --shards 7              print the slices
    python3 scripts/ci_shards.py verify --shards 7 <folder>     the folder holds the shard-*.json each job wrote (the files it RAN):
                                                                exit 1 if a shard is missing, or a test file ran in none or in two
    python3 scripts/ci_shards.py refresh <CI log> [...]         store the measured seconds ("dur tests/x.py 1.2") in tests/ci_durations.json
tests/check_repo.py takes its slice from shard(). The durations only balance the slices; they never decide whether a file runs."""
import json, pathlib, re, subprocess, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
STORE = ROOT / 'tests/ci_durations.json'
ALONE = ('test_c9_clean_tree.py', 'test_cloud_states.py')       # the two that set the floor: each gets a job to itself
DEFAULT = 6.0                                                   # seconds assumed for a file never measured
# First weights, seconds, from the check's logs of 22 Dec 2026 (GitHub and local); tests/ci_durations.json overrides them.
SEED = {'test_c9_clean_tree.py': 200, 'test_cloud_states.py': 250, 'test_pre_albert.py': 145, 'test_check_tracked_only.py': 110,
        'test_fresh_clone.py': 60, 'test_cold_start_fixes.py': 55, 'test_review_1217_struct.py': 48, 'test_local_render_smoke.py': 42,
        'test_pipeline_round2.py': 38, 'test_review_gate4.py': 37, 'test_machinery_install.py': 36, 'test_review_flow.py': 31,
        'test_machinery_ship.py': 30, 'test_review_1217_loop.py': 22, 'test_ship_lock.py': 20, 'test_state_generated.py': 16,
        # fault injection (24 Dec 2026): estimates until a CI log is stored
        'test_fault_prepush_merge.py': 150, 'test_fault_prepush_merge_2.py': 150, 'test_fault_prepush_checks.py': 140, 'test_fault_prepush_pages.py': 100, 'test_fault_scripts.py': 90,
        'test_fault_precommit.py': 80, 'test_fault_prepush_sound.py': 60, 'test_fault_prepush_scan.py': 30}


def weights():
    w = dict(SEED)
    if STORE.exists(): w.update(json.loads(STORE.read_text()))
    return w


def plan(files, n, w=None):
    """-> n lists covering every file once: ALONE files each in their own list, the rest longest-first into the lightest of the others."""
    w = weights() if w is None else w
    files = sorted(set(files))
    alone = [f for f in ALONE if f in files]
    if n <= len(alone): raise ValueError(f'{n} shards are too few: {len(alone)} files run alone')
    bins = [[f] for f in alone] + [[] for _ in range(n - len(alone))]
    load = [0.0] * len(bins)
    for f in sorted((f for f in files if f not in alone), key=lambda f: (-w.get(f, DEFAULT), f)):
        i = min(range(len(alone), len(bins)), key=lambda i: (load[i], i))
        bins[i].append(f); load[i] += w.get(f, DEFAULT)
    return bins


def shard(files, spec, w=None):
    """spec "i/n" (i from 1) -> the files of slice i. Anything else raises: never a silent empty run."""
    m = re.fullmatch(r'(\d+)/(\d+)', spec or '')
    if not m or not 1 <= int(m.group(1)) <= int(m.group(2)): raise ValueError(f'bad shard {spec!r}: give i/n with 1 <= i <= n')
    return plan(files, int(m.group(2)), w)[int(m.group(1)) - 1]


def test_files(root=ROOT):
    """The files tests/check_repo.py runs: tests/test_*.py that git holds (tracked, or new and not ignored)."""
    out = subprocess.run(['git', 'ls-files', '--cached', '--others', '--exclude-standard', 'tests'], cwd=root, capture_output=True, text=True, check=True).stdout
    return sorted({p.split('/', 1)[1] for p in out.split('\n') if re.fullmatch(r'tests/test_[^/]*\.py', p) and (pathlib.Path(root) / p).exists()})


def verify(files, n, folder):
    """-> fault lines from what the n jobs say they ran."""
    faults, seen, shards = [], {}, set()
    for p in sorted(pathlib.Path(folder).glob('shard-*.json')):
        d = json.loads(p.read_text())
        if d['shard'] in shards: faults.append(f'shard {d["shard"]} reported twice')
        shards.add(d['shard'])
        for f in d['ran']: seen.setdefault(f, []).append(d['shard'])
    want = {f'{i}/{n}' for i in range(1, n + 1)}
    faults += [f'no report from shard {s}' for s in sorted(want - shards)]
    faults += [f'a report from a shard that is not in the plan: {s}' for s in sorted(shards - want)]
    faults += [f'tests/{f} ran in NO shard' for f in files if f not in seen]
    faults += [f'tests/{f} ran in {len(s)} shards: {", ".join(s)}' for f, s in sorted(seen.items()) if len(s) > 1]
    faults += [f'tests/{f} ran but is not a test file of this commit' for f in sorted(set(seen) - set(files))]
    if not files: faults.append('no test file found at all')
    return faults


def refresh(logs, store=STORE, files=None):
    got = {}
    for log in logs:
        for f, s in re.findall(r'\bdur tests/(test_\w+\.py) ([0-9]+(?:\.[0-9]+)?)', pathlib.Path(log).read_text(errors='replace')):
            got[f] = float(s)
    if not got: raise ValueError('no "dur tests/..." line in the logs given: nothing was written')
    old = json.loads(store.read_text()) if store.exists() else {}
    old.update(got)
    keep = set(test_files() if files is None else files)
    tmp = store.with_name(store.name + '.tmp')      # a run that is cut off never leaves half a file
    tmp.write_text(json.dumps({f: s for f, s in sorted(old.items()) if f in keep}, indent=1) + '\n'); tmp.replace(store)
    return len(got)


def main(argv):
    try:
        if argv[:1] == ['refresh'] and len(argv) > 1:
            print(f'{refresh(argv[1:])} durations written to {STORE.relative_to(ROOT)}'); return 0
        if len(argv) >= 3 and argv[1] == '--shards':
            n, files = int(argv[2]), test_files()
            if argv[0] == 'plan' and len(argv) == 3:
                w = weights()
                for i, b in enumerate(plan(files, n, w), 1): print(f'{i}/{n}: {len(b)} files, about {sum(w.get(f, DEFAULT) for f in b):.0f} s: {" ".join(b)}')
                return 0
            if argv[0] == 'verify' and len(argv) == 4:
                faults = verify(files, n, argv[3])
                print('\n'.join(faults) if faults else f'every one of {len(files)} test files ran in exactly one of {n} shards')
                return 1 if faults else 0
    except (ValueError, OSError, KeyError) as e:
        print(f'ci_shards: {e}', file=sys.stderr); return 1
    print(__doc__, file=sys.stderr); return 2


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
