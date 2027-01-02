"""Albert, 1 Jan 2027: "don't add sounds for now". Every live page that names the effects tool (sfx.py) also says so (outside-tools reviews 1 and 2 each found pages
that still asked for effects). When he allows sounds again, take the line out of channel/RULES.md R13: this test then asks for nothing."""
import pathlib, subprocess, sys
ROOT = pathlib.Path(__file__).resolve().parent.parent
STOP = 'no sound effects for now'
LIVE = ('channel/*.md', '.claude/agents/*.md', '.claude/skills/**/*.md', 'content/_template/**/*.md', 'pipeline/**/*.md')
DESCRIBES = {'pipeline/qa/README.md', 'pipeline/qa/compliance_review_prompt.md', 'channel/RIGHTS.md'}      # say what the tool is or whose the sounds are; no step


def missing(root):
    if STOP not in (root / 'channel/RULES.md').read_text().lower(): return []
    pages = sorted({p for g in LIVE for p in root.glob(g)})
    return [str(p.relative_to(root)) for p in pages if str(p.relative_to(root)) not in DESCRIBES and 'archive' not in p.parts
            and ('sfx.py' in (t := p.read_text(errors='ignore')) or 'hook_sfx' in t) and STOP not in t.lower()]


if __name__ == '__main__':
    import tempfile
    with tempfile.TemporaryDirectory() as d:
        r = pathlib.Path(d); (r / 'channel').mkdir(); (r / 'channel/RULES.md').write_text('No sound effects for now\n'); (r / 'channel/A.md').write_text('run sfx.py\n')
        assert missing(r) == ['channel/A.md'], missing(r)
        (r / 'channel/RULES.md').write_text('sounds are back\n'); assert missing(r) == []
    bad = missing(ROOT)
    print('\n'.join(f'FAIL: {b} names the effects tool without "{STOP}"' for b in bad) or 'no sounds for now: every live page that names the effects tool says so')
    sys.exit(bool(bad))
