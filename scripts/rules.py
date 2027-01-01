#!/usr/bin/env python3
"""channel/CURRENT_RULES.md: the rules as they stand NOW, per production stage, built from the rule pages (17 Dec 2026).

The source pages (RULES, SCRIPT_FLAWS, PILOT_LESSONS, CHECKLIST, AGENT_STANDARDS, PRODUCTION_PROCESS, ENGINE) keep every line
(Albert: "do not overwrite existing rules, only improve and add too"). This script only READS them and writes ONE generated view:

  python3 scripts/rules.py build           write channel/CURRENT_RULES.md
  python3 scripts/rules.py check           exit 1 when the file differs from what build would make (compared by content), or a record in
                                           rules/meta.jsonl is stale, orphaned or contradicts its page
  python3 scripts/rules.py lint [--write-baseline]   one record per rule (channel/ONE_RECORD.md): FAIL on copied record text in a non-record page
  python3 scripts/rules.py pointers <page|--stage S>  print the pointer lines (id -> action (check)) for the ids a page cites, or a stage holds
  python3 scripts/rules.py for <agent> <stage> | find "<words>" | show <id> | coverage | eval | meta-check | confirm <id>   the knowledge base over every line (docs/RULES_KB.md)
  python3 scripts/rules.py stage <name> [--full]    print one stage's section (--full: and each rule's whole text) (name: start research outline script cold-review opening lines
                                           pictures voice opening-test render package store publish every; or the status.md number)

What it does:
  - stages are the numbered sections of content/_template/status.md (the same ones engine.py uses);
  - a rule that several pages repeat (one flaw id such as V14, PILOT_LESSONS row 76, a checklist box) is ONE line naming
    every page it came from, and the check that enforces it (read from the tools, tests and golden cases; "words only" if none);
  - a line a later dated line corrects (`replaces "<its words>"`) or a line marked NOT IN FORCE / PROPOSAL is left out and listed
    under "Left out on purpose"; any dated line it cannot place is listed under "Could not place". Nothing is dropped silently;
  - no clock time and no commit id (contract C6): the same pages give the same file.
Parsing is heuristic (markdown tables, bullets, headings); where it cannot tell, it says so in the file.
"""
import sys, re, json, pathlib, importlib.util, hashlib, io, tokenize

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = 'channel/CURRENT_RULES.md'
SKIP_ENFORCERS = ('rules.py', 'test_rules_view.py', 'rules_kb.py', 'test_rules_kb.py')        # this view mentions ids in its own help and tests; it enforces nothing

# stage key -> regex on the status.md section title; 'every' is the cross-cutting section
STAGES = [('start', r'^start'), ('research', r'research'), ('outline', r'outline'), ('script', r'^script\b(?!.*cold)'),
          ('cold-review', r'cold review'), ('opening', r'^opening'), ('lines', r'^lines'), ('pictures', r'^pictures'),
          ('voice', r'^voice'), ('opening-test', r'opening test'), ('render', r'render'), ('package', r'^package'),
          ('store', r'^store'), ('publish', r'^publish')]
KEYS = [k for k, _ in STAGES] + ['every']

# keyword fallback: first matching stage wins (checked in this order; the order puts the narrow stages first)
KW = [('opening-test', r'opening test|gate 9\b|first 30 seconds|opening_check|hook_mix|opening-test'),
      ('opening', r'\bopening\b|\bhook\b'),
      ('cold-review', r'cold review|cold-review|fact[- ]review|viewer test|scorecard|scored round|fresh agent'),
      ('lines', r'prep_lines|voice/lines|lines\.json|\bgate 5\b|\bsay\b line'),
      ('voice', r'\bvoice\b|listen|narrat|kokoro|whisper|take[s ]|pronounc|\bR13\b|retake|loudness|LUFS'),
      ('render', r'\brender|pace_check|encode|final_check|seam|qc-inspector|mp4|pre_albert'),
      ('pictures', r'picture|\bshot|chart|thumbnail|image|\bvisual|still|caption|beat list|plan_holds|\bheld\b|\bhold'),
      ('package', r'title|description|\btags?\b|hashtag|packag|thumbnail|policy|safety|compliance'),
      ('store', r'\bstore\b|export_video|hugging ?face|archive'),
      ('publish', r'publish|upload|analytics|retention|after[- ]upload|scoreboard|48 hours'),
      ('outline', r'outline|blueprint|chapter|structure|story'),
      ('research', r'research|topic|rival|claims? ledger|source-researcher|facts\.py|competitor'),
      ('script', r'script|sentence|\bwords?\b|sources? line|number|fact|ai_tells|fact_diff|contract_check|quote'),
      ('start', r'\bbranch\b|session start')]
DATED = re.compile(r'\b(?:Added|Corrected|Correction|Dated line|Held by)\b[^.\n]{0,60}\d{1,2}\s+(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)\w*\s+20\d\d'
                   r'|\((?:Dated line|Corrected|Correction|Added)\b|^\s*(?:- )?(?:Added|Corrected) \d')
# the MARKER only: "not in force", or PROPOSAL in capitals. The ordinary word "proposal" is not a status (23 Dec 2026: PILOT_LESSONS 97, 105,
# 107, 109, 110 and 111 each carry a "proposal: ..." sentence inside a row that is in force, and lost their whole text); rules/meta.jsonl sets status.
NOT_IN_FORCE = re.compile(r'(?i:not in force)|\bPROPOSAL\b')
NOW_IN_FORCE = re.compile(r'now in force|is now in force|adopted|accepted by albert', re.I)
REPLACES = re.compile(r'(?:replaces|supersedes|corrects)\b[^"\u201c\n]{0,60}["\u201c]([^"\u201d\n]{14,})["\u201d]', re.I)
FLAW_RE = re.compile(r'\b(?:PL|RF-|[A-Z])\d{1,3}\b')
PL_WORDS = re.compile(r'\bPILOT_LESSONS(?:\.md)?(?:\s+rows?)?\s+(\d{1,3})\b')
FILM = re.compile(r'\bV\d+(?= is (?:great|excellent)\b)')      # his words about a film version ("V7 is great"), not the voice flaw of that number
NOT_IDS = {'A1', 'A2', 'A3', 'R1', 'R2'} - {'R1', 'R2'}      # A1-A3 are grades/amendments, not flaws (as evals.py)


