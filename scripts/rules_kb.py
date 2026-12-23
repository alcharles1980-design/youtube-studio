#!/usr/bin/env python3
"""The rules knowledge base (23 Dec 2026; docs/RULES_KB.md): every rule, lesson and checklist line, filtered or searched.

The rule pages keep the text. rules/meta.jsonl keeps the metadata beside it (append-only; the last line for an id wins).
The registry is built in memory from the two at every call, so there is no generated file to go stale.

  rules.py for <agent> <stage> [--json]                 every rule for the stage, plus the cross-cutting ones (filtering, no ranking)
  rules.py find "<words>" [--domain d] [--stage s] [--k 10] [--json]     keyword search (SQLite FTS5 BM25)
  rules.py show <id>                                    one rule: every line that states it, with page and metadata
  rules.py coverage [--json]                            rules with no enforcing check, by domain
  rules.py guesses                                      records whose domain or stage is a low-confidence guess
  rules.py seed                                         append a guessed record for every line that has none
  rules.py eval                                         the retrieval test set (rules/retrieval_eval.json)
"""
import sys, re, json, math, pathlib, hashlib, importlib.util, datetime

ROOT = pathlib.Path(__file__).resolve().parent.parent


def _load_rules():
    spec = importlib.util.spec_from_file_location('rules_for_kb', pathlib.Path(__file__).resolve().parent / 'rules.py')
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m


rules = _load_rules()
META = 'rules/meta.jsonl'
EVAL = 'rules/retrieval_eval.json'
PASS_RECALL = 0.9

DOMAINS = ['infra', 'ship', 'money', 'agents', 'content', 'script', 'facts', 'audio', 'imagery', 'presentation',
           'packaging', 'safety', 'rights', 'research', 'publish']
DOMAIN_ALIAS = {'voice': 'audio', 'style': 'presentation', 'policy': 'safety'}
DOMAIN_WORDS = {
    'infra': r'\brestart|heavy lock|heavylock|\bdisk\b|\bcloud\b|hugging ?face|\bjobs?\b|chunk|ffmpeg|\bCPU|\bGPU|watchdog|workflow|GitHub|runner|encoder|cache|machine',
    'ship': r'\bship(?:\.sh|ped|ping)?\b|pull request|\bmerge|\bbranch\b|\bcommit|\bpush(?:ed)?\b|\bCI\b|handoff|retro|worktree',
    'money': r'\$\s?\d|\bspend|\bcosts?\b|budget|\bpaid\b|\bprice|\bbrake\b',
    'agents': r'\bagents?\b|showrunner|sub-?agent|\blease|orchestrator|session file',
    'content': r'\bstory\b|\bviewer|\btopic|\bhook\b|\bopening\b|outline|chapter',
    'script': r'\bscript|sentence|\bwords?\b|narration|cold review|\bsay\b',
    'facts': r'\bfacts?\b|\bsource|\bclaim|\bfigure|\bnumbers?\b|\bdated\b|\bquote|filing',
    'audio': r'\bvoice|\baudio|loudness|LUFS|pronounc|\btakes?\b|listen|kokoro|chatterbox|whisper|\bspoken\b|\bmusic\b|\bsound\b',
    'imagery': r'\bpictures?\b|\bimages?\b|\bphotos?\b|\bscenes?\b|\barchive\b|\bclips?\b|footage|\bdrawn\b|background|thumbnail',
    'presentation': r'\bpace\b|\bcards?\b|\bcharts?\b|layout|\bframe\b|motion|\bcamera\b|animation|overlay|\bstyle\b|font|colou?r|\bscreen\b|caption',
    'packaging': r'\btitles?\b|thumbnail|\bdescription|\bhashtags?|\btags\b|packag',
    'safety': r'\bsafety|polic|disclos|\blabel\b|altered|synthetic|\badvice\b|secret|\bkeys?\b|live orders?|compliance|monetis',
    'rights': r'copyright|licen[cs]|\brights\b|\blogos?\b|fair use',
    'research': r'\bresearch|\brival|competitor|\bstudy\b|backtest',
    'publish': r'\bpublish|\bupload|analytics|retention|scoreboard|A/B',
}
PAGE_DOMAINS = {'RULES.md': ['content'], 'SCRIPT_FLAWS.md': ['script'], 'PILOT_LESSONS.md': ['content'], 'CHECKLIST.md': ['content'],
                'AGENT_STANDARDS.md': ['agents'], 'PRODUCTION_PROCESS.md': ['agents'], 'ENGINE.md': ['agents'], 'AGENTS.md': ['agents'],
                'CLAUDE.md': ['agents'], 'POLICY.md': ['safety'], 'RIGHTS.md': ['rights'], 'STYLE.md': ['presentation'], 'voice.md': ['audio'],
                'VALUE.md': ['content'], 'PACKAGING.md': ['packaging'], 'QUALITY_STANDARD.md': ['content']}
