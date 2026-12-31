"""contract_check STORY (R27; Albert, 29 Dec 2026): a company or person story dated from 29 Dec 2026 is told through its lead person's dated, spoken words
(pipeline/qa/story_check.py; channel/STORY_STANDARD.md). Fixtures: the spoken text and quote rows of SpaceX v6 (passes), SpaceX v5 draft 5d (fails) and NVIDIA (passes).
Run: python3 tests/test_story_standard.py"""
import json, pathlib, shutil, subprocess, sys, tempfile
ROOT = pathlib.Path(__file__).resolve().parent.parent
FIX = ROOT / 'tests/fixtures/story_standard'
QUOTE = 'we will not give up'


def story(v, stage='script'):
    r = subprocess.run([sys.executable, str(ROOT / 'pipeline/qa/contract_check.py'), str(v), '--stage', stage, '--json'], capture_output=True, text=True, timeout=120)
    assert r.stdout.startswith('{'), r.stderr
    return [(l, m) for l, m in json.loads(r.stdout)['lines'] if m.startswith('STORY')]


def video(root, name, lead='Elon Musk', kind='A', date='2026-12-29', fixture=None, script='', rows=(), outline=''):
    v = pathlib.Path(root) / f'{date}-{name}'; v.mkdir()
    if fixture: [shutil.copy(FIX / fixture / f, v / f) for f in ('script.md', 'claims.yaml')]
    else: (v / 'script.md').write_text(script); (v / 'claims.yaml').write_text(json.dumps(dict(scope='all', claims=list(rows))))
    (v / 'metadata.json').write_text(json.dumps(dict(lead=lead, structure=dict(type=kind))))
    if outline: (v / 'outline.md').write_text(outline)
    return v


def made(root, name, positions, total, speaker='Ann Lee', as_of='2020-01-02', **kw):
    """a script of `total` spoken words with one quote paragraph starting at each word position."""
    n = len(QUOTE.split()); paras = []; at = 0
    for p in positions:
        if p > at: paras.append(' '.join(['word'] * (p - at)))
        paras.append(f'"{QUOTE}"'); at = p + n
    if total > at: paras.append(' '.join(['word'] * (total - at)))
    rows = [dict(id='c1', quote=f'She said {QUOTE}.', speaker=speaker, as_of=as_of)]
    return video(root, name, lead='Ann Lee', script='## Film\n' + ''.join(f'[n] {p}\n' for p in paras), rows=rows, **kw)


def levels(lines): return sorted({l for l, _ in lines})


SIX = [100, 500, 900, 1300, 1700, 2100]


def test_the_v6_film_and_nvidia_pass_and_v5_fails():
    with tempfile.TemporaryDirectory() as d:
        for name, lead, fx in (('v6', 'Elon Musk', 'spacex_v6'), ('nv', 'Jensen Huang', 'nvidia')):
            got = story(video(d, name, lead, fixture=fx)); assert levels(got) == ['PASS'] and '10 quote moments' in got[0][1], (name, got)
        got = story(video(d, 'v5', fixture='spacex_v5'))
        assert levels(got) == ['FAIL'] and any('1 spoken quote(s)' in m for _, m in got) and any('first two minutes' in m for _, m in got), got


def test_the_limits_on_each_side():
    with tempfile.TemporaryDirectory() as d:
        ok = lambda name, pos, total: levels(story(made(d, name, pos, total)))
        assert ok('six', SIX, 2500) == ['PASS']
        assert ok('five', SIX[:5], 2400) == ['FAIL']
        assert ok('early', [320] + SIX[1:], 2500) == ['PASS'] and ok('late', [321] + SIX[1:], 2500) == ['FAIL']
        assert ok('tail', SIX, 3000) == ['PASS'] and ok('longtail', SIX, 3001) == ['FAIL']
        assert ok('gap', [100, 1000, 1100, 1200, 1300, 1400], 1500) == ['PASS'] and ok('longgap', [100, 1001, 1100, 1200, 1300, 1400], 1500) == ['FAIL']
        assert ok('none', [], 800) == ['FAIL']


