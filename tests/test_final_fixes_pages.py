#!/usr/bin/env python3
"""Page and card checks of the final fixes (15 Dec 2026): G1 pages, G9, G10, G12, G13. Structure only.
 G1  the template and the NVIDIA page say, under their gate-4 rounds box, who asks Albert and what his yes and no mean; the NVIDIA page says no review is launched again
 G9  no card or page tells a session to schedule its own wake-up (channel/ENGINE.md sections 7 and 9); PROTOCOL.md keeps it only as a proposal "not in force"
 G10 content/_template/README.md keeps the old re-render step 3 (copy hook_mix.wav) and carries the dated correction under it
 G12 every `approve.py record ... --words` shown on a page or card has --source; `state.py show` ends with a NEVER block of at most 4 lines
 G13 every question id a page names in `ask `id`` is in ops/asks.yaml (or is the one the lead adds from asks_from_G.yaml)
Run: python3 tests/test_final_fixes_pages.py"""
import json, pathlib, re, subprocess, sys
ROOT = pathlib.Path(__file__).resolve().parent.parent
fails = []
rd = lambda p: (ROOT / p).read_text()
for page in ('content/_template/status.md', 'content/2026-12-14-nvidia-jensen-huang/status.md'):
    t = rd(page)
    if not re.search(r'Dated line, 15 Dec 2026 ET \(final fixes\).*approve\.py ask.*His yes closes this box as it stands and no further round runs; his no allows one more round', t): fails.append(f'G1: {page} lacks the dated line (ask, yes closes, no allows one more round)')
if not re.search(r'no review is launched again, and the notes fix waits, until Albert has decided', rd('content/2026-12-14-nvidia-jensen-huang/status.md')): fails.append('G1: the NVIDIA page does not correct the "launch the fact and viewer reviews again" line')
for f in ('AGENTS.md', '.claude/agents/showrunner.md', '.claude/commands/engine.md', 'scripts/state.py'):
    if re.search(r'schedule your own (next )?wake-?up (with|for)', rd(f), re.I): fails.append(f'G9: {f} tells a session to schedule its own wake-up')
pr = rd('continuity/PROTOCOL.md')
if '(ours, 15 Dec 2026, awaiting Albert; not in force' not in pr or 'section 7' not in pr or 'section 9' not in pr: fails.append('G9: PROTOCOL.md does not mark the wake-up as a proposal not in force that points to ENGINE sections 7 and 9')
rm = rd('content/_template/README.md')
if 'Copy `voice/hook_mix.wav` over `/tmp/work/voice/hook.wav`' not in rm or 'Dated correction, 15 Dec 2026 ET (final fixes): no copying is needed' not in rm: fails.append('G10: README step 3: the old text is not restored with a dated correction under it')
def corrected(lines, n, what):
    """The old line n is kept as the old text when a dated correction right under it names `what`."""
    return any('Dated correction' in x and what in x for x in lines[n:n + 2])
for f in [p for p in ROOT.rglob('*') if p.suffix in ('.md', '.py') and p.is_file() and not any(x in p.parts for x in ('research', 'tests', '.git', 'learning', 'memory', 'handoff', 'node_modules'))]:
    lines = f.read_text(errors='ignore').splitlines()
    for n, ln in enumerate(lines, 1):
        if re.search(r'approve\.py record[^`\n]*--words', ln) and '--source' not in ln and not corrected(lines, n, '--source'):
            fails.append(f'G12: {f.relative_to(ROOT)}:{n}: `approve.py record ... --words` without --source: {ln.strip()[:90]}')
sh = subprocess.run([sys.executable, str(ROOT / 'scripts/state.py'), 'show'], capture_output=True, text=True, cwd=ROOT).stdout.splitlines()
if 'NEVER' not in sh: fails.append('G12: state.py show has no NEVER block')
else:
    i = sh.index('NEVER'); blk = []
    for l in sh[i + 1:]:
        if not l.startswith('- '): break
        blk.append(l)
    if not 1 <= len(blk) <= 4: fails.append(f'G12: the NEVER block has {len(blk)} lines (1 to 4 wanted)')
    lim = json.load(open(ROOT / 'ops/engine.json')).get('run_limit_usd', 3)      # Albert's per-run limit ($3 from 19 Dec 2026; it was $1)
    for need in ('upload', 'scripts/approve.py', f'${lim:g}', 'settings.json'):
        if not any(need in l for l in blk): fails.append(f'G12: the NEVER block does not mention {need}')
ids = set(re.findall(r'^- id: "([^"]+)"', rd('ops/asks.yaml'), re.M)); PENDING = set()       # the lead adds it from /tmp/setup_review/asks_from_G.yaml; remove it here then
for f in [ROOT / 'channel', ROOT / 'content/_template', *ROOT.glob('content/2026-*')]:
    for p in ([f] if f.is_file() else list(f.rglob('*.md'))):
        for n, ln in enumerate(p.read_text(errors='ignore').splitlines(), 1):
            lines = p.read_text(errors='ignore').splitlines()
            for i in re.findall(r'\bask(?:s)? `([a-z0-9-]+)`', ln):
                if i not in ids and i not in PENDING and not ('Dated correction' in ln or corrected(lines, n, i)): fails.append(f'G13: {p.relative_to(ROOT)}:{n} names the question id `{i}`, which is not in ops/asks.yaml')
if fails: print('final fixes pages test fails:\n  ' + '\n  '.join(fails)); sys.exit(1)
print('final fixes pages test: all good')