LETTER_DOMAIN = {'F': 'script', 'M': 'script', 'N': 'facts', 'V': 'audio', 'P': 'imagery'}
# stage keys for the rules R14 on (rules.RULE_STAGE has R1-R13 and R20)
RULE_STAGE = dict(rules.RULE_STAGE, R14='outline', R15='pictures', R16='script', R17='pictures', R18='pictures', R19='pictures', R21='every')
STAGE_OWNERS = {'start': ['showrunner'], 'research': ['scout', 'source-researcher', 'researcher'], 'outline': ['story-editor'],
                'script': ['scriptwriter', 'fact-checker'], 'cold-review': ['cold-reviewer'], 'opening': ['render-engineer', 'art-director'],
                'lines': ['voice-producer'], 'pictures': ['art-director', 'qc-inspector'], 'voice': ['voice-producer'],
                'opening-test': ['cold-reviewer', 'showrunner'], 'render': ['render-engineer', 'qc-inspector'],
                'package': ['packager', 'compliance-officer'], 'store': ['render-engineer'], 'publish': ['analyst']}
# pseudo-stages for work with no video: everything in these domains, whatever its stage
WORK_STAGES = {'ship': {'ship', 'money', 'safety'}, 'infra': {'infra', 'money', 'safety'}}
# reference pages: searchable with `find`; not listed by `for` (hard-rule sections of the two entry files are listed)
REFERENCE = ['channel/POLICY.md', 'channel/RIGHTS.md', 'channel/STYLE.md', 'channel/voice.md', 'channel/VALUE.md',
             'channel/PACKAGING.md', 'channel/QUALITY_STANDARD.md']
HARD = [('AGENTS.md', r'^Non-negotiable rules'), ('.claude/CLAUDE.md', r'^Hard rules')]
SUBRULE = re.compile(r'^- \*\*(R\d+[a-z])\b\s*([^*]*)\*\*(.*)')
CHECK_NAME = re.compile(r'\b((?:test_)?[a-z0-9_]+?)(?:\.py)?\b')
MONTHS = 'Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec'.split()


def agents_list(root):
    return sorted(p.stem for p in (root / '.claude/agents').glob('*.md'))


# ---------------------------------------------------------------- units
def bullets(path, only_head=None):
    """-> [(heading, line number, text)]: top-level bullets, table rows and paragraphs, continuation lines joined."""
    out, head, last = [], '', None
    for n, raw in enumerate(path.read_text().splitlines(), 1):
        h = re.match(r'#{1,3}\s+(.*)', raw)
        if h: head, last = h.group(1).strip(), None; continue
        if not raw.strip(): last = None; continue
        if only_head and not re.search(only_head, head): continue
        if raw.startswith('|'):
            c = rules.cells_of(raw)
            last = None
            if c and not re.match(r'^:?-{2,}', c[0]): out.append([head, n, ' | '.join(c)])
            continue
        b = re.match(r'(?:[-*]|\d+\.)\s+(?:\[[ x~]\]\s+)?(.*)', raw)
        if b: last = [head, n, b.group(1)]; out.append(last)
        elif last is not None: last[2] += ' ' + raw.strip()
        else: last = [head, n, raw.strip()]; out.append(last)
    return out


