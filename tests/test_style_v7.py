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
for part in ('## Where v7 does not meet our own rules', '## Albert decides'): ok(part in spec, f'STYLE_V7.md has lost its section {part}')
body = lists[lists.index('\n### '):]; rows = [l for l in body.splitlines() if l.startswith('- ')]
KINDS = {'- [ ] RULE ': r'- \[ \] RULE (v7\.\d+) -> .*; [^;]*\b(?:RULES|STORY_STANDARD|SCRIPT_FLAWS|PACKAGING|STYLE|BENCHMARK|imagery_targets\.json)\b.*\(([^()]*)\)', '- FACT ': r'- FACT (v7\.\d+) -> (?:v7 measured: |compare the film: ).*\(([^()]*)\)',
         '- PROPOSAL, NOT IN FORCE, awaiting Albert: ': r'- PROPOSAL, NOT IN FORCE, awaiting Albert: (v7\.\d+) -> .*\(([^()]*)\)'}
boxes = []
for l in rows:      # a box is only ever an existing rule, with its page; a number of ours is a fact or a proposal, never a box
    rx = next((rx for k, rx in KINDS.items() if l.startswith(k)), None); m = re.fullmatch(rx, l) if rx else None
    ok(m, f'STYLE_V7_CHECKLISTS.md: neither a RULE with its page, a FACT "v7 measured", nor a PROPOSAL: {l[:90]}')
    if m: boxes.append(m.groups())
rules_text = {p: (ROOT / 'channel' / p).read_text() for p in ('RULES.md', 'SCRIPT_FLAWS.md')}
for rid in re.findall(r'\bRULES (R\d+[a-z]?)', lists): ok(re.search(rf'^(?:## |- \*\*){rid}\b', rules_text['RULES.md'], re.M), f'checklist cites RULES {rid}, which is not there')
for ids_ in re.findall(r'SCRIPT_FLAWS ((?:[A-Z]\d+(?:, )?)+)', lists):
    for fid in ids_.split(', '): ok(re.search(rf'^\| {fid} \|', rules_text['SCRIPT_FLAWS.md'], re.M), f'checklist cites SCRIPT_FLAWS {fid}, which is not there')
stems = {f.stem for d in ('pipeline/qa', 'pipeline/voice', 'scripts') for f in (ROOT / d).glob('*.py')}
for i, chk in boxes:
    ok(i in ids, f'checklist: {i} is no line of STYLE_V7.md')
    ok(chk == 'no check' or all(x.strip() in stems for x in chk.split(',')), f'checklist {i}: no such check: {chk}')
T = json.loads((ROOT / 'channel/style_v7.json').read_text())['measures']
for k, r in T.items():
    ok(r['line'] in ids, f'style_v7.json {k}: {r["line"]} is no line of STYLE_V7.md')
    if 'band' in r and r['basis'].startswith('PROPOSAL, NOT IN FORCE'): ok(check.judge(r['v7'], r) == 'PASS', f'style_v7.json {k}: v7 is outside a band drawn around it')
    ok('band' not in r or re.match(r'RULE, .{8,}|PROPOSAL, NOT IN FORCE, awaiting Albert$', r['basis']), f'style_v7.json {k}: its band is neither a cited rule nor a proposal')
missed = {k for k, r in T.items() if 'band' in r and check.judge(r['v7'], r) != 'PASS'}
ok(missed == {'film_minutes', 'number_cards_under_2_5_s', 'office_passages', 'founder_quotes_without_date_and_place'}, f'what v7 misses changed: {missed}')
for k in ('words', 'words_a_minute', 'hook_words', 'pictures', 'pictures_a_minute', 'pictures_a_paragraph', 'scenes', 'scenes_a_minute', 'scene_seconds_median', 'pictures_a_scene', 'portraits', 'film_hold_median_s',
          'film_photo_hold_longest_s', 'film_graphic_hold_median_s', 'film_graphic_hold_longest_s', 'office_passages', 'number_cards_under_2_5_s'):      # a figure changed on one page only
    v = T[k]['v7']; row = next(w for i, w in lines if i == T[k]['line']).replace(',', '')
    ok(any(re.search(rf'(?<![\d.]){re.escape(s)}(?![\d]|\.\d)', row) for s in {str(v), f'{v:g}', f'{v:.0f}'}) or k == 'office_passages' and 'Three' in row, f'STYLE_V7.md {T[k]["line"]} does not give the measured {k}: {v}')
for i, chk in boxes:
    if 'style_v7_check' in chk: ok(any(r['line'] == i and 'band' in r for r in T.values()), f'checklist {i} names style_v7_check, which measures nothing for it')

# ---- the look-up: a list goes to its own agent and stage only, and comes first
reg = rules_kb.Registry(ROOT); heads = re.findall(r'^### ([a-z-]+) at ([a-z-]+)$', lists, re.M)
for agent, stage in heads:
    here = reg.for_(agent, stage)[0]; want = len(re.findall(r'^- (?!PROPOSAL)', re.search(rf'^### {agent} at {stage}\n(.*?)(?=^### |\Z)', lists, re.M | re.S)[1], re.M))
    ok([x['style'] for x in here[:want + 1]] == [True] * want + [False], f'{agent} at {stage}: its {want} style lines are not first in the list, or not all there')
