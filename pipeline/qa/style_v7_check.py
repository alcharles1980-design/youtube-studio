#!/usr/bin/env python3
"""STYLE v7: how close is a video to the finished SpaceX v7 (channel/STYLE_V7.md)? A report, NOT a gate: it never exits 1 on a difference
(exit 2 = the video cannot be read). Albert, 31 Dec 2026 02:42 ET: "we need to follow our latest video spcx v7 style in every sense and aspect".

  python3 pipeline/qa/style_v7_check.py content/<folder>                 one line per measure: PASS | WARN | FAIL, the rule, v7
      --work WORK      every time (length, rates, scenes, holds, cards) is the film's own, read from the pages that were filmed; without it, the plan's estimates
      --pace FILE      still stretches and changes after the hook: the saved output of  pace_probe.py finished VIDEO --video-dir content/<folder>
      --opening FILE   the same for the first 45 s: the saved output of  pace_check.py VIDEO --opening --dur 45
      --numbers        only the measurements, as JSON
  python3 pipeline/qa/style_v7_check.py --table                          channel/STYLE_V7_RULES.md: every number, the rule that covers it, whether v7 meets it

Reads visuals/SCENES.yaml, visuals/shots.json (or the plan's own `shot:`), voice/lines.json, voice/hook_durs.json and metadata.json; it writes nothing.
channel/style_v7.json is the one place the numbers live. Where a rule exists the row is judged by that rule and nothing else, so v7 itself can miss it; a band
of ours stands only where no rule was found (PROPOSAL, NOT IN FORCE). PASS = as the rule says, WARN = outside an "about" or advice rule or near a proposal's band,
FAIL = outside. No data prints NOT MEASURED, never PASS."""
import collections, json, pathlib, re, statistics, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

ROOT = pathlib.Path(__file__).resolve().parents[2]
TARGETS = ROOT / 'channel/style_v7.json'
OPENING_S = 45.0
SCENE_S = (5.0, 9.0)      # a scene of one thought (RULES, the pace rule's line of 28 Dec 2026)
CARD_S = 2.45      # "about 2.5 s" (SCRIPT_FLAWS P27), less the two frames a card leaves before its picture
AMOUNT = re.compile(r'(?<![\w.])\$?\d[\d,.]*\s*(?:%|percent\b|per cent\b|(?:thousand|million|billion|trillion|dollars?|cents?|gigawatts?|bn|m|GW)\b)|\$\d', re.I)      # a figure with a unit: money, a share, a size. Dates, years and counts of things are not
QUOTED = re.compile(r'["\u201c]([^"\u201c\u201d]+)["\u201d]')


def n_words(text): return len(re.findall(r"[^\s/]*[A-Za-z0-9][^\s/]*", str(text or '')))
def r(x, n=1): return None if x is None else round(x, n)
def share(part, whole): return r(100 * part / whole) if whole else None


def load(video):
    import yaml
    f = video / 'visuals/SCENES.yaml'
    if not f.is_file(): raise ValueError(f'no {f}: this check reads scene films only')
    d = yaml.load(f.read_text(), Loader=getattr(yaml, 'CSafeLoader', yaml.SafeLoader))
    if not isinstance(d, dict) or not d.get('scenes'): raise ValueError(f'{f} holds no scenes')
    return d


def film_times(work):
    """-> [(start, seconds, transition, is a full-frame graphic, seconds its text card is up or None)] of every picture on the video clock, from the built hook and body pages."""
    out, end = [], 0.0
    for page, meta in (('hook.html', 'hook_meta.json'), ('page.html', 'meta.json')):
        f = pathlib.Path(work) / page
        if not f.is_file(): raise ValueError(f'no {f}')
        s = f.read_text(); i = s.find('const BEATS=')
        if i < 0: raise ValueError(f'{f} holds no BEATS')
        beats = json.JSONDecoder().raw_decode(s[i + len('const BEATS='):])[0]
        t0 = json.loads((f.parent / meta).read_text()).get('T0', 0.0) if (f.parent / meta).is_file() else end
        for b in beats:
            bg = next((e for e in b.get('add', []) if e.get('k') == 'bgm'), None)
            card = next((e for e in b.get('add', []) if e.get('k') in ('tag', 'qcard', 'label')), None)
            if bg: out.append((t0 + b['t0'], b['dur'], bg.get('tr', 'dis'), bool(bg.get('soft')), card['t1'] - card['t0'] if card and 't1' in card else None)); end = t0 + b['t0'] + b['dur']
    return out