def all_units(root):
    """-> (units, groups, order). The seven rule pages grouped as CURRENT_RULES groups them, then RULES sub-rules, hard rules and reference pages."""
    units, prim, groups, order = rules.build_model(root)
    rec = rules.records(root)
    for u in units:
        u.scope = 'rule'
        if u.kind == 'rule' and u.own_id in rec: u.body = re.sub(r'^##\s+', '', rec[u.own_id])
    def add(u, key, scope):
        u.scope = scope
        units.append(u)
        if key not in groups: groups[key] = []; order.append(key)
        groups[key].append(u)
    p = root / 'channel/RULES.md'
    if p.is_file():
        for head, n, text in bullets(p):
            m = SUBRULE.match('- ' + text)
            if not m: continue
            u = rules.Unit('RULES.md', head, n, (m.group(2) + m.group(3)).strip(' :'), 'subrule', own_id=m.group(1))
            parent = re.match(r'R\d+', m.group(1)).group(0)
            u.stage = RULE_STAGE.get(parent); add(u, u.own_id, 'rule')
    for rel, rx in HARD:
        p = root / rel
        if p.is_file():
            for head, n, text in bullets(p, rx):
                u = rules.Unit(p.name, head, n, text, 'hard'); u.stage = 'every'; u.rel = rel; add(u, f'~{rel}:{n}', 'rule')
    for rel in REFERENCE:
        p = root / rel
        if p.is_file():
            for head, n, text in bullets(p):
                if len(text.split()) < 5: continue
                u = rules.Unit(p.name, head, n, text, 'ref'); u.stage = None; add(u, f'~{rel}:{n}', 'reference')
    seen = {}
    for u in units:
        base = rules.unit_id(u)
        seen[base] = seen.get(base, 0) + 1
        u.uid = base if seen[base] == 1 else f'{base}~{seen[base]}'
    return units, groups, order


def rel_of(u):
    if getattr(u, 'rel', None): return u.rel
    return f'channel/{u.src}'


def text_of(u):
    return getattr(u, 'body', None) or u.full()


# ---------------------------------------------------------------- metadata
def read_meta(root):
    """-> {id: record}; a later line for the same id adds to or changes the earlier one (append-only revisions)."""
    out = {}
    p = root / META
    if p.is_file():
        for n, line in enumerate(p.read_text().splitlines(), 1):
            if not line.strip(): continue
            try: r = json.loads(line); i = r['id']
            except (ValueError, KeyError): sys.exit(f'rules: {META}:{n} is not a JSON record with an id')
            out[i] = dict(out.get(i, {}), **r)
    return out


def first_date(text):
    m = re.search(rf'\b(\d{{1,2}})\s+({"|".join(MONTHS)})[a-z]*\s+(20\d\d)', text)
    if not m: return None
    return f'{m.group(3)}-{MONTHS.index(m.group(2)) + 1:02d}-{int(m.group(1)):02d}'


