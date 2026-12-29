"""Safety and policy check before a video is published (gate 11b; channel/POLICY.md, 13 Dec 2026 re-check).
A scan for the things that can cost the channel its income or its standing: advice, an "AI expert" voice, accusations the
record may not support, promised returns, kids' settings, missing disclosure lines, claims on the thumbnail that the script
does not source, and upload-day items (captions, end screen). It finds candidates; the fresh-agent compliance review
(pipeline/qa/compliance_review_prompt.md) and Albert judge them.

usage: python3 pipeline/qa/safety_check.py content/<folder> [--json]
Prints PASS / FAIL / WARN lines. Exit 1 on any FAIL. Every WARN is answered in the video's status.md.

Why each check exists (YouTube pages read 13 Dec 2026; links in channel/POLICY.md):
- Channels where an AI persona "presents itself as a human expert providing advice" on finances cannot be monetised
  (YouTube channel monetization policies, "AI Personas Related to Sensitive Topics").
- Template-made content with no original insight cannot be monetised ("Generic or Repetitive Content").
- YouTube can set a video to "made for kids" itself; that removes comments, end screens and personalised ads.
- We never give advice and never promise returns (channel/POLICY.md "Money topics")."""
import json, pathlib, re, sys
from collections import OrderedDict

REPO = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / 'pipeline/publish'))

LEAD = r"(^|[.!?;][\"”'’)\]]* |, and |, then )"        # the start of a sentence or clause, also after a closing quote mark
ADVICE = [r"\byou (should|must|need to|have to|ought to|might want to) (seriously |really |all |now )?(consider )?(buy|buying|sell|selling|invest|investing|hold|holding|short|dump|put|putting)\b",
          r"\b(we|i) (recommend|suggest|advise|urge)\b", r"\b(my|our) (advice|recommendation|top pick|pick)\b",
          r"\b(best|top) (stocks?|funds?|shares|etfs?|coins?|investments?) to (buy|own|hold)\b",
          r"\b(buy|sell) (it|this|them|these) (now|today|before)\b", r"\bdon'?t (buy|sell) (it|this|them|these)\b",
          r"\bfinancial (guidance|planning advice)\b", r"\b(investment|stock|trading) tips?\b", r"\bwealth management advice\b",
          # an order to the viewer about their own money: "Put your savings into ...", "Keep your money in ..."
          LEAD + r"(put|move|keep|park|invest|buy|sell|hold|shift|pull)\b[^.!?]{0,40}\byour (money|savings|cash|portfolio|pension|retirement|investments?|nest egg)\b"]
# Softer shapes that may be advice or may be the story talking: WARN, for the reviewer to judge.
RECOMMEND = [LEAD + r"(buy|sell|short|own|dump|load up on|get (into|out of))\b(?! (side|back|backs|out)\b)",          # a bare trade order opening a sentence
             r": (put|move|keep|park|invest|buy|sell|hold)\b[^.!?]{0,40}\byour (money|savings|cash|portfolio|pension|retirement|investments?)\b",   # after a colon it is usually someone in the story speaking
             r"\b(i|we)('d| would) (buy|sell|own|short|avoid|hold)\b", r"\bconsider (buying|selling|owning|holding|putting)\b",
             r"\bif you have (spare |extra |some )?(cash|money|savings)\b",
             r"\b(smart|best|right|safe|safest|wise|wisest|obvious) (move|bet|play|choice|thing to do)\b[^.!?]{0,30}\b(is|would be|for (you|anyone|everyone|investors|savers|viewers))\b",
             r"\b(is|are|looks like|remains) (a|an) (strong |clear |screaming )?(buy|sell|must[- ]own|no[- ]brainer|bargain)\b",
             r"\bworth (buying|owning|holding)\b", r"\b(anyone|everyone|investors|savers|viewers) (should|must|ought to|need to)\b",
             r"\bif (i|we) were you\b", r"\byou('d| would) be (wise|smart|foolish|mad) to\b"]
