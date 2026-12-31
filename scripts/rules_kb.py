#!/usr/bin/env python3
"""The rules knowledge base (23 Dec 2026; docs/RULES_KB.md): every rule, lesson and checklist line, filtered or searched.

The rule PAGES are the source of truth. Domain, stage, agents, status and approval are read from them at every call.
rules/meta.jsonl holds only the records someone confirmed by hand, each tied to a hash of its page line (append-only): when the
line changes the record is stale, is ignored, and `rules.py check` fails and names it. Nothing generated, nothing to go stale.

  rules.py for <agent> <stage> [--json]                 every rule for the stage, plus the cross-cutting ones (filtering, no ranking)
  rules.py find "<words>" [--domain d] [--stage s] [--k 10] [--json]     keyword search (SQLite FTS5 BM25)
  rules.py show <id>                                    one rule: every line that states it, with page and metadata
  rules.py coverage [--json]                            rules with no enforcing check, by domain
  rules.py meta-check                                   stale, orphaned or contradicting records (also part of `rules.py check`)
  rules.py confirm <id> key=value ...                   append a record tied to the page line as it is now (status, superseded_by, evidence, stages ...)
  rules.py guesses                                      records whose domain or stage is a low-confidence guess
  rules.py eval                                         the retrieval test sets (rules/retrieval_eval.json, and the reviewer's retrieval_heldout.json)
"""
import sys, re, json, math, pathlib, hashlib, importlib.util

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from clock import today      # the repo's one clock (US Eastern), never the machine's


def _load_rules():
    spec = importlib.util.spec_from_file_location('rules_for_kb', pathlib.Path(__file__).resolve().parent / 'rules.py')
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m


rules = _load_rules()
META = 'rules/meta.jsonl'
EVAL = 'rules/retrieval_eval.json'
HELDOUT = 'rules/retrieval_heldout.json'      # written by review 1, read by the builder since: no longer held out
UNSEEN = 'rules/retrieval_unseen.json'        # written by someone who is not the builder, and not read by the builder: the only measure of new questions
LIVE = ('checked', 'manual')      # in force on the page: `checked` = a check names it and can stop a step, or its blocking is not recorded; `manual` = no check, or one that only reports: you are the only guard
MODES = 'pipeline/qa/check_modes.json'      # what each check does with a finding: the one source
MODE_WORDS = {'blocks': 'blocks', 'sometimes': 'blocks in some cases', 'reports': 'reports only', 'test': 'a test of the tool or page', None: 'blocking not recorded'}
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
                'STYLE_V7.md': ['presentation'], 'STYLE_V7_CHECKLISTS.md': ['presentation'], 'VALUE.md': ['content'], 'PACKAGING.md': ['packaging'], 'QUALITY_STANDARD.md': ['content']}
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
             'channel/PACKAGING.md', 'channel/QUALITY_STANDARD.md', 'channel/STYLE_V7.md']
# the v7 style checklists (31 Dec 2026): a heading "### <agent> at <stage>" and its boxes; `for` gives them to that agent at that stage only
STYLE_LISTS = 'channel/STYLE_V7_CHECKLISTS.md'
STYLE_HEAD = re.compile(r'^([a-z-]+) at ([a-z0-9-]+)$')
HARD = [('AGENTS.md', r'^Non-negotiable rules'), ('.claude/CLAUDE.md', r'^Hard rules')]
SUBRULE = re.compile(r'^- \*\*(R\d+[a-z])\b\s*([^*]*)\*\*(.*)')
CHECK_NAME = re.compile(r'\b((?:test_)?[a-z0-9_]+?)(?:\.py)?\b')
# a rule line that names its own check: "check: `tests/test_x.py`", "(check: `tests/a.py`, `tests/b.py`)"
NAMES_CHECK = re.compile(r'\b[Cc]hecks?:\s*((?:`[^`]+`(?:\s*(?:,|and)\s*)?)+)')
CHECK_FILE = re.compile(r'`((?:tests|pipeline/qa|scripts)/[\w.-]+\.(?:py|sh))`')
MONTHS = 'Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec'.split()


