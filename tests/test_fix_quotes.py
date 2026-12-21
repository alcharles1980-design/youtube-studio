"""pipeline/qa/fix_quotes.py (PILOT_LESSONS 100; 20 Dec 2026): a sentence changed since the reviewed script needs a drafts/changes_log.md entry whose quoted source line is in the
named file under research/sources; no entry, no quote or a made-up quote FAILs; an unchanged script is a PASS. Scoped to videos from 2026-12-17 (contract_check.r17_video).
Run: python3 tests/test_fix_quotes.py"""
import pathlib, sys, tempfile
ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'pipeline/qa'))
import fix_quotes as fq, contract_check as cc
fails = []
def expect(c, m):
    if not c: fails.append(m)
OLD = "# T\n\n## Hook\n\n[x] SpaceX spent 19.6 billion dollars. It was a lot.\n\n## Chapter 1\n\n[x] It was founded in 2002.\n"
NEW = "# T\n\n## Hook\n\n[x] SpaceX spent 19.6 billion dollars. It was a lot.\n\n## Chapter 1\n\n[x] It was founded in 2002. By June 2026 it had about 100 billion dollars.\n"
SRC = "We ended the second quarter with $100 billion of cash, cash equivalents, and marketable securities, and $47.5 billion in backlog."
def video(d, log):
    v = pathlib.Path(d) / '2099-01-01-t'; (v / 'drafts').mkdir(parents=True); (v / 'research/sources').mkdir(parents=True)
    (v / 'script.md').write_text(NEW); (v / 'research/sources/q2.txt').write_text('line one\n' + SRC.replace(' ', '\n ') + '\nend')   # words broken over lines: whitespace is relaxed
    (v / 'drafts/changes_log.md').write_text(log); return v
SENT = '"By June 2026 it had about 100 billion dollars."'
def go(log):
    with tempfile.TemporaryDirectory() as d: return fq.check(video(d, log), OLD)
# 1. the changed sentence with its entry and a true quote: PASS
f, n, c = go(f'- {SENT} (c156) <- Q2 release (research/sources/q2.txt, line 7): "We ended the second quarter with $100 billion of cash, cash equivalents, and marketable securities"\n')
expect(c == 1 and not f, f'good entry: {c} {f}')
# 2. an ellipsis quote whose parts are both in the file: PASS
f, n, c = go(f'- {SENT} <- (research/sources/q2.txt): "We ended the second quarter ... and $47.5 billion in backlog"\n'); expect(not f, f'ellipsis: {f}')
# 3. no entry at all: FAIL
f, n, c = go('Draft 1: nothing about it.\n'); expect(len(f) == 1 and 'no entry' in f[0], f'no entry: {f}')
# 4. an entry with a made-up quote: FAIL
f, n, c = go(f'- {SENT} <- (research/sources/q2.txt): "SpaceX ended June with a hundred billion dollars in the bank"\n'); expect(len(f) == 1 and 'is not in q2.txt' in f[0], f'made-up quote: {f}')
# 5. an entry with no source file or no quote: FAIL
f, n, c = go(f'- {SENT} (c156) <- the Q2 release\n'); expect(len(f) == 1 and 'no file' in f[0], f'no file: {f}')
f, n, c = go(f'- {SENT} <- (research/sources/q2.txt) from memory\n'); expect(len(f) == 1 and 'no quoted' in f[0], f'no quote: {f}')
# 6. nothing changed since the reviewed script: PASS, no entries needed
with tempfile.TemporaryDirectory() as d:
    v = video(d, ''); f, n, c = fq.check(v, NEW); expect(c == 0 and not f, f'unchanged: {c} {f}')
# 7. scope: only videos from 2026-12-17
expect(cc.r17_video('content/2099-01-01-t') and not cc.r17_video('content/2026-12-14-nvidia-jensen-huang'), 'scope')
print('\n'.join(fails) if fails else 'fix_quotes test: all good'); sys.exit(1 if fails else 0)