def _norm(t): return ' '.join(re.sub(r'[`*_]', '', t).lower().split())


def ids_in(text):
    t = PL_WORDS.sub(lambda m: 'PL' + m.group(1), FILM.sub('', text or ''))
    out = []
    for m in FLAW_RE.findall(t):
        if m in ('A1', 'A2', 'A3') or m.startswith('RF-'): continue
        if m not in out: out.append(m)
    return out


def load_evals():
    """evals.py read-only (its id pattern and the names of files that are not checks); None when it will not import."""
    try:
        spec = importlib.util.spec_from_file_location('evals_ro', ROOT / 'scripts/evals.py')
        m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m
    except Exception:
        return None


PAGE_TEXT = re.compile(r'\*\*(?:R\d+[a-z]?|PL\d+|[A-Z]\d+)\b|(?:^[rbuf]*["\']+|\\n)\|\s*[A-Z]{0,2}\d+\s*\|')


def without_fixtures(src):
    """A test's source with the strings that write a rule page (`**R20q Old** x`, `| F1 | ... |`) blanked: an id there is test data."""
    try:
        toks = list(tokenize.generate_tokens(io.StringIO(src).readline))
    except (tokenize.TokenError, SyntaxError):
        return src
    lines = src.splitlines(True)
    starts = [0]
    for l in lines: starts.append(starts[-1] + len(l))
    out = list(src)
    for t in toks:
        if tokenize.tok_name[t.type] in ('STRING', 'FSTRING_MIDDLE') and PAGE_TEXT.search(t.string):
            a, b = starts[t.start[0] - 1] + t.start[1], starts[t.end[0] - 1] + t.end[1]
            out[a:b] = ['\n' if c == '\n' else ' ' for c in out[a:b]]
    return ''.join(out)


class Enforcers:
    """Which files name a flaw id as a check, a golden case or a gate (same rule as evals.catchers, on a given root, this view excluded)."""
    def __init__(self, root):
        self.files = []
        ev = load_evals()
        self.loop = tuple(getattr(ev, 'LOOP_FILES', ('evals.py', 'learn.py', 'retro.py')))
        self.idpat = getattr(ev, '_id_pattern', None)
        for pat in ('pipeline/qa/*.py', 'scripts/*.py', 'evals/golden/*.yaml', 'tests/*.py', 'pipeline/qa/*.tsv'):
            for f in sorted(root.glob(pat)):
                if f.name in self.loop or f.name in SKIP_ENFORCERS: continue
                text = f.read_text(errors='ignore')
                if f.parent.name == 'tests' and f.suffix == '.py': text = without_fixtures(text)
                self.files.append((f.name, text))

    def pat(self, i):
        if self.idpat: return self.idpat(i)
        return re.compile(rf'\b{i}\b|\bPILOT_LESSONS(?:\.md)?(?:\s+rows?)?\s+{i[2:]}\b') if i.startswith('PL') else re.compile(rf'\b{i}\b')

    def of(self, i):
        p = self.pat(i)
        return sorted({n for n, t in self.files if p.search(t)})


def unit_id(u):
    """The id a line has in rules/meta.jsonl: its own id (R13, F1, V14, PL76, R18h), else a prefix for its kind and a hash of its words."""
    if u.own_id: return u.own_id
    pre = {'box': 'CL', 'dated': 'DL', 'standard': 'ST', 'correction': 'CR', 'hard': 'HR', 'ref': 'KB'}.get(u.kind, 'LN')
    return f'{pre}-{hashlib.sha1(_norm(u.full()).encode()).hexdigest()[:8]}'


def read_meta_lines(root):
    """-> the records of rules/meta.jsonl in file order. A bad line stops with its number, never a traceback."""
    out = []
    p = pathlib.Path(root) / 'rules/meta.jsonl'
    if p.is_file():
        for n, line in enumerate(p.read_text().splitlines(), 1):
            if not line.strip(): continue
            try:
                r = json.loads(line)
                if not isinstance(r, dict) or not isinstance(r.get('id'), str): raise ValueError
            except ValueError:
                sys.exit(f'rules: rules/meta.jsonl:{n} is not a JSON record with an id')
            out.append(r)
    return out


def read_meta(root):
    """-> {id: record} of the confirmed records (a guessed one is ignored: guesses are made live from the page). A later line for the
    same id and the same page line adds to the earlier one; a line with another page-line hash starts the record again."""
    out = {}
    for r in read_meta_lines(root):
        if r.get('guessed'): continue
        old = out.get(r['id'])
        out[r['id']] = dict(old, **r) if old and r.get('line_hash', old.get('line_hash')) == old.get('line_hash') else dict(r)
    return out


HEADING_MARK = re.compile(r'^##\s+')


def line_hash(u, rec):
    """Hash of what a record was made against: the page, the heading the line stands under, and the line (a rule R1... is its whole
    section). A line moved to another section or page makes its records stale."""
    t = rec.get(u.own_id) if u.kind == 'rule' and u.own_id in rec else u.full()
    where = f'{getattr(u, "rel", None) or u.src} > {u.head}'
    return hashlib.sha1(f'{_norm(where)} | {_norm(HEADING_MARK.sub("", t))}'.encode()).hexdigest()[:12]


# ---------------------------------------------------------------- reading the pages
class Unit:
    def __init__(self, src, head, line, text, kind, own_id=None, cells=None, parent=None):
        self.src, self.head, self.line, self.text, self.kind, self.own_id, self.cells, self.parent = src, head, line, text, kind, own_id, cells or [], parent
        self.stage = None; self.out = None; self.idx = None; self.heir = None

    def full(self):
        return ' '.join(self.cells) if self.cells and self.kind != 'standard' else self.text

    def link(self):
        return f'{self.src}:{self.own_id or self.head}'


def cells_of(row):
    s = row.strip().strip('|')
    return [c.strip() for c in re.split(r'(?<!\\)\|', s)]