def named_checks(root, text):
    """-> stems of the check files a line names, only those that exist: a missing file enforces nothing."""
    return [pathlib.Path(f).stem for group in NAMES_CHECK.findall(text) for f in CHECK_FILE.findall(group) if (root / f).is_file()]


def agents_list(root):
    return sorted(p.stem for p in (root / '.claude/agents').glob('*.md'))


# ---------------------------------------------------------------- units
def bullets(path, only_head=None):
    """-> [(heading, line number, text)]: top-level bullets, table rows and paragraphs, continuation lines joined."""
    out, head, last = [], '', None
    for n, raw in enumerate(path.read_text().splitlines(), 1):
        h = re.match(r'#{1,3}\s+(.*)', raw)
        if h: head, last = h.group(1).strip(), None; continue
        if not raw.strip() or re.match(r'<!--.*-->\s*$', raw): last = None; continue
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
    p = root / STYLE_LISTS
    if p.is_file():
        for head, n, text in bullets(p):
            m = STYLE_HEAD.match(head)
            if not m: continue
            u = rules.Unit(p.name, head, n, text, 'style'); u.agent, u.stage = m.groups(); add(u, f'~{STYLE_LISTS}:{n}', 'rule')
    added = [u for u in units if u.kind in ('hard', 'ref', 'subrule', 'style')]      # build_model has marked the rest: every indexed line gets a status
    rules.mark_status(added, rules.read_meta(root), rules.records(root), root)
    rules.supersede_named(units)      # once more over both lists: a dated line may retire a sub-rule, and the other way round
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
def first_date(text):
    m = re.search(rf'\b(\d{{1,2}})\s+({"|".join(MONTHS)})[a-z]*\s+(20\d\d)', text)
    if not m: return None
    return f'{m.group(3)}-{MONTHS.index(m.group(2)) + 1:02d}-{int(m.group(1)):02d}'


def guess(u, names):
    """Domain, stage and agent read live from the page, the id letter and the words. A guess, never stored."""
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
    if u.kind == 'style': agents, st_conf = [u.agent], 'high'
    r = dict(id=u.uid, src=rel_of(u), domains=domains, stages=stages, agents=agents, date=first_date(text_of(u)),
             guessed=True, confidence=dict(domain=dom_conf, stage=st_conf))
    return r


# ---------------------------------------------------------------- Albert's recorded words
QUOTED = re.compile(r'["\u201c]([^"\u201d]{12,})["\u201d]')
SUBJECT = re.compile(r'^(?:Video )?[Rr]ules? R(\d+)(?:\s*-\s*R?(\d+))?\b')      # a DECISIONS row that is ABOUT the rule: it opens with its id
SPAN = re.compile(r'\b[A-Z]{1,2}\d+\s*-\s*[A-Z]{0,2}\d+\b')                      # "P8-P16": end-points of a range are not named rules
BULLET_DATE = re.compile(r'^- \d{4}-\d\d-\d\d(?:\s+\d\d:\d\d(?:\s+ET)?)?:\s*')


def unquoted(text):
    return re.sub(r'["\u201c][^"\u201d]*["\u201d]', '', text)


