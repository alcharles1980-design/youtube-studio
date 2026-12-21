"""scripts/review.py reads_path: tool code in pipeline/qa/ voids only the reviews that run tools; prompts, headings and channel/ void every kind
(19 Dec 2026: a SpaceX viewer test, which runs no tool, was rejected because pipeline/qa/stills_prep.py changed beside it).
Run: python3 tests/test_review_reads_tools.py"""
import pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'scripts'))
import review
fails = []
def expect(c, m):
    if not c: fails.append(m)
folder = ROOT / 'content/_template'
for kind, k in review.KINDS.items():
    expect(review.reads_path(folder, kind, 'channel/RULES.md'), f'{kind}: channel/ must always count')
    expect(review.reads_path(folder, kind, k['prompt']), f'{kind}: its own prompt must count')
    expect(review.reads_path(folder, kind, 'pipeline/qa/report_headings.json'), f'{kind}: the headings file must count')
    code = review.reads_path(folder, kind, 'pipeline/qa/stills_prep.py')
    expect(code == bool(k.get('tools')), f'{kind}: tools={k.get("tools")} but tool code counts={code}')
expect(not review.reads_path(folder, 'viewer', 'pipeline/qa/pictures_pack.py'), 'viewer: a new tool file must not void it')
expect(review.reads_path(folder, 'fact', 'pipeline/qa/contract_check.py'), 'fact: its tool code must still count')
expect(not review.reads_path(folder, 'fact', 'pipeline/render/engine/chunks.py'), 'render code is never a review read')
print('\n'.join(fails) if fails else 'review reads (tool code) test: all good'); sys.exit(1 if fails else 0)
