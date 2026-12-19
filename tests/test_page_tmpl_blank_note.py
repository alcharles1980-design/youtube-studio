"""A blank note (empty or whitespace) clears the earlier note and draws nothing (page_tmpl.html; 19 Dec 2026, pictures review round 7 finding 2)."""
import re, sys, json, pathlib, subprocess, shutil
TMPL = pathlib.Path(__file__).resolve().parent.parent / 'pipeline/render/engine/page_tmpl.html'

def note_html(texts):
    """Run the template's own note statement in node. texts = notes set in order (the last replaces the earlier ones)."""
    src = TMPL.read_text()
    m = re.search(r"if\(st\.note[^\n]*?</div>`;", src)
    assert m, 'note statement not found in page_tmpl.html'
    js = ("let h='';const st={};for(const t of %s){st.note=[{t:t,big:false},0]}%s;process.stdout.write(h)"
          % (json.dumps(texts), m.group(0)))
    return subprocess.run(['node', '-e', js], capture_output=True, text=True, check=True).stdout

def test_blank_note_draws_nothing():
    for blank in (' ', '', '   '):
        assert 'class="note"' not in note_html([blank]), repr(blank)

def test_blank_note_clears_earlier_note():
    assert 'class="note"' not in note_html(['Earlier note', ' '])

def test_real_note_still_drawn():
    out = note_html(['A real note'])
    assert 'class="note"' in out and 'A real note' in out

if __name__ == '__main__':
    if not shutil.which('node'): print('node missing'); sys.exit(1)
    fails = []
    for name, fn in sorted(globals().items()):
        if name.startswith('test_') and callable(fn):
            try: fn()
            except AssertionError as e: fails.append(f'{name}: {e or "assertion failed"}')
    print('\n'.join(fails) if fails else 'blank note test: all good'); sys.exit(1 if fails else 0)