def albert_record(root):
    """-> ({id: ref}, [(his quoted words, ref)]). His WORDS come only from memory/APPROVALS.md (column "his words") and
    memory/CORRECTIONS.md part 1: quotation marks anywhere else may quote a script, a page or a tool. An ID is cited only where it
    is the SUBJECT: the flaw tag of a CORRECTIONS line, or a DECISIONS row he decided that opens "Rule Rn" / "Video rules Rn-Rm".
    A mention, a range end-point and a SUPERSEDED row cite nothing."""
    ids, quotes = {}, []
    def lines(rel):
        p = root / rel
        return [(n, l) for n, l in enumerate(p.read_text().splitlines(), 1) if 'SUPERSEDED' not in unquoted(l)] if p.is_file() else []
    def said(text, ref):
        quotes.extend((rules._norm(q), ref) for q in QUOTED.findall(text) if len(q.split()) >= 3)
    part1 = False
    for n, l in lines('memory/CORRECTIONS.md'):
        if l.startswith('## '): part1 = l.startswith("## Albert's exact words"); continue
        if not part1 or not l.startswith('- '): continue
        ref = f'memory/CORRECTIONS.md:{n}'
        tag = re.search(r'\bflaw ([^\u00b7]+)', l)
        if tag:
            for i in rules.ids_in(SPAN.sub('', tag.group(1))): ids.setdefault(i, ref)
        said(l, ref)
    for n, l in lines('memory/APPROVALS.md'):
        c = rules.cells_of(l) if l.startswith('|') else []
        if len(c) >= 6 and re.match(r'\d', c[0]): said(c[3], f'memory/APPROVALS.md:{n}')
    for n, l in lines('memory/DECISIONS.md'):
        c = rules.cells_of(l) if l.startswith('|') else []
        if len(c) >= 5 and c[-1].startswith('Albert'): decision = c[2]
        elif BULLET_DATE.match(l) and '(Albert' in l: decision = BULLET_DATE.sub('', l)
        else: continue
        m = SUBJECT.match(decision)
        if not m or decision.rstrip().endswith('?'): continue
        a, b = int(m.group(1)), int(m.group(2) or m.group(1))
        for k in range(a, b + 1): ids.setdefault(f'R{k}', f'memory/DECISIONS.md:{n}')
    return ids, quotes


def approval_of(u, record):
    """-> the ref of Albert's recorded words for this page line, or None. Never his name on the page alone. A page line that is
    itself a question to him is not approved by the earlier words it quotes."""
    ids, quotes = record
    if u.own_id and u.own_id in ids: return ids[u.own_id]
    text = u.full() if u.kind != 'rule' else text_of(u)
    if '?' in unquoted(text): return None
    for q in QUOTED.findall(text):
        nq = rules._norm(q)
        if len(nq.split()) < 4: continue
        hit = next((ref for his, ref in quotes if nq in his), None)
        if hit: return hit
    return None


