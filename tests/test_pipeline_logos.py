"""Logos (integration join 7, 15 Dec 2026; channel/POLICY.md section E). Run: python3 tests/test_pipeline_logos.py
safety_check.py: a logo file listed in the video's visuals/logos/SOURCES.md is a NOTE (not a WARN); a logo file that is NOT listed is a WARN; a logo mentioned in the
visual notes with no listed file is a WARN, as before; and the four pages that said "no logos" flatly now point to POLICY section E."""
import json, pathlib, re, subprocess, sys, tempfile
ROOT = pathlib.Path(__file__).resolve().parent.parent
fails = []
def expect(c, m):
    if not c: fails.append(m)
def check(logos=(), listed=(), note='A line.'):
    with tempfile.TemporaryDirectory() as d:
        v = pathlib.Path(d) / '2026-01-01-case'; (v / 'visuals/logos').mkdir(parents=True)
        (v / 'script.md').write_text(f'# case\n\n## Hook\n[{note}] The company makes chips.\n\n## Sources\n- none\n')
        for f in logos: (v / 'visuals/logos' / f).write_text('<svg/>')
        if listed: (v / 'visuals/logos/SOURCES.md').write_text('# Logos\n\n' + '\n'.join(f'| {f} | TEST ONLY wordmark | a named source | 1 Jan 2026 | TEST ONLY not Albert |' for f in listed) + '\n')
        r = subprocess.run([sys.executable, str(ROOT / 'pipeline/qa/safety_check.py'), str(v), '--json'], capture_output=True, text=True, timeout=120)
        return [(l, m) for l, m in json.loads(r.stdout)['lines'] if 'logo' in m.lower()]
got = check(logos=['co_wordmark.svg'], listed=['co_wordmark.svg'])
expect(got and all(l == 'NOTE' for l, m in got) and 'POLICY section E' in got[0][1], f'a listed logo file was not a NOTE: {got}')
got = check(logos=['co_wordmark.svg', 'other.svg'], listed=['co_wordmark.svg'])
expect(any(l == 'NOTE' and 'co_wordmark' in m for l, m in got) and any(l == 'WARN' and 'other.svg' in m for l, m in got), f'an unlisted logo file next to a listed one was not a WARN: {got}')
got = check(logos=['stray.png'])
expect(any(l == 'WARN' and 'stray.png' in m for l, m in got), f'a logo file with no SOURCES.md was not a WARN: {got}')
got = check(note='the NVIDIA logo fills the screen')
expect(any(l == 'WARN' for l, m in got), f'a logo in the notes with no listed file stopped being a WARN: {got}')
got = check(logos=['co_wordmark.svg'], listed=['co_wordmark.svg'], note='the company logo fills the screen')
expect(got and not any(l == 'WARN' for l, m in got), f'a logo in the notes with a listed file is still a WARN: {got}')
for f in ('pipeline/qa/compliance_review_prompt.md', '.claude/agents/art-director.md', '.claude/agents/compliance-officer.md', 'pipeline/qa/safety_check.py'):
    t = (ROOT / f).read_text()
    expect('POLICY' in t and re.search(r'section E', t), f'{f} does not point to POLICY section E')
print('\n'.join(fails) if fails else 'logo tests: all good'); sys.exit(1 if fails else 0)