def read_units(root):
    """-> list of Unit from every source page. A page missing from root is skipped."""
    units = []
    def page(name): 
        p = root / 'channel' / name
        return p.read_text().splitlines() if p.is_file() else None

    for name in ('RULES.md', 'SCRIPT_FLAWS.md', 'PILOT_LESSONS.md', 'CHECKLIST.md', 'AGENT_STANDARDS.md', 'PRODUCTION_PROCESS.md', 'ENGINE.md'):
        lines = page(name)
        if lines is None: continue
        head = ''; last = None
        for n, raw in enumerate(lines, 1):
            m = re.match(r'(#{2,3})\s+(.*)', raw)
            if m:
                head = m.group(2).strip(); last = None
                if name == 'RULES.md':
                    r = re.match(r'(R\d+)\s+(.*)', head)
                    if r: units.append(Unit(name, head, n, r.group(2), 'rule', own_id=r.group(1)))
                continue
            if raw.startswith('|'):
                c = cells_of(raw)
                if not c or re.match(r'^:?-{2,}', c[0]) or c[0] in ('ID', '#', 'Stage (agent)'): continue
                if name == 'SCRIPT_FLAWS.md' and re.fullmatch(r'[A-Z]\d{1,3}', c[0]):
                    last = Unit(name, head, n, c[1] if len(c) > 1 else '', 'flaw', own_id=c[0], cells=c); units.append(last)
                elif name == 'PILOT_LESSONS.md' and re.fullmatch(r'\d{1,3}', c[0]):
                    last = Unit(name, head, n, c[1] if len(c) > 1 else '', 'lesson', own_id='PL' + c[0], cells=c); units.append(last)
                elif name == 'AGENT_STANDARDS.md' and head.startswith('2. Every stage') and len(c) >= 3:
                    last = Unit(name, head, n, c[2], 'standard', own_id=None, cells=c); units.append(last)
                elif name in ('PRODUCTION_PROCESS.md', 'ENGINE.md') and DATED.search(raw):
                    last = Unit(name, head, n, ' '.join(c), 'dated', cells=c); units.append(last)
                continue
            b = re.match(r'(\s*)(?:[-*]|\d+\.)\s+(?:\[[ x~]\]\s+)?(.*)', raw)
            if b and not b.group(1):
                text = b.group(2)
                kind = None
                if name == 'CHECKLIST.md': kind = 'box'
                elif name == 'SCRIPT_FLAWS.md' and head.startswith('Added'): kind = 'dated'
                elif name == 'RULES.md' and DATED.search(text): kind = 'dated'
                elif name == 'AGENT_STANDARDS.md' and head.startswith('3. Albert'): kind = 'correction'
                elif name == 'PILOT_LESSONS.md' and head.startswith('Corrections'): kind = 'dated'
                elif name in ('PRODUCTION_PROCESS.md', 'ENGINE.md') and DATED.search(text): kind = 'dated'
                if kind:
                    last = Unit(name, head, n, text, kind); units.append(last)
                    lead = re.match(r'([A-Z]\d{1,3})\b', text)
                    if kind == 'dated' and lead and name == 'SCRIPT_FLAWS.md': last.own_id = None
                else: last = None
                continue
            if raw.startswith((' ', '\t')) and raw.strip() and last is not None:
                s = raw.strip()
                if s.startswith('(') and DATED.search(s):
                    last = Unit(name, head, n, s, 'dated', parent=last); units.append(last)
                elif last.kind != 'dated' or not last.parent:
                    last.text += ' ' + s
                else: last.text += ' ' + s
            elif not raw.strip(): continue
            elif name in ('PRODUCTION_PROCESS.md', 'ENGINE.md') and DATED.search(raw) and not raw.startswith(('#', '>')):
                last = Unit(name, head, n, raw.strip(), 'dated'); units.append(last)
    return units


def stage_titles(root):
    """-> {key: 'N. Title'} from content/_template/status.md; the numbered sections are the production stages."""
    p = root / 'content/_template/status.md'
    out = {}
    if p.is_file():
        for h in re.findall(r'^## (\d+b?)\. (.*)$', p.read_text(), re.M):
            for k, rx in STAGES:
                if k not in out and re.search(rx, h[1].lower()): out[k] = f'{h[0]}. {h[1]}'; break
    for k, _ in STAGES: out.setdefault(k, k)
    return out


# heading -> stage for the pages whose headings name the stage; None = decide from the words
HEAD_MAP = {
    'CHECKLIST.md': [(r'^topic', 'research'), (r'^title|^thumbnail|^packaging|^safety', 'package'), (r'^structure', 'outline'),
                     (r'^first 30', 'opening-test'), (r'^before the render', 'pictures'), (r'^after the render', 'render'),
                     (r'^ending and after', 'publish'), (r'^production machinery', 'render'), (r'^channel', 'every'), (r'^albert', 'every')],
    'SCRIPT_FLAWS.md': [(r'^a\.|^b\.|^c\.', 'script'), (r'^d\.', 'voice')],
    'PILOT_LESSONS.md': [(r'^1\.|^2\.', 'script'), (r'^3\.', 'voice'), (r'^5\.|^6\.', 'every')],
    'PRODUCTION_PROCESS.md': [(r'^phase 0', 'research'), (r'^phase 1', 'research'), (r'^phase 2b', 'opening'), (r'^phase 2\.', 'script'),
                              (r'^phase 3', 'pictures'), (r'^phase 4', 'voice'), (r'^phase 5', 'render'), (r'^phase 6', 'package'), (r'^phase 7', 'publish')],
    'ENGINE.md': [(r'^5\. the brakes|^7\.|^9\.|^3\.|^1\.|^2\.|^6\.|^8\.', 'every'), (r'^4\.', 'every')],
    'AGENT_STANDARDS.md': [],
}
HEAD_DEFAULT = {'CHECKLIST.md': [(r'^body', 'script'), (r'^look and sound', 'pictures')],
                'PILOT_LESSONS.md': [(r'^video 2|^corrections|^4\.', 'every')], 'SCRIPT_FLAWS.md': [(r'^added', 'every')],
                'PRODUCTION_PROCESS.md': [(r'^$|^[^p]', 'every')], 'ENGINE.md': [(r'', 'every')]}
