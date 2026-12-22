#!/usr/bin/env python3
"""No claim without evidence (docs/QUALITY_SYSTEM.md Q13; PILOT_LESSONS 217, 21 Dec 2026). A line in a status file or status template that says work is running or part done must carry
`evidence: <source> @ <time> = <value>`, the form scripts/status_now.py prints: paste its line. Lines that were there before the rule are frozen in tests/evidence_baseline.txt.

  python3 scripts/evidence_lint.py [FILE ...]     exit 1 on a claim without evidence (no FILE: every status file)"""
import fnmatch, hashlib, pathlib, re, subprocess, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
SCOPE = ['content/*/status.md', 'content/*/handoff/*.md', 'content/BOARD.md', 'content/_template/*.md', 'sessions/active/*.md', 'projects/*.md', 'ops/*.md']
CLAIM = re.compile(r"\b(is|are|still|now|currently)\s+(running|rendering|filming|uploading|generating|encoding|building)\b|\bin progress\b|\b\d{1,3}\s?%\s+(done|complete|finished|through)\b|"
                   r"\b\d+\s*(of|/)\s*\d+\s+(chunks?|parts?|jobs?|pictures?|stills?)\s+(done|filmed|finished|complete)\b|\bETA\b|\balmost (done|finished)\b", re.I)
EVIDENCE = re.compile(r'evidence:\s*\S.*? @ \S.*? = \S')
BASELINE = 'tests/evidence_baseline.txt'


def key(rel, line): return f'{rel}\t{hashlib.sha1(line.strip().encode()).hexdigest()[:16]}'


def files():
    r = subprocess.run(['git', 'ls-files', '--cached', '--others', '--exclude-standard'], cwd=ROOT, capture_output=True, text=True)
    if r.returncode: sys.exit('evidence_lint: REFUSED: git ls-files failed, so nothing can be said to be clean')
    return [f for f in r.stdout.splitlines() if any(fnmatch.fnmatch(f, g) for g in SCOPE) and (ROOT / f).is_file()]


def claims(rel):
    """-> [(line number, line)] claims in the file that carry no evidence. Headings are titles, not claims."""
    return [(n, l) for n, l in enumerate((ROOT / rel).read_text(errors='replace').splitlines(), 1) if not l.lstrip().startswith('#') and CLAIM.search(l) and not EVIDENCE.search(l)]


def check(rels):
    base = set((ROOT / BASELINE).read_text().splitlines()) if (ROOT / BASELINE).is_file() else set()
    return [f'{rel}:{n}: a progress claim with no evidence: "{l.strip()[:90]}"' for rel in rels for n, l in claims(rel) if key(rel, l) not in base]


if __name__ == '__main__':
    bad = check(sys.argv[1:] or files())
    print('\n'.join(bad) + '\nPaste the line from python3 scripts/status_now.py (it ends "evidence: <source> @ <time> = <value>"), or drop the claim.' if bad else 'evidence lint: ok')
    sys.exit(1 if bad else 0)