def script_numbers(video, minutes):
    f = video / 'voice/lines.json'
    if not f.is_file(): return {}
    L = json.loads(f.read_text()); by, order, paras = collections.Counter(), [], collections.defaultdict(list)
    for x in L:
        if x['sec'] not in order: order.append(x['sec'])
        by[x['sec']] += n_words(x['text']); paras[x['p']].append(x['text'])
    chapters = [s for s in order if re.match(r'Chapter \d', s)]; total = sum(by.values()); quotes, first, seen = [], None, 0
    for p in sorted(paras):
        t = ' '.join(paras[p]); q = QUOTED.findall(t)
        if q and first is None: first = seen + n_words(t[:t.find(q[0])])
        if q: quotes.append(p)
        seen += n_words(t)
    figs = [len(re.findall(r'\d[\d,.]*', x['text'])) for x in L]; said = collections.Counter(); size = [n_words(x['text']) for x in L]
    for x in L: said[x['sec']] += len(AMOUNT.findall(x['text']))
    f = video / 'voice/hook_durs.json'; hook = sum(json.loads(f.read_text())['durs']) if f.is_file() else by.get('Hook', 0) / (total / minutes) * 60 if minutes and total else None
    return {'words': total, 'words_a_minute': r(total / minutes) if minutes else None, 'hook_words': by.get('Hook'), 'chapters': len(chapters),
            'chapter_words_median': r(statistics.median(by[c] for c in chapters)) if chapters else None, 'chapter_words_max': max((by[c] for c in chapters), default=None),
            'chapter_minutes_median': r(statistics.median(by[c] for c in chapters) / (total / minutes)) if chapters and minutes else None, 'hook_seconds': r(hook),
            'amounts_a_chapter_median': r(statistics.median(said[c] for c in chapters)) if chapters else None, 'sentences_8_to_25_words_pct': share(sum(8 <= w <= 25 for w in size), len(size)),
            'sentence_words_median': r(statistics.median(n_words(x['text']) for x in L)), 'paragraphs_with_a_quote': len(quotes),
            'words_before_the_first_quote': first, 'sentences_with_a_figure_pct': share(sum(1 for n in figs if n), len(figs)), 'figures_in_a_sentence_max': max(figs)}


def pace_of(path, part='body'):
    """-> (changes a minute, longest still seconds) from a saved pace_check.py output."""
    s = pathlib.Path(path).read_text(); a = re.search(r'= ([\d.]+) a minute', s); b = re.search(r'longest stretch without a change: ([\d.]+) s', s)
    if a and b and part == 'opening' and re.search(r'^PACE: ', s, re.M) and 'target <= 4 s' in s: return float(a[1]), float(b[1])
    if part == 'opening': raise ValueError(f'{path} is not an output of pace_check.py --opening')
    if not a or not b or 'PACE FINISHED RENDER:' not in s: raise ValueError(f'{path} is not an output of pace_probe.py finished (a bare pace_check.py run knows nothing of the 6 s and 12 s a scene film may stand)')
    return float(a[1]), float(b[1])