ROLE = r"(financial |investment |licensed |certified |professional |former )?(advis[eo]r|analyst|expert|planner|trader|economist|broker|accountant|banker|fund manager)"
PERSONA = [rf"\b(i am|i'm|i was|i work(ed)? as) an? {ROLE}\b",
           rf"\b(speaking )?as an? {ROLE},? (i|we|my|let me)\b",      # "As an analyst, I ..." (not "known as an expert", said of someone in the story)
           r"\bin my (experience|career|\d+ years)\b", r"\bmy (portfolio|clients?|own money|brokerage)\b",
           r"\bi('ve| have) (traded|invested|managed|worked (on|in|at))\b", r"\bi personally\b", r"\btrust me\b"]
PROMISE = [r"\bguaranteed\b", r"\bget rich\b", r"\brisk[- ]free\b", r"\bcan'?t lose\b", r"\bto the moon\b", r"\bpassive income\b",
           r"\bdouble your money\b", r"\bfinancial freedom\b", r"\bsecret they don'?t want you to know\b"]
LEGAL = r"\b(fraud\w*|criminal\w*|crook\w*|thie(f|ves)|stole|stolen|steal\w*|scam\w*|con ?man|con artist|liar|lied|lying|guilty|convict\w*|charged|indict\w*|alleg\w*|accus\w*|ponzi|embezzl\w*|brib\w*|insider trading|launder\w*|swindl\w*|cheat\w*)\b"
# (added 14 Dec 2026, setup review 10 finding F2) the wider list: matters about a named person or company that the record may not support. Seeing a sentence is
# not a failure: each one must then meet the rules in main() section 5 (a ledger row with a saved primary source, sensitive: true, neutral attribution, no stronger word than the source).
LEGAL_MORE = (r"\b(investigat\w*|probe[sd]?|probing|violat\w*|lawsuits?|sued|sues|suing|material weakness\w*|misconduct|allegations?|arrest\w*|sentenc\w*|illegal\w*|unlawful\w*|"
              r"broke (the|u\.?s\.?|federal|securities|\w+) law|break (the|u\.?s\.?) law|fined|fines? of|a fine|misled|mislead\w*|defraud\w*|cooked (the|its|his|their) books|"
              r"wrongdoing|liable|perjur\w*|subpoena\w*|whistleblow\w*|under oath)\b")
# softer words that are often just the story (a CEO resigned, a claim settled, a firm went bankrupt): the sentence is SEEN and listed (WARN), but needs no ledger row
LEGAL_WEAK = r"\b(resign\w*|reinstat\w*|settle[sd]?|settlements?|affairs?|fired|ousted|forced out|hid|hidden|conceal\w*|bankrupt\w*|insolven\w*|recall\w*)\b"
LEGAL_ALL = "(?:" + LEGAL + ")|(?:" + LEGAL_MORE + ")"
ATTRIBUTION = r"\b(the (filing|report|10-?[kq]|8-?k|release|ruling|complaint|court (said|ruled|found))|(filing|report|release|10-?[kq])['’]s|says|said|states?|stated|according to|reports?|reported|disclosed?|discloses|calls? (it|them)|ruled)\b"
STRONG = r"\b(broke|break|breaks|violated|violates|illegal\w*|unlawful\w*|defraud\w*|misled|lied|fraud\w*|stole|criminal\w*|guilty|cooked|cheat\w*|crimes?)\b"
SENSITIVE = r"\b(dead|death|dies|died|dying|funeral\w*|obituar\w*|passed away|passing of|tragedy|tragic|kill\w*|suicide|murder\w*|shoot\w*|shot|terror\w*|war|bomb\w*|rape\w*|abus\w*|drug\w*|cocaine|heroin|overdose\w*|sex\w*|nude\w*|porn\w*)\b"
POLITICS = r"\b(democrat\w*|republican\w*|trump|biden|harris|obama|election\w*|tariffs?|left[- ]wing|right[- ]wing|liberals?|conservatives?|socialis\w*|communis\w*|immigra\w*|abortion)\b"
OWN_VIEW = r"\b(our (own )?(arithmetic|view|sums|maths?|calculation|estimate|analysis|reading|take)|in our view|we (worked|added|ran|did) (it|the numbers|the sums|this|that)( out| up)?)\b"
IMPERATIVE = LEAD + r"(never|always|don'?t|do not|make sure|remember to|know|keep|avoid|start|stop|buy|sell|invest|save|put|hold|diversify|spread|pay off|check|ask yourself)\b"
MONEY_WORD = r"\b(money|savings?|invest\w*|stocks?|shares?|funds?|debts?|loans?|borrow\w*|spend\w*|cash|sell|buy|portfolio|pension|retire\w*|mortgage|credit|interest|budget)\b"
CONTRACTION = {'it', 'that', 'what', 'here', 'there', 'let', 'who', 'he', 'she', 'where', 'how', 'when', 'why', 'everyone', 'nobody', 'one'}
WEALTH = r"\b(fortune|wealth|net worth|rich|richest|billionaire)\b"
KIDS = r"\b(kids?|children|child|toys?|nursery|bedtime|cartoon for)\b"
PHOTO = r"\b(photo(graph)?s?|footage|clip of|news clip|stock video|screenshot of)\b|(?<!no )(?<!label )(?<!our )(?<!channel )\blogos?\b"