RULE_STAGE = {'R1': 'pictures', 'R2': 'opening', 'R3': 'script', 'R4': 'script', 'R5': 'script', 'R6': 'pictures', 'R7': 'pictures', 'R8': 'outline',
              'R9': 'research', 'R10': 'script', 'R11': 'cold-review', 'R12': 'pictures', 'R13': 'voice', 'R20': 'render'}      # R20 (21 Dec 2026, review 8 row E): production machinery files under render
AGENT_STAGE = [(r'^facts', 'research'), (r'^story', 'outline'), (r'^script', 'script'), (r'^reviews', 'cold-review'), (r'^topic', 'research'),
               (r'^checks on the render', 'render'), (r'^results', 'publish'), (r'^training', 'every'), (r'^pictures', 'pictures'), (r'^voice', 'voice'),
               (r'^opening and render', 'render'), (r'^package', 'package'), (r'^showrunner', 'every'), (r'^whole operation', 'every')]


def keyword_stage(text):
    low = text.lower()
    for k, rx in KW:
        if re.search(rx, low): return k
    return None


def classify(u):
    """Set u.stage; None when it cannot be told."""
    if u.kind == 'rule': return RULE_STAGE.get(u.own_id) or keyword_stage(u.text)
    if u.kind == 'standard':
        for rx, k in AGENT_STAGE:
            if re.search(rx, u.cells[0].lower()): return k
    if u.kind == 'flaw':
        L = u.own_id[0]
        if L in 'FMN': return 'script'
        if L == 'V': return 'voice'
        if L == 'P': return keyword_stage(u.text + ' ' + ' '.join(u.cells[2:])) if keyword_stage(u.text) in ('render', 'opening', 'opening-test') else 'pictures'
    for rx, k in HEAD_MAP.get(u.src, []):
        if re.search(rx, u.head.lower()): return k
    k = keyword_stage(u.text)
    if k: return k
    for rx, d in HEAD_DEFAULT.get(u.src, []):
        if re.search(rx, u.head.lower()): return d
    return None


# ---------------------------------------------------------------- the view
def clip(text, n):
    t = ' '.join(re.sub(r'\s+', ' ', text).split())
    w = t.split(' ')
    if len(w) <= n: return t
    return ' '.join(w[:n]).rstrip(' ,;:(') + ' ...'


def clean(text):
    t = re.sub(r'\((?:added|Added|Corrected|Correction|Dated line|Held by)[^()]*(?:\([^()]*\)[^()]*)*\)', '', text)     # a dated parenthesis is the layer, not the rule
    t = re.sub(r'\*\*|`', '', t)
    t = re.sub(r'\s+', ' ', t).strip(' ;,')
    return t


NO_LONGER = re.compile(r'(?i:no longer true)')
DEAD_HEAD = re.compile(r'\bSUPERSEDED\b|\bNOT IN FORCE\b')
REPLACES_ABOVE = re.compile(r'(?i:this replaces the) (\d+) above\b')
AWAITING = re.compile(r"awaiting (?:Albert|his )|ours, awaiting|waits for his (?:v\d+ notes|yes|confirm)|waiting for Albert's yes\)", re.I)


def awaiting(u):
    """The page says this line waits for Albert (its own words or its heading; words quoted inside it do not count)."""
    return bool(AWAITING.search(re.sub(r'["\u201c][^"\u201d]*["\u201d]', '', f'{u.head} {u.full()}')))


END_DEAD = re.compile(r'^<!--\s*end of (?:the )?SUPERSEDED\b.*-->\s*$')


def dead_spans(path):
    """-> [(first line, last line, heading)] a page's SUPERSEDED / NOT IN FORCE headings govern: their own lines and every deeper
    section under them. A banner (a dead heading with no lines of its own, followed by a section of the same level) also governs
    the sections after it, up to a higher heading or a line `<!-- end of SUPERSEDED ... -->`."""
    return dead_spans_in(path.read_text()) if path.is_file() else []


def dead_spans_in(text):
    lines = text.splitlines()
    heads = [(n, len(m.group(1)), m.group(2).strip()) for n, l in enumerate(lines, 1) for m in [re.match(r'(#{1,6})\s+(.*)', l)] if m]
    out = []
    for i, (n, level, title) in enumerate(heads):
        if not DEAD_HEAD.search(title) or NOW_IN_FORCE.search(title): continue
        nxt = heads[i + 1] if i + 1 < len(heads) else None
        banner = bool(nxt) and nxt[1] <= level and not any(l.strip() for l in lines[n:nxt[0] - 1])
        stop = next((m for m, lv, _ in heads[i + 1:] if lv < level or (lv == level and not banner)), len(lines) + 1)
        end = next((k for k, l in enumerate(lines[n:stop - 1], n + 1) if END_DEAD.match(l)), stop)
        out.append((n, end - 1, title))
    return out


# supersession said in plain words on a rule line: "R20q is superseded", "supersedes R20q", "replaces PL75" (23 Dec 2026, review 4 M1)
_ID = r'(?:R\d+[a-z]?|PL\d+|[BFMNPSV]\d+)'
_IDS = rf'({_ID}(?:\s*(?:,|and)\s*{_ID})*)'
_END = r'(?=\s*(?:[:;.,)]|$)|\s+by\b)'      # "is superseded in part", "replaces R13's limit" and "replaces R13 checks" are not this
SAYS_SUPERSEDED = (re.compile(rf'\b{_IDS}\s+(?:is|are)\s+(?:now\s+)?superseded{_END}'),
                   re.compile(rf'\b(?i:supersedes|replaces)\s+{_IDS}{_END}'))
HEDGED = re.compile(r'(?i:\b(?:not|never|no|nothing|if|when|until|unless|whether|once|would|will|may|might|can|could|should|cannot|propos\w*|whether|says?|said|claims?|that|because|before|after)\b|n\'t\b|\?)')
STATES = ('rule', 'subrule', 'hard', 'dated', 'correction')      # a flaw or lesson row describes what went wrong: it retires nothing