def guess(u, names, corrections):
    """A seeded record: domain, stage and agent from the page, the id letter and the words. Marked guessed."""
    text = f'{u.head} {text_of(u)}'
    hits = [(len(set(m.lower() for m in re.findall(rx, text, re.I))), d) for d, rx in DOMAIN_WORDS.items()]
    domains = [d for n, d in sorted(hits, key=lambda x: (-x[0], x[1])) if n][:3]
    letter = LETTER_DOMAIN.get(u.own_id[0]) if u.kind == 'flaw' and u.own_id else None
    if letter: domains = [letter] + [d for d in domains if d != letter][:2]
    dom_conf = 'high' if (letter or (hits and max(hits)[0] >= 2)) else ('medium' if domains else 'low')
    if not domains: domains = PAGE_DOMAINS.get(u.src, ['content'])
    stage = u.stage
    if u.kind in ('rule', 'subrule'): stage = RULE_STAGE.get(re.match(r'R\d+', u.own_id).group(0)) or stage
    mapped = u.kind in ('rule', 'subrule', 'hard') or (u.kind == 'flaw' and u.own_id[0] in 'FMNV') or u.kind == 'standard' \
        or any(re.search(rx, u.head.lower()) for rx, _ in rules.HEAD_MAP.get(u.src, []))
    if u.scope == 'reference': stages, st_conf = [], 'high'
    elif stage: stages, st_conf = [stage], 'high' if mapped else 'low'
    else: stages, st_conf = ['every'], 'low'
    agents = [a for a in names if re.search(rf'(?<![\w-]){re.escape(a)}(?![\w-])', text)]
    if stages and stages[0] != 'every':
        agents = sorted(set(agents) | (set(STAGE_OWNERS.get(stages[0], [])) & set(names)))
    r = dict(id=u.uid, src=rel_of(u), domains=domains, stages=stages, agents=agents, date=first_date(text_of(u)),
             guessed=True, confidence=dict(domain=dom_conf, stage=st_conf))
    if u.own_id and re.search(rf'\b{u.own_id}\b', corrections): r['words_ref'] = 'memory/CORRECTIONS.md'
    elif re.search(r'\bAlbert\b', text_of(u)): r['words_ref'] = f'{rel_of(u)} (the line names him)'
    return r


