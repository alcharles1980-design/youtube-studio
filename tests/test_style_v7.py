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
KINDS = {'- [ ] RULE ': r'- \[ \] RULE (v7\.\d+) -> .*; [^;]*\b(?:RULES|STORY_STANDARD|SCRIPT_FLAWS|PACKAGING|STYLE|BENCHMARK|STRUCTURE|AGENT_STANDARDS|CHECKLIST|imagery_targets\.json)\b.*\(([^()]*)\)', '- FACT ': r'- FACT (v7\.\d+) -> (?:v7 measured: |compare the film: ).*\(([^()]*)\)',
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
J = json.loads((ROOT / 'channel/style_v7.json').read_text()); T = J['measures']
for k, r in T.items():      # one judge a number: the rule where one exists, a band of ours only where none was found (31 Dec 2026: three review rounds on this one fault)
    ok(r['line'] in ids, f'style_v7.json {k}: {r["line"]} is no line of STYLE_V7.md')
    ok(r['kind'] in ('rule', 'covered', 'proposal', 'count') and ('band' in r) == (r['kind'] == 'proposal') and bool(r.get('stated')) == (r['kind'] == 'rule') and (r['kind'] != 'covered' or r['rule']), f'style_v7.json {k}: its kind, its band and its rule do not fit together')
    for q in [r] + r.get('stated', []): ok('the words are gone' not in check.cites(q), f'style_v7.json {k}: a page it cites no longer says that: {check.cites(q)}. Read the page, then correct the row')
    for q in r.get('stated', []): ok(q['rule'] and q['says'] and len(q['band']) == 2, f'style_v7.json {k}: a stated value has no page, no words or no band')
    ok(r['kind'] != 'rule' or check.live(r), f'style_v7.json {k}: every stated value is marked as not judged')
    ok(r['kind'] != 'covered' or not r['judged_by'] or T[r['judged_by']]['kind'] == 'rule', f'style_v7.json {k}: judged by a row that is no rule')
    ok(r['kind'] not in ('proposal', 'count') or r['near'], f'style_v7.json {k}: does not say what was looked for and not found')
for d in ('film', 'plan'):
    got = json.loads((ROOT / f'channel/style_v7_measured/numbers_{d}.json').read_text())
    ok(set(got) <= set(T), f'measured but in no row of the table: {set(got) - set(T)}')
    ok(all(got[k] == T[k]['v7'] for k in got if not (d == 'plan' and k in json.loads((ROOT / 'channel/style_v7_measured/numbers_film.json').read_text()))), f'style_v7.json differs from the saved {d} measurement')
for k, c in J['constants'].items():
    ok('the words are gone' not in check.cites(c) and (not hasattr(check, k) or list(check.__dict__[k]) == c['value'] if isinstance(c['value'], list) else getattr(check, k, c['value']) == c['value']), f'constant {k} differs from the table')
ok((ROOT / 'channel/STYLE_V7_RULES.md').read_text() == check.table(J), 'channel/STYLE_V7_RULES.md is not what the tool makes now: python3 pipeline/qa/style_v7_check.py --table > channel/STYLE_V7_RULES.md')
for e in J['elsewhere']: ok('the words are gone' not in check.cites(e) and e['rule'] and e['by'], f'a rule named below the table no longer stands where it says: {e["what"]}: {check.cites(e)}')
ok([q for r in T.values() for q in r.get('stated', []) if q.get('not_judged')] != [], 'no replaced value is kept in sight')
missed = {k for k, r in T.items() if check.true_miss(r)}; split = {k for k, r in T.items() if r['kind'] == 'rule' and not check.true_miss(r) and check.judge(r['v7'], r) != 'PASS'}
ok(missed == {'film_minutes', 'chapters', 'chapter_minutes_median', 'flat_run_of_sentences', 'different_first_words_pct', 'paragraphs_over_120_words', 'amounts_a_chapter_median', 'scenes_over_9_s', 'scenes_under_5_s', 'scenes_not_2_or_3_pictures',
              'number_cards_under_2_5_s', 'number_styles', 'office_passages', 'founder_quotes_without_date_and_place', 'title_words', 'title_b_words'}, f'the rules v7 misses changed: {missed}')
ok(split == {'words_a_minute', 'hook_seconds', 'question_by_s', 'longest_still_s'}, f'the rows where v7 meets one page and misses another changed: {split}')
PIN = {'film_minutes': [[12, 16], [11, 17]], 'words_a_minute': [[140, 160], [150, 170]], 'hook_seconds': [[None, 30], [None, 40], [None, 45]], 'question_by_s': [[None, 30], [None, 40]], 'first_amount_by_s': [[None, 10]], 'chapters': [[3, 3], [3, 6]],
       'chapter_minutes_median': [[2.5, 3.5]], 'sentence_words_mean': [[14, None]], 'sentences_8_to_25_words_pct': [[50, None]], 'sentences_of_30_or_more_words': [[None, 0]], 'sentence_length_variation': [[0.35, None]], 'flat_run_of_sentences': [[None, 4]],
       'different_first_words_pct': [[60, None]], 'short_last_sentences_pct': [[None, 59.9]], 'paragraphs_over_120_words': [[None, 0]], 'amounts_a_chapter_median': [[None, 3]], 'paragraphs_with_a_quote': [[6, None]], 'words_before_the_first_quote': [[None, 320]],
       'words_without_a_quote_max': [[None, 900]], 'pictures_a_minute': [[15, None]], 'pictures_a_paragraph': [[3, None], [4, None], [8, None]], 'scene_seconds_median': [[5, 9]], 'scenes_over_9_s': [[None, 0]], 'scenes_under_5_s': [[None, 0]], 'pictures_a_scene': [[2, 3]],
       'scenes_not_2_or_3_pictures': [[None, 0]], 'uses_of_one_picture_max': [[None, 1], [None, 2], [None, 3]], 'opening_changes_a_minute': [[25, None]], 'opening_longest_still_s': [[None, 4]], 'changes_a_minute': [[30, None], [15, None], [26, None]],
       'longest_still_s': [[None, 5], [None, 4], [None, 8]], 'hold_median_s': [[3, 4], [2, 4]], 'hold_average_s': [[None, 4]], 'hold_shortest_s': [[1.5, None], [2.5, None]], 'photo_hold_longest_s': [[None, 6]], 'graphic_hold_longest_s': [[None, 12]],
       'number_pictures_under_2_5_s': [[None, 0]], 'number_cards_under_2_5_s': [[None, 0]], 'number_styles': [[6, None]], 'office_passages': [[None, 2]], 'shots_labelled_pct': [[100, None]], 'hard_cuts_a_minute': [[None, 6]], 'pictures_without_text': [[None, 0]],
       'scenes_without_a_headline': [[None, 0]], 'cards_a_minute': [[15, None]], 'card_words_max': [[None, 30]], 'quote_cards': [[6, None]], 'founder_quotes_without_date_and_place': [[None, 0]], 'figure_scenes_without_a_source': [[None, 0]],
       'end_tail_s': [[8, 20], [5, 20], [15, 20]], 'thumbnail_words': [[2, 4], [None, 5], [None, 3]], 'thumbnail_b_words': [[2, 4], [None, 5], [None, 3]], 'title_characters': [[None, 60], [None, 40], [None, 100]], 'title_b_characters': [[None, 60], [None, 40], [None, 100]],
       'title_words': [[8, 12]], 'title_b_words': [[8, 12]], 'title_capital_words': [[None, 1], [None, 2]], 'title_b_capital_words': [[None, 1], [None, 2]]}      # a band loosened in the json is caught here: change both only after reading the page
for k, r in T.items():
    if r['kind'] == 'rule': ok([q['band'] for q in r['stated']] == PIN.get(re.sub('^(film|plan)_(?=.*hold)', '', k)), f'style_v7.json {k}: a value differs from the one read on the page: {[q["band"] for q in r["stated"]]}')
misses = spec[spec.index('## Where v7 does not meet our own rules'):spec.index('## Albert decides')]
for word in ('41 of the 123 scenes', '10 more scenes', '19 of the 123', '22 of the 31', '37.6 s', '162 words a minute', '7, of 2.0 minutes', '146 words', '6 sentences in a row', '6 and 7 words', 'Where our own pages disagree', '4 spoken amounts', '17.4 minutes', '3 office passages', 'no date or setting', '3 styles used'):
    ok(word in misses, f'STYLE_V7.md does not list a rule v7 misses: {word}')
ok(all(r['v7'] is not None and check.judge(r['v7'], r) == 'PASS' for r in T.values() if r['kind'] == 'proposal'), 'v7 is outside a band drawn around it')
for k in ('words', 'words_a_minute', 'hook_words', 'pictures', 'pictures_a_minute', 'pictures_a_paragraph', 'scenes', 'scenes_a_minute', 'scene_seconds_median', 'pictures_a_scene', 'portraits', 'film_hold_median_s',
          'film_photo_hold_longest_s', 'film_graphic_hold_median_s', 'film_graphic_hold_longest_s', 'office_passages', 'number_cards_under_2_5_s', 'number_cards', 'hook_seconds'):      # a figure changed on one page only
    v = T[k]['v7']; row = next(w for i, w in lines if i == T[k]['line']).replace(',', '')
    ok(any(re.search(rf'(?<![\d.]){re.escape(s)}(?![\d]|\.\d)', row) for s in {str(v), f'{v:g}', f'{v:.0f}'}) or k == 'office_passages' and 'Three' in row, f'STYLE_V7.md {T[k]["line"]} does not give the measured {k}: {v}')
for i, chk in boxes:
    if 'style_v7_check' in chk: ok(any(r['line'] == i and r['kind'] in ('rule', 'proposal') for r in T.values()), f'checklist {i} names style_v7_check, which measures nothing for it')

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

# ---- the six questions to Albert: each says what the rule is today and where it stands (31 Dec 2026: two did not, and a review round went on it)
for a in re.split(r'\n(?=- id: )', (ROOT / 'ops/asks.yaml').read_text()):
    if not re.match(r'- id: "style-v7-', a) or 'status: "open"' not in a: continue
    cited = re.findall(r'((?:channel|content/_template|pipeline/qa)/[A-Z_a-z0-9]+\.(?:md|py)):(\d+)', a)
    ok(re.search(r'ask: "[^"]*\btoday\b', a, re.I) and cited or 'STYLE_V7_RULES.md' in a, f'{a[7:40]}: does not say today\'s rule with its page and line, or point to the table that shows there is none')
    ok(not re.search(r'no rule (?:sets|of ours)?', a, re.I) or 'STYLE_V7_RULES.md' in a, f'{a[7:40]}: says there is no rule and does not point to the table')
    for f, n in cited: ok(f'{f}:{n}' in (ROOT / 'channel/STYLE_V7_RULES.md').read_text() or f in ('channel/POLICY.md', 'channel/RULES.md') and int(n) <= len((ROOT / f).read_text().splitlines()), f'{a[7:40]} cites {f}:{n}, which the table does not')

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
    ok(code == 0 and 'NOT MEASURED' in out and re.search(r'^FAIL +Kinds of graphic', out, re.M), f'a difference must be printed, and never exit 1: {code}\n{out[-400:]}')
    ok('Hard cuts' not in out, 'film-only rows are printed without the built pages')
    ok(check.measure(film(d, seconds=9.0))['plan_photo_hold_longest_s'] == 9.0 and re.search(r'^FAIL +Longest hold of a photograph', run(d)[1], re.M), 'a 9 s photograph is not a FAIL')
    ok(check.measure(film(d, file='same.jpg'))['pictures_used_twice'] == 19 and re.search(r'^FAIL +Times one picture is used', run(d)[1], re.M), 'a repeated picture is not a FAIL')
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

two = dict(kind='rule', v7=7, stated=[dict(says='about 5', band=[4, 6], about=True), dict(says='6 to 8', band=[6, 8]), dict(says='old', band=[1, 2], not_judged='replaced')])
for v, want in ((6, 'PASS'), (7, 'WARN'), (5, 'WARN'), (9, 'FAIL'), (None, 'NOT MEASURED')): ok(check.judge(v, two) == want, f'two pages: judge({v}) is not {want}')
ok(not check.true_miss(two) and check.true_miss(dict(two, v7=9)) and check.disagree(two), 'a rule is missed only when every stated value is missed')
ok(check.judge(17, T['film_minutes'], 'B') == 'PASS' and check.judge(17, T['film_minutes'], 'A') == 'WARN' and check.judge(18, T['film_minutes']) == 'FAIL', 'the length of a founder film is not read from its own blueprint')

for f in fails: print('FAIL', f)
print(f'test_style_v7: {len(fails)} failures'); sys.exit(1 if fails else 0)
