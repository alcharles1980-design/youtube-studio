#!/usr/bin/env python3
"""Fingerprints of the skills we copied from outside (docs/SKILLS_REFERENCE.md): a change nobody wrote down shows at once.

  python3 scripts/skills_lock.py check                     exit 1 when a copied skill differs from its fingerprint, or is not listed
  python3 scripts/skills_lock.py write <skill> "<why>"     after a reviewed change: store the new fingerprint with the reason

The list is .claude/skills/outside.lock.json: source, commit, licence, fingerprint, and the reason of the last change. The fingerprint is the `computedHash` that vercel-labs/skills publishes
(README, "Lock File Content Hash"), so the same number comes out of any tool that follows it. LEARNINGS.md is left out: it is our own diary and grows every week."""
import hashlib, json, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'scripts'))
SKILLS, LOCK = ROOT / '.claude/skills', ROOT / '.claude/skills/outside.lock.json'
OURS = ('LEARNINGS.md',)


def fingerprint(folder, skip=()):
    h = hashlib.sha256(); files = {}
    for p in pathlib.Path(folder).rglob('*'):
        rel = p.relative_to(folder).as_posix()
        if p.is_file() and not p.is_symlink() and p.name != 'metadata.json' and rel not in skip and not {'.git', '__pycache__', '__pypackages__'} & set(rel.split('/')): files[rel.encode()] = p
    for rel in sorted(files):
        b = files[rel].read_bytes(); b = b if b'\0' in b else b.replace(b'\r\n', b'\n'); h.update(rel + b'\0' + str(len(b)).encode() + b'\0' + b)
    return h.hexdigest()


def check():
    lock = json.loads(LOCK.read_text())['skills']; bad = []
    for name, r in lock.items():
        d = SKILLS / name
        if not (d / 'SKILL.md').is_file(): bad.append(f'{name}: listed, but the skill is gone'); continue
        if fingerprint(d, OURS) != r['computedHash']: bad.append(f'{name}: changed since {r["date"]}. Look at the change (git log -p .claude/skills/{name}), then: python3 scripts/skills_lock.py write {name} "<why>"')
    for f in SKILLS.glob('*/SKILL.md'):
        if f.parent.name not in lock and 'upstream' in next((l for l in (SKILLS / 'INDEX.md').read_text().splitlines() if l.startswith(f'| {f.parent.name} |')), ''): bad.append(f'{f.parent.name}: copied from outside (INDEX.md), but not listed')
    return bad


def main(a):
    if a[:1] == ['check']:
        bad = check()
        for b in bad: print('FAIL ' + b)
        print('skills lock: ' + ('FAIL' if bad else 'PASS')); return 1 if bad else 0
    if a[:1] == ['write'] and len(a) == 3 and len(a[2].split()) >= 4:
        import clock
        j = json.loads(LOCK.read_text())
        if a[1] not in j['skills']: print(f'{a[1]} is not listed: add its source, commit and licence to {LOCK.relative_to(ROOT)} first', file=sys.stderr); return 2
        j['skills'][a[1]].update(computedHash=fingerprint(SKILLS / a[1], OURS), date=clock.today().isoformat(), why=a[2]); LOCK.write_text(json.dumps(j, indent=1) + '\n'); print(f'{a[1]}: stored'); return 0
    print(__doc__); return 2


if __name__ == '__main__': sys.exit(main(sys.argv[1:]))