def test_every_spoken_quote_has_a_dated_row_and_only_the_lead_counts():
    with tempfile.TemporaryDirectory() as d:
        got = story(made(d, 'undated', SIX, 2500, as_of='')); assert any(l == 'FAIL' and 'with a date' in m for l, m in got), got
        got = story(made(d, 'other', SIX, 2500, speaker='Bob Ray')); assert any(l == 'FAIL' and '0 spoken quote(s)' in m for l, m in got) and not any('with a date' in m for _, m in got), got
        v = made(d, 'norow', SIX, 2500); (v / 'claims.yaml').write_text(json.dumps(dict(claims=[])))
        assert any('with a date' in m for l, m in story(v) if l == 'FAIL')


def test_no_usable_words_warns_and_names_who_speaks():
    said = 'No usable words: no dated quote of hers survives in any source we hold.\nSpeaks instead: Bob Ray, her deputy.\n'
    with tempfile.TemporaryDirectory() as d:
        got = story(made(d, 'said', [], 800, outline=said)); assert levels(got) == ['WARN'] and 'Bob Ray' in got[0][1], got
        got = story(made(d, 'saidundated', SIX, 2500, as_of='', outline=said)); assert 'FAIL' in levels(got), got
        for n, text in (('template', (ROOT / 'content/_template/outline.md').read_text()), ('half', said.split('\n')[0] + '\n'), ('nowhy', said.split('\n')[1] + '\n')):
            assert levels(story(made(d, n, [], 800, outline=text))) == ['FAIL'], n


def test_who_is_judged():
    with tempfile.TemporaryDirectory() as d:
        kw = dict(fixture='spacex_v5')
        assert story(video(d, 'old', date='2026-12-28', **kw)) == []
        assert story(video(d, 'markets', kind='C', **kw)) == []
        for n, k in (('person', 'B'), ('company', 'A')):
            assert 'FAIL' in levels(story(video(d, n, kind=k, **kw))), n
        assert any(l == 'FAIL' and 'structure.type is missing' in m for l, m in story(video(d, 'notype', kind='', **kw)))
        assert any(l == 'FAIL' and '"lead" is empty' in m for l, m in story(video(d, 'nolead', lead='', **kw)))
        assert 'FAIL' in levels(story(video(d, 'voice', **kw), 'voice'))


def test_the_types_are_the_codebooks_and_an_unknown_one_fails():
    import yaml
    types = yaml.safe_load((ROOT / 'research/structure/codebook.yaml').read_text())['types']
    assert {'A', 'B', 'C', 'M', 'E'} <= set(types)
    with tempfile.TemporaryDirectory() as d:
        for k in types:
            got = story(video(d, f't{k}', kind=k, fixture='spacex_v5'))
            assert (levels(got) == ['FAIL']) if k in ('A', 'B') else (got == []), (k, got)
        for n, bad in enumerate(('Company', 'company story', 'D', 'A/B', 'm')):
            for stage in ('script', 'render'):
                got = story(video(d, f'bad{n}{stage}', kind=bad, fixture='spacex_v5'), stage)
                assert levels(got) == ['FAIL'] and f"'{bad}'" in got[0][1] and 'codebook.yaml' in got[0][1], (bad, got)


def counted(d, name, lead, speaker, fact=''):
    """six quote paragraphs, every row's speaker the same; -> True when they count as the lead's."""
    v = made(d, name, SIX, 2500, speaker=speaker)
    (v / 'metadata.json').write_text(json.dumps(dict(lead=lead, structure=dict(type='A'))))
    if fact:
        rows = json.loads((v / 'claims.yaml').read_text())['claims'] + [dict(id='c2', fact=fact)]
        (v / 'claims.yaml').write_text(json.dumps(dict(claims=rows)))
    return levels(story(v)) == ['PASS']


