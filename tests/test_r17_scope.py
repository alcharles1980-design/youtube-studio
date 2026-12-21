"""R17 and lessons 102-110 apply to every video from 17 Dec 2026 on (Albert, 20 Dec 2026 04:52 ET: "followed from now onwards"):
contract_check.r17_video picks them by folder date, so a future video without visuals/panels.py is still checked."""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'pipeline/qa'))
import contract_check as cc
def test_scope():
    assert cc.r17_video('content/2026-12-17-spacex-filings-story')
    assert cc.r17_video('content/2027-01-05-some-new-video')
    assert not cc.r17_video('content/2026-12-14-nvidia-jensen-huang')
    assert not cc.r17_video('content/2026-12-12-buffett-real-engine')
    assert not cc.r17_video('content/_template')
if __name__ == '__main__':
    test_scope(); print('r17 scope test: all good')
