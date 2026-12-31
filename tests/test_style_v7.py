#!/usr/bin/env python3
"""The v7 style: the page, the checklists, the examples and the comparison check agree with each other (31 Dec 2026)."""
import contextlib, io, json, pathlib, re, sys, tempfile
ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT / 'scripts'), str(ROOT / 'pipeline/qa')]
import rules_kb, style, style_v7_check as check
fails = []


def ok(cond, what):
    if not cond: fails.append(what)


def run(*a):
    b = io.StringIO()
    with contextlib.redirect_stdout(b): code = check.main(list(a))
    return code, b.getvalue()


# ---- the pages
spec = (ROOT / 'channel/STYLE_V7.md').read_text(); lists = (ROOT / 'channel/STYLE_V7_CHECKLISTS.md').read_text()
lines = re.findall(r'^\| (v7\.\d+) \|(.*)$', spec, re.M); ids = [i for i, _ in lines]
ok(len(ids) > 50 and len(ids) == len(set(ids)), 'STYLE_V7.md: a line number is used twice, or the table is gone')
for i, row in lines:
    c = [x.strip() for x in row.strip().strip('|').split('|')]
    ok(len(c) == 3 and all(c), f'{i}: needs what v7 does, where it was measured, and what it rests on')
    ok('Albert' in c[-1] or 'ours' in c[-1].lower(), f'{i}: does not say whether it rests on his words or is ours')
boxes = re.findall(r'^- \[ \] (v7\.\d+) -> .*\(([^()]*)\)$', lists, re.M)
ok(len(boxes) == lists.count('- [ ]'), 'STYLE_V7_CHECKLISTS.md: a box is not "v7.N -> action (check)"')
stems = {f.stem for d in ('pipeline/qa', 'pipeline/voice', 'scripts') for f in (ROOT / d).glob('*.py')}
for i, chk in boxes:
    ok(i in ids, f'checklist: {i} is no line of STYLE_V7.md')
    ok(chk == 'no check' or all(x.strip() in stems for x in chk.split(',')), f'checklist {i}: no such check: {chk}')
T = json.loads((ROOT / 'channel/style_v7.json').read_text())['measures']
for k, r in T.items():
    ok(r['line'] in ids, f'style_v7.json {k}: {r["line"]} is no line of STYLE_V7.md')
    if 'band' in r: ok(check.judge(r['v7'], r) == 'PASS', f'style_v7.json {k}: v7 itself is outside its band')
for i, chk in boxes:
    if 'style_v7_check' in chk: ok(any(r['line'] == i and 'band' in r for r in T.values()), f'checklist {i} names style_v7_check, which measures nothing for it')

# ---- the look-up: a list goes to its own agent and stage only, and comes first
reg = rules_kb.Registry(ROOT); heads = re.findall(r'^### ([a-z-]+) at ([a-z-]+)$', lists, re.M)
for agent, stage in heads:
    here = reg.for_(agent, stage)[0]; want = len(re.findall(r'^- \[ \]', re.search(rf'^### {agent} at {stage}\n(.*?)(?=^### |\Z)', lists, re.M | re.S)[1], re.M))
    ok([x['style'] for x in here[:want + 1]] == [True] * want + [False], f'{agent} at {stage}: its {want} style boxes are not first in the list, or not all there')
ok(not any(x['style'] for x in reg.for_('coach', 'pictures')[0] + reg.for_('art-director', 'voice')[0]), "another agent's or stage's style list is shown")
for agent in {a for a, _ in heads}: ok('STYLE_V7_CHECKLISTS.md' in (ROOT / f'.claude/agents/{agent}.md').read_text(), f'card {agent} does not name its style list')

# ---- the examples
ok(not style.problems(), f'examples: {style.problems()[:3]}')
for engine in (['fts5'] if rules_kb.has_fts5() else []) + ['python']:
    for q, want in (('founder quote across an empty scene', 'quote card'), ('document crop highlighted phrases', 'document crop'), ('painted portrait of the founder', 'portrait'), ('opening first 45 seconds', 'hook'),
                    ('thumbnail words and face', 'thumbnail'), ('bars chart to scale', 'figure card'), ('chapter bridge', 'chapter bridge'), ('map with a pin', 'map'), ('payoff paragraph', 'payoff')):
        ok(any(want in e['kind'] for e in style.find(q, k=3, engine=engine)), f'{engine}: "{q}" finds no {want} example in its first three')
