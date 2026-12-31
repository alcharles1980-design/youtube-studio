"""scripts/ledger_apply.py: the scriptwriter's proposed says reach claims.yaml only when safe, nothing else in the ledger moves, and the commit-msg
hook lets the scriptwriter commit exactly that. Run: python3 tests/test_ledger_apply.py"""
import pathlib, shutil, subprocess, sys, tempfile
import yaml
ROOT = pathlib.Path(__file__).resolve().parent.parent
TOOL = ROOT / 'scripts/ledger_apply.py'
LEDGER = '''# the ledger's own comment
scope: all
claims:
# ===== money =====
- id: c1
  fact: Nvidia paid 2 billion dollars in cash for Marvell shares on 31 March 2026.
  says: []
  used_in:
  - outline
  value: 2000000000
  as_of: '2026-03-31'
  quote: we want to have a stake in that future
  speaker: Jensen Huang
  url: https://example.com/8k
  saved: research/sources/x.txt
  note: 'REFUSED: "we want to be an investor in them".'
# a comment between rows
- id: c2
  fact: Huang spoke about customers who design chips.
  says: [Huang spoke about customers]
  quote: you don't have to buy everything from us. ... Just buy something from us.
  recording_check: 'NOT CONFIRMED 30 Dec 2026'
- id: c3
  fact: A jury found against Marvell.
  says: []
  used_in: [outline]
  sensitive: true
'''
GOOD = 'Nvidia paid 2 billion dollars in cash for Marvell shares on 31 March 2026'
BAD = {      # wording -> what the reason must name
    'Nvidia paid 3 billion dollars for Marvell shares': 'figure',
    'Nvidia paid 2 billion dollars for Marvell shares, 40 percent more': 'figure',
    'Nvidia paid 2 billion dollars in April 2026': 'date',
    'Nvidia paid 2 billion dollars for Google shares': 'name "Google"',
    'Amazon paid 2 billion dollars': 'name "Amazon"',
    'Nvidia paid 2 billion dollars, "a huge bet" on Marvell': 'quotation marks',
    'Nvidia paid 2 billion dollars and never said why': 'negation',
    'Nvidia paid 2 billion dollars, its largest sum': 'superlative',
    'Nvidia paid 2 billion dollars for five Marvell shares': 'amount "five"',
    'Nvidia paid cash for a stake in 2025': 'date',
}


def make(d, extra=()):
    v = pathlib.Path(d) / 'content/2026-12-30-x'; (v / 'drafts').mkdir(parents=True)
    (v / 'claims.yaml').write_text(LEDGER)
    spoken = [GOOD, 'Huang spoke about customers', '"Just buy something from us", he said', 'A jury found against Marvell', 'we want to have a stake in that future', *BAD, *extra]
    (v / 'script.md').write_text('## Hook\n' + ''.join(f'[n] {s}.\n\n' for s in spoken))
    return v


def run(v, says, *a, cwd=ROOT):
    p = v / 'drafts/says.yaml'; p.write_text(yaml.safe_dump({'says': says}))
    r = subprocess.run([sys.executable, str(TOOL), str(v), str(p), *a], capture_output=True, text=True, timeout=120, cwd=cwd)
    return r.returncode, r.stdout + r.stderr


def test_a_safe_says_is_applied_and_every_other_byte_stays():
    with tempfile.TemporaryDirectory() as d:
        v = make(d); want = LEDGER.replace('  says: []\n  used_in:\n  - outline\n', f'  says:\n  - {GOOD}\n  used_in:\n  - outline\n', 1)
        code, out = run(v, {'c1': [GOOD]}, '--dry-run'); assert code == 0 and 'would apply  c1' in out and (v / 'claims.yaml').read_text() == LEDGER, out
        assert not (v / 'drafts/ledger_apply_log.md').exists()
        code, out = run(v, {'c1': [GOOD]}); assert code == 0 and (v / 'claims.yaml').read_text() == want, out + (v / 'claims.yaml').read_text()
        log = (v / 'drafts/ledger_apply_log.md').read_text(); assert 'c1 | proposed by scriptwriter' in log and GOOD in log
        code, out = run(v, {'c1': [GOOD]}); assert '1 already as proposed' in out and (v / 'drafts/ledger_apply_log.md').read_text() == log and (v / 'claims.yaml').read_text() == want, out


def test_a_says_that_adds_what_the_row_does_not_hold_is_not_applied():
    """the one that matters: a number, date, name, quotation or claim word the row does not hold"""
    with tempfile.TemporaryDirectory() as d:
        v = make(d)
        for says, why in BAD.items():
            code, out = run(v, {'c1': [says]})
            assert code == 0 and (v / 'claims.yaml').read_text() == LEDGER, (says, out)
            assert why in (v / 'drafts/needs_researcher.md').read_text(), (says, why, out)
        for cid, says, why in [('c2', '"Just buy something from us", he said', 'not confirmed'), ('c2', 'Just buy something from us', 'not confirmed'),
                               ('c1', 'we want to be an investor in them', 'no spoken paragraph'), ('c3', 'A jury found against Marvell', 'sensitive'), ('c9', GOOD, 'no such row')]:
            run(v, {cid: [says]}); assert why in (v / 'drafts/needs_researcher.md').read_text() and (v / 'claims.yaml').read_text() == LEDGER, (cid, says, why)
        run(v, {'c1': [GOOD]}); assert not (v / 'drafts/needs_researcher.md').exists()