def supersede_named(units):
    """A live rule line that says another rule id is superseded takes that id's own lines out. Read from the page at every call."""
    for u in units:
        if u.kind not in STATES or u.out or awaiting(u): continue
        # words inside quotation marks or backticks are somebody else's
        text = re.sub(r'`[^`]*`|"[^"]*"|\u201c[^\u201d]*\u201d', ' _ ', u.full())
        for rx in SAYS_SUPERSEDED:
            for m in rx.finditer(text):
                clause = re.split(r'[.;:](?=\s)|[()]', text[:m.start()])[-1]
                if HEDGED.search(clause) or text[m.end():].split('.')[0].rstrip().endswith('?'): continue
                for i in re.findall(_ID, m.group(1)):
                    for v in units:
                        if v.own_id == i and v is not u and u.own_id != i and not v.out:
                            v.out = ('superseded', f'{u.src}:{u.line} says "{" ".join(m.group(0).split())}"'); v.heir = u


def mark_status(units, meta=None, rec=None, root=ROOT):
    """Fill u.out with (status, reason): 'superseded' / 'not in force' leave the line out of the view (and listed there).
    The PAGE is the truth: its markers are read first and no record lifts them. A record in rules/meta.jsonl may only take a line
    out, and only while the page line is the one it was made against (line_hash)."""
    norm = [(_norm(u.full()), u) for u in units]
    spans = {}
    for n, u in enumerate(units):
        txt = u.full()
        for q in REPLACES.findall(txt):
            nq = _norm(q)[:80]
            for nt, v in norm:
                if v is u or v.out or v.line == u.line and v.src == u.src: continue
                if nq in nt and len(nq) >= 0.5 * len(nt):          # the quoted words are (most of) the old line: the old line goes
                    v.out = ('superseded', f'replaced by {u.link()}'); v.heir = u
        for num in REPLACES_ABOVE.findall(txt):                    # "This replaces the 5 above": the nearest earlier line of the section with that number
            old = next((v for v in reversed(units[:n]) if v.src == u.src and v.head == u.head and re.search(rf'(?<![\w.$]){num}(?![\w.])', v.full())), None)
            if old is not None and not old.out: old.out = ('superseded', f'replaced by {u.src}:{u.line} ("This replaces the {num} above")'); old.heir = u
        if NO_LONGER.search(txt) and u.kind != 'rule' and not u.out:
            u.out = ('superseded', 'its page says "No longer true"')
        rel = getattr(u, 'rel', None) or f'channel/{u.src}'
        if rel not in spans: spans[rel] = dead_spans(pathlib.Path(root) / rel)
        dead = next((title for a, b, title in spans[rel] if a <= u.line <= b), None)
        if dead and not u.out:      # the heading is quoted whole: it may name what still applies
            u.out = ('superseded', f'its page heading marks the section dead: "{dead}"')
        if NOT_IN_FORCE.search(txt) and not NOW_IN_FORCE.search(txt) and u.kind != 'rule':
            if not u.out: u.out = ('not in force', 'marked NOT IN FORCE / PROPOSAL on its page')
    supersede_named(units)
    for u in units:
        r = (meta or {}).get(unit_id(u))
        if not r or u.out or r.get('line_hash') != line_hash(u, rec or {}): continue
        st = r.get('status')
        if r.get('superseded_by'): u.heir = next((v for v in units if unit_id(v) == r['superseded_by']), None)
        if r.get('superseded_by'): u.out = ('superseded', f'replaced by {r["superseded_by"]} (rules/meta.jsonl: {r.get("evidence", "")})')
        elif st == 'proposed': u.out = ('not in force', 'status proposed in rules/meta.jsonl')
        elif st in ('superseded', 'retired'): u.out = ('superseded', f'status {st} in rules/meta.jsonl')


def build_model(root):
    units = read_units(root)
    for u in units: u.stage = classify(u)
    mark_status(units, read_meta(root), records(root), root)
    prim = {}                       # id -> Unit that defines it
    for u in units:
        if u.own_id and u.kind in ('flaw', 'rule', 'lesson'): prim.setdefault(u.own_id, u)
    alias = {}                      # PL76 -> V14 when the lesson row's own words name a flaw row
    for u in units:
        if u.kind == 'lesson':
            for i in ids_in(u.text + ' ' + (u.cells[3] if len(u.cells) > 3 else '')):
                if i in prim and i != u.own_id and prim[i].kind in ('flaw', 'rule'): alias[u.own_id] = i; break
    groups, order = {}, []
    for u in units:
        cand = [alias.get(i, i) for i in ([u.own_id] if u.own_id else []) + ids_in(u.text if u.kind != 'standard' else ' '.join(u.cells))]
        key = next((c for c in cand if c in prim and (prim[c].kind in ('flaw', 'rule') or c == u.own_id)), None)
        if key is None and cand:
            key = cand[0] if cand[0].startswith('PL') and cand[0] in prim else None
        if key is None and u.parent is not None: key = next((k for k, g in groups.items() if u.parent in g), None)
        if key is None: key = f'~{u.src}:{u.line}'
        if key not in groups: groups[key] = []; order.append(key)
        groups[key].append(u)
    return units, prim, groups, order


def build(root=ROOT):
    root = pathlib.Path(root)
    units, prim, groups, order = build_model(root)
    enf = Enforcers(root)
    titles = stage_titles(root)
    body = {k: [] for k in KEYS}; left = []; unplaced = []; counts = {k: 0 for k in KEYS}
    seen_units = set()

    def rank(key):
        u = groups[key][0]
        pr = prim.get(key)
        return ({'rule': 0, 'flaw': 1, 'lesson': 2}.get(pr.kind, 3) if pr else 4, key if pr else '', u.src, u.line)

    def natural(k):
        m = re.match(r'([A-Za-z]+)(\d+)', k)
        return (m.group(1), int(m.group(2))) if m else (k, 0)

    for key in sorted(order, key=lambda k: (rank(k)[0], natural(k) if k in prim else (k, 0), rank(k)[2:])):
        us = groups[key]
        live = [u for u in us if not u.out]
        for u in us:
            if u.out: left.append((u, u.out))
        if not live: continue
        pr = prim.get(key)
        lead = pr if (pr and not pr.out) else live[0]
        if lead.kind == 'lesson' and re.search(r'\bproposal\b', lead.full(), re.I):      # a row that also carries a "proposal: ..." sentence: its box says what is in force
            lead = next((u for u in live if u.kind == 'box' and '->' in u.text), lead)
        stage = lead.stage or next((u.stage for u in live if u.stage), None)
        if stage is None:
            unplaced.extend(live)
            continue
        text = line_for(lead, live, key, enf, pr)
        body[stage].append(text); counts[stage] += 1

    return render(root, titles, body, counts, left, unplaced)


