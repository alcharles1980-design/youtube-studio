#!/usr/bin/env python3
"""The v7 style: the page, the stage lists, the numbers and the examples agree with each other, and hold measured facts only (31 Dec 2026).
Five fresh reviews failed because these pages restated our own rules: a rule value or a verdict here is a failure."""
import contextlib, io, json, pathlib, re, sys, tempfile
ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'scripts'))
import rules_kb, style
fails = []


def ok(cond, what):
    if not cond: fails.append(what)


def out_of(fn, *a):
    b = io.StringIO()
    with contextlib.redirect_stdout(b): fn(list(a))
    return b.getvalue()


read = lambda p: (ROOT / p).read_text()
spec, lists, raw = read(style.SPEC), read(style.LISTS), read('channel/style_v7.json')
HONEST = ('v7 differs from several written rules; the comparison is being rebuilt (branch ops/style-v7-rules) and Albert will be asked; until then the written rules stay in force.')

# ---- facts only: no verdict, no limit, no rule page's value
ok(HONEST in spec, 'STYLE_V7.md has lost the line that says the written rules stay in force')
ok('not rules' in lists and 'rules.py stage <stage>' in lists, 'the stage lists do not say the existing rules stay in force')
VERDICT = re.compile(r'\b(?:PASS|WARN|FAIL|PROPOSAL|RULE|misses|meets|must|should|bands|at least|at most|or fewer|the rule is|minimum|maximum|limit)\b|- \[ \]|(?:RULES|SCRIPT_FLAWS|STRUCTURE|CHECKLIST|BENCHMARK|CONTENT_GUIDE|imagery_targets)\b')
def verdicts(text): return [l[:110] for l in text.splitlines() if (l.startswith('| v7.') or l.startswith('- v7.')) and VERDICT.search(l)]
for p, t in ((style.SPEC, spec), (style.LISTS, lists)): ok(not verdicts(t), f'{p} states a rule or a verdict: {verdicts(t)}')
ok(verdicts('- v7.21 -> scenes of 5 to 9 s; RULES R1') and verdicts('| v7.1 | 17:25 long; it misses 16 | a | b |') and not verdicts('- v7.21 -> 123 scenes'), 'the test does not see a restated rule')
for p in ('STYLE_V7_' + 'RULES', 'style_v7_' + 'check', 'check_' + 'modes', 'style-v7-' + 'misses', 'style-v7-' + 'bands', 'style-v7-' + 'portraits', 'style-v7-' + 'quotes', 'style-v7-' + 'card-time', 'style-v7-' + 'still-time'):
    hit = [str(f.relative_to(ROOT)) for d in ('channel', 'scripts', 'pipeline/qa', '.claude/agents', '.claude/skills', 'content/_template', 'docs', 'ops', 'memory', 'learning') for f in (ROOT / d).rglob('*') if f.suffix in ('.md', '.py', '.json', '.yaml', '.txt') and p in f.read_text(errors='ignore')]
    ok(not hit, f'{p} was taken out and is still named in {hit[:3]}')

# ---- the page: every line says what, where, and whose word
rows = {}
for l in spec.splitlines():
    if not l.startswith('| v7.'): continue
    c = [x.strip() for x in l.strip('| ').split(' | ')]
    ok(len(c) == 4 and all(c), f'{c[0]}: needs what was measured, where, and what it rests on'); ok(c[0] not in rows, f'{c[0]} is used twice')
    ok('Albert' in c[-1] or 'ours' in c[-1].lower(), f'{c[0]}: does not say whether it rests on his words or is ours'); rows[c[0]] = c[1]
ok(len(rows) > 50, 'the tables of STYLE_V7.md are gone')
num = lambda t: set(re.findall(r'(?<![\w.])\d+(?:\.\d+)?', re.sub(r'(?<=\d),(?=\d{3})', '', t)))

# ---- the numbers: the json, the page and the lists give the same value
T = json.loads(raw)['measures']
ok(len(T) > 50 and 'not rules' in raw, 'style_v7.json: numbers gone, or not marked as facts')
for k, r in T.items():
    ok(set(r) == {'line', 'what', 'v7'} and r['line'] in rows and isinstance(r['v7'], (int, float)), f'style_v7.json {k}: needs its line, its words and its v7 value, nothing else')