# ---------------------------------------------------------------- the registry
class Registry:
    def __init__(self, root=ROOT):
        self.root = root = pathlib.Path(root)
        self.units, self.groups, self.order = all_units(root)
        meta = read_meta(root)
        names = agents_list(root)
        cf = root / 'memory/CORRECTIONS.md'
        corrections = cf.read_text() if cf.is_file() else ''
        for u in self.units:
            u.recorded = u.uid in meta
            u.meta = meta.get(u.uid) or guess(u, names, corrections)
        self.orphans = sorted(set(meta) - {u.uid for u in self.units})
        self.enf = rules.Enforcers(root)
        self.check_files = {f.stem for pat in ('pipeline/qa/*.py', 'tests/*.py', 'scripts/*.py') for f in root.glob(pat)}
        self.items = [self._item(k) for k in self.order]
        blob = json.dumps([[i['id'], i['text'], i['status'], i['stages'], i['domains'], i['agents']] for i in self.items], sort_keys=True)
        self.version = hashlib.sha1(blob.encode()).hexdigest()[:10]

    def _item(self, key):
        us = self.groups[key]
        live = [u for u in us if not u.out]
        use = live or us
        ident = bool(re.match(r'(?:PL|[A-Z])\d+[a-z]?$', key))
        union = lambda f: list(dict.fromkeys(x for u in use for x in (u.meta.get(f) or [])))
        checks = []
        for u in use:
            if not u.meta.get('guessed') and u.meta.get('checks'): checks += u.meta['checks']
        if ident:
            for i in dict.fromkeys([key] + [u.own_id for u in use if u.own_id]):
                checks += [n.rsplit('.', 1)[0] for n in self.enf.of(i)]
        for u in use:      # a box that names its check in brackets: "... (card_sources)"
            for par in re.findall(r'\(([a-z0-9_]+(?:\.py)?(?:,\s*[a-z0-9_]+(?:\.py)?)*)\)', u.full()):
                checks += [n for n in CHECK_NAME.findall(par) if n in self.check_files and ('_' in n)]
        own = next((u for u in use if u.own_id == key), None)      # a rule says it in its own title; a flaw or lesson is best said by the checklist box that acts on it
        lead = (own if own and own.kind in ('rule', 'subrule') else next((u for u in use if u.kind == 'box' and '->' in u.text), None)) or own or use[0]
        rid = key if ident else use[0].uid
        status = 'active' if live else ('superseded' if us[0].out[0] == 'superseded' else 'proposed')
        return dict(id=rid, ids=[u.uid for u in us], status=status, scope=use[0].scope, domains=union('domains'), stages=union('stages'),
                    agents=union('agents'), checks=list(dict.fromkeys(checks)) or ['manual'], action=action_of(lead),
                    open_proposal=next((u.meta['open_proposal'] for u in us if u.meta.get('open_proposal')), None),
                    basis=next((u.meta['basis'] for u in us if u.meta.get('basis')), None),
                    source=list(dict.fromkeys(f'{rel_of(u)}:{u.line}' for u in us)),
                    text=' '.join(text_of(u) for u in use), title=' '.join(u.head for u in use[:2]),
                    low=[f for f in ('domain', 'stage') if any((u.meta.get('confidence') or {}).get(f) == 'low' for u in use)])

    def get(self, i):
        return next((x for x in self.items if x['id'] == i or i in x['ids']), None)

    # ---------- filtering
    def stage_key(self, stage):
        s = str(stage).strip()
        if s in rules.KEYS or s in WORK_STAGES: return s
        num = re.match(r'(\d+b?)(?:\.|$)', s)
        if num:
            for k, title in rules.stage_titles(self.root).items():
                if title.startswith(num.group(1) + '.'): return k
        return None

    def for_(self, agent, stage):
        """-> (this stage's rules, cross-cutting rules): active only, complete, in page order. No ranking and no cap."""
        key = self.stage_key(stage)
        if key is None: raise KeyError(f'no such stage {stage!r}: use a number, or one of {" ".join(rules.KEYS + sorted(WORK_STAGES))}')
        if agent not in agents_list(self.root): raise KeyError(f'no such agent {agent!r}: see .claude/agents/')
        live = [x for x in self.items if x['status'] == 'active' and x['scope'] == 'rule']
        mine = lambda x: not x['agents'] or agent in x['agents']
        if key in WORK_STAGES:
            here = [x for x in live if set(x['domains'][:2]) & WORK_STAGES[key]]
        else:
            here = [x for x in live if key in x['stages']]
        got = {x['id'] for x in here}
        cross = [] if key == 'every' else [x for x in live if x['id'] not in got and 'every' in x['stages'] and mine(x)]
        return here, cross

    # ---------- search
    def find(self, query, domain=None, stage=None, k=10, engine=None):
        direct = self.get(query.strip())
        pool = [x for x in self.items if x['status'] != 'superseded']
        if domain:
            d = DOMAIN_ALIAS.get(domain, domain)
            if d not in DOMAINS: raise KeyError(f'no such domain {domain!r}: {" ".join(DOMAINS)}')
            pool = [x for x in pool if d in x['domains']]
        if stage:
            s = self.stage_key(stage)
            if s is None: raise KeyError(f'no such stage {stage!r}')
            pool = [x for x in pool if s in x['stages'] or 'every' in x['stages']]
        docs = [(x['id'] + ' ' + x['title'] + ' ' + x['action'], x['text'] + ' ' + ' '.join(x['checks'] + x['domains'])) for x in pool]
        order = search(docs, query, engine)
        hits = [pool[i] for i in order]
        if direct: hits = [direct] + [h for h in hits if h is not direct]
        return hits[:k]


