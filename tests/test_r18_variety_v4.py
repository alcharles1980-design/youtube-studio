"""R18 entries in variety_check (20 Dec 2026)."""
import pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "pipeline/qa"))


def test_v4_entries_are_read_as_named_layouts_and_parallax_moves():
    """R18 entries (v4) are judged on their named layouts and their opening camera move, and unique pictures are never 'generic' (20 Dec 2026)."""
    import variety_check as v
    e = dict(v4=True, bg='p1a', cam=(1, 1, 0, 0), steps=[[{'k': 'clear'}, {'k': 'bgm', 'img': 'p1a', 'mv': 'lr'}, {'k': 'card', 'kick': 'a', 'big': 'b'}], [{'k': 'chart2', 'kind': 'bars'}]])
    assert v.layout(e, {}, set()) == 'v4:card+chart'
    assert v.motion(e['cam'], e) == 'parallax-lr'
    f, info = v.scene_analyse([(0, 0, 'p1a'), (1, 0, 'p2b')], {'p1a': {'kind': 'neutral'}})
    assert not f