b = io.StringIO()
with contextlib.redirect_stdout(b): rules_kb.main(['find', 'quote card over a scene'])
ok('EXAMPLE quote' in b.getvalue(), '`rules.py find` prints no example')
with tempfile.TemporaryDirectory() as d: ok(style.find('quote', pathlib.Path(d)) == [], 'a repo with no example file is not an empty answer')

# ---- the check, on a small film
def film(d, n=10, seconds=4.0, **pic):
    v = pathlib.Path(d); (v / 'visuals').mkdir(parents=True, exist_ok=True); (v / 'voice').mkdir(exist_ok=True)
    S = [dict(paragraph=i // 2, scene=f'p{i}', headline='Two words', source_line='Facts: x', pictures=[dict(dict(file=f'a{i}{j}.jpg', seconds=seconds, credit='ILLUSTRATION', text=dict(type='label', words='three small words')), **pic) for j in (0, 1)]) for i in range(n)]
    (v / 'visuals/SCENES.yaml').write_text(json.dumps(dict(scenes=S)))
    (v / 'voice/lines.json').write_text(json.dumps([dict(p=0, sec='Hook', text='It cost 5 dollars and 6 cents.'), dict(p=1, sec='Chapter 1: A', text='He said "we will go on" that day.')]))
    return v
with tempfile.TemporaryDirectory() as d:
    m = check.measure(film(d))
    ok((m['pictures'], m['scenes'], m['pictures_a_scene'], m['scene_seconds_median'], m['pictures_a_minute'], m['plan_hold_median_s']) == (20, 10, 2.0, 8.0, 15.0, 4.0), f'wrong counts: {m}')
    ok((m['words'], m['hook_words'], m['paragraphs_with_a_quote'], m['words_before_the_first_quote'], m['figures_in_a_sentence_max']) == (15, 7, 1, 9, 2), f'wrong script counts: {m}')
    ok(m['pictures_used_twice'] == 0 and m['card_words_median'] == 3, f'wrong picture counts: {m}')
    code, out = run(d)
    ok(code == 0 and 'NOT MEASURED' in out and re.search(r'^FAIL +Full-screen graphics', out, re.M), f'a difference must be printed, and never exit 1: {code}\n{out[-400:]}')
    ok('Hard cuts' not in out, 'film-only rows are printed without the built pages')
    ok(check.measure(film(d, seconds=9.0))['plan_photo_hold_longest_s'] == 9.0 and re.search(r'^FAIL +Longest hold of a photograph', run(d)[1], re.M), 'a 9 s photograph is not a FAIL')
    ok(check.measure(film(d, file='same.jpg'))['pictures_used_twice'] == 19 and re.search(r'^FAIL +Pictures used twice', run(d)[1], re.M), 'a repeated picture is not a FAIL')
    film(d)      # the built pages, on the film's own clock, and pages of another film
    beats = [dict(t0=i * 4.0, dur=4.0, add=[dict(k='bgm', img='x', tr='cut' if i in (0, 5) else 'dis', soft=int(i == 3))]) for i in range(20)]
    w = pathlib.Path(d) / 'work'; w.mkdir()
    def pages(split):
        for name, meta, b, t0 in (('hook.html', 'hook_meta.json', beats[:split], 0), ('page.html', 'meta.json', beats[split:], 0)):
            (w / name).write_text('const BEATS=' + json.dumps(b) + ', X=1;'); (w / meta).write_text(json.dumps({'T0': t0}))
    pages(4); m = check.measure(d, w)
    ok((m['hard_cuts'], m['cross_dissolve_pct'], m['film_graphic_hold_median_s']) == (1, 90.0, 4.0) and 'plan_hold_median_s' not in m, f'wrong film numbers: {m}')
    ok(run(d, '--work', str(w))[0] == 0, '--work does not run')
    beats = beats[:-1]; pages(4)
    ok(run(d, '--work', str(w))[0] == 2, 'pages of another film were compared')
    (pathlib.Path(d) / 'visuals/SCENES.yaml').unlink()
    ok(run(d)[0] == 2, 'a video with no scene plan must exit 2, never pass')
for v, row, want in ((5, dict(band=[3, 6]), 'PASS'), (7, dict(band=[3, 6], limit=[None, 8]), 'WARN'), (9, dict(band=[3, 6], limit=[None, 8]), 'FAIL'), (None, dict(band=[3, 6]), 'NOT MEASURED'), (0, dict(band=[1, None], limit=[1, None]), 'FAIL')):
    ok(check.judge(v, row) == want, f'judge({v}, {row}) is not {want}')

for f in fails: print('FAIL', f)
print(f'test_style_v7: {len(fails)} failures'); sys.exit(1 if fails else 0)