mine = [x for x in reg.items if x['style']]
ok(not any('NOT IN FORCE' in x['text'] and x['status'] in rules_kb.LIVE for x in mine), 'a proposal is served as a rule in force')
ok(all(x['status'] == 'manual' for x in mine if x['checks'] == ['style_v7_check']) and all('not a rule' in rules_kb.held_by(x) for x in mine if x['text'].startswith('FACT ')), 'a report or a fact is shown as holding a rule')
modes = json.loads((ROOT / 'pipeline/qa/check_modes.json').read_text())['checks']
ok(all(m['mode'] in ('blocks', 'sometimes', 'reports') and len(m['how']) > 15 for m in modes.values()) and set(modes) <= stems, 'check_modes.json: an unknown mode, no reason, or a check that does not exist')
ok(modes['style_v7_check']['mode'] == 'reports', 'style_v7_check only reports')
ok(not any(c in ('style_v7_check', 'test_style_v7', 'test_story_standard', 'style') for c in reg.get('V' + '7')['checks']), 'the film name is read as the voice flaw of that number')
ok(not any('enforced' in rules_kb.held_by(x) or 'enforced' in rules_kb.line_of(x).replace(x['action'], '') for x in reg.items), 'the look-up calls a check enforced')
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

# ---- the five questions to Albert: each says what the rule is today and where it stands (31 Dec 2026: two did not, and a review round went on it)
for a in re.split(r'\n(?=- id: )', (ROOT / 'ops/asks.yaml').read_text()):
    if not re.match(r'- id: "style-v7-', a) or 'status: "open"' not in a: continue
    cited = re.findall(r'(channel/[A-Z_a-z0-9]+\.md):(\d+)', a)
    ok(re.search(r'ask: "[^"]*\btoday\b', a, re.I) and (cited or 'Not a rule today' in a), f'{a[7:40]}: does not say today\'s rule with its page and line')
    for f, n in cited: ok(int(n) <= len((ROOT / f).read_text().splitlines()), f'{f}:{n} is not a line')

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
    film(d, seconds=1.0, text=dict(type='figure', words='$5 billion'))      # the built pages, on the film's own clock, and pages of another film
    beats = [dict(t0=i * 4.0, dur=4.0, add=[dict(k='bgm', img='x', tr='cut' if i in (0, 5) else 'dis', soft=int(i == 3)), dict(k='tag', t='x', t0=i * 4.0, t1=i * 4.0 + (1.5 if i == 1 else 3.0))]) for i in range(20)]
    w = pathlib.Path(d) / 'work'; w.mkdir()
    def pages(split):
        for name, meta, b, t0 in (('hook.html', 'hook_meta.json', beats[:split], 0), ('page.html', 'meta.json', beats[split:], 0)):
            (w / name).write_text('const BEATS=' + json.dumps(b) + ', X=1;'); (w / meta).write_text(json.dumps({'T0': t0}))
    pages(4); m = check.measure(d, w)
    ok((m['hard_cuts'], m['cross_dissolve_pct'], m['film_hold_median_s']) == (1, 90.0, 4.0) and 'plan_hold_median_s' not in m, f'wrong film numbers: {m}')
    ok((m['minutes'], m['pictures_a_minute'], m['number_cards'], m['number_cards_under_2_5_s'], m['number_pictures_under_2_5_s'], m['card_seconds_median']) == (1.33, 15.0, 20, 1, 0, 3.0), f'with the pages, times must be the film\'s own, not the plan\'s: {m}')
    ok(run(d, '--work', str(w))[0] == 0, '--work does not run')
    f = w / 'pace.txt'; f.write_text('5 visible changes in 10.0 s = 30.0 a minute (target)\nlongest stretch without a change: 6.2 s (target)\nPACE FINISHED RENDER: FAIL')
    ok(re.search(r'^FAIL +Longest still stretch', run(d, '--pace', str(f))[1], re.M) and 'Longest still' not in run(d)[1], '--pace: a 6.2 s still stretch is not a FAIL, or is judged unmeasured')
    f.write_text(f.read_text().split('PACE FIN')[0]); ok(run(d, '--pace', str(f))[0] == 2, 'a flat pace_check run, which knows nothing of the 6 s and 12 s, was judged')
    f.write_text('nothing here'); ok(run(d, '--pace', str(f))[0] == 2, 'a file that is no pace output was read')
    beats = beats[:-1]; pages(4)
    ok(run(d, '--work', str(w))[0] == 2, 'pages of another film were compared')
    (pathlib.Path(d) / 'visuals/SCENES.yaml').unlink()
    ok(run(d)[0] == 2, 'a video with no scene plan must exit 2, never pass')
for v, row, want in ((5, dict(band=[3, 6]), 'PASS'), (7, dict(band=[3, 6], limit=[None, 8]), 'WARN'), (9, dict(band=[3, 6], limit=[None, 8]), 'FAIL'), (None, dict(band=[3, 6]), 'NOT MEASURED'), (0, dict(band=[1, None], limit=[1, None]), 'FAIL')):
    ok(check.judge(v, row) == want, f'judge({v}, {row}) is not {want}')

for f in fails: print('FAIL', f)
print(f'test_style_v7: {len(fails)} failures'); sys.exit(1 if fails else 0)