def measure(video, work=None, pace=None, opening=None):
    """-> {measure: number or None}. Nothing is judged here."""
    video = pathlib.Path(video); d = load(video); S = d['scenes']; P = [(s, p) for s in S for p in s['pictures']]; n = len(P)
    film = film_times(work) if work else None
    if film is not None and len(film) != n: raise ValueError(f'the built pages in {work} hold {len(film)} pictures and the plan {n}: not the same film')
    tail = float((d.get('end') or {}).get('tail_s') or 0); D = [x[1] for x in film] if film else [float(p['seconds']) for _, p in P]
    if film: D[-1] -= tail
    of_scene = {}
    for (s, _), x in zip(P, D): of_scene[s['scene']] = of_scene.get(s['scene'], 0) + x
    seconds = sum(D); minutes = seconds / 60; m = {'minutes': r(minutes, 2)}
    m.update(script_numbers(video, minutes))
    text = lambda p: p.get('text') or {}; full = lambda p: p.get('layout', 'photo') not in ('photo', 'quote')
    paragraphs = len({s['paragraph'] for s in S}); files = [p['file'] for _, p in P]
    m.update(pictures=n, pictures_a_minute=r(n / minutes), pictures_a_paragraph=r(n / paragraphs), scenes=len(S), scenes_a_minute=r(len(S) / minutes),
             scene_seconds_median=r(statistics.median(of_scene.values())),
             scenes_over_9_s=sum(x > SCENE_S[1] + .05 for x in of_scene.values()), scenes_under_5_s=sum(x < SCENE_S[0] - .05 for x in of_scene.values()), scenes_not_2_or_3_pictures=sum(len(s['pictures']) not in (2, 3) for s in S),
             pictures_a_scene=r(n / len(S)), pictures_used_twice=len(files) - len(set(files)))
    at = open_n = 0.0
    for x in D:
        if at < OPENING_S: open_n += 1
        at += x
    m['opening_pictures_a_minute'] = r(open_n / (OPENING_S / 60))
    # what is on screen
    m['graphic_pct'] = share(sum(full(p) for _, p in P), n)
    m['graphic_kinds'] = len({k for _, p in P for k in [graphic_kind(p)] if k})
    credit = [str(p.get('credit', '')) for _, p in P]
    m['made_pct'] = share(sum(c.startswith('ILLUSTRATION') for c in credit), n); m['photograph_pct'] = share(sum(c.startswith('Photo') for c in credit), n)
    m['portraits'] = sum(c.startswith('PAINTED') for c in credit)
    m['pictures_without_text'] = sum(not text(p).get('words') for _, p in P); m['scenes_without_a_headline'] = sum(not s.get('headline') for s in S)
    W = [n_words(text(p)['words']) for _, p in P if text(p).get('words')]; plain = [n_words(text(p)['words']) for _, p in P if text(p).get('words') and text(p).get('type') != 'quote']
    m['card_words_median'] = r(statistics.median(plain)) if plain else None; m['card_words_max'] = max(plain, default=None); m['cards_a_minute'] = r(len(W) / minutes)
    m['headline_words_median'] = r(statistics.median(n_words(s['headline']) for s in S if s.get('headline')))
    m['quote_cards'] = sum(text(p).get('type') == 'quote' for _, p in P); m['quote_words_max'] = max((n_words(text(p)['words']) for _, p in P if text(p).get('type') == 'quote'), default=None)
    m['quotes_with_name_date_place_pct'] = share(sum(all(text(p).get(k) for k in ('who', 'when', 'where')) for _, p in P if text(p).get('type') == 'quote'), m['quote_cards'])
    m['scenes_with_a_source_pct'] = share(sum(bool(s.get('source_line')) for s in S), len(S))
    figure = lambda p: text(p).get('type') in ('figure', 'sum', 'small chart') or graphic_kind(p) in ('bars', 'terms', 'rings', 'number', 'compare')
    m['figure_scenes_without_a_source'] = sum(any(figure(p) for p in s['pictures']) and not s.get('source_line') for s in S)
    # shot labels
    import shot_kind; L = shot_kind.labels_of(video)
    shot = [p.get('shot') or L.get(pathlib.Path(p['file']).stem) for _, p in P]; shot = [x for x in shot if x]
    m['shots_labelled_pct'] = share(len(shot), n)
    office = re.compile('|'.join(re.escape(w) for w in shot_kind.ip.targets()['r19']['v5']['office_words']), re.I)
    if shot: m['office_passages'] = len({s['paragraph'] for s, p in P if office.search(str((p.get('shot') or L.get(pathlib.Path(p['file']).stem) or {}).get('setting') or ''))})
    try: styles = {s.get('number_style') for s in shot_kind.ip.plan(video)['steps']} & set(shot_kind.ip.targets()['r19']['v5']['number_styles'])
    except Exception: styles = None      # a plan the picture checks cannot read: not measured
    m['number_styles'] = len(styles) if styles is not None else None
    if len(shot) >= 0.9 * n:
        for field, value in (('framing', 'wide'), ('framing', 'medium'), ('framing', 'close'), ('place', 'outside'), ('angle', 'aerial'), ('tone', 'warm')):
            m[f'{value}_pct'] = share(sum(x.get(field) == value for x in shot), len(shot))
    # how long a picture holds
    m['end_tail_s'] = tail; key = 'film' if film else 'plan'
    holds = [(x, full(p)) for x, (_, p) in zip(D, P)]
    a = sorted(h for h, _ in holds); photo = [h for h, g in holds if not g]; graph = [h for h, g in holds if g]
    m[f'{key}_hold_average_s'] = r(sum(a) / len(a), 2)
    m.update({f'{key}_hold_median_s': r(statistics.median(a)), f'{key}_hold_shortest_s': r(a[0]), f'{key}_photo_hold_longest_s': r(max(photo)), f'{key}_graphic_hold_median_s': r(statistics.median(graph)) if graph else None,
              f'{key}_graphic_hold_longest_s': r(max(graph)) if graph else None})
    if film:
        c = collections.Counter(x[2] for x in film); m['hard_cuts'] = c['cut'] - (film[0][2] == 'cut'); m['hard_cuts_a_minute'] = r(m['hard_cuts'] / minutes); m['cross_dissolve_pct'] = share(c['dis'], n)
        cards = [(up, x) for up, x, (_, p) in zip((x[4] for x in film), D, P) if up is not None and text(p).get('words') and (text(p).get('type') in ('figure', 'sum', 'small chart') and re.search(r'\d', str(text(p)['words'])) or AMOUNT.search(str(text(p)['words'])))]
        m['number_cards'] = len(cards); m['number_cards_under_2_5_s'] = sum(up < CARD_S for up, _ in cards); m['number_pictures_under_2_5_s'] = sum(x < CARD_S for _, x in cards)
        up = [x[4] for x in film if x[4] is not None]; m['card_seconds_median'] = r(statistics.median(up), 2) if up else None
    if pace: m['changes_a_minute'], m['longest_still_s'] = pace_of(pace)
    if opening: m['opening_changes_a_minute'], m['opening_longest_still_s'] = pace_of(opening, 'opening')
    m['film_minutes'] = r(minutes + tail / 60, 2)
    # the package
    f = video / 'metadata.json'
    if f.is_file():
        M = json.loads(f.read_text()); name = (M.get('name_in_thumbnails') or '').strip()
        if name: m['founder_quotes_without_date_and_place'] = sum(text(p).get('type') == 'quote' and not all(text(p).get(k) for k in ('who', 'when', 'where'))
                                                                 and (str(text(p).get('who') or '') + ' ' + str(text(p)['words']).split('"')[0]).lower().find(name.lower()) >= 0 for _, p in P)
        for k, name in (('thumbnail_text', 'thumbnail_words'), ('thumbnail_b_text', 'thumbnail_b_words')): m[name] = n_words(M[k]) if M.get(k) else None
        for k, name in (('title', 'title_characters'), ('title_b', 'title_b_characters')): m[name] = len(M[k]) if M.get(k) else None
    return m