ABBR = {'RULES': 'RU', 'SCRIPT_FLAWS': 'SF', 'PILOT_LESSONS': 'PL', 'CHECKLIST': 'CL', 'AGENT_STANDARDS': 'AS', 'PRODUCTION_PROCESS': 'PP', 'ENGINE': 'EN'}


def short_src(v):
    f = ABBR[v.src[:-3]]
    if v.own_id: return f'{f}:{v.own_id}'
    # (17 Dec 2026) a heading is cited with [brackets], never "quotes": quotation marks on a channel page mean Albert's words (test_docs_quotes)
    return f'{f}:[{clip(re.sub(r"^[0-9]+b?\. ", "", v.head), 3).replace(" ...", "")}]'


def line_for(lead, live, key, enf, pr):
    u = lead
    if u.kind == 'flaw':
        right = u.cells[3] if len(u.cells) > 3 else ''
        said, do = clip(clean(u.text), 4), clip(clean(right), 3)
        what = f'{said} -> {do}' if do else said
    elif u.kind in ('lesson', 'rule'): what = clip(clean(u.text), 7)
    elif u.kind == 'standard': what = f'{clean(u.cells[0])}: {clip(clean(u.cells[2]), 11)}'
    else: what = clip(strip_layer(re.sub(r'\*\*|`', '', u.text)) or clean(u.text), 8)
    ident = bool(re.match(r'(?:PL|[A-Z])\d+$', key))
    enfs = []
    if ident and not key.startswith('R'):
        for i in [key] + sorted({v.own_id for v in live if v.kind == 'lesson' and v.own_id != key}):
            for f in enf.of(i):
                if f not in enfs: enfs.append(f)
    srcs = []
    for v in live:
        s = short_src(v)
        if s not in srcs: srcs.append(s)
    later = [v for v in live if v.parent is not None and v is not u]
    lab = f'**{key}** ' if ident else ''
    check = ''
    if ident and not key.startswith('R'):
        check = f' [{", ".join(e.replace(".py", "") for e in enfs[:1])}]' if enfs else ' [no check]'
    note = ''.join(f' (later: {clip(strip_layer(re.sub(r'\*\*|`', '', v.text)), 8)})' for v in later[:1])
    return f'- {lab}{what}{note}{check} -> {"; ".join(srcs[:1])}{" +" + str(len(srcs) - 1) if len(srcs) > 1 else ""}'


def strip_layer(t):
    t = re.sub(r'^(?:\(?(?:Added|Corrected|Correction|Dated line)(?:[^:"\u201c]|(?<=\d):(?=\d)){0,120}:\s*)', '', t).strip(' ()')      # a time (04:45) is not the end of the prefix (19 Dec 2026)
    m = REPLACES.match(t) or REPLACES.search(t)
    if m:                                    # a replacing line: show the new rule, not the old words it quotes
        after = t[m.end():]
        c = after.find(':')
        if 0 <= c < 80: after = after[c + 1:]
        after = after.strip(' ()')
        if len(after.split()) >= 3: return after
    return t


def render(root, titles, body, counts, left, unplaced):
    total = sum(counts.values())
    out = ['# Current rules, per stage (generated; do not edit by hand)', '',
           'Built by `python3 scripts/rules.py build` from the rule pages (`rules.py check` fails when stale). The pages keep every line; this is one line per rule as it stands NOW. '
           'Repeats of one rule (flaw id, lesson row, checklist box) are one line; corrected and NOT-IN-FORCE lines are left out and listed at the end. '
           'Line ends: `[file]` = the check, test or golden case that names the rule, `[no check]` = none does; then sources as page:id or page:"heading" '
           '(RU RULES, SF SCRIPT_FLAWS, PL PILOT_LESSONS, CL CHECKLIST, AS AGENT_STANDARDS, PP PRODUCTION_PROCESS, EN ENGINE, all in channel/). The page wins over this summary.',
           f'Rules: {total}. Left out on purpose: {len(left)}. Could not place: {len(unplaced)}.', '']
    for k in KEYS:
        name = titles.get(k, k) if k != 'every' else 'Every stage (cross-cutting)'
        out.append(f'## {name}')
        out.append(f'(key `{k}`; {counts[k]} rules)')
        out.extend(body[k] or ['- (none placed)'])
        out.append('')
    out.append('## Left out on purpose')
    if not left: out.append('- (none)')
    for u, (why, note) in sorted(left, key=lambda x: (x[0].src, x[0].line)):
        note = note.split(' (rules/meta.jsonl:')[0]      # the record's evidence is in `rules.py show <id>`, not in the short view
        out.append(f'- {why}: {clip(clean(u.text) or u.text, 9)} -> {short_src(u)}' + (f' ({note})' if why == 'superseded' else ''))
    out.append('')
    out.append('## Could not place')
    out.append('Dated or rule lines the script could not give a stage (heuristic parsing); read them on their pages.')
    if not unplaced: out.append('- (none)')
    for u in sorted(unplaced, key=lambda x: (x.src, x.line)):
        out.append(f'- {clip(clean(u.text), 16)} -> {u.src}:{u.line} ({clip(u.head, 6)})')
    out.append('')
    return '\n'.join(out)


# ---------------------------------------------------------------- one record per rule (17 Dec 2026; channel/ONE_RECORD.md)
BASELINE = 'channel/archive/one_record_baseline.txt'
RECORD_PAGES = {'channel/RULES.md', 'channel/SCRIPT_FLAWS.md', 'channel/PILOT_LESSONS.md', 'channel/CURRENT_RULES.md', 'channel/ONE_RECORD.md',
                'memory/APPROVALS.md', 'evals/INBOX.md'}      # records, generated view, work items; memory/CORRECTIONS.md part 1 is handled by line
SCAN = ('channel/*.md', 'content/_template/*.md', 'content/_template/**/*.md', 'memory/MEMORY.md', 'memory/CORRECTIONS.md', '.claude/agents/*.md',
        'learning/agents/*.md', 'AGENTS.md', '.claude/CLAUDE.md', 'continuity/*.md', 'projects/*/*.md', '.claude/skills/*/SKILL.md')
LONG_WORDS = 30            # a line that cites a record id and runs past this is a restatement, not a pointer (pointer = id, <=12 words, check name, owner)
COPY_WORDS = 20            # more than this many words of a record's wording in one line = a copy, not a pointer
SHINGLE = 4


def _words(t): return re.findall(r"[a-z0-9$%.'-]+", re.sub(r'[`*_]', '', t.lower()))


