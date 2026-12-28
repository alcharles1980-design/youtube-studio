"""R14 (Albert, 18 Dec 2026: "i also want the content to cover all the ways the businesses make money currently and future plans and options"; INBOX i122):
contract_check FAILs a new video whose outline has no filled row of each kind, and the viewer test's prompt still asks for them. Run: python3 tests/test_r14_outline.py"""
import pathlib, sys, tempfile
ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'pipeline/qa')); import contract_check as cc
TPL = (ROOT / 'content/_template/outline.md').read_text()
ROW = '| Kind |'
def run(text, name='2099-01-01-x'):
    with tempfile.TemporaryDirectory() as d:
        v = pathlib.Path(d) / name; v.mkdir(); out = []
        if text is not None: (v / 'outline.md').write_text(text)
        cc.check_r14(v, lambda l, m: out.append((l, m))); return out
def filled(skip='nothing'):
    out = []
    for l in TPL.splitlines():
        c = l.split('|')
        if len(c) == 7 and l.endswith('| | | | |') and skip not in l: l = f'|{c[1]}| a thing | $1B, Q3 2026 | c1 | ch. 2, spoken |'
        out.append(l)
    return '\n'.join(out)
if __name__ == '__main__':
    r = run(TPL); assert r[0][0] == 'FAIL' and all(k in r[0][1] for k in ('revenue lines', 'future plans', 'investments', 'partnerships')), r      # the unfilled template
    assert run(filled())[0][0] == 'PASS', run(filled())
    r = run(filled('Future plan')); assert r[0][0] == 'FAIL' and 'future plans' in r[0][1] and 'revenue' not in r[0][1], r
    assert run('# Outline\n')[0][0] == 'FAIL' and run(None)[0][0] == 'WARN'
    assert run(TPL, '2026-12-17-old') == [], 'a video from before the check is not judged'
    assert 'check_r14(v, add)' in (ROOT / 'pipeline/qa/contract_check.py').read_text().split('def main(')[1], 'contract_check main() runs it'
    p = (ROOT / 'pipeline/qa/value_review_prompt.md').read_text(); i = p.index('**R14 check'); assert 'future plans' in p[i:] and 'Viewer test: FIX FIRST' in p[i:], 'the viewer test asks for R14'
    print('r14 outline test: all good')