def read_script(path):
    """-> (spoken paragraphs [(section, visual note, spoken text)], sources text, whole text)"""
    text = path.read_text() if path.exists() else ''
    spoken, sec, sources, in_sources = [], '', [], False
    for line in text.splitlines():
        if line.startswith('## '):
            sec = line[3:].strip(); in_sources = sec.lower().startswith('sources')
            if not in_sources and sec.lower().startswith(('changes', 'notes')): sec = '(notes)'
            continue
        if in_sources: sources.append(line); continue
        m = re.match(r'\[(.*?)\]\s*(.+)', line)
        if m and sec != '(notes)': spoken.append((sec, m.group(1), m.group(2).strip()))
    return spoken, '\n'.join(sources), text


def ledger_rows(v):
    f = v / 'claims.yaml'
    if not f.exists(): return []
    try:
        import yaml
        return [c for c in ((yaml.safe_load(f.read_text()) or {}).get('claims') or []) if isinstance(c, dict)]
    except Exception: return []


def _n(t): return ' '.join(re.sub(r"[^a-z0-9' ]+", ' ', str(t).lower().replace('\u2019', "'")).split())


def supports(sentence, snippet):
    """A ledger row's `says` snippet supports a spoken sentence when one holds the other (compared as lower-case words)."""
    a, b = _n(sentence), _n(snippet)
    return bool(a and b and len(b.split()) >= 3 and (a in b or b in a))


CLAUSE_SPLIT = re.compile(r',\s+(?:and|but|so|while|though|which|yet)\s+|;\s+|:\s+|\s+(?:\u2014|--)\s+')       # the parts of one sentence that can carry different claims
STOP = set('the a an and or of to in on at is are was were be been it its that this for with by as from he his she her they their than then so but not no'.split())


def _nearest_sensitive(rows, clause, word):
    """The `sensitive: true` rows whose own words (fact, says, quote) hold the trouble word and share the most plain words with the clause: where the clause's `says` belongs."""
    cw = {w for w in _n(clause).split() if w not in STOP and len(w) > 2}; scored = []
    for r in rows:
        if r.get('sensitive') is not True: continue
        text = _n(' '.join([str(r.get('fact', '')), str(r.get('quote', ''))] + [str(x) for x in (r.get('says') or [])]))
        if word[:6] not in text: continue
        scored.append((-len(cw & set(text.split())), str(r.get('id'))))
    return [i for _, i in sorted(scored)[:2]]