def graphic_kind(p):
    g = p.get('graphic') or {}
    if g.get('kind') == 'who_paid': return 'payers'
    for k in ('bars', 'terms', 'rings', 'points', 'places', 'list', 'lines'):
        if k in g: return k
    return g.get('design')


def judge(value, row):
    """band [low, high]: PASS inside it; limit [low, high]: FAIL outside it; None = no bound on that side."""
    if value is None: return 'NOT MEASURED'
    out = lambda b: (b[0] is not None and value < b[0]) or (b[1] is not None and value > b[1])
    return 'FAIL' if row.get('limit') and out(row['limit']) else 'WARN' if out(row['band']) else 'PASS'


def cites(row):
    """-> "channel/RULES.md:9, ...": where the row's rule stands now. The json keeps the page and the rule's own words, so a moved line is still found; words that are gone say so."""
    out = []
    for q in row.get('rule') or []:
        f = ROOT / q['page']; hit = next((n for n, l in enumerate(f.read_text().splitlines(), 1) if q['words'] in l), None) if f.is_file() else None
        out.append(f"{q['page']}:{hit}" if hit else f"{q['page']} (the words are gone: read the page again)")
    return ', '.join(dict.fromkeys(out))


FILM_ONLY = ('hard_cuts_a_minute', 'cross_dissolve_pct', 'number_cards_under_2_5_s', 'number_pictures_under_2_5_s')      # need --work
ASKED = ('changes_a_minute', 'longest_still_s', 'opening_changes_a_minute', 'opening_longest_still_s')      # need --pace or --opening


def compare(m, targets):
    """-> [(verdict, measure, this video, v7, the row)]: the judged rows only (rule and proposal). Rows that need the film are left out when it was not given."""
    skip = 'film_' if any(k.startswith('plan_') for k in m) else 'plan_'; rows = []
    for k, row in targets['measures'].items():
        if 'band' not in row or k.startswith(skip + 'hold') or k.startswith((skip + 'photo', skip + 'graphic')) or (skip == 'film_' and k in FILM_ONLY) or (k in ASKED and k not in m): continue
        rows.append((judge(m.get(k), row), k, m.get(k), row['v7'], row))
    return rows


def bounds(row):
    a, b = row['band']; return f'{a} or more' if b is None else f'{b} or fewer' if a is None else f'{a} to {b}' if a != b else str(a)


