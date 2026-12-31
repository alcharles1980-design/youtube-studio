"""Albert, 30 Dec 2026 22:03 ET: an angle-and-title question unanswered for an hour lets the top-ranked angle proceed. approve.py proceed-angle ticks the topic box only,
with his standing rule's own words, and refuses in every other case. Also his limit of 5 videos in work (30 Dec 03:24 ET)."""
import atexit, contextlib, datetime, io, json, pathlib, shutil, sys, tempfile
ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT / 'scripts')]
import approve, clock, engine

BOX = '**Albert said yes** to the topic, title A and the angle (date)'
OTHER = '**Albert approved the opening** (date; his own words only tick this box)'
NAME = '2026-12-30-x'
NOW = datetime.datetime(2026, 12, 30, 23, 30, tzinfo=clock.TZ)
REAL_ENG = approve.eng


def film(asked=' (asked 30 Dec 2026)', topic=True, held=False):
    d = pathlib.Path(tempfile.mkdtemp()); atexit.register(shutil.rmtree, d, ignore_errors=True)
    v = d / 'content' / NAME; v.mkdir(parents=True)
    approve.LEDGER = d / 'APPROVALS.md'; approve.LEDGER.write_text(approve.HEAD)
    line = ''
    if topic:
        line = '**Topic message (30 Dec 2026):** "do X" ; source: chat, 30 Dec 2026 21:00 ET\n'
        approve.ledger_add('30 Dec 2026', NAME, 'topic message', 'do X', 'chat, 30 Dec 2026 21:00 ET', 'topic')
    (v / 'status.md').write_text(f'{line}## 1. Topic\n- [ ] {BOX}{asked}\n## 4b. Opening\n- [ ] {OTHER}\n')
    approve.folder_of = lambda a: v
    fake = type('E', (), dict(moves=staticmethod(lambda s: {NAME: {'held': held, 'why': 'test'}}), snapshot=staticmethod(lambda: None), albert_word=staticmethod(engine.albert_word)))
    approve.eng = lambda: fake
    clock.now = lambda: NOW
    return v


def run(sent='30 Dec 2026 22:20'):
    err = io.StringIO()
    try:
        with contextlib.redirect_stderr(err), contextlib.redirect_stdout(io.StringIO()): return approve.main(['proceed-angle', NAME, '--sent', sent]), ''
    except SystemExit as e: return e.code, err.getvalue() + str(e.code)


def ticked(v): return [l for l in (v / 'status.md').read_text().split('\n') if l.startswith('- [x]')]


def test_after_an_hour_the_topic_box_is_ticked_and_nothing_else():
    v = film(); code, why = run()
    assert code == 0, why
    got = ticked(v); assert len(got) == 1 and BOX in got[0] and '30 Dec 2026 22:20 ET' in got[0] and 'not an answer' in got[0], got
    row = approve.ledger_rows()[-1]
    assert row['words'] == approve.ANGLE_WORDS and '22:03 ET' in row['source'] and '22:20 ET' in row['source'], row
    assert engine.albert_word(got[0], NAME), 'the engine reads it on this box'
    copied = f'{OTHER} **Albert (30 Dec 2026):** "{approve.ANGLE_WORDS}"'
    assert engine.albert_word(copied, NAME) is None, 'copied to another box it counts for nothing'
    assert any('standing rule on angles' in x for x in approve.topic_boxes_recorded())


def test_refusals_change_nothing():
    for why, how, sent in [('59 minutes', {}, '30 Dec 2026 22:31'), ('not asked', dict(asked=''), '30 Dec 2026 22:20'),
                           ('he answered no', dict(asked=' (asked 30 Dec 2026) **Albert (30 Dec 2026, no):** "No"'), '30 Dec 2026 22:20'),
                           ('not yet', dict(asked=' (asked 30 Dec 2026) **Albert (30 Dec 2026, not yet):** "I will shortly"'), '30 Dec 2026 22:20'),
                           ('no topic message', dict(topic=False), '30 Dec 2026 22:20'), ('held', dict(held=True), '30 Dec 2026 22:20'),
                           ('asked another day', {}, '29 Dec 2026 22:20'), ('no time', {}, '30 Dec 2026')]:
        v = film(**how); before = (v / 'status.md').read_text(), approve.LEDGER.read_text()
        assert run(sent)[0] != 0, why
        assert before == ((v / 'status.md').read_text(), approve.LEDGER.read_text()), why


def test_his_later_no_wins():
    v = film(); assert run()[0] == 0
    approve.eng = REAL_ENG
    with contextlib.redirect_stdout(io.StringIO()): approve.main(['record', NAME, '--box', 'said yes', '--words', 'Other angle', '--source', 'chat, 30 Dec 2026 23:25 ET', '--no'])
    assert not ticked(v) and engine.albert_word((v / 'status.md').read_text().split('- [ ] ')[1], NAME) is None


def test_five_videos_in_work():
    assert json.loads((ROOT / 'ops/engine.json').read_text())['wip_limit'] == 5


if __name__ == '__main__':
    for n, f in list(globals().items()):
        if n.startswith('test_'): f(); print('ok', n)