def action_of(u, words=26):
    """One line saying what to do."""
    if u.kind == 'flaw':
        right = u.cells[3] if len(u.cells) > 3 else ''
        t = rules.clean(u.text) + (' -> ' + rules.clean(right) if right else '')
    elif u.kind == 'lesson':
        guard = u.cells[3] if len(u.cells) > 3 else ''
        t = rules.clean(u.text) + (' -> ' + rules.clean(guard) if guard else '')
        words = 34
    elif u.kind == 'standard': t = f'{rules.clean(u.cells[0])}: {rules.clean(u.cells[2])}'
    elif u.kind == 'dated': t = rules.strip_layer(re.sub(r'\*\*|`', '', u.text)) or rules.clean(u.text)
    else: t = rules.clean(u.text)
    return rules.clip(t, words)


# ---------------------------------------------------------------- BM25
STOP = set('a an and are as at be by do for from has have how i in is it its of on or our should that the their this to us we what when which who with must can may'.split())
# words people ask with -> words the pages use (general vocabulary, not tuned to single rules)
SYNONYMS = {'spend': ['cost', 'budget'], 'cap': ['limit'], 'label': ['disclosure', 'altered', 'synthetic'], 'picture': ['image'],
            'image': ['picture'], 'speed': ['pace'], 'fallback': ['local', 'cloud'], 'secret': ['key'], 'approval': ['approve']}


def terms(query):
    words = [w for w in re.findall(r'[a-z0-9]+', query.lower()) if w not in STOP]
    extra = [s for w in words for s in SYNONYMS.get(w.rstrip('s'), SYNONYMS.get(w, []))]
    return words, [e for e in extra if e not in words]


def has_fts5():
    try:
        import sqlite3
        sqlite3.connect(':memory:').execute("create virtual table t using fts5(a, tokenize='porter unicode61')")
        return True
    except Exception: return False


def search(docs, query, engine=None):
    """-> indexes of docs [(title, body)], best first. The asked words weigh double the synonyms; a title hit weighs triple."""
    words, extra = terms(query)
    if not words or not docs: return []
    engine = engine or ('fts5' if has_fts5() else 'python')
    score = {}
    passes = [(words, 1.0), (extra, 0.5)]
    if engine == 'fts5':
        import sqlite3
        db = sqlite3.connect(':memory:')
        db.execute("create virtual table t using fts5(title, body, tokenize='porter unicode61')")
        db.executemany('insert into t(rowid, title, body) values (?,?,?)', [(i, a, b) for i, (a, b) in enumerate(docs)])
        for ws, w in passes:
            if not ws: continue
            q = ' OR '.join(f'"{x}"' for x in ws)
            for i, s in db.execute('select rowid, bm25(t, 3.0, 1.0) from t where t match ?', (q,)):
                score[i] = score.get(i, 0.0) - s * w
        db.close()
    else:
        stem = lambda x: re.sub(r'(?<=...)(?:ing|ed|es|s|e)$', '', x)
        toks = [[stem(x) for x in re.findall(r'[a-z0-9]+', a.lower())] * 3 + [stem(x) for x in re.findall(r'[a-z0-9]+', b.lower())] for a, b in docs]
        avg = sum(map(len, toks)) / len(toks) or 1
        for ws, w in passes:
            for q in {stem(x) for x in ws}:
                tf = [t.count(q) for t in toks]
                df = sum(1 for f in tf if f)
                if not df: continue
                idf = math.log(1 + (len(docs) - df + 0.5) / (df + 0.5))
                for i, f in enumerate(tf):
                    if f: score[i] = score.get(i, 0.0) + w * idf * f * 2.2 / (f + 1.2 * (0.25 + 0.75 * len(toks[i]) / avg))
    return sorted(score, key=lambda i: (-score[i], i))


# ---------------------------------------------------------------- output
def line_of(x):
    note = ' (an open proposal sits in this line, not approved: `show` it)' if x['open_proposal'] else ''
    chk = ', '.join(x['checks'][:2])
    ident = x['id'] if re.match(r'(?:PL|[A-Z])\d', x['id']) and not re.match(r'(CL|DL|ST|CR|HR|KB)-', x['id']) else None
    return f'- **{ident}** {x["action"]} [{chk}]{note}' if ident else f'- {x["action"]} [{chk}] ({x["id"]}){note}'