def table(targets):
    """The page channel/STYLE_V7_RULES.md: every number of the json and of this file, the rule that covers it, and whether v7 meets it."""
    M = targets['measures']; out = []; say = {'PASS': 'yes', 'WARN': 'no, near', 'FAIL': 'NO'}
    for n, (k, row) in enumerate(M.items(), 1):
        c = cites(row); kind = row['kind']; clock = ' (film)' if k.startswith('film_') else ' (plan)' if k.startswith('plan_') else ''
        by = row.get('judged_by'); note = f"; judged by \"{M[by]['what']}\"" if by else ''
        rule = {'rule': row.get('says', ''), 'covered': row.get('says', '') + note}.get(kind, 'none found' + (f": {row['near']}" if row.get('near') else ''))
        if kind == 'proposal': rule += f'. Our band, PROPOSAL, NOT IN FORCE: {bounds(row)}'
        if kind == 'count': rule = 'a count, not judged: ' + row['near']
        meets = say[judge(row['v7'], row)] if kind == 'rule' else '-'
        out.append(f"| {n} | {row['what']}{clock} | {c or '-'} | {rule} | {row['v7']} | {meets} |")
    for k, c in targets['constants'].items(): n += 1; out.append(f"| {n} | In the check itself, {k}: {c['what']} | {cites(c) or '-'} | {c['says'] or 'none: a setting of the tool'} | uses {c['value']} | - |")
    kinds = collections.Counter(r['kind'] for r in M.values()); kc = sum(bool(c['rule']) for c in targets['constants'].values())
    head = f"""# Every number of the v7 style and the rule that covers it (31 Dec 2026)

Made by `python3 pipeline/qa/style_v7_check.py --table` from `channel/style_v7.json`; do not edit by hand. The page that explains the style: `channel/STYLE_V7.md`.
**Where a rule exists, it is the only judge; v7 may miss it and the rule stays.** A band of ours appears only where no rule was found, and it is not in force.
Read end to end for this table, besides the look-up: RULES, SCRIPT_FLAWS, QUALITY_STANDARD, STORY_STANDARD, BENCHMARK, STYLE, PACKAGING, CHECKLIST, STRUCTURE, FIRST_CUT, voice and the company blueprint. Line numbers are looked up when the page is made.

{n} rows: {kinds['rule'] + kinds['covered'] + kc} covered by an existing rule ({kinds['rule']} judged by it, {kinds['covered']} judged in another row, {kc} settings of the check), {kinds['proposal']} with no rule (our proposals), {kinds['count'] + len(targets['constants']) - kc} counts and tool settings.

| # | What is measured | Rule, page and line | What the rule says | v7 | Meets it |
|---|---|---|---|---|---|
"""
    return head + '\n'.join(out) + '\n'


def main(argv=None):
    a = list(sys.argv[1:] if argv is None else argv); opt = {}
    if a == ['--table']: print(table(json.loads(TARGETS.read_text())), end=''); return 0
    for name in ('--work', '--pace', '--opening'):
        if name not in a: continue
        i = a.index(name)
        if i + 1 >= len(a): print(__doc__); return 2
        opt[name] = a[i + 1]; del a[i:i + 2]
    work, pace, opening = (opt.get(k) for k in ('--work', '--pace', '--opening'))
    numbers = '--numbers' in a; a = [x for x in a if x != '--numbers']
    if len(a) != 1 or a[0].startswith('-'): print(__doc__); return 2
    try: m = measure(a[0], work, pace, opening); T = None if numbers else json.loads(TARGETS.read_text())
    except (ValueError, OSError, KeyError, TypeError) as e: print(f'STYLE v7: cannot measure {a[0]}: {e!r}'); return 2
    if numbers: print(json.dumps(m, indent=1)); return 0
    rows = compare(m, T); c = collections.Counter(x[0] for x in rows)
    print(f'STYLE v7 (a report, not a gate; it stops nothing): {pathlib.Path(a[0]).resolve().name}, times from the {"built pages" if work else "plan"}')
    for kind, title in (('rule', 'Existing rules, in force:'), ('proposal', 'No rule found; our bands, PROPOSALS, NOT IN FORCE, awaiting Albert:')):
        print(title)
        for v, k, x, v7, row in rows:
            if row['kind'] != kind: continue
            print(f'{v:<13}{row["what"]}: {"-" if x is None else x} | ' + (f'rule: {row["says"]} ({cites(row)})' if kind == 'rule' else f'band: {bounds(row)}') + f' | v7 {v7} | STYLE_V7.md {row["line"]}')
    by = lambda kind: ', '.join(f'{sum(1 for x in rows if x[0] == v and x[4]["kind"] == kind)} {v}' for v in ('PASS', 'WARN', 'FAIL', 'NOT MEASURED'))
    print(f'STYLE v7: rules {by("rule")}; proposals {by("proposal")}'); return 0


if __name__ == '__main__': sys.exit(main())
