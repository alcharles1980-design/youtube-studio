"""scripts/review.py launch: the reviewer's frozen copy carries nothing of earlier rounds (PILOT_LESSONS 96; INBOX i027, i087, i107, i119). A scratch repo, the real command.
Run: python3 tests/test_review_frozen_clean.py"""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from review_fixture import Scratch


def test_the_frozen_copy_has_no_earlier_findings():
    s = Scratch()
    try:
        f = s.c / 'script.md'; body = f.read_text().split('\n## Sources')[0].split('\n## Changes')[0]
        f.write_text(body + '\n## Changes\n- finding 3 of the last scorecard (82/100) fixed\n\n## Sources\n- the filing says it\n')
        for d in ('drafts', 'handoff'): (s.c / d).mkdir(); (s.c / d / 'n.md').write_text('scorecard 82')
        (s.c / 'audits/old_notes.md').write_text('scorecard 82'); s.commit(); was = f.read_text()
        for kind, sources, folders in (('viewer', False, []), ('cold', True, []), ('fact', True, ['audits', 'drafts', 'handoff'])):
            r = s.rv('launch', kind, 'content/x', '--draft', '1'); assert r.returncode == 0, r.stdout + r.stderr
            z = pathlib.Path(s.rec(kind)['frozen']); t = (z / 'script.md').read_text()
            assert '82/100' not in t and '## Changes' not in t and ('the filing says it' in t) is sources and body.strip()[:400] in t, (kind, t[-300:])
            assert [d for d in ('audits', 'drafts', 'handoff') if (z / d).exists()] == folders, kind
            assert f.read_text() == was and 'left out on purpose' in r.stdout; s.commit()
    finally: s.cleanup()


if __name__ == '__main__': test_the_frozen_copy_has_no_earlier_findings(); print('ok')