def for_lines(reg, agent, stage):
    """-> (header count text, lines) for one agent at one stage; used by the CLI and by engine.py brief."""
    here, cross = reg.for_(agent, stage)
    out = [line_of(x) for x in here]
    if cross: out += [f'### Cross-cutting, every stage ({len(cross)})'] + [line_of(x) for x in cross]
    return len(here), len(cross), out


def public(x, full=False):
    d = {k: x[k] for k in ('id', 'status', 'scope', 'domains', 'stages', 'agents', 'checks', 'action', 'source', 'open_proposal', 'basis')}
    if full: d['text'] = x['text']
    return d


def coverage(reg):
    live = [x for x in reg.items if x['status'] == 'active' and x['scope'] == 'rule']
    by = {}
    for x in live:
        d = x['domains'][0] if x['domains'] else 'none'
        b = by.setdefault(d, dict(rules=0, manual=[]))
        b['rules'] += 1
        if x['checks'] == ['manual']: b['manual'].append(x['id'])
    return dict(version=reg.version, rules=len(live), manual=sum(len(b['manual']) for b in by.values()), by_domain=by,
                unrecorded=[u.uid for u in reg.units if not u.recorded], orphans=reg.orphans,
                low_confidence=[x['id'] for x in live if x['low']])


def seed(root=ROOT):
    reg = Registry(root)
    new = [u.meta for u in reg.units if not u.recorded]
    p = reg.root / META
    p.parent.mkdir(parents=True, exist_ok=True)
    if new:
        with open(p, 'a') as f:
            for r in new: f.write(json.dumps(r, sort_keys=True) + '\n')
    print(f'seed: appended {len(new)} guessed records to {META} ({len(reg.units)} lines in the registry)')
    return 0


def evaluate(root=ROOT, engine=None, k=10):
    """-> dict: recall@k (share of cases with an expected rule in the top k), MRR, the misses."""
    reg = Registry(root)
    cases = json.loads((reg.root / EVAL).read_text())
    ranks, misses = [], []
    for c in cases:
        hits = reg.find(c['q'], domain=c.get('domain'), stage=c.get('stage'), k=k, engine=engine)
        def match(h, want):
            if '~' in want:
                rel, words = want.split('~', 1)
                return any(s.startswith(rel + ':') for s in h['source']) and words.lower() in h['text'].lower()
            return h['id'] == want
        rank = next((n for n, h in enumerate(hits, 1) if any(match(h, w) for w in c['expect'])), 0)
        ranks.append(rank)
        if not rank: misses.append(dict(q=c['q'], expect=c['expect'], got=[h['id'] for h in hits[:5]]))
    n = len(cases)
    return dict(cases=n, recall=sum(1 for r in ranks if r) / n, mrr=sum(1 / r for r in ranks if r) / n,
                top1=sum(1 for r in ranks if r == 1), misses=misses, k=k)


def _opt(argv, name, default=None):
    if name in argv:
        i = argv.index(name)
        if i + 1 >= len(argv): raise KeyError(f'{name} needs a value')
        v = argv[i + 1]; del argv[i:i + 2]; return v
    return default