# ---------------------------------------------------------------- the registry
class Registry:
    def __init__(self, root=ROOT):
        self.root = root = pathlib.Path(root)
        self.units, self.groups, self.order = all_units(root)
        meta = rules.read_meta(root)
        self.rec = rules.records(root)
        names = agents_list(root)
        for u in self.units:
            u.meta = guess(u, names)
            r = meta.get(u.uid)
            u.record = r if r and r.get('line_hash') == rules.line_hash(u, self.rec) else None
            if u.record: u.meta = dict(u.meta, **u.record)
        for old in self.units:      # the line that replaced another is shown wherever the old one was
            new = old.heir
            if new is None or not hasattr(new, 'meta'): continue
            for k in ('stages', 'agents'):
                new.meta = dict(new.meta, **{k: list(dict.fromkeys((new.meta.get(k) or []) + (old.meta.get(k) or [])))})
        self.enf = rules.Enforcers(root)
        self.check_files = {f.stem for pat in ('pipeline/qa/*.py', 'tests/*.py', 'scripts/*.py', 'pipeline/voice/*.py') for f in root.glob(pat)}
        f = root / MODES; self.modes = {k: v['mode'] for k, v in json.loads(f.read_text())['checks'].items()} if f.is_file() else {}
        self.words = albert_record(root)
        self.items = [self._item(k) for k in self.order]
        blob = json.dumps([[i['id'], i['text'], i['status'], i['approved_by'], i['stages'], i['domains'], i['agents']] for i in self.items], sort_keys=True)
        self.version = hashlib.sha1(blob.encode()).hexdigest()[:10]

    def mode(self, check): return 'test' if check.startswith('test_') else self.modes.get(check)

    def problems(self):
        """-> [str]: records that no longer match their page. Each one fails `rules.py check`."""
        out = []
        by = {}
        for u in self.units: by.setdefault(u.uid.split('~')[0], []).append(u); by.setdefault(u.uid, []).append(u)
        for i, r in rules.read_meta(self.root).items():
            us = by.get(i)
            if not us: out.append(f'ORPHAN {i}: no page line has this id any more (removed or reworded); delete or remake the record'); continue
            u = next((v for v in us if r.get('line_hash') == rules.line_hash(v, self.rec)), None)
            where = f'{rel_of(us[0])}:{us[0].line}'
            if u is None:
                out.append(f'STALE {i}: {where} changed since the record was made (or it has no line_hash). Read the line, then: python3 scripts/rules.py confirm {i} ...'); continue
            if r.get('status') in ('active', 'enforced', 'checked', 'manual') and u.out:
                out.append(f'CONFLICT {i}: the record says {r["status"]} but the page marks it {u.out[0]} ({rel_of(u)}:{u.line}). The page wins; remove the status from the record')
            if r.get('superseded_by') and (r['superseded_by'] not in by or not r.get('evidence')):
                out.append(f'BAD {i}: superseded_by needs an id that exists and an `evidence` field')
        return out

    def _item(self, key):
        us = self.groups[key]
        live = [u for u in us if not u.out]
        use = live or us
        ident = bool(re.match(r'(?:PL|[A-Z])\d+[a-z]?$', key))
        union = lambda f: list(dict.fromkeys(x for u in use for x in (u.meta.get(f) or [])))
        checks = []
        for u in use:
            if u.record and u.record.get('checks'): checks += u.record['checks']
        for u in use: checks += named_checks(self.root, text_of(u) if u.kind == 'subrule' else u.full())      # its own words first
        if ident:
            for i in dict.fromkeys([key] + [u.own_id for u in use if u.own_id]):
                checks += [n.rsplit('.', 1)[0] for n in self.enf.of(i)]
        for u in use:      # a box that names its check in brackets: "... (card_sources)"
            for par in re.findall(r'\(([a-z0-9_]+(?:\.py)?(?:,\s*[a-z0-9_]+(?:\.py)?)*)\)', u.full()):
                checks += [n for n in CHECK_NAME.findall(par) if n in self.check_files and ('_' in n)]
        own = next((u for u in use if u.own_id == key), None)      # a rule says it in its own title; a flaw or lesson is best said by the checklist box that acts on it
        lead = (own if own and own.kind in ('rule', 'subrule') else next((u for u in use if u.kind == 'box' and '->' in u.text), None)) or own or use[0]
        rid = key if ident else use[0].uid
        checks = list(dict.fromkeys(checks)) or ['manual']
        if live: status = 'manual' if checks == ['manual'] or all(self.mode(c) == 'reports' for c in checks) else 'checked'
        else: status = 'superseded' if us[0].out[0] == 'superseded' else 'proposed'
        waits = [u for u in use if rules.awaiting(u)]
        ref = next((r for r in (approval_of(u, self.words) for u in [lead] + use if not rules.awaiting(u)) if r), None)
        approved = 'awaiting Albert' if (lead in waits or (waits and not ref)) else ('albert' if ref else 'ours')
        proposal = next((u.record['open_proposal'] for u in us if u.record and u.record.get('open_proposal')), None)
        if not proposal and live:
            m = next((m for m in (re.search(r'\bproposal:\s*([^|]+)', u.full()) for u in use) if m), None)
            proposal = m.group(1).strip() if m else None
        return dict(id=rid, ids=[u.uid for u in us], status=status, style=use[0].kind == 'style', fact=use[0].kind == 'style' and use[0].text.startswith('FACT '), approved_by=approved, approval_ref=ref if approved == 'albert' else None,
                    part_awaits=bool(waits) and approved == 'albert', scope=use[0].scope, domains=union('domains'), stages=union('stages'),
                    agents=union('agents'), modes={c: MODE_WORDS[self.mode(c)] for c in checks if c != 'manual'}, agents_confirmed=any(u.record and 'agents' in u.record for u in use), checks=checks, action=action_of(lead),
                    open_proposal=proposal, basis=next((u.record['basis'] for u in us if u.record and u.record.get('basis')), None),
                    why_out=None if live else us[0].out[1],
                    passages=[(u.head, text_of(u)) for u in use],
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
        """-> (this stage's rules, cross-cutting rules): in force only, complete, in page order. No ranking and no cap. A cross-cutting
        rule is left out for an agent only when a confirmed record names its agents: a guess never hides a rule."""
        key = self.stage_key(stage)
        if key is None: raise KeyError(f'no such stage {stage!r}: use a number, or one of {" ".join(rules.KEYS + sorted(WORK_STAGES))}')
        if agent not in agents_list(self.root): raise KeyError(f'no such agent {agent!r}: see .claude/agents/')
        live = [x for x in self.items if x['status'] in LIVE and x['scope'] == 'rule']
        live = [x for x in live if not x['style'] or agent in x['agents']]      # a style checklist belongs to one agent
        mine = lambda x: not x['agents_confirmed'] or agent in x['agents']
        if key in WORK_STAGES:
            here = [x for x in live if set(x['domains'][:2]) & WORK_STAGES[key]]
        else:
            here = sorted((x for x in live if key in x['stages']), key=lambda x: not x['style'])      # the short style checklist first: a brief names what is past its budget from the end
        got = {x['id'] for x in here}
        cross = [] if key == 'every' else [x for x in live if x['id'] not in got and 'every' in x['stages'] and mine(x)]
        return here, cross

    # ---------- search
    def find(self, query, domain=None, stage=None, k=10, engine=None):
        direct = self.get(query.strip())
        pool = list(self.items)      # dead lines are found too, and shown flagged with their whole text
        if domain:
            d = DOMAIN_ALIAS.get(domain, domain)
            if d not in DOMAINS: raise KeyError(f'no such domain {domain!r}: {" ".join(DOMAINS)}')
            pool = [x for x in pool if d in x['domains']]
        if stage:
            s = self.stage_key(stage)
            if s is None: raise KeyError(f'no such stage {stage!r}')
            pool = [x for x in pool if s in x['stages'] or 'every' in x['stages']]
        page = lambda x: ' '.join(dict.fromkeys(pathlib.Path(s.rsplit(':', 1)[0]).stem.replace('_', ' ') for s in x['source']))
        # a rule restated on many pages is one long document, and BM25 ranks long documents down: score each page line on its own
        # and give the rule its best line
        docs, owner = [], []
        for i, x in enumerate(pool):
            for head, text in x['passages']:
                docs.append((' '.join([x['id'], page(x), head, x['action']]), text + ' ' + ' '.join(x['checks'] + x['domains']))); owner.append(i)
        order = list(dict.fromkeys(owner[n] for n in search(docs, query, engine)))
        hits = [pool[i] for i in order]
        if direct: hits = [direct] + [h for h in hits if h is not direct]
        return hits[:k]


def past_problems(root, query, k=3, engine=None):
    """-> the rows of learning/PROBLEMS.md nearest to the words: has this gone wrong before, and what was done? (29 Dec 2026; the search read rules only)"""
    f = pathlib.Path(root) / 'learning/PROBLEMS.md'
    rows = [[c.strip() for c in l.strip().strip('|').split(' | ')] for l in f.read_text().splitlines() if re.match(r'\| P\d+ ', l)] if f.is_file() else []
    return [rows[n] for n in search([(r[0], ' '.join(r[2:5])) for r in rows], query, engine)[:k]] if rows else []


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
    elif u.kind == 'dated':
        t = re.sub(r'\*\*|`', '', u.text)
        t = re.split(r'["\u201d]\):\s*', t, maxsplit=1)[-1] if re.search(r'["\u201d]\):', t) else rules.strip_layer(t) or rules.clean(u.text)      # after his quoted words comes the rule
    else: t = rules.clean(u.text)
    return rules.clip(t, words)


# ---------------------------------------------------------------- BM25
STOP = set('a an and are as at be by do for from has have how i in is it its of on or our should that the their this to us we what when which who with must can may'.split())
# words people ask with -> words the pages use (general vocabulary, not tuned to single rules)
SYNONYMS = {'spend': ['cost', 'money', 'budget'], 'cost': ['spend', 'money', 'budget'], 'money': ['spend', 'cost', 'budget'], 'budget': ['spend', 'cost', 'money'],
            'key': ['secret', 'token'], 'secret': ['key', 'token'], 'token': ['key', 'secret'], 'fallback': ['local', 'cloud'], 'local': ['cloud', 'fallback'],
            'number': ['figure', 'stat'], 'figure': ['number', 'stat'], 'stat': ['number', 'figure'], 'cap': ['limit'],
            'label': ['disclosure', 'altered', 'synthetic'],
            'publish': ['upload', 'post'], 'upload': ['publish', 'post'], 'post': ['publish', 'upload'],
            'aloud': ['spoken', 'said'], 'spoken': ['aloud', 'said'], 'said': ['aloud', 'spoken'], 'picture': ['image'], 'image': ['picture'], 'speed': ['pace'], 'approval': ['approve']}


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
def note_of(x):
    out = []
    if x['approved_by'] == 'awaiting Albert': out.append('ours, AWAITING Albert')
    elif x['part_awaits']: out.append('part of it AWAITS Albert: `show` it')
    if x['open_proposal']: out.append('holds an open proposal, not approved: `show` it')
    return f' ({"; ".join(out)})' if out else ''


def shown_id(x):
    return bool(re.match(r'(?:PL|[A-Z])\d', x['id'])) and not re.match(r'(CL|DL|ST|CR|HR|KB|SV)-', x['id'])


def held_by(x, n=3):
    """What holds a rule, in words from check_modes.json; never a default word."""
    if x['fact']: return 'a measured fact about SpaceX v7, not a rule'
    m = x['modes']
    if not m: return 'no check: you are the only guard'
    return ', '.join(f'{c} ({m[c]})' for c in x['checks'][:n] if c in m) + ('' if x['status'] != 'manual' else ': you are the only guard')


def line_of(x):
    if x['fact']: return f"- {x['action']} [fact, not a rule] ({x['id']})"
    chk = ', '.join(c + (': reports only' if x['modes'].get(c) == 'reports only' else '') for c in x['checks'][:2])
    return f'- **{x["id"]}** {x["action"]} [{chk}]{note_of(x)}' if shown_id(x) else f'- {x["action"]} [{chk}] ({x["id"]}){note_of(x)}'


def for_lines(reg, agent, stage):
    """-> (stage count, cross-cutting count, lines) for one agent at one stage; used by the CLI."""
    here, cross = reg.for_(agent, stage)
    out = [line_of(x) for x in here]
    if cross: out += [f'### Cross-cutting, every stage ({len(cross)})'] + [line_of(x) for x in cross]
    return len(here), len(cross), out


def title_of(x):
    return rules.clip(re.sub(r'^PILOT_LESSONS \d+ -> ', '', x['action']), 6).replace(' ...', '').rstrip(' ->:')


def brief_lines(reg, agent, stage, cap_lines, cap_words):
    """-> (stage count, cross count, lines, overflow ids) for engine.py brief: the stage's rules one line each, the cross-cutting
    ones as ids with short titles, one line per domain. Everything is printed; `overflow` names the rules past the size budget."""
    here, cross = reg.for_(agent, stage)
    out = [(line_of(x), [x['id']]) for x in here]
    if cross:
        out.append((f'### Cross-cutting, every stage ({len(cross)}): id and title only; the whole rule: `python3 scripts/rules.py show <id>`; '
                    'all of them in full: `python3 scripts/rules.py stage every`', []))
        by = {}
        for x in cross: by.setdefault(x['domains'][0] if x['domains'] else 'other', []).append(x)
        for d, xs in by.items():
            items = [f"{x['id']} {title_of(x)}" + (' (AWAITING Albert)' if x['approved_by'] == 'awaiting Albert' else '') for x in xs]
            out.append((f'- {d}: ' + '; '.join(items), [x['id'] for x in xs]))
    words, over = 0, []
    for n, (line, ids) in enumerate(out, 1):
        words += len(line.split())
        if n > cap_lines or words > cap_words: over += ids
    return len(here), len(cross), [l for l, _ in out], over


def public(x, full=False):
    d = {k: x[k] for k in ('id', 'status', 'approved_by', 'approval_ref', 'scope', 'domains', 'stages', 'agents', 'checks', 'modes', 'action', 'source', 'open_proposal', 'basis', 'why_out')}
    if full: d['text'] = x['text']
    return d


def coverage(reg):
    live = [x for x in reg.items if x['status'] in LIVE and x['scope'] == 'rule']
    by = {}
    for x in live:
        d = x['domains'][0] if x['domains'] else 'none'
        b = by.setdefault(d, dict(rules=0, manual=[]))
        b['rules'] += 1
        if x['status'] == 'manual': b['manual'].append(x['id'])
    return dict(version=reg.version, rules=len(live), manual=sum(len(b['manual']) for b in by.values()), by_domain=by,
                approval={k: sum(x['approved_by'] == k for x in live) for k in ('albert', 'ours', 'awaiting Albert')},
                problems=reg.problems(), low_confidence=[x['id'] for x in live if x['low']])


def confirm(root, argv):
    """Append a record for one id, tied to the page line as it is now."""
    reg = Registry(root)
    if not argv: print('usage: rules.py confirm <id> key=value ...'); return 2
    us = [u for u in reg.units if argv[0] in (u.uid, u.own_id)]
    if not us: print(f'no page line has the id {argv[0]}'); return 2
    r = dict(id=us[0].uid, line_hash=rules.line_hash(us[0], reg.rec), guessed=False, date=today().isoformat())
    for a in argv[1:]:
        if '=' not in a: print(f'not key=value: {a}'); return 2
        k, v = a.split('=', 1)
        r[k] = v.split(',') if k in ('domains', 'stages', 'agents', 'checks') else v
    p = reg.root / META
    p.parent.mkdir(parents=True, exist_ok=True)
    with open(p, 'a') as f: f.write(json.dumps(r, sort_keys=True) + '\n')
    print(f'appended {r["id"]} ({rel_of(us[0])}:{us[0].line}) to {META}')
    return 0


def evaluate(root=ROOT, engine=None, k=10, cases_file=EVAL, reg=None):
    """-> dict: recall@k (share of cases with an expected rule in the top k and no dead rule shown as live), MRR, the misses.
    `expect` / `must_not` entries: an id, `page~words`, or `re:<pattern>`."""
    reg = reg or Registry(root)
    cases = json.loads((reg.root / cases_file).read_text())
    ranks, misses = [], []
    def match(h, want):
        if want.startswith('re:'): return bool(re.search(want[3:], h['text'], re.I))
        if '~' in want:
            rel, words = want.split('~', 1)
            return any(s.startswith(rel + ':') for s in h['source']) and words.lower() in h['text'].lower()
        return want == h['id'] or want in h['ids']
    for c in cases:
        if 'expect' not in c: c['expect'] = c['ids']      # `ids` is the same field under the name the unseen set uses
        hits = reg.find(c['q'], domain=c.get('domain'), stage=c.get('stage'), k=k, engine=engine)
        rank = next((n for n, h in enumerate(hits, 1) if h['status'] != 'superseded' and any(match(h, w) for w in c['expect'])), 0)
        bad = [h['id'] for h in hits if h['status'] in LIVE and any(match(h, w) for w in c.get('must_not', []))]
        if bad: rank = 0
        ranks.append(rank)
        if not rank: misses.append(dict(q=c['q'], expect=c['expect'], got=[h['id'] for h in hits[:5]], dead_shown_live=bad))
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
        if cmd == 'confirm': return confirm(root, argv)
        if cmd == 'eval':
            reg, out, code = Registry(root), {}, 0
            for name, f in (('builder set (written and tuned on by the builder)', EVAL), ('review 1 set (read by the builder since: NOT held out)', HELDOUT),
                            ('unseen set (not written by the builder)', UNSEEN)):
                if not (reg.root / f).is_file():
                    if f == UNSEEN and not as_json: print(f'retrieval, {name}: not written yet ({UNSEEN}). recall >= {PASS_RECALL} on new questions is unproven.')
                    continue
                r = out[name] = evaluate(root, cases_file=f, reg=reg)
                # the unseen set is a measurement, not a gate: a gate would be tuned on, and then nothing would be unseen
                if r['recall'] < PASS_RECALL and f != UNSEEN: code = 1
                if not as_json:
                    print(f"retrieval, {name}: {r['cases']} cases, recall@{r['k']} {r['recall']:.3f} (pass >= {PASS_RECALL}), MRR {r['mrr']:.3f}, first place {r['top1']}/{r['cases']}")
                    if f == UNSEEN and r['recall'] < PASS_RECALL: print(f'  the {PASS_RECALL} target is NOT met on unseen questions (reported; this set does not fail the command)')
                    for m in r['misses']: print(f"  MISS {m['q']!r}: wanted {m['expect']}, got {m['got']}" + (f"; DEAD rule shown as live: {m['dead_shown_live']}" if m['dead_shown_live'] else ''))
            if as_json: print(json.dumps(out, indent=1))
            return code
        if cmd == 'meta-check':
            bad = Registry(root).problems()
            for b in bad: print(f'FAIL rules/meta.jsonl: {b}')
            if not bad: print('rules/meta.jsonl: every record matches its page line')
            return 1 if bad else 0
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
                dead = x['status'] not in LIVE
                flag = f' [{x["status"].upper()}, not in force: {x["why_out"]}]' if dead else ''
                whole = dead or x['scope'] == 'reference'      # the note that kills or limits a line sits at its end: never clip it
                print(f"{x['id']}{flag}{note_of(x)}  {x['text'] if whole else x['action']}\n    approved: {x['approved_by']} | check: {held_by(x)} | {x['source'][0]}")
            import style
            for e in style.find(' '.join(argv), root, k=3): print('EXAMPLE ' + style.line_of(e))
            for c in past_problems(root, ' '.join(argv)): print(f'PAST PROBLEM {c[0]} ({c[1]}): {rules.clip(c[2], 34)}\n    fix: {rules.clip(c[4], 34) if len(c) > 4 else "none written"}')
            return 0
        if cmd == 'show':
            x = reg.get(argv[0]) if argv else None
            if not x: print('no such id'); return 2
            if as_json: print(json.dumps(public(x, full=True), indent=1)); return 0
            print(f"RULESET {reg.version} | {x['id']} ({'in force' if x['status'] in LIVE else x['status'] + ', not in force'}; {', '.join(x['domains'])}; stages {', '.join(x['stages']) or 'reference'}; check: {held_by(x, 99)})")
            print(f"approved: {x['approved_by']}" + (f" ({x['approval_ref']})" if x['approval_ref'] else '') + note_of(x) + (f"; out because {x['why_out']}" if x['why_out'] else ''))
            if x['basis']: print('basis: ' + x['basis'])
            if x['open_proposal']: print('open proposal, not approved: ' + x['open_proposal'])
            for u in reg.units:
                if u.uid in x['ids']: print(f"- {rel_of(u)}:{u.line}{' [' + u.out[0] + ']' if u.out else ''} {text_of(u)}")
            return 0
        if cmd in ('coverage', 'guesses'):
            c = coverage(reg)
            if as_json: print(json.dumps(c, indent=1)); return 0
            if cmd == 'guesses':
                low = [x for x in reg.items if x['status'] in LIVE and x['scope'] == 'rule' and x['low']]
                print(f'{len(low)} rules with a low-confidence guess (pin a value: python3 scripts/rules.py confirm <id> stages=... domains=...)')
                for x in low: print(f"{x['id']}  {'/'.join(x['low'])}  stage={','.join(x['stages'])} domain={','.join(x['domains'])}  {rules.clip(x['action'], 10)}")
                return 0
            print(f"RULESET {c['version']} | {c['rules']} rules in force, {c['manual']} with no check, or only one that reports (manual). A check that names a rule is a mention, not proof that it blocks.")
            print('approval: ' + ', '.join(f'{v} {k}' for k, v in c['approval'].items()) + " (albert = a pointer to his recorded words; ours = none found)")
            for d, b in sorted(c['by_domain'].items(), key=lambda kv: -len(kv[1]['manual'])):
                print(f"  {d:13s} {len(b['manual']):3d} of {b['rules']:3d} manual: {' '.join(b['manual'][:12])}{' ...' if len(b['manual']) > 12 else ''}")
            print(f"records stale, orphaned or contradicting their page: {len(c['problems'])}; low-confidence guesses: {len(c['low_confidence'])}")
            return 0
    except KeyError as e:
        print(f'rules: {e.args[0]}'); return 2
    print(__doc__); return 2


if __name__ == '__main__': sys.exit(main(sys.argv[1:]))