def test_a_quote_must_be_the_rows_word_for_word():
    with tempfile.TemporaryDirectory() as d:
        ok, wrong = 'we want to have a stake in that future', 'we want to have a stake in the future'
        v = make(d, [f'He said "{ok}"', f'He said "{wrong}"'])
        run(v, {'c1': [f'He said "{wrong}"']}); assert (v / 'claims.yaml').read_text() == LEDGER
        code, out = run(v, {'c1': [f'He said "{ok}"']}); assert 'applied  c1' in out, out


KIND = {      # no new number, name or claim word: each adds or drops something the row does not say (c149 was the first)
    'clause': 'Nvidia paid 2 billion dollars in cash for Marvell shares, whose chips turn electric signals into light',
    'cause': 'Nvidia paid 2 billion dollars in cash for Marvell shares to secure supply',
    'comparison': 'Nvidia paid 2 billion dollars in cash for Marvell shares, like its earlier deals',
    'qualifier': 'Nvidia paid 2 billion dollars in cash for Marvell shares at a discount',
    'attribution': 'Huang said Nvidia paid 2 billion dollars in cash for Marvell shares',
    'around a quote': 'He admitted "we want to have a stake in that future"',
    'swapped': 'Marvell shares paid 2 billion dollars in cash for Nvidia',
}


def test_wording_the_row_does_not_say_is_never_applied():
    with tempfile.TemporaryDirectory() as d:
        v = make(d, KIND.values())
        for name, says in KIND.items():
            code, out = run(v, {'c1': [says]})
            assert code == 0 and (v / 'claims.yaml').read_text() == LEDGER, (name, out)
            note = (v / 'drafts/needs_researcher.md').read_text()
            assert '- why: ' in note and '- fact: Nvidia paid' in note and '- source: https://example.com/8k (saved: research/sources/x.txt)' in note, note


def test_a_dropped_hedge_goes_to_the_researcher():
    with tempfile.TemporaryDirectory() as d:
        v = make(d, ['the shares turn into 22 million', 'the shares can turn into at most 22 million'])
        (v / 'claims.yaml').write_text(LEDGER + '- id: c4\n  fact: If approved, the shares can turn into at most 22 million.\n  says: []\n  used_in: [outline]\n')
        code, out = run(v, {'c4': ['the shares can turn into at most 22 million']}); assert '0 row(s) applied' in out and 'if' in out, out
        code, out = run(v, {'c4': ['the shares turn into 22 million']}); assert '0 row(s) applied' in out, out


def test_the_hook_takes_a_says_only_change_from_the_scriptwriter_and_nothing_else():
    with tempfile.TemporaryDirectory() as d:
        v = make(d); r = pathlib.Path(d)
        for n in ('scripts', 'pipeline'): (r / n).symlink_to(ROOT / n)
        shutil.copytree(ROOT / '.claude/agents', r / '.claude/agents'); (r / '.githooks').mkdir(); shutil.copy(ROOT / '.githooks/commit-msg', r / '.githooks/commit-msg')
        git = lambda *a: subprocess.run(['git', '-c', 'user.name=t', '-c', 'user.email=t@t', *a], cwd=r, capture_output=True, text=True)
        git('init', '-q'); git('config', 'core.hooksPath', '.githooks'); git('add', 'content', '.githooks')
        assert git('commit', '-qm', 'start', '-m', 'Agent: source-researcher').returncode == 0
        commit = lambda who: (git('add', 'content'), git('commit', '-qm', 'ledger', '-m', f'Agent: {who}'))[1]
        refused = {'another field': LEDGER.replace('value: 2000000000', 'value: 3000000000'), 'a comment': LEDGER.replace('# a comment between rows\n', ''),
                   'a number by hand': LEDGER.replace('says: []', 'says: [Nvidia paid 3 billion dollars for Marvell shares]', 1)}
        for name, text in refused.items():
            (v / 'claims.yaml').write_text(text); c = commit('scriptwriter')
            assert c.returncode != 0 and 'ledger_apply' in c.stderr, (name, c.stderr)
            git('reset', '-q', '--hard')
        run(v, {'c1': [GOOD]}, cwd=r); c = commit('scriptwriter'); assert c.returncode == 0, c.stderr
        (v / 'claims.yaml').write_text(refused['another field']); c = commit('source-researcher'); assert c.returncode == 0, c.stderr


if __name__ == '__main__':
    for n, f in list(globals().items()):
        if n.startswith('test_'): f(); print('ok  ', n)
