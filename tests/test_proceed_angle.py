"""Albert, 30 Dec 2026 22:03 ET: an angle-and-title question unanswered for an hour lets the top-ranked angle proceed. approve.py proceed-angle ticks the topic box only,
with his standing rule's own words, and refuses in every other case. Also his limit of 5 videos in work (30 Dec 03:24 ET)."""
import atexit, contextlib, datetime, io, json, os, pathlib, shutil, subprocess, sys, tempfile
ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT / 'scripts')]
import approve, clock, engine

BOX = '**Albert said yes** to the topic, title A and the angle (date)'
OTHER = '**Albert approved the opening** (date; his own words only tick this box)'
NAME = '2026-12-30-x'
NOW = datetime.datetime(2026, 12, 30, 23, 30, tzinfo=clock.TZ)

def at(hh, mm, day=30): return datetime.datetime(2026, 12, day, hh, mm, tzinfo=clock.TZ)


def git(d, *a, when=None):
    env = dict(os.environ, **({'GIT_COMMITTER_DATE': when.isoformat()} if when else {}))
    subprocess.run(['git', '-C', str(d), '-c', 'user.name=t', '-c', 'user.email=t@t', *a], check=True, capture_output=True, env=env)


def commit(v, when): git(v.parent.parent, 'add', '-A'); git(v.parent.parent, 'commit', '-qm', 'x', '--allow-empty', when=when)


def film(topic=True, held=False, extra=''):
    d = pathlib.Path(tempfile.mkdtemp()); atexit.register(shutil.rmtree, d, ignore_errors=True)
    v = d / 'content' / NAME; v.mkdir(parents=True); (d / 'ops').mkdir()
    approve.LEDGER = d / 'APPROVALS.md'; approve.LEDGER.write_text(approve.HEAD)
    line = ''
    if topic:
        line = '**Topic message (30 Dec 2026):** "do X" ; source: chat, 30 Dec 2026 21:00 ET\n'
        approve.ledger_add('30 Dec 2026', NAME, 'topic message', 'do X', 'chat, 30 Dec 2026 21:00 ET', 'topic')
    (v / 'status.md').write_text(f'{line}## 1. Topic\n- [ ] {BOX}{extra}\n## 4b. Opening\n- [ ] {OTHER}\n')
    engine.ASKS = d / 'ops/asks.yaml'
    engine.ASKS.write_text('- id: "angle"\n  ask: "Angle one and title A?"\n  raised: "2026-12-30"\n  why: "w"\n  unblocks: "u"\n  status: "open"\n  blocks: "now"\n'
                           f'  default: "(ours) x"\n  source: "ops/asks.yaml"\n  video: "{NAME}"\n  covers: "title A and the angle"\n')
    approve.folder_of = lambda a: v
    engine.moves = lambda s: {NAME: {'held': held, 'why': 'test'}}; engine.snapshot = lambda: None
    git(d, 'init', '-q'); commit(v, at(21, 30))
    return v


def call(now, *argv):
    clock.now = lambda: now; out, err = io.StringIO(), io.StringIO()
    try:
        with contextlib.redirect_stderr(err), contextlib.redirect_stdout(out): return approve.main(list(argv)), out.getvalue()
    except SystemExit as e: return e.code, err.getvalue() + str(e.code)


def ask(v, when, *more, committed=True):
    got = call(when, 'ask', NAME, '--box', 'said yes', '--question', 'Angle one and title A?', *(more or ('--ask', 'angle')))
    if committed and got[0] == 0: commit(v, when)
    return got


def proceed(now, *more): return call(now, 'proceed-angle', NAME, *more)


def ticked(v): return [l for l in (v / 'status.md').read_text().split('\n') if l.startswith('- [x]')]


def refused(v, now, why, *more):
    before = (v / 'status.md').read_text(), approve.LEDGER.read_text()
    code, said = proceed(now, *more)
    assert code != 0, why
    assert before == ((v / 'status.md').read_text(), approve.LEDGER.read_text()), why


def test_after_an_hour_from_the_recorded_ask_the_topic_box_is_ticked_and_nothing_else():
    v = film(); code, said = ask(v, at(22, 20))
    assert code == 0 and 'within an hour' in said and '--sent' not in said, said
    refused(v, at(22, 20), 'at once')
    refused(v, at(22, 20), 'an invented time', '--sent', '30 Dec 2026 20:00')
    refused(v, at(23, 19), '59 minutes')
    code, said = proceed(at(23, 20)); assert code == 0, said
    got = ticked(v); assert len(got) == 1 and BOX in got[0] and '30 Dec 2026 22:20 ET' in got[0] and 'not an answer' in got[0], got
    row = approve.ledger_rows()[-1]
    assert row['words'] == approve.ANGLE_WORDS and '22:03 ET' in row['source'] and '22:20 ET' in row['source'] and 'angle' in row['source'], row
    assert engine.albert_word(got[0], NAME), 'the engine reads it on this box'
    assert engine.albert_word(f'{OTHER} **Albert (30 Dec 2026):** "{approve.ANGLE_WORDS}"', NAME) is None, 'copied to another box it counts for nothing'
    assert any('standing rule on angles' in x for x in approve.topic_boxes_recorded())