def test_the_whole_name_must_match():
    sister = 'Daniela Amodei is the president of the company.'
    with tempfile.TemporaryDirectory() as d:
        no = [('Dario Amodei', 'Daniela Amodei'), ('Elon Musk', 'Kimbal Musk'), ('Elon Musk', 'Elon Reeve'), ('J. Morgan', 'P. Morgan')]
        for n, (lead, who) in enumerate(no): assert not counted(d, f'no{n}', lead, who), (lead, who)
        yes = [('Elon Musk', 'Elon Musk'), ('Elon Musk', 'Elon R. Musk'), ('Elon Musk', 'Elon Reeve Musk'), ('Elon Musk', 'Musk'), ('Musk', 'Elon Musk'),
               ('Dr. Dario Amodei', 'Dario Amodei, CEO of Anthropic'), ('Warren Buffett Jr.', 'Warren Buffett'), ('Guido van Rossum', 'van Rossum'),
               ('Guido van Rossum', 'Guido van Rossum')]
        for n, (lead, who) in enumerate(yes): assert counted(d, f'yes{n}', lead, who), (lead, who)
        for n, (lead, who) in enumerate((('Dario Amodei', 'Amodei'), ('Amodei', 'Dario Amodei'))):
            assert counted(d, f'alone{n}', lead, who, 'CEO Dario Amodei and the Amodei family, as Dr Amodei said. Then the IPO Amodei filed.'), (lead, who)
        assert not counted(d, 'amb0', 'Dario Amodei', 'Amodei', sister)
        assert not counted(d, 'amb1', 'Amodei', 'Daniela Amodei', 'Dario Amodei is the chief executive.')
        assert counted(d, 'full', 'Dario Amodei', 'Dario Amodei', sister)
        v = made(d, 'mix', SIX, 2500, speaker='Dario Amodei')
        (v / 'metadata.json').write_text(json.dumps(dict(lead='Dario Amodei', structure=dict(type='A'))))
        (v / 'claims.yaml').write_text(json.dumps(dict(claims=[dict(id='c1', quote=QUOTE, speaker='Amodei', as_of='2020-01-02'), dict(id='c2', fact=sister)])))
        assert any(l == 'FAIL' and 'full name' in m and 'Daniela' in m for l, m in story(v))


def test_short_quotes_curly_marks_and_the_place_in_the_paragraph():
    rows = [dict(id='c1', quote=f'{QUOTE}. Never say.', speaker='Ann Lee', as_of='2020-01-02')]
    with tempfile.TemporaryDirectory() as d:
        for n, (a, b) in enumerate((('\u201c', '\u201d'), ('\u2018', '\u2019'))):
            text = '## Film\n' + f'[n] {"word " * 320}{a}{QUOTE}{b}\n' + ''.join(f'[n] {"word " * 390}{a}{QUOTE}{b}\n' for _ in range(5))
            assert levels(story(video(d, f'c{n}', lead='Ann Lee', script=text, rows=rows))) == ['PASS'], n
        text = '## Film\n' + ''.join(f'[n] {"word " * 321}"{QUOTE}" {"word " * 70}\n' for _ in range(6))
        assert any('first two minutes' in m for _, m in story(video(d, 'mid', lead='Ann Lee', script=text, rows=rows))), 'the place is where the quote starts, not the paragraph'
        got = story(video(d, 'two', lead='Ann Lee', script='## Film\n' + '[n] "Never say"\n' * 6, rows=rows))
        assert any('0 spoken quote(s)' in m for _, m in got), got


def test_the_benchmark_pages_name_the_story_film():      # v7 since 31 Dec 2026 (Albert: "V7 is great"); it was v6
    pages = ['channel/QUALITY_STANDARD.md', 'channel/AGENT_STANDARDS.md', 'channel/BENCHMARK.md', 'content/_template/README.md', 'content/_template/status.md',
             'content/README.md', 'projects/youtube-studio/RUNBOOK.md', '.claude/skills/capital-unwrapped-brand/SKILL.md']
    for p in pages:
        named = [l for l in (ROOT / p).read_text().splitlines() if 'pilot' in l.lower() and ('benchmark' in l.lower() or 'bar is' in l.lower())]
        assert named and 'SpaceX v7' in named[0], (p, named[:1])


if __name__ == '__main__':
    for k, f in sorted(globals().items()):
        if k.startswith('test_'): f(); print('ok', k)
