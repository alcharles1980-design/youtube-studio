"""versions.spoken_text() must equal what pipeline/voice/prep_lines.py writes to voice/lines.json (pre-merge review #4, 15 Dec 2026): the Spoken sha is
only honest if the stamp sees exactly the words that are voiced, [brackets] inside the narration included. Run: python3 tests/test_spoken_text.py
Checks every content/*/script.md that has a voice/lines.json (both scripts at the time of writing), and a throw-away script with a [...] inside the words."""
import json, pathlib, subprocess, sys, tempfile
ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'pipeline/qa')); import versions
fails, checked = [], 0
def prep(script):
    with tempfile.TemporaryDirectory() as d:
        out = pathlib.Path(d) / 'lines.json'
        r = subprocess.run([sys.executable, str(ROOT / 'pipeline/voice/prep_lines.py'), str(script), str(out)], capture_output=True, text=True, timeout=300)
        return json.loads(out.read_text()) if r.returncode == 0 and out.exists() else None
def same(script):
    rows = prep(script)
    if rows is None: return 'prep_lines crashed'
    voiced = ' '.join(' '.join(r['text'] for r in rows).split())
    return None if voiced == versions.spoken_text(script) else f'spoken_text differs from prep_lines text:\n  {versions.spoken_text(script)[:160]}\n  {voiced[:160]}'
for s in sorted((ROOT / 'content').glob('20*/script.md')):
    if (s.parent / 'voice/lines.json').exists():
        checked += 1; msg = same(s)
        if msg: fails.append(f'{s.parent.name}: {msg}')
with tempfile.TemporaryDirectory() as d:
    f = pathlib.Path(d) / 'script.md'
    f.write_text('# T\n\nintro [not spoken]\n\n## Hook\n[a drawn box] It held 176 billion dollars [sic] in 2025. Then it fell.\n\n## Chapter 1\n[note] Second [aside] paragraph.\n\n## Sources\n- [x] a\n')
    msg = same(f); checked += 1
    if msg: fails.append(f'throw-away script with [..] in the words: {msg}')
    if '[sic]' not in versions.spoken_text(f): fails.append('a [..] inside the spoken words was dropped from spoken_text')
    # i149 / i156: a picture note with no words after it has no sentence, so its paragraph breaks the film's builder: refused where the lines are made
    for text, want in (('## Hook\n[a box] It rose.\n[only a picture]\n\n## Chapter 1\n[b] It fell.\n', 1), ('## Hook\n[a box] It rose.\n\n## Sources\n[x]\n', 0)):
        f.write_text(text); r = subprocess.run([sys.executable, str(ROOT / 'pipeline/voice/prep_lines.py'), str(f), str(f) + '.json'], capture_output=True, text=True, timeout=120)
        if r.returncode != want or (want and ('line 3' not in r.stderr or 'no spoken words' not in r.stderr)): fails.append(f'prep_lines on {text[:50]!r}: exit {r.returncode}, wanted {want}: {r.stderr[-200:]}')
print('\n'.join(fails) if fails else f'spoken_text test: all good ({checked} scripts)'); sys.exit(1 if fails else 0)