def test_the_time_is_the_record_not_what_was_typed():
    v = film(); ask(v, at(22, 20), committed=False)
    refused(v, at(23, 50), 'not committed')
    p = engine.ASKS; p.write_text(p.read_text().replace('22:20 ET', '20:00 ET')); commit(v, at(22, 20))
    refused(v, at(23, 0), 'an earlier time written by hand: the commit is at 22:20')
    v = film(); ask(v, at(22, 20)); ask(v, at(23, 0))
    refused(v, at(23, 30), 'a repeated ask restarts the hour')
    assert ask(v, at(23, 10), '--ask', 'angle')[0] == 0
    code, said = call(at(23, 40), 'ask', NAME, '--box', 'said yes', '--question', 'Or B?')
    assert code != 0, 'a new question without the ask would keep the old clock: ' + said
    v = film(extra=' (asked 30 Dec 2026)')
    refused(v, at(23, 59), 'asked on the page, but no ask holds a time')


def test_other_refusals():
    for why, how, line in [('no topic message', dict(topic=False), ''), ('held', dict(held=True), ''),
                           ('he answered no', {}, ' **Albert (30 Dec 2026, no):** "No"'), ('not yet', {}, ' **Albert (30 Dec 2026, not yet):** "I will shortly"')]:
        v = film(**how); ask(v, at(22, 20))
        if line: (v / 'status.md').write_text((v / 'status.md').read_text().replace('(asked 30 Dec 2026)', '(asked 30 Dec 2026)' + line))
        refused(v, at(23, 30), why)


def test_his_later_no_wins():
    v = film(); ask(v, at(22, 20)); assert proceed(at(23, 30))[0] == 0
    code, said = call(at(23, 40), 'record', NAME, '--box', 'said yes', '--words', 'Other angle', '--source', 'chat, 30 Dec 2026 23:35 ET', '--no')
    assert code == 0, said
    assert not ticked(v) and engine.albert_word((v / 'status.md').read_text().split('- [ ] ')[1], NAME) is None


def test_the_angle_rule_never_counts_as_his_answer_to_the_ask():
    import pm
    v = film(); ask(v, at(22, 20)); assert proceed(at(23, 20))[0] == 0
    text = ticked(v)[0][6:]
    keep = engine.CONTENT; engine.CONTENT = v.parent
    try:
        assert engine.went_ahead_only(NAME, text)
        assert engine.ask_box_warns(engine.load_asks()) == [], 'no warning that the ask must be set answered'
        box = dict(state='done', text=text, recorded=not engine.went_ahead_only(NAME, text))
        assert box['recorded'] is False
        code, said = call(at(23, 30), 'close', '--ask', 'angle', NAME)
        assert code != 0 and engine.load_asks()[0]['status'] == 'open', said
        code, said = call(at(23, 40), 'record', NAME, '--box', 'said yes', '--words', 'Angle two', '--source', 'chat, 30 Dec 2026 23:35 ET', '--ask', 'angle')
        assert code == 0 and engine.load_asks()[0]['status'] == 'answered', said
        assert not engine.went_ahead_only(NAME, ticked(v)[0][6:]), 'his own answer is on the box now'
    finally: engine.CONTENT = keep


def test_two_timed_asks_and_a_box_day_that_is_not_the_asks_are_refused():
    v = film(); ask(v, at(22, 20))
    one = engine.ASKS.read_text(); engine.ASKS.write_text(one + one.replace('id: "angle"', 'id: "angle2"')); commit(v, at(22, 20))
    refused(v, at(23, 50), 'two asks time this box')
    v = film(); ask(v, at(22, 20))
    p = v / 'status.md'; p.write_text(p.read_text().replace('(asked 30 Dec 2026)', '(asked 29 Dec 2026)'))
    refused(v, at(23, 50), 'the box says another day than the ask')


def test_an_answer_already_in_the_ledger_stops_it():
    v = film(); ask(v, at(22, 20))
    approve.ledger_add('30 Dec 2026', NAME, BOX.replace('**', '')[:90], 'Angle two', 'chat', 'yes')
    refused(v, at(23, 50), 'he already answered')


def test_five_videos_in_work():
    assert json.loads((ROOT / 'ops/engine.json').read_text())['wip_limit'] == 5


if __name__ == '__main__':
    for n, f in list(globals().items()):
        if n.startswith('test_'): f(); print('ok', n)