def records(root):
    """-> {id: record text}: R1..R13 (the whole rule section), flaw rows and their dated bullets, lesson rows (PLn)."""
    rec = {}
    p = root / 'channel/RULES.md'
    if p.is_file():
        cur = None
        for line in p.read_text().splitlines():
            m = re.match(r'##\s+(R\d+)\b', line)
            if m: cur = m.group(1); rec[cur] = line; continue
            if re.match(r'##\s', line): cur = None
            elif cur: rec[cur] += ' ' + line
    p = root / 'channel/SCRIPT_FLAWS.md'
    if p.is_file():
        for line in p.read_text().splitlines():
            c = cells_of(line) if line.startswith('|') else []
            if c and re.fullmatch(r'[A-Z]\d{1,3}', c[0]): rec[c[0]] = rec.get(c[0], '') + ' ' + ' '.join(c)
            else:
                m = re.match(r'\s*-\s+([A-Z]\d{1,3})\b', line)
                if m: rec[m.group(1)] = rec.get(m.group(1), '') + ' ' + line
    p = root / 'channel/PILOT_LESSONS.md'
    if p.is_file():
        for line in p.read_text().splitlines():
            c = cells_of(line) if line.startswith('|') else []
            if c and re.fullmatch(r'\d{1,3}', c[0]): rec['PL' + c[0]] = rec.get('PL' + c[0], '') + ' ' + ' '.join(c)
    return rec


def _covered(lw, rw):
    """number of words of the line lw that sit inside a run of >= SHINGLE words also found, in order, in the record rw."""
    grams = {tuple(rw[i:i + SHINGLE]) for i in range(len(rw) - SHINGLE + 1)}
    hit = set()
    for i in range(len(lw) - SHINGLE + 1):
        if tuple(lw[i:i + SHINGLE]) in grams: hit.update(range(i, i + SHINGLE))
    return len(hit)


def copies_in(line, rec, words_cache):
    """-> [(id, covered words, ratio)] for the records this line copies (cited id, or the line is mostly that record)."""
    lw = _words(line)
    if len(lw) <= COPY_WORDS: return []
    if len(lw) <= LONG_WORDS and not ids_in(line): pass
    cited = set(ids_in(line)) & set(rec)
    out = []
    for i, rw in words_cache.items():
        cov = _covered(lw, rw)
        if cov <= COPY_WORDS and not (cov >= 12 and cov >= 0.5 * max(len(lw), len(rw))): continue
        ratio = cov / max(len(lw), len(rw))
        if i in cited or ratio >= 0.5 or cov > COPY_WORDS: out.append((i, cov, round(ratio, 2)))
    if not out and cited and len(lw) > LONG_WORDS: out.append((sorted(cited)[0], 0, 0.0))      # restated in its own words
    return sorted(out, key=lambda x: -x[1])[:1]


def scan_files(root):
    seen = []
    for g in SCAN:
        for f in sorted(root.glob(g)):
            rel = str(f.relative_to(root))
            if not f.is_file() or rel in RECORD_PAGES or '/archive/' in rel or rel in seen: continue
            seen.append(rel)
    return seen


def line_key(rel, line): return f'{rel}\t{hashlib.sha1(" ".join(line.split()).encode()).hexdigest()[:12]}'


def corrections_part2_start(text_lines):
    """CORRECTIONS.md part 1 (Albert's exact words) is a record: scan only from 'What Albert said, in our words' on."""
    for n, l in enumerate(text_lines):
        if l.startswith('## What Albert said, in our words'): return n
    return len(text_lines)


def lint_scan(root):
    rec = records(root)
    cache = {i: _words(t) for i, t in rec.items()}
    found = []
    for rel in scan_files(root):
        lines = (root / rel).read_text(errors='ignore').splitlines()
        start = corrections_part2_start(lines) if rel == 'memory/CORRECTIONS.md' else 0
        for n, line in enumerate(lines, 1):
            if n <= start: continue
            for i, cov, ratio in copies_in(line, rec, cache):
                found.append((rel, n, i, cov, ratio, line))
    return found


PTR = re.compile(r'((?:(?:PL\d+|PILOT_LESSONS \d+|[A-Z]\d{1,3})(?:,\s*)?)+) -> ([^;]*)')


def pointer_problems(root, rec):
    """A pointer's parenthesised check must be one the record's id really has (generated, so it cannot drift): -> [(file, line, text)]."""
    enf = Enforcers(root); bad = []
    for rel in scan_files(root):
        for n, line in enumerate((root / rel).read_text(errors='ignore').splitlines(), 1):
            for m in PTR.finditer(line):
                ids = [i for i in ids_in(m.group(1)) if i in rec]
                tail = re.findall(r'\(([\w .-]+)\)', m.group(2))
                if not ids or not tail: continue
                chk = tail[-1].strip(); allowed = set()
                for i in ids: allowed |= {e.replace('.py', '') for e in enf.of(i)}
                rules_only = all(re.fullmatch(r'R\d+', i) for i in ids)
                ok = (chk == 'RULES' and rules_only) or (chk == 'no check' and not allowed) or chk in allowed
                if not ok: bad.append((rel, n, f'{m.group(1)} -> ... ({chk}): the record has {sorted(allowed)[:4] or "no check"}'))
    return bad


