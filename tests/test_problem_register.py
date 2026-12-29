"""learning/PROBLEMS.md is the register Albert asked for on 24 Dec 2026 (his words: memory/DECISIONS.md; policy: learning/LOOP.md): every row says what happened, its cause and how it recurs,
the fix so far, a status and how often it was seen; and every agent is told to add to it. Run: python3 tests/test_problem_register.py"""
import pathlib, re
ROOT = pathlib.Path(__file__).resolve().parent.parent
PAGE = (ROOT / 'learning/PROBLEMS.md').read_text()
WORDS = re.findall(r'\b([A-Z]{4,}) =', PAGE.split('**Statuses**', 1)[1].split('\n\n', 1)[0])      # the page says which words are allowed
STATUS = re.compile('(' + '|'.join(WORDS) + r'|tools? (in|building|queued))\b')


def problems(text):
    out, seen = [], set()
    for l in text.splitlines():
        if not re.match(r'\| *P\d+ *\|', l): continue
        c = [x.strip() for x in l.strip()[1:-1].split('|')]; pid = c[0]
        if len(c) != 7: out.append(f'{pid}: {len(c)} cells, not 7 (id, first seen, problem, cause, fix, status, times)'); continue
        if pid in seen: out.append(f'{pid}: the id is used twice')
        seen.add(pid)
        for name, x in zip(('first seen', 'problem', 'cause and how it recurs', 'fix so far', 'status', 'times'), c[1:]):
            if not x: out.append(f'{pid}: no {name}')
        if not STATUS.match(c[5]): out.append(f'{pid}: status {c[5][:40]!r} starts with none of the page\'s words: {", ".join(WORDS)}')
    return out if seen else ['no rows found']


def test_the_register_is_whole():
    bad = problems(PAGE); assert not bad, bad


def test_a_bad_row_is_named():
    good = '| P1 | 1 Dec | it broke | a guess; recurs anywhere | a tool | TOOL | 1 |'
    assert not problems(good) and problems('nothing')
    for old, new in (('a guess; recurs anywhere', ''), ('| a tool ', ''), ('| TOOL |', '| SOLVED |'), ('it broke', 'it | broke')): assert problems(good.replace(old, new)), new
    assert problems(good + '\n' + good)


def test_the_words_in_use_are_allowed():
    """rows on other branches (28 Dec 2026) say WORKING, DONE and FIXED: a merge must not turn this red"""
    assert WORDS == ['OPEN', 'WORKING', 'RULE', 'TOOL', 'DONE', 'FIXED', 'NOTE', 'VERIFIED'], WORDS
    for w in (*WORDS, 'FIXED (this change)', 'RULE, tool in review', 'tools in review'): assert not problems(f'| P1 | 1 Dec | it broke | a guess | a tool | {w} | 1 |'), w


def test_every_agent_is_told():
    assert re.search(r'Register a problem the first time you see it.*learning/PROBLEMS\.md', (ROOT / 'AGENTS.md').read_text())
    loop = (ROOT / 'learning/LOOP.md').read_text(); assert '**First time.**' in loop and '**Second time = urgent.**' in loop


if __name__ == '__main__':
    for k, f in sorted(globals().items()):
        if k.startswith('test_'): f(); print('ok', k)