def main(argv, root=ROOT):
    argv = list(argv)
    if not argv: print(__doc__); return 2
    cmd = argv.pop(0)
    as_json = '--json' in argv
    if as_json: argv.remove('--json')
    try:
        if cmd == 'seed': return seed(root)
        if cmd == 'eval':
            r = evaluate(root)
            if as_json: print(json.dumps(r, indent=1))
            else:
                print(f"retrieval: {r['cases']} cases, recall@{r['k']} {r['recall']:.3f} (pass >= {PASS_RECALL}), MRR {r['mrr']:.3f}, first place {r['top1']}/{r['cases']}")
                for m in r['misses']: print(f"  MISS {m['q']!r}: wanted {m['expect']}, got {m['got']}")
            return 0 if r['recall'] >= PASS_RECALL else 1
        domain, stage, k = _opt(argv, '--domain'), _opt(argv, '--stage'), int(_opt(argv, '--k', 10))
        reg = Registry(root)
        if cmd == 'for':
            if len(argv) != 2: print('usage: rules.py for <agent> <stage> [--json]'); return 2
            here, cross = reg.for_(argv[0], argv[1])
            if as_json:
                print(json.dumps(dict(version=reg.version, agent=argv[0], stage=reg.stage_key(argv[1]), rules=[public(x) for x in here], cross_cutting=[public(x) for x in cross]), indent=1)); return 0
            n, m, lines = for_lines(reg, argv[0], argv[1])
            print(f'RULESET {reg.version} | {argv[0]} at {reg.stage_key(argv[1])}: {n} rules for the stage, {m} cross-cutting. One rule in full: python3 scripts/rules.py show <id>')
            print('\n'.join(lines)); return 0
        if cmd == 'find':
            if not argv: print('usage: rules.py find "<words>" [--domain d] [--stage s] [--k 10] [--json]'); return 2
            hits = reg.find(' '.join(argv), domain, stage, k)
            if as_json: print(json.dumps(dict(version=reg.version, hits=[public(x) for x in hits]), indent=1)); return 0
            print(f'RULESET {reg.version} | {len(hits)} hits')
            for x in hits:
                flag = '' if x['status'] == 'active' else f' [{x["status"].upper()}, not in force]'
                print(f"{x['id']}{flag}  {x['action']}\n    check: {', '.join(x['checks'][:3])} | {x['source'][0]}")
            return 0
        if cmd == 'show':
            x = reg.get(argv[0]) if argv else None
            if not x: print('no such id'); return 2
            if as_json: print(json.dumps(public(x, full=True), indent=1)); return 0
            print(f"RULESET {reg.version} | {x['id']} ({x['status']}; {', '.join(x['domains'])}; stages {', '.join(x['stages']) or 'reference'}; checks {', '.join(x['checks'])})")
            if x['basis']: print('basis: ' + x['basis'])
            if x['open_proposal']: print('open proposal, awaiting Albert: ' + x['open_proposal'])
            for u in reg.units:
                if u.uid in x['ids']: print(f"- {rel_of(u)}:{u.line}{' [' + u.out[0] + ']' if u.out else ''} {text_of(u)}")
            return 0
        if cmd in ('coverage', 'guesses'):
            c = coverage(reg)
            if as_json: print(json.dumps(c, indent=1)); return 0
            if cmd == 'guesses':
                low = [x for x in reg.items if x['status'] == 'active' and x['scope'] == 'rule' and x['low']]
                print(f'{len(low)} rules with a low-confidence guess (fix by appending a record with "guessed": false to {META})')
                for x in low: print(f"{x['id']}  {'/'.join(x['low'])}  stage={','.join(x['stages'])} domain={','.join(x['domains'])}  {rules.clip(x['action'], 10)}")
                return 0
            print(f"RULESET {c['version']} | {c['rules']} active rules, {c['manual']} with no enforcing check (manual). A check that names a rule is a mention, not proof.")
            for d, b in sorted(c['by_domain'].items(), key=lambda kv: -len(kv[1]['manual'])):
                print(f"  {d:13s} {len(b['manual']):3d} of {b['rules']:3d} manual: {' '.join(b['manual'][:12])}{' ...' if len(b['manual']) > 12 else ''}")
            print(f"lines with no record in {META}: {len(c['unrecorded'])}; records whose line is gone or reworded: {len(c['orphans'])}; low-confidence guesses: {len(c['low_confidence'])}")
            return 0
    except KeyError as e:
        print(f'rules: {e.args[0]}'); return 2
    print(__doc__); return 2


if __name__ == '__main__': sys.exit(main(sys.argv[1:]))