for k in ('film_minutes words words_a_minute hook_seconds hook_words chapters chapter_words_median chapter_words_max sentence_words_mean sentence_words_median sentences_with_a_figure_pct figures_in_a_sentence_max paragraphs_with_a_quote words_before_the_first_quote pictures '
          'pictures_a_minute pictures_a_paragraph scenes scenes_a_minute scene_seconds_median pictures_a_scene opening_changes_a_minute opening_pictures_a_minute changes_a_minute still_longest_chart_s still_longest_picture_s film_hold_median_s film_photo_hold_longest_s '
          'film_graphic_hold_median_s film_graphic_hold_longest_s card_seconds_median card_seconds_shortest graphic_pct graphic_kinds made_pct photograph_pct portraits wide_pct medium_pct close_pct outside_pct aerial_pct warm_pct cross_dissolve_pct cards_a_minute card_words_median '
          'card_words_max headline_words_median quote_words_max scenes_with_a_source_pct end_tail_s thumbnail_words title_characters title_b_characters').split():
    v = T[k]['v7']; want = {f'{v:g}', f'{v:.0f}', f'{v:.1f}'} if k != 'film_minutes' else {'17'}; got = num(rows[T[k]['line']])
    if k == 'graphic_pct': want |= {'22'}
    ok(want & got, f'STYLE_V7.md {T[k]["line"]} does not give the measured {k}: {v}')

# ---- the lists: a real agent and stage, a real line, and only numbers that line gives
heads = re.findall(r'^### ([a-z-]+) at ([a-z-]+)$', lists, re.M); reg = rules_kb.Registry(ROOT)
ok(len(heads) >= 12, 'stage lists are gone')
for agent, stage in heads:
    got = style.facts(agent, stage)
    ok(got and reg.stage_key(stage) == stage and 'STYLE_V7_CHECKLISTS.md' in read(f'.claude/agents/{agent}.md'), f'{agent} at {stage}: no lines, no such stage, or its card does not name the list')
    for l in got:
        m = re.fullmatch(r'- (v7\.\d+) -> (.+)', l)
        ok(m and m[1] in rows, f'{agent} at {stage}: not "- <line of STYLE_V7.md> -> <fact>": {l}')
        if m and m[1] in rows: ok(num(m[2]) <= num(rows[m[1]]), f'{agent} at {stage}, {m[1]}: gives {num(m[2]) - num(rows[m[1]])}, which STYLE_V7.md {m[1]} does not')
o = out_of(rules_kb.main, 'for', 'art-director', 'pictures')
ok('measured facts, not rules' in o and all(l in o for l in style.facts('art-director', 'pictures')) and style.facts('qc-inspector', 'render')[0] not in o, '`rules.py for` does not print the facts of that agent and stage, marked as facts')
ok(not any('STYLE_V7' in s or 'style_v7' in s for x in reg.items for s in x['source']), 'a measured fact is indexed as a rule')
ok(not any('style' in c for c in reg.get('V' + '7')['checks']), 'the film name is read as the voice flaw of that number')

import rules
F = 'V' + '7'      # his words about the film carry the voice flaw's id: rules.ids_in must not read them as that flaw (31 Dec 2026: the rules lint failed on his quote)
ok(rules.ids_in(f'"{F} is great"') == [] and rules.ids_in(f'{F} rising ends') == [F], 'his words about the film are read as a voice flaw')

# ---- the examples
ok(not style.problems(), f'examples: {style.problems()[:3]}')
for engine in (['fts5'] if rules_kb.has_fts5() else []) + ['python']:
    for q, want in (('founder quote across an empty scene', 'quote card'), ('document crop highlighted phrases', 'document crop'), ('painted portrait of the founder', 'portrait'), ('opening first 45 seconds', 'hook'),
                    ('thumbnail words and face', 'thumbnail'), ('bars chart to scale', 'figure card'), ('chapter bridge', 'chapter bridge'), ('map with a pin', 'map'), ('payoff paragraph', 'payoff')):
        ok(any(want in e['kind'] for e in style.find(q, k=3, engine=engine)), f'{engine}: "{q}" finds no {want} example in its first three')
    ok('v7.64' in [r[0] for r in style.measured('loudness peak music', engine=engine)], f'{engine}: the measured lines are not searched')
ok('EXAMPLE quote' in out_of(rules_kb.main, 'find', 'quote card over a scene'), '`rules.py find` prints no example')
ok('v7 measured, v7.' in out_of(style.main, 'find', 'quote card'), '`style.py find` prints no measured line')
with tempfile.TemporaryDirectory() as d: ok(style.find('quote', pathlib.Path(d)) == [] == style.facts('scout', 'research', d) == style.measured('quote', d), 'a repo with no style files is not an empty answer')

for f in fails: print('FAIL', f)
print(f'test_style_v7: {len(fails)} failures'); sys.exit(1 if fails else 0)