ABBR = re.compile(r'\b(U\.S|U\.K|U\.N|Inc|Corp|Co|Ltd|St|Mr|Mrs|Ms|Dr|vs|No|approx|e\.g|i\.e)\.(?=\s+[a-z\d(])|\b(U\.S|U\.K)\.(?=\s)')


def sentences(par):
    par = re.sub(r'\b(U)\.(S|K|N)\.', lambda m: f'{m.group(1)}\x00{m.group(2)}\x00', par)       # U.S. is not the end of a sentence
    return [s.strip().replace('\x00', '.') for s in re.split(r'(?<=[.!?])["”\'’)\]]*\s+', par) if s.strip()]      # also after a closing quote mark


def hits(patterns, text):
    pats = patterns if isinstance(patterns, list) else [patterns]
    return [s for s in sentences(text) if any(re.search(p, s, re.I) for p in pats)]


def main(folder, as_json=False):
    v = pathlib.Path(folder).resolve(); out = []
    add = lambda lvl, msg: out.append((lvl, msg))
    spoken, sources, raw = read_script(v / 'script.md')
    m = json.load(open(v / 'metadata.json')) if (v / 'metadata.json').exists() else {}
    title, desc = m.get('title', ''), m.get('description', '')
    package = ' '.join([title, m.get('title_b', ''), m.get('thumbnail_text', ''), m.get('thumbnail_b_text', ''), desc, ' '.join(m.get('tags', []))])
    talk = ' '.join(t for _, _, t in spoken)
    if not spoken: add('FAIL', 'script.md has no spoken paragraphs ("[visual note] spoken words" lines)')
    left = [t for _, _, t in spoken if re.search(r'<[^<>\n]{2,80}>', t)]
    if left: add('FAIL', f'script.md still has {len(left)} line(s) of template placeholders ("{left[0][:60]}"): this is not a finished script')

    # 1. advice and promised returns (channel/POLICY.md "Money topics"; YouTube "AI personas ... investment tips")
    for s in hits(ADVICE, talk): add('FAIL', f'reads as advice (we explain, we never advise): "{s[:140]}"')
    for s in hits(ADVICE, package): add('FAIL', f'advice wording in the title, thumbnail, description or tags: "{s[:120]}"')
    for s in hits(PROMISE, ' '.join([title, m.get('title_b', ''), m.get('thumbnail_text', ''), m.get('thumbnail_b_text', '')])):
        add('FAIL', f'promise or hype wording in a title or thumbnail: "{s[:120]}"')
    for s in hits(PROMISE, talk): add('WARN', f'promise or hype wording in the narration (fine only when quoting what someone claimed): "{s[:140]}"')
    for s in [x for x in hits(RECOMMEND, talk + ' ' + desc) if x not in hits(ADVICE, talk + ' ' + desc)]:
        add('WARN', f'may read as a recommendation (fine when it is the story speaking, never when it is us telling the viewer): "{s[:140]}"')
    if not any(hits(ADVICE, talk + ' ' + package)): add('PASS', 'no advice wording in the narration or the package')
    told = [x for x in sentences(talk) if re.search(IMPERATIVE, x, re.I) and re.search(r"\byou(r|rself)?\b", x, re.I) and re.search(MONEY_WORD, x, re.I)]
    for x in told: add('WARN', f'an instruction to the viewer about their own money: say it as what the story shows, not what to do: "{x[:150]}"')

    # 2. the narrator never poses as a human expert (YouTube: AI personas on finance cannot be monetised)
    p = hits(PERSONA, talk + ' ' + desc)
    for s in p: add('FAIL', f'the narrator claims personal expertise or experience (an "AI expert" persona): "{s[:140]}"')
    if not p: add('PASS', 'the narrator speaks as the channel, never as a human expert ("I am an analyst", "in my experience")')

    # 3. fixed lines
    last = ' '.join(t for _, _, t in spoken[-3:]).lower()
    add('PASS' if 'not investment advice' in last else 'FAIL', 'the narration ends with the education-only, not-investment-advice line')
    if desc:
        for need in ('not investment advice', 'synthetic voice'):
            add('PASS' if need in desc.lower() else 'FAIL', f'description has "{need}"')
        ai_pics = re.search(r"illustrat\w*[^.\n]*\bAI\b|\bAI\b[^.\n]*(illustrat|pictures|images|drawn)", desc)
        add('PASS' if ai_pics else 'WARN', 'description says the pictures are made with AI tools (YouTube shows labels for non-realistic AI content in the description)')
    else: add('WARN', 'no description in metadata.json yet (run again at gate 11)')

    # 4. our own analysis is in the script (YouTube "Generic or Repetitive Content": original insight)
    add('PASS' if re.search(OWN_VIEW, talk, re.I) else 'WARN', 'the script carries the channel\'s own analysis ("our arithmetic", "in our view")'
        + ('' if re.search(OWN_VIEW, talk, re.I) else ': none found; say what is ours (DECISIONS 12 Dec 2026)'))
    brief = (v / 'brief.md').read_text() if (v / 'brief.md').exists() else ''
    angle = re.search(r'\*\*Original angle[^*\n]*\*\*:?[ \t]*(.*)', brief)
    add('PASS' if angle and len(angle.group(1).strip()) > 20 else 'WARN', 'brief.md says what this video adds that others do not ("Original angle")')

    # 5. accusations: every such word must match the court or regulator record (blueprint 6, RULES R5).
    # Setup review 10 (F2, 14 Dec 2026): the old list missed all nine sentences of chapter 7 (a board investigation of a named living person). Now every sentence with
    # an accusation-type word (LEGAL_ALL: investigation, resigned, violation, lawsuit, material weakness, misconduct, probe, fined, sued ...) is SEEN, and each must have:
    # a ledger row that supports it, with a saved primary source (ACCUSATION-NO-ROW / NO-SOURCE), `sensitive: true` on that row (NOT-SENSITIVE), neutral attribution
    # in the sentence or its chapter (NO-ATTRIBUTION), and no word stronger than the source's (STRONGER: a WARN for Albert, never an edit).
    rows = ledger_rows(v)
    seen = [(sec, s_) for sec, _, t in spoken for s_ in sentences(t) if re.search(LEGAL_ALL, s_, re.I)]
    weak = [s_ for sec, _, t in spoken for s_ in sentences(t) if re.search(LEGAL_WEAK, s_, re.I) and not re.search(LEGAL_ALL, s_, re.I)]
    for s_ in weak: add('WARN', f'ACCUSATION-WEAK: a softer legal or trouble word (resigned, settled, fired, bankrupt ...): read it against the record: "{s_[:130]}"')
    if seen:
        add('WARN', f'{len(seen)} sentence(s) carry accusation-type words (investigation, lawsuit, violation, resigned, fined ...): each is checked below against the ledger; the compliance review reads every one (RULES R5, POLICY)')
        chapter = {}
        for sec, _, t in spoken: chapter.setdefault(sec, []).append(t)
        for sec, s_ in seen:
            tag = f'"{s_[:110]}"'
            # R23 (15 Dec 2026): the row must support the CLAUSE that carries the trouble word, not just any part of the sentence. A row for the fiscal year end ("Its financial
            # year ends on 31 January 2027", c198) sits in the same sentence as "and the second is the board's investigation" but says nothing about the investigation.
            clauses = [c for c in CLAUSE_SPLIT.split(s_) if re.search(LEGAL_ALL, c, re.I)] or [s_]
            sup = []; missing = False
            for c in clauses:
                cs = [r for r in rows if any(supports(c, sn) for sn in (r.get('says') or []))]
                if not cs:
                    missing = True; w = re.search(LEGAL_ALL, c, re.I).group(0).lower()
                    others = [str(r.get('id')) for r in rows if any(supports(s_, sn) for sn in (r.get('says') or []))]
                    near = _nearest_sensitive(rows, c, w)
                    add('FAIL', f'ACCUSATION-NO-ROW: no ledger row supports the clause "{c.strip()[:90]}" (it carries "{w}") of {tag}' + (f'; {", ".join(others)} covers only another part of the sentence' if others else '')
                        + f'. Remedy (source-researcher): add the clause\'s words, exactly as the script has them, to the `says` of the sensitive row that holds this matter ({" or ".join(near) if near else "a primary row with its saved source"}), or give it a new primary row with `sensitive: true`; do not mark an unrelated row sensitive')
                sup += [r for r in cs if r not in sup]
            if missing: continue
            if not any(str(r.get('kind')) == 'primary' and r.get('saved') and (v / str(r['saved'])).exists() for r in sup):
                add('FAIL', f'ACCUSATION-NO-SOURCE: {tag} rests on {", ".join(str(r.get("id")) for r in sup)}, but none is kind: primary with a saved source file that exists (a link alone can disappear)')
            if not any(r.get('sensitive') is True for r in sup): add('FAIL', f'ACCUSATION-NOT-SENSITIVE: {tag} rests on {", ".join(str(r.get("id")) for r in sup)}; no row says `sensitive: true`, so the re-check dates and the compliance list never see it')
            if not re.search(ATTRIBUTION, s_, re.I) and not re.search(ATTRIBUTION, ' '.join(chapter.get(sec, [])), re.I):
                add('FAIL', f'ACCUSATION-NO-ATTRIBUTION: {tag} says it in the channel\'s own voice, with no "the filing says" / "NVIDIA\'s report says" in the sentence or its chapter')
            src_words = ' '.join(str(r.get('quote', '')) for r in sup).lower()      # the source's own words only (a row's `fact` is our paraphrase)
            for w in sorted({m_.group(0).lower() for m_ in re.finditer(STRONG, s_, re.I)}):
                if w[:5] not in src_words: add('WARN', f'ACCUSATION-STRONGER: {tag} says "{w}", a stronger word than its source\'s own ({", ".join(str(r.get("id")) for r in sup)}): Albert decides; the script is not edited by this check')
    elif not weak: add('PASS', 'no accusation-type words (fraud, convicted, alleged, investigation, lawsuit, violation ...) in the narration')
    # (b) every spoken sentence that rests on a sensitive row is listed with its source line, for the compliance officer and Albert to read one by one
    listed = 0
    for sec, _, t in spoken:
        for s_ in sentences(t):
            sup = [r for r in rows if r.get('sensitive') is True and any(supports(s_, sn) for sn in (r.get('says') or []))]
            if sup:
                listed += 1
                add('WARN', f'SENSITIVE-SENTENCE: "{s_[:120]}" <- {", ".join(str(r.get("id")) for r in sup)}; source: {str(sup[0].get("source", ""))[:110]}')
    if rows and not listed and any(r.get('sensitive') is True for r in rows): add('WARN', 'SENSITIVE-SENTENCE: the ledger has `sensitive: true` rows but no spoken sentence matches their `says`: check the ledger against the script')

    # 6. words that can limit ads, in the title, thumbnails and the first 30 seconds
    first = ' '.join(t for sec, _, t in spoken if sec.lower().startswith('hook'))
    for where, text in (('title or thumbnail', ' '.join([title, m.get('title_b', ''), m.get('thumbnail_text', ''), m.get('thumbnail_b_text', '')])), ('opening', first)):
        w = sorted({x.group(0).lower() for x in re.finditer(SENSITIVE, text, re.I)})
        if w: add('WARN', f'{where} mentions {", ".join(w)}: keep it factual and non-graphic, and check the monetisation icon after upload (advertiser-friendly guidelines)')
    for tag in m.get('tags', []):
        if re.search(SENSITIVE, tag, re.I): add('WARN', f'tag "{tag}": a tag must describe what the video is about; a death or disaster tag on a video that only mentions it reads as riding the news')
    pol = sorted({x.group(0).lower() for x in re.finditer(POLITICS, talk, re.I)})
    if pol: add('WARN', f'political words in the narration ({", ".join(pol)}): both sides stated fairly (RULES R5); politics is one of YouTube\'s sensitive topics')

    # 7. audience and kids' cues
    add('PASS' if m.get('made_for_kids') is False else 'FAIL', 'metadata.json made_for_kids is false')
    if m.get('category_id') not in (None, '27'): add('WARN', f"category_id is {m.get('category_id')} (we publish under 27, Education)")
    k = sorted({x.group(0).lower() for x in re.finditer(KIDS, package, re.I)})
    if k: add('WARN', f'kids\' words in the package ({", ".join(k)}): a cartoon video can be set to "made for kids" by YouTube; reword or be ready to appeal')
    if re.search(r"like you'?re (5|five)", title + ' ' + m.get('title_b', ''), re.I):
        add('WARN', 'title says "Like You\'re 5" over cartoon pictures: set "not made for kids" and look again after upload (UPLOAD.md extras)')

    # 8. numbers on the thumbnails are in the script (the title's numbers are checked by package_check.py)
    flat = re.sub(r'[,$]', '', raw)
    for key in ('thumbnail_text', 'thumbnail_b_text'):
        for n in re.findall(r'\d[\d,.]*', m.get(key, '')):
            core = re.sub(r'[^\d.]', '', n).rstrip('.')
            if core and core not in flat: add('FAIL', f'number {n} on the thumbnail ({key}) is not in script.md')

    money = r"\$\s?\d"
    for key, label in (('thumbnail_text', 'thumbnail A'), ('thumbnail_b_text', 'thumbnail B')):
        t = m.get(key, '')
        owners = [w for w in re.findall(r"\b(\w+)['’]s\b", t, re.I) if w.lower() not in CONTRACTION]
        if owners and re.search(money, t):
            add('WARN', f'{label} "{t}": a name beside a dollar figure reads as that person\'s own money. Is that what the video says?')
    for name, pair in (m.get('ab_test') or {}).items():
        both = f"{m.get(pair.get('title', ''), '')} {m.get(pair.get('thumbnail', '') + '_text', '')}"
        if re.search(WEALTH, both, re.I) and re.search(money, both):
            add('WARN', f'{name} ("{both.strip()}"): a wealth word with a dollar figure. The figure must be that wealth, or the pair misleads')

    # 9. quotes are in the Sources word for word (flaw N15)
    for _, _, par in spoken:
        marks = [i for i, c in enumerate(par) if c in '"“”']
        for a, b in zip(marks[::2], marks[1::2]):                 # quote marks pair up in order within a paragraph
            q = par[a + 1:b].strip()
            if len(q) < 25 or len(q.split()) < 5: continue
            norm = lambda x: ' '.join(re.sub(r"[^a-z0-9' ]", ' ', x.lower().replace('’', "'")).split())   # punctuation may differ (a dash for a comma)
            if norm(' '.join(q.split()[:6])) not in norm(sources): add('WARN', f'Sources do not hold this quote\'s full words, so it cannot be checked word for word (N15): "{q[:80]}"')

    # 10. real photos, footage, logos, music (RULES R6, channel/POLICY.md "Copyright")
    notes = ' '.join(n for _, n, _ in spoken)
    ph = sorted({x.group(0).lower() for x in re.finditer(PHOTO, notes, re.I)})
    # Logos (channel/POLICY.md section E, "Added 14 Dec 2026"): a logo is allowed where Albert says so for THIS video, as an official file from a named source, unaltered,
    # listed in the video's visuals/logos/SOURCES.md. A file listed there is a NOTE; a logo file that is not listed, or a logo mentioned with none listed, stays a WARN.
    lg = v / 'visuals/logos'; srcs = (lg / 'SOURCES.md').read_text() if (lg / 'SOURCES.md').is_file() else ''
    listed = sorted(f.name for f in lg.iterdir() if f.is_file() and f.name != 'SOURCES.md' and f.name in srcs) if lg.is_dir() else []
    unlisted = sorted(f.name for f in lg.iterdir() if f.is_file() and f.name != 'SOURCES.md' and f.name not in srcs) if lg.is_dir() else []
    for f in listed: add('NOTE', f'logo file {f} is listed in visuals/logos/SOURCES.md: allowed where Albert asked for it for this video (POLICY section E); check his words are in that file, the file is the official one, unaltered, and only names the company')
    for f in unlisted: add('WARN', f'logo file visuals/logos/{f} is not listed in visuals/logos/SOURCES.md (source, date fetched, Albert\'s words): not allowed until it is (POLICY section E)')
    ph_other = [x for x in ph if not (listed and re.fullmatch(r'logos?', x))]
    if ph_other: add('WARN', f'visual notes mention {", ".join(ph_other)}: only drawn pictures, public documents and our own screenshots (R6); a company logo only as POLICY section E allows')
    elif ph and listed: add('NOTE', 'visual notes mention a logo, and a logo file is listed in visuals/logos/SOURCES.md (POLICY section E)')
    mj = json.load(open(v / 'media.json')) if (v / 'media.json').exists() else {}
    music = [f for f in mj.get('files', {}) if re.search(r'music|song|track|\.mp3', f, re.I)]
    if music: add('WARN', f'music files listed ({", ".join(music)}): licence recorded? AI-made music must be disclosed to YouTube')
    realistic = (v / 'clips').exists() or any(f.startswith('clips/') for f in mj.get('files', {}))
    if realistic and not m.get('contains_synthetic_media'):
        add('FAIL', 'realistic AI clips are used but metadata.json contains_synthetic_media is false: YouTube requires the altered/synthetic disclosure')

    # 11. upload-day items (packaging, not policy: listed here so one run covers everything before Albert approves)
    if (v / 'captions.srt').exists(): add('PASS', 'captions.srt made')
    else: add('WARN', 'captions.srt missing: run python3 pipeline/publish/publish_prep.py content/<folder> (after the voice step)')
    try:
        import publish_prep
        if (v / 'voice/hook_durs.json').exists() and (v / 'voice/sentences.json').exists():
            ec = publish_prep.end_card_seconds(v)
            if ec is None and publish_prep.scene_pictures(v) is not None: add('WARN', 'end card not measured: visuals/SCENES.yaml does not say when one is drawn; watch the last 20 s of the film')
            elif ec is None: add('WARN', 'no end card in visuals/spec.py: nowhere for YouTube\'s end screen (channel/GROWTH.md "The last 20 seconds")')
            else: add('PASS' if ec >= 15 else 'WARN', f'end card on screen {ec:.1f} s (YouTube\'s end screen uses the last 5-20 s; our aim of 15-20 s is proposed, not yet a rule: channel/GROWTH.md section 4)'
                      + (': too short to hold an end screen at all' if ec < 5 else ''))
    except Exception as e:
        add('WARN', f'end-card time not measured ({type(e).__name__}: {e})')

    fails, warns = sum(l == 'FAIL' for l, _ in out), sum(l == 'WARN' and not msg.startswith('   ') for l, msg in out)
    if as_json: print(json.dumps(dict(folder=v.name, fails=fails, warns=warns, lines=out), indent=2))
    else:
        for lvl, msg in out: print(f'{lvl:4}  {msg}')
        print(f'\n{fails} FAIL, {warns} WARN  (answer every WARN in status.md; then the fresh-agent compliance review)')
    return fails


if __name__ == '__main__':
    a = sys.argv[1:]
    if not a or a[0] in ('-h', '--help'): print(__doc__); sys.exit(0)
    sys.exit(1 if main(a[0], '--json' in a) else 0)