def lint(root=ROOT, write=False):
    root = pathlib.Path(root)
    found = lint_scan(root)
    bp = root / BASELINE
    base = set(l for l in bp.read_text().splitlines() if l and not l.startswith('#')) if bp.is_file() else set()
    if write:
        bp.parent.mkdir(parents=True, exist_ok=True)
        bp.write_text('# Lines that still copy a record (channel/ONE_RECORD.md); phase 2 migrates each and empties this file. file<TAB>sha1 of the line.\n'
                      + ''.join(line_key(r, l) + '\n' for r, n, i, c, ra, l in found))
        print(f'wrote {BASELINE}: {len(found)} lines'); return 0
    keys = {line_key(r, l) for r, n, i, c, ra, l in found}
    bad = [f for f in found if line_key(f[0], f[5]) not in base]
    stale = sorted(base - keys)
    per = {}
    for r, n, i, c, ra, l in found: per[r] = per.get(r, 0) + 1
    for r, n, i, c, ra, l in bad:
        print(f'FAIL {r}:{n}: copies {i} ({c} words, overlap {ra}): {" ".join(l.split())[:90]}... -> keep a pointer: "{i} -> <12 words> (<check>)"')
    pb = pointer_problems(root, records(root))
    for rel, n, t in pb: print(f'FAIL {rel}:{n}: pointer names a check the record does not have: {t}')
    for k in stale: print(f'FAIL stale baseline entry (migrated or changed; remove it with: rules.py lint --write-baseline): {k}')
    print(f'lint: {len(found)} copying lines in {len(per)} pages, {len(found) - len(bad)} baselined, {len(bad)} new, {len(stale)} stale baseline entries, {len(pb)} pointers with a wrong check name')
    for r, c in sorted(per.items(), key=lambda x: -x[1]): print(f'  {c:3d} {r}')
    return 1 if bad or stale or pb else 0


# ---------------------------------------------------------------- pointers: generated from the record
def short_action(t, n=12):
    t = re.sub(r'\([^()]*\)', '', clean(t)); t = re.sub(r'\s+', ' ', t).strip(' ;,.:')
    return clip(t, n).replace(' ...', '')


def pointer_for(i, prim, enf):
    u = prim.get(i)
    if u is None: return None
    if u.kind == 'flaw': right = u.cells[3] if len(u.cells) > 3 else ''; what = short_action(right or u.text)
    elif u.kind == 'lesson': what = short_action(u.cells[3] if len(u.cells) > 3 and u.cells[3] else u.text)
    else: what = short_action(u.text)
    chk = 'RULES' if re.fullmatch(r'R\d+', i) else (enf.of(i)[:1] or [''])[0].replace('.py', '')
    return f'{i} -> {what} ({chk or "no check"})'


def pointers(argv):
    root = ROOT
    units, prim, groups, order = build_model(root)
    enf = Enforcers(root)
    if argv and argv[0] == '--stage':
        for u in sorted((u for u in units if u.own_id and u.stage == (argv[1] if len(argv) > 1 else '') and u.kind in ('rule', 'flaw', 'lesson')), key=lambda u: u.own_id):
            print(pointer_for(u.own_id, prim, enf))
        return 0
    if not argv: print('usage: rules.py pointers <page> | --stage <stage>'); return 2
    p = root / argv[0]
    if not p.is_file(): print(f'no such page: {argv[0]}'); return 2
    head, seen = '', set()
    for line in p.read_text().splitlines():
        if line.startswith('## '): head = line; continue
        for i in ids_in(line):
            if i in prim and (head, i) not in seen:
                seen.add((head, i)); print(f'{head[:40]:40s} {pointer_for(i, prim, enf)}')
    return 0


def stage_text(text, name):
    key = name.lower().strip().replace(' ', '-').replace('_', '-')
    heads = [(m.start(), m.group(1)) for m in re.finditer(r'^## (.*)$', text, re.M)]
    for i, (pos, h) in enumerate(heads):
        end = heads[i + 1][0] if i + 1 < len(heads) else len(text)
        sec = text[pos:end]
        mk = re.search(r'\(key `([^`]+)`', sec)
        num = re.match(r'(\d+b?)\.', h)
        if (mk and mk.group(1) == key) or (num and num.group(1) == key) or h.lower() == key:
            return sec.rstrip() + '\n'
    return None


KB_COMMANDS = ('for', 'find', 'show', 'coverage', 'guesses', 'confirm', 'eval', 'meta-check')      # the knowledge base: scripts/rules_kb.py, docs/RULES_KB.md


def main(argv):
    if argv and argv[0] in KB_COMMANDS:
        spec = importlib.util.spec_from_file_location('rules_kb_cli', pathlib.Path(__file__).resolve().parent / 'rules_kb.py')
        kb = importlib.util.module_from_spec(spec); spec.loader.exec_module(kb)
        return kb.main(argv)
    if argv and argv[0] == 'lint': return lint(write='--write-baseline' in argv)
    if argv and argv[0] == 'pointers': return pointers(argv[1:])
    if not argv or argv[0] not in ('build', 'check', 'stage'):
        print(__doc__); return 2
    cmd = argv[0]; target = ROOT / OUT
    text = build()
    if cmd == 'build':
        target.write_text(text); print(f'wrote {OUT} ({len(text.split())} words)'); return 0
    if cmd == 'check':
        if not target.is_file() or target.read_text() != text:
            print(f'{OUT} differs from a fresh build: run python3 scripts/rules.py build'); return 1
        print(f'{OUT} is current')
        kbf = pathlib.Path(__file__).resolve().parent / 'rules_kb.py'
        if not kbf.is_file(): return 0
        spec = importlib.util.spec_from_file_location('rules_kb_check', kbf); kb = importlib.util.module_from_spec(spec); spec.loader.exec_module(kb)
        return kb.main(['meta-check'], root=ROOT)
    if len(argv) < 2: print('usage: rules.py stage <name> [--full]'); return 2
    s = stage_text(text, argv[1])
    if s is None: print('no such stage; use one of: ' + ' '.join(KEYS)); return 2
    print(s, end='')
    if '--full' in argv:       # whole rules (cold-start review, 17 Dec 2026): each rule's full text from its source page, not the clipped one-liner above
        mk = re.search(r'\(key `([^`]+)`', s); key = mk.group(1) if mk else argv[1]
        units, prim, groups, order = build_model(ROOT)
        print('\n### Full text (from the source pages; they win on detail)')
        for u in sorted((u for u in units if u.own_id and u.stage == key and u.kind in ('rule', 'flaw', 'lesson') and not u.out), key=lambda u: (u.src, u.line)):
            print(f'- **{u.own_id}** ({u.src}:{u.line}) {u.full()}')
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
