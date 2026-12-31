"""Contract checks between stages (on trial, 13 Dec 2026; channel/TEAM.md): what one stage must hand the next, checked
by code BEFORE voice or render is paid for. Most of what the owner found by eye in the pilot was a broken handoff: a
number with no source, a picture that did not match its line, a script changed after its lines were made.

usage: python3 pipeline/qa/contract_check.py content/<folder> [--stage script|voice|render|upload] [--json]
Prints PASS / FAIL / WARN lines. Exit 1 on any FAIL. A part whose files do not exist yet is skipped with a note.

  script  FIX-QUOTES (PILOT_LESSONS 100; videos from 2026-12-17) every sentence changed since the script the latest fact review read has a drafts/changes_log.md entry quoting its source line, found word for word in research/sources (pipeline/qa/fix_quotes.py)
  script  CLAIMS    every number spoken in the script is covered by a row of claims.yaml (the claims ledger); every row
                    has a dated source; rows that are our own arithmetic are worked out again from the rows they use
          QUOTE-GROUND / XBRL-MATCH / EVIDENCE  quote_ground.py, xbrl_match.py, evidence_check.py (PILOT_LESSONS 217-219)
          OCR-PICTURES / PICTURE-NOTE / LEGIBILITY (render, upload)  ocr_check.py, note_match.py, legibility.py (MASTER_PLAN phase 3)
          QUOTES    words in quotation marks are the source's own words: some row's "quote" holds them (a real person is
                    never given words the source does not have); the same for a quote card drawn on screen
          R14       (28 Dec 2026, INBOX i122; Albert, 18 Dec 2026; videos from 2026-12-21) outline.md's "Money, plans and deals" table has at least one filled row for
                    each kind: revenue line, future plan, investment, partnership; each says where it is told or why it is left out
          NAMES     every name in the script is one the voice has said before (pipeline/voice/known_names.txt) or has
                    a respelling; a new name needs one test take first
  voice   LINES     voice/lines.json still says what script.md says (the script was not changed after its lines were made)
          DATES     (17 Dec 2026, flaw V14) no `say` in voice/lines.json has a bare number before a month ("twenty-two January"): dates read
                    "the twenty-second of January"; a video on splitter v1 (the Buffett pilot) is left as voiced
  render  PICTURES  one picture-plan entry for every paragraph after the hook; no paragraph has more steps than sentences
          NUMBERS   every number drawn on screen (visuals/spec.py) is also in the script or the ledger
          TIMINGS   voice/sentences.json (the one source of timings) still matches the lines
          NOTE-SCREEN (19 Dec 2026, PILOT_LESSONS 83; WARN only until its false-positive rate is known) a script picture note that says an item is "not drawn"
                    while its number is on screen, an on-screen figure the note and the words never give, a note figure not on screen
                    (pipeline/qa/note_screen.py, which has the detail; a FAIL there shows here as a WARN)
          INFO-CHECK (19 Dec 2026, PILOT_LESSONS 89, R15) FAIL: a document page of grey placeholder lines with no words beyond its header (doc(), p31_note1()) on
                    screen; WARN: nothing to read for 1 s+, only 4 words or fewer for 4.5 s+, a paragraph changing the picture far less often than NVIDIA's median
                    (pipeline/qa/info_check.py; the NVIDIA benchmark has 0 DOCPAGE and 8 WARN-level hits, so only DOCPAGE is a FAIL)
          PACE / OVERLAP (20 Dec 2026, videos from 2026-12-17) FAIL: the newest pictures pack's map.md says PACE FAIL (the stricter count; no pack or no PACE line also FAILs); overlay_overlap.py finds a stamp over
                    another box, the source line, the Analyst or an edge
          SCRIPT-ACCEPTED (PILOT_LESSONS 97; videos from 2026-12-17) FAIL: gate 4 not closed for the current script (no recorded yes of Albert's, no current passing cold review and viewer test)
          FRAME / VARIETY (20 Dec 2026, R17, PILOT_LESSONS 109 and 110; only a video with visuals/panels.py) FAIL: a still over 45% bare background or with a card over 40%
                    empty (pictures pack's frame_fill.txt, pipeline/qa/frame_fill.py); a layout over twice in a row or over 25% of the video, a camera move over 25%
                    (visuals/spec.py, pipeline/qa/variety_check.py); CARD-SOURCES (PILOT_LESSONS 105, 102): a figure with no claims row, a source line that names
                    none of its row's documents, an own sum without 'our arithmetic', a digit in a panel/chart id (pipeline/qa/card_sources.py)
  CHART-COMPLETE / CARD-OVERLAP  every bar and label of a chart fully drawn and on screen 0.3 s before the cut; no text printing over text or past its card (pipeline/qa/chart_complete.py, card_overlap.py, PILOT_LESSONS 130)
          R18 (20 Dec 2026, Albert 16:08 ET; strict = FAIL for videos dated 2026-12-21 or later and the opt-in videos (SpaceX after v3), WARN for older ones; channel/imagery_targets.json)
                    UNIQUE (unique_images.py), ARCHIVE (archive_sources.py), MOTION (motion_check.py), LAYOUT (layout_variety.py), TEXTFIT (text_fit.py, the pack's browser measurement),
                    CLIPS (clips_check.py), SPEND (spend_check.py), DISCLOSURE (ai_disclosure.py, R18i)
          R19 (20 Dec 2026, Albert 21:42 ET; strict for videos dated 2026-12-21 or later and SpaceX v5+, WARN for SpaceX v4 and older; channel/imagery_targets.json "r19")
                    NEARCOPY (near_copy.py), SCENES (scene_similarity.py), SHOTS (shot_kind.py); the COUNT (8 a paragraph) is part of UNIQUE (unique_images.py)
  SCENE-EVENTS  an event scene (SCENE_TAGS in visuals/scenes.py) only where the spoken words name that event (pipeline/qa/scene_events.py, PILOT_LESSONS 111)
          HOLDS     a picture held into a chapter break, estimated from the plan and the timings before filming
                    (pipeline/qa/plan_holds.py; 16 Dec 2026): FAIL 4.5 s+ into a break, WARN 3.5 s+; WARN 8 s+ elsewhere
          LISTEN-BODY (17 Dec 2026, PILOT_LESSONS 79) the body's listen-back is SAVED: audits/*_listen_body.md (full pass) and, when the body
                    has a date or a known name, audits/*_listen_close.md (listen_check.py --close, medium.en), each stamped with the
                    current voice/body_sentences.json; FAIL when missing or stamped with older timings; WARN for each FORM? left in the
                    close report (answer it: re-pick or re-voice, or say why it stays); a splitter v1 video (the pilot) is a PASS note

  voice+  NUMBERS   (also) every number visuals/hook_page.py draws is in the script or the ledger (the opening test comes before the body pictures)
  voice+  GATE-4    status.md section 4 (script cold review) has boxes and each is [x], [~] with a reason, or carries Albert's quoted words and
                    a date: no spend before gate 4 closes (FAIL when the section or its boxes are missing)
  every stage:
          STORY     (R27, videos from 2026-12-29, structure type A or B) FAIL: too few spoken quotes of the lead person, none early, a long stretch without one, or a spoken
                    quote with no dated row; WARN when outline.md says no usable words exist and who speaks instead (pipeline/qa/story_check.py)
          REVIEWED-VERSION  the newest audits/*fact_review*.md carries "Script sha:" and "Claims sha:" of the script and ledger as they are now,
                    stamped at launch, and "Fact integrity: PASS" (WARN at script, FAIL from voice)
          LEDGER-CHANGED    claims rows whose says/quote changed since the ledger the reviewer was given ("Claims blob:"; an old review: its
                    "Revision:", with a warning) (for the fact-checker to re-open); LEDGER-NOTES (WARN): rows whose fact/note changed
  every stage:
          VALUE     the video carries what is ours (channel/VALUE.md): three "after watching" lines in brief.md, at least
                    one piece of our own analysis (kind: own: a calc built from sourced rows, or a kept result of our
                    own research with study, method and saved; in a markets explainer a worked example, kind: example,
                    also counts), at least one row whose kept copy exists (research/sources/,
                    or a pull in research/data/ whose manifest still matches).
                    A warning while the script is being written; a failure before a voice job or a render
          SOURCES   every sourced row can be checked again: a saved copy that exists, or the link and the exact words
  upload  FRESH     on upload day: no row is past its stale_after date (a figure that a new report has since replaced)
  every stage:
          COUNTERPARTY (29 Dec 2026) a spoken or shown row about a deal between two parties names the other party and when its own filings were read
                    (counterparty:, counterparty_checked:), or says "closed <date>" or "not a deal: <why>". WARN; FAIL at upload for videos dated or
                    fact-reviewed from 29 Dec 2026

What it cannot decide: an amount written in words ("half of his savings", "five dollars") is listed as a WARN to be read,
never a FAIL, because the check cannot tell a figure from a turn of phrase. What it cannot see at all: a claim made
without a number ("nobody had measured it before"), a quotation of one or two words, a name that is one plain word
at the start of a sentence. Those are the fact-checker's to read for (pipeline/qa/fact_review_prompt.md).

claims.yaml (in the video's folder; template: content/_template/claims.yaml):
  scope: all                      or a list of script sections the ledger covers so far, e.g. [Hook]
  claims:
    - id: c01
      says: ["176 billion dollars"]         the words exactly as they stand in script.md
      value: 176000000000                    the number, written out in full
      as_of: 2025-12-31                      the date the number is true for
      source: Berkshire Hathaway 2025 Annual Report
      kind: primary                          primary | secondary | own (our arithmetic, or a result of our own research) | example (a made-up figure used to explain)
      quote: "..."                           the source's own words, short, for the fact checker
      retrieved: 2026-12-12
    - id: c09
      says: ["17% a year"]
      kind: own
      calc: "(c01 / c02) ** (1 / 58) - 1"    worked out again by this tool from the rows it names
      value: 0.17"""
import ast, datetime, hashlib, json, operator, pathlib, re, runpy, sys

REPO = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from safety_check import read_script, sentences
import versions

NUM = re.compile(r"\$?\d[\d,]*(?:\.\d+)?(?:\s?(?:%|(?:percent|per cent|million|billion|trillion|thousand)\b))?", re.I)
TEXT_KEYS = {'t', 'big', 'kick', 'q', 's', 'n', 'r', 'title', 'a', 'b', 'v', 'label', 'good', 'bad', 'src', 'note', 'journal', 'authors', 'next', 'items', 'txt'}
OPS = {ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul, ast.Div: operator.truediv, ast.Pow: operator.pow, ast.USub: operator.neg}
COMMON = set("""The A An And But So Or If In On At By For From To Of It Its That This These Those There Then When What Why How Who
Years Every Each Most Some Many One Two Three Four Five Six Seven Eight Nine Ten Not No Yes Here Now Today Still Even Just Only Because
After Before During Since While With Without Between Over Under Instead Both Either Neither Our We You They He She His Her Their Your
I January February March April May June July August September October November December Monday Tuesday Wednesday Thursday Friday Saturday Sunday
Educational Source Sources Chapter""".split())
norm = lambda x: ' '.join(re.sub(r"[^a-z0-9$%.' ]", ' ', re.sub(r'(?<=\d),(?=\d{3}(?!\d))', '', x.lower().replace('’', "'"))).split())   # 10,000 stays one number
qnorm = lambda x: norm(x).replace('. ', ' ').rstrip('.')
QUOTED = re.compile(r'["“]([^"”]+)["”]|‘([^‘’]{12,})’')        # double quotes, straight or curly, and curly single quotes


def calc_names(expr):
    """The ledger ids a calc names: real names only, so a piece of a number such as the e02 in 1e02 is never one."""
    try: return {n.id for n in ast.walk(ast.parse(str(expr), mode='eval')) if isinstance(n, ast.Name)}
    except (SyntaxError, ValueError): return set()


def calc(expr, vals):
    def ev(n):
        if isinstance(n, ast.Expression): return ev(n.body)
        if isinstance(n, ast.Constant) and isinstance(n.value, (int, float)): return n.value
        if isinstance(n, ast.Name) and n.id in vals: return vals[n.id]
        if isinstance(n, ast.BinOp) and type(n.op) in OPS:
            a, b = ev(n.left), ev(n.right)
            if isinstance(n.op, ast.Pow) and (abs(b) > 200 or abs(a) > 1e30): raise ValueError('a power that large is not a sum we make')
            return OPS[type(n.op)](a, b)
        if isinstance(n, ast.UnaryOp) and type(n.op) in OPS: return OPS[type(n.op)](ev(n.operand))
        raise ValueError(f'only numbers, claim ids and + - * / ** are allowed in calc (got {ast.dump(n)[:40]})')
    return ev(ast.parse(expr, mode='eval'))


MULT = {'thousand': 1e3, 'million': 1e6, 'billion': 1e9, 'trillion': 1e12}
WORDNUM = re.compile(r"\b(?:(?:a|one|two|three) (?:half|third|thirds|quarters?|fifth|eighth|tenth)|half|twice|doubled?|tripled?|(?:two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|"
                     r"thirteen|fourteen|fifteen|sixteen|seventeen|eighteen|nineteen|twenty|thirty|forty|fifty|sixty|seventy|eighty|ninety|hundred|thousand|dozen)"
                     r"(?:[ -](?:one|two|three|four|five|six|seven|eight|nine|hundred|thousand|million|billion|and))*)\b")
said = lambda t: re.sub(r'<[^<>]*>', ' ', t)            # a <placeholder> in a script not written yet is not spoken text


def spoken_values(phrase):
    """The numbers a phrase says, as numbers: "7.3 billion dollars" -> 7.3e9; "17 percent" -> 17 and 0.17; "11 dollars and 50 cents" -> 11.5."""
    t = norm(phrase); out = []
    for m in re.finditer(r'(\d[\d,]*(?:\.\d+)?) dollars? and (\d+) cents?', t): out.append(float(m.group(1).replace(',', '')) + float(m.group(2)) / 100)
    for m in NUM.finditer(t):
        g = m.group(0); core = re.sub(r'[^\d.]', '', g).strip('.')
        try: val = float(core)
        except ValueError: continue
        val *= next((x for w, x in MULT.items() if re.search(rf'\b{w}\b', g)), 1)
        out.append(val)
        if '%' in g or 'percent' in g or 'per cent' in g: out.append(val / 100)
    return out


def check_claims(v, spoken, add, stage='script'):
    f = v / 'claims.yaml'
    texts = [(sec, said(t)) for sec, _, t in spoken]
    spoken_numbers = sum(len(NUM.findall(norm(t))) for _, t in texts)
    empty = lambda why: add('FAIL' if spoken_numbers else 'WARN', f'CLAIMS: {why}' + (f', but the script speaks {spoken_numbers} number(s): the row comes before the sentence (channel/TEAM.md section 3)' if spoken_numbers else ''))
    if not f.exists(): empty('there is no claims.yaml'); return
    import yaml
    try: doc = yaml.safe_load(f.read_text()) or {}
    except yaml.YAMLError as e: add('FAIL', f'CLAIMS: claims.yaml does not parse: {str(e)[:120]}'); return
    if not isinstance(doc, dict) or not isinstance(doc.get('claims') or [], list) or any(not isinstance(c, dict) for c in doc.get('claims') or []):
        add('FAIL', 'CLAIMS: claims.yaml must be "scope: ..." and "claims:" with a list of rows (see content/_template/claims.yaml)'); return
    claims, scope = doc.get('claims') or [], doc.get('scope', 'all')
    if isinstance(scope, str) and scope.strip().lower() == 'all': scope = 'all'
    if scope != 'all':
        have = {sec for sec, _ in texts}
        if not isinstance(scope, list) or not scope: add('FAIL', 'CLAIMS: scope must be "all" or a list of script sections, e.g. [Hook, Promise]'); return
        for sec in scope:
            if sec not in have: add('FAIL', f'CLAIMS: scope names the section "{sec}", which the script does not have (its sections: {", ".join(sorted(have))[:160]})')
        add('FAIL' if stage != 'script' else 'WARN', f'CLAIMS: the ledger covers only {scope}. It must cover the whole script (scope: all) before the script is reviewed'
            + (' and before any voice or render is paid for' if stage != 'script' else ''))
    if not claims: empty('claims.yaml has no rows yet'); return
    ids, vals = set(), {}
    paras = [norm(t) for _, t in texts]
    for c in claims:
        cid = str(c.get('id', '?'))
        if cid in ids: add('FAIL', f'CLAIMS: id {cid} is used twice')
        ids.add(cid)
        says = c.get('says') or []
        for u in c['used_in'] if isinstance(c.get('used_in'), list) else []:      # INBOX i410: [screen p19 caption "CARGO CRAFT, 2016"] is read as two items, cut at the comma
            if isinstance(u, dict) or str(u).count('"') % 2: add('WARN', f'CLAIMS: {cid} used_in was split inside its quotation marks ("{u}"): put the whole item in single quotes'); break
        if not says and not c.get('used_in'): add('FAIL', f'CLAIMS: {cid} has no "says" (the words as they stand in the script); a figure used only in the description or on a thumbnail gives "used_in" instead')
        for s in says:
            if not any(norm(s) in p for p in paras): add('FAIL', f'CLAIMS: {cid} says "{s}" but no spoken paragraph of the script does (the script changed, or the wording differs)')
        kind = c.get('kind'); val = c.get('value')
        if kind not in ('primary', 'secondary', 'own', 'example'): add('FAIL', f'CLAIMS: {cid} kind must be primary, secondary, own (our arithmetic) or example (a made-up figure used to explain)')
        if kind == 'own':
            # ours in one of two ways: a sum worked out from other rows (calc), or a result of our own research (study:
            # Albert, 14 Dec 2026, "we can use results from our research lab, but we can also run our own research for the video")
            if not c.get('calc') and not c.get('study'): add('FAIL', f'CLAIMS: {cid} is our own work but has neither a calc (a sum from other rows) nor a study (a result of our own research, with method and saved)')
            if 'study' in c:                              # every row that calls itself a research result, with or without a calc
                if not isinstance(c.get('study'), str) or len(c['study'].strip()) < 10: add('FAIL', f'CLAIMS: {cid} study must say which research it is ("quant-research-lab EXP-0261", or "study for this video: research/study.md")')
                if len(re.findall(r'[A-Za-z]{2,}', str(c.get('method') or ''))) < 6: add('FAIL', f'CLAIMS: {cid} is a research result with no method: say in plain words what was counted, on what, over which period and how many cases')
                if not c.get('saved'): add('FAIL', f'CLAIMS: {cid} is a research result with no saved file: keep it with pipeline/facts/facts.py keep')
                if not c.get('as_of'): add('WARN', f'CLAIMS: {cid} is a research result with no as_of (the last day of the period it covers)')
        elif kind in ('primary', 'secondary'):
            if not c.get('source'): add('FAIL', f'CLAIMS: {cid} has no source')
            try: datetime.date.fromisoformat(str(c.get('retrieved')))
            except ValueError: add('FAIL', f'CLAIMS: {cid} has no retrieved date (YYYY-MM-DD: the day the source was read)')
            if kind == 'secondary': add('WARN', f'CLAIMS: {cid} rests on a secondary source ({str(c.get("source"))[:50]}): find the primary one')
            if 'value' in c and not c.get('as_of'): add('WARN', f'CLAIMS: {cid} has a number but no as_of date')
        if isinstance(val, bool) or (val is not None and not isinstance(val, (int, float))):
            add('FAIL', f'CLAIMS: {cid} value "{val}" is not a number: write it out in full (176000000000, not 176e9 or 176B)')
        elif val is not None:
            vals[cid] = val
            heard = [x for s in says for x in spoken_values(s)]
            tol = c.get('rounding', 0.06)             # speech rounds: "7.3 billion" for 7.26, "almost 60 years" for 58
            if heard and not any(abs(x - val) <= tol * max(abs(val), 1e-12) for x in heard):
                add('FAIL', f'CLAIMS: {cid} says "{"; ".join(says)[:80]}" but its value is {val:,}: no number in those words is within {tol:.0%} of it')
    for c in claims:
        if c.get('kind') in ('own', 'example') and c.get('calc'):
            big = [x for x in re.findall(r'(?<![\w.])\d[\d_]*(?:\.\d+)?', str(c['calc'])) if float(x) >= 1000 and not re.fullmatch(r'10+', x.replace('_', '')) and not 1900 <= float(x) <= 2100]
            if c['kind'] == 'own' and big: add('WARN', f"CLAIMS: {c.get('id')} calc holds a figure typed by hand ({', '.join(big[:3])}): give that figure its own row with its source and name the row (INBOX i197)")
            if str(c.get('id')) in calc_names(c['calc']): add('FAIL', f"CLAIMS: {c.get('id')} calc names its own row: a sum is worked out from OTHER rows of the ledger"); continue
            try:
                got = calc(str(c['calc']), vals); want = c.get('value')
                tol = c.get('tolerance', abs(want) * 0.02 if isinstance(want, (int, float)) else 0)
                if not isinstance(want, (int, float)): add('FAIL', f"CLAIMS: {c.get('id')} has a calc but no value to compare it with")
                elif abs(got - want) > tol: add('FAIL', f"CLAIMS: {c.get('id')} says {want:g} but its calc gives {got:.4g}")
                else: add('PASS', f"CLAIMS: {c.get('id')} worked out again: {got:.4g} (stated {want:g})")
            except Exception as e: add('FAIL', f"CLAIMS: {c.get('id')} calc cannot be worked out: {str(e)[:100]}")
    # every number spoken (in the sections the ledger covers) sits inside some row's "says"
    phrases = [norm(s) for c in claims for s in (c.get('says') or [])]
    total = bare = 0; words = []
    for sec, text in texts:
        if scope != 'all' and sec not in scope: continue
        nt = norm(text)
        covered = [(m.start(), m.end()) for p in phrases if p for m in re.finditer(re.escape(p), nt)]
        inside = lambda m: any(a <= m.start() and m.end() <= b for a, b in covered)
        for m in NUM.finditer(nt):
            total += 1
            if not inside(m): bare += 1; add('FAIL', f'CLAIMS: "{m.group(0).strip()}" has no row in the ledger: "{text.strip()[:110]}"')
        words += [(m.group(0), text.strip()) for m in WORDNUM.finditer(nt) if not inside(m)]
    if words:
        add('WARN', f'CLAIMS: {len(words)} amount(s) written in words have no row. The check cannot tell a figure from a turn of phrase, so read each: a figure needs a row whose "says" holds it:')
        for w, text in words[:30]: add('WARN', f'   {w}: "{text[:100]}"')
    # words in quotation marks must be the source's own: one row's "quote" holds them
    held = [qnorm(str(c.get('quote') or '')) for c in claims if c.get('quote')]; nq = badq = 0
    for sec, text in texts:
        if scope != 'all' and sec not in scope: continue
        for m in QUOTED.finditer(text):
            q = m.group(1) or m.group(2)
            if len(q.split()) < 3: continue
            nq += 1
            if not any(qnorm(q) in h for h in held):
                badq += 1; add('FAIL', f'QUOTES: "{q[:90]}" is in quotation marks but no row of the ledger has those words in its quote (a real person is never given words the source does not have)')
    if nq and not badq: add('PASS', f'QUOTES: {nq} quotation(s) in the script are in the ledger, word for word')
    prim = sum(c.get('kind') == 'primary' for c in claims); ex = sum(c.get('kind') == 'example' for c in claims)
    add('PASS' if total and not bare else 'WARN' if not total else 'FAIL',
        f"CLAIMS: {total - bare} of {total} spoken numbers are in the ledger (scope: {scope}); {len(claims)} rows, {prim} on primary sources" + (f', {ex} made-up example(s)' if ex else ''))


FIRST_CLAIM = re.compile(r"\b(for the first time|first full year|the first (?:year|quarter|time)|a record|record (?:high|low|year|sales|revenue)|never before|the largest|the biggest|all[- ]time high)\b", re.I)


def check_claim_words(v, spoken, add):
    """29 Dec 2026: a dropped limit, sales called cash, a sum told as its parts, a span counted from another year (claim_words.py). WARN: a list to read."""
    import claim_words, quote_ground
    try:
        rows = quote_ground.rows_of(v)
        got = claim_words.screen(v, rows) + claim_words.look(rows, [t for _, _, t in spoken])      # the screen's first: a short exact list
    except Exception as e: add('WARN', f'CLAIM-WORDS could not run: {type(e).__name__}: {str(e)[:100]}'); return
    if got: add('WARN', f'CLAIM-WORDS: {len(got)} claim(s), spoken or on screen, to read beside their row (a fine one gets scope_ok: "<why>" in its row or scene):')
    for l in got[:20]: add('WARN', '   ' + l)
    if len(got) > 20: add('WARN', f'   ... and {len(got) - 20} more: python3 pipeline/qa/claim_words.py content/{v.name}')


# 29 Dec 2026: the SpaceX film quoted May terms of a deal from SpaceX's own prospectus; the other party's later prospectus had new ones
DEAL = re.compile(r'\b(contracts?(?!ed)|agreements?|leases?|lessor|suppliers?|(?:licen[sc]e )?purchase(?! consideration)|one customer|the customer|partnerships?)\b', re.I)
DEAL_VERB = re.compile(r'\b(agreed (?:to (?:buy|pay|acquire)|with)|bought|acquired|(?:will|was to) pay|signed)\b', re.I)
MONEY = re.compile(r'\$ ?\d|\b\d[\d,.]*\s?(?:bn|billion|million|dollars)\b', re.I)
NOT_A_PARTY = set('SpaceX SpaceXAI Starlink Starship Falcon Dragon AI SI US OUR READING Space Mobile Musk Total The In On By As All One Under Act Agreement Agreements '
                  'January February March April May June July August September October November December Jan Feb Mar Apr Jun Jul Aug Sep Oct Nov Dec Christmas'.split())
CHECKED = re.compile(r'^(\d{4}-\d\d-\d\d)\b.*?(\d{10}-\d\d-\d{6}|none files)(.*)$', re.S)
NO_FILINGS = re.compile(r'\b(private(?:ly)?|foreign|state|government|agency|public body|individual)\b', re.I)      # why a party files nothing
CHECK_DAYS = 30      # how old a look at the other party's filings may be
DEALS_FROM = '2026-12-29'      # FAIL at upload for a video dated, or last fact-reviewed, on or after this day; WARN for older ones


def names_in(text, skip=()):
    return [m for m in re.findall(r'\b[A-Z][A-Za-z\-]*[A-Za-z]\b', text) if m not in skip]


def deal_row(c):
    """is this ledger row about a deal between two parties? A guess from its "fact": a deal word or a deal verb, and another party or a price."""
    fact = str(c.get('fact'))
    if c.get('kind') in ('own', 'example') or not (DEAL.search(fact) or DEAL_VERB.search(fact)): return False
    named = names_in(fact[1:], NOT_A_PARTY)      # [1:]: the sentence's first word is not read as a name
    return bool(named) or bool(MONEY.search(fact)) or bool(re.search(r'\bone customer\b|\bparties\b', fact, re.I))


def plainly_a_deal(c):
    """a row whose own fact says agreement or contract, or gives a price between two named parties: "not a deal" needs a reviewer there."""
    fact = str(c.get('fact'))
    return bool(re.search(r'\b(agreements?|contracts?)\b', fact, re.I)) or bool(MONEY.search(fact) and len(set(names_in(fact, NOT_A_PARTY - {'SpaceX'})) - {'The'}) >= 2)


def screen_texts(v):
    """every string the film draws: the scene file's headlines and picture words, or the panels' and charts' strings."""
    import scene_plan, card_sources
    if scene_plan.has(v):
        out = [str(sc.get('headline') or '') for sc in scene_plan.scenes(v)]
        for _, _, p, extra in scene_plan.pictures(v): out += scene_plan.shown_text(p, extra)
        return out
    return [t for d in (card_sources.panels(v), card_sources.charts(v)) for x in d.values() for t in x['texts']]


def rows_in_film(v, rows):
    """-> the ids of the rows whose words are spoken or on screen (or that say they are used anywhere but the outline)."""
    import card_sources
    f = v / 'script.md'; spoken = norm(' '.join(t for _, _, t in read_script(f)[0])) if f.exists() else ''
    try: texts = screen_texts(v)
    except Exception: return {str(c.get('id')) for c in rows}      # a screen nobody can read: every row is asked
    screen = norm(' '.join(texts)); figs = [g for t in texts for g in card_sources.figures(t)]
    out = {str(c.get('id')) for g in figs for c in card_sources.rows_for(g, rows)}
    for c in rows:
        said = [norm(x) for x in c.get('says') or []]
        if any(x and (x in spoken or x in screen) for x in said) or any(str(u).split()[:1] != ['outline'] for u in c.get('used_in') or []): out.add(str(c.get('id')))
    return out


def deals_bite(v):
    days = [m.group(1) for n in [v.name] + [p.name for p in v.glob('audits/*fact_review*.md')] for m in [re.match(r'(\d{4}-\d\d-\d\d)', n)] if m]
    return any(d >= DEALS_FROM for d in days)


def not_a_deal(why, c, today, stage):
    """-> why this "not a deal: ..." is refused, or None."""
    real = {w.lower() for w in re.findall(r'[A-Za-z]{2,}', re.sub(r'\breviewed by\b.*$', '', why, flags=re.I)) if re.search(r'[aeiouy]', w, re.I)}
    if len(real) < 4: return 'the reason needs at least four real words'
    if stage == 'upload' and plainly_a_deal(c):
        m = re.search(r'\breviewed by [A-Za-z][A-Za-z\- ]{2,}?,? (\d{4}-\d\d-\d\d)\b', why, re.I)
        if not m or m.group(1) > today.isoformat(): return 'its fact reads as a deal: end the reason with "reviewed by <name>, <YYYY-MM-DD>"'
    return None


def check_counterparty(v, add, stage):
    """A deal row names the other party (`counterparty:`) and when its filings were last read (`counterparty_checked: <date> <accession>`, or
    `<date> none files: <why>`). A finished deal: `counterparty: closed <date>`. A wrong guess: `counterparty: "not a deal: <why>"`. Every exception is
    printed. WARN before upload; FAIL at upload for videos from DEALS_FROM."""
    f = v / 'claims.yaml'
    if not f.exists(): return
    import yaml
    try: rows = [c for c in ((yaml.safe_load(f.read_text()) or {}).get('claims') or []) if isinstance(c, dict)]
    except (yaml.YAMLError, AttributeError): return      # CLAIMS says it
    sys.path.insert(0, str(REPO / 'scripts')); import clock
    today = clock.today(); bad = []; excused = []; n = 0; used = rows_in_film(v, rows)
    for c in rows:
        party = str(c.get('counterparty') or '').strip(); low = party.lower()
        said = f'{c.get("id")} "{str(c.get("fact"))[:80]}"'; asked = str(c.get('id')) in used
        if low.startswith('not a deal'):
            why = party[len('not a deal'):].lstrip(' :'); excused.append(f'{c.get("id")}: {party}')
            no = not_a_deal(why, c, today, stage)
            if no and asked: n += 1; bad.append(f'{said}: "not a deal" is refused: {no}')
            continue
        if low.startswith('closed'):
            m = re.match(r'closed:? (\d{4}-\d\d-\d\d)\b', low)
            excused.append(f'{c.get("id")}: {party}')
            if asked and (not m or m.group(1) > today.isoformat()): n += 1; bad.append(f'{said}: a finished deal is "counterparty: closed <YYYY-MM-DD>", a day that has come')
            continue
        if not asked or not (party or deal_row(c)): continue
        n += 1
        m = CHECKED.match(str(c.get('counterparty_checked') or '').strip())
        if not party or not m: bad.append(f'{said}: needs counterparty: and counterparty_checked: "<YYYY-MM-DD> <accession, or none files: why>" (or "closed <date>", or "not a deal: <why>")'); continue
        if len(re.findall(r'[A-Za-z]', party)) < 3: bad.append(f'{said}: counterparty "{party}" is not a name (under 3 letters)'); continue
        if m.group(2) == 'none files':
            if not NO_FILINGS.search(m.group(3)): bad.append(f'{said}: "none files" needs why: private, foreign without SEC filings, or a state body'); continue
            excused.append(f'{c.get("id")}: {party}, none files{m.group(3).rstrip()}')
        try:
            day = datetime.date.fromisoformat(m.group(1))
            due = datetime.date.fromisoformat(str(c['stale_after'])) if c.get('stale_after') else None
        except ValueError: bad.append(f'{said}: counterparty_checked or stale_after is not a date'); continue
        if day > today: bad.append(f'{said}: counterparty_checked {day} is a day that has not come yet')
        elif (due and due <= today and day < due) or (today - day).days > CHECK_DAYS:
            bad.append(f"{said}: {party}'s filings were last read on {day}, past the row's stale date or {CHECK_DAYS} days: read them again")
    if excused:
        add('WARN', f'COUNTERPARTY: {len(excused)} exception(s), each to be read by the fact-checker:')
        for x in excused: add('WARN', f'   {x}')
    lvl = 'FAIL' if stage == 'upload' and deals_bite(v) else 'WARN'
    if bad and lvl == 'WARN': add('WARN', f'COUNTERPARTY: {len(bad)} deal row(s) with no current look at the other party\'s own filings (FAIL at upload for videos from {DEALS_FROM}):')
    for b in bad: add(lvl, f'   {b}' if lvl == 'WARN' else f'COUNTERPARTY: {b}')
    if n and not bad: add('PASS', f'COUNTERPARTY: {n} deal row(s), each with a current look at the other party\'s filings')


def check_sources_rows(v, spoken, raw, add):
    """29 Dec 2026 (INBOX i204, i590): a Sources section that names ledger ids names EVERY row the script speaks, on the line that quotes its words.
    A section that names no ids (the first pilot) is not judged; FAIL for videos dated 2026-12-21 or later, WARN before (quote_ground.strict)."""
    import quote_ground
    part = raw.split('\n## Sources', 1)[-1].split('\n## Changes')[0] if '\n## Sources' in raw else ''
    def ids(t):      # "c34-c50" and "c34 to c50" name every row between them too; "c71 - c76" is one of our own sums, not a range
        out = set(re.findall(r'\bc\d+\b', t))
        for x, y in re.findall(r'\bc(\d+)(?:-|\u2013|\s+to\s+)c(\d+)\b', t): out |= {f'c{k:0{len(x)}d}' for k in range(int(x), min(int(y), int(x) + 500) + 1)}
        return out
    if not ids(part): return
    paras = [norm(t) for _, _, t in spoken]; lines = [(norm(l), ids(l)) for l in part.splitlines() if l.strip()]; bad = []; n = 0
    for c in quote_ground.rows_of(v):
        for s in c.get('says') or []:
            w = norm(str(s)); cid = str(c.get('id'))
            if not w or not any(w in p for p in paras): continue
            n += 1; there = [i for t, i in lines if w in t]
            if cid not in ids(part): bad.append(f'{cid} is spoken ("{str(s)[:60]}") and named nowhere in Sources')
            elif there and not any(cid in i for i in there): bad.append(f'the Sources line that quotes "{str(s)[:60]}" does not name its row {cid}')
    for b in dict.fromkeys(bad): add('FAIL' if quote_ground.strict(v) else 'WARN', f'SOURCES-ROWS: {b}')
    if n and not bad: add('PASS', f'SOURCES-ROWS: every ledger row the script speaks ({n} phrases) is named in its Sources section')


def check_first_claims(v, spoken, add, stage):
    """N20 (video 2, 14 Dec 2026; INBOX i001): a "first / record / largest / never" sentence is true at ONE level the company reports (a full year) and can be false at
    another (one quarter was already ahead in 2020). A ledger row that backs such a sentence records the finer level that contradicts it in `first_contradicted_at:`
    (quarter, month, segment ...); the sentence must then say that unit aloud ("in a single quarter"). Otherwise: WARN at the script stage, FAIL from voice on."""
    f = v / 'claims.yaml'
    if not f.exists(): return
    import yaml
    try: claims = [c for c in ((yaml.safe_load(f.read_text()) or {}).get('claims') or []) if isinstance(c, dict)]
    except (yaml.YAMLError, AttributeError): return
    for sec, _, text in spoken:
        for s_ in sentences(said(text)):
            if not FIRST_CLAIM.search(s_): continue
            for c in claims:
                unit = str(c.get('first_contradicted_at') or '').strip().lower()
                if unit and any(norm(sn) in norm(s_) or norm(s_) in norm(sn) for sn in (c.get('says') or []) if len(norm(sn).split()) >= 3) and not re.search(r'\b' + re.escape(unit) + r's?\b', s_, re.I):
                    add('FAIL' if stage != 'script' else 'WARN', f'N20: "{s_[:100]}" is a first/record claim true by one level of detail only: row {c.get("id")} records that the {unit} figures contradict it. Say the unit aloud ("in a single {unit}") or drop the claim (channel/SCRIPT_FLAWS.md N20)')


def check_value(v, add, stage):
    """What is ours (channel/VALUE.md) and whether each sourced row can be checked again (data/SOURCES.md)."""
    lvl = 'WARN' if stage == 'script' else 'FAIL'
    brief = (v / 'brief.md').read_text() if (v / 'brief.md').exists() else ''
    lines = []; on = False
    for l in brief.splitlines():                       # the list under "After watching": numbers or bullets, blank lines allowed
        if 'After watching' in l: on = True; continue
        if not on: continue
        m = re.match(r'[ \t]*(?:\d+[.)]|[-*])[ \t]+(.*)', l)
        if m and not m.group(1).startswith('**'): lines.append(m.group(1).strip())
        elif l.strip() and (l.lstrip().startswith(('#', '- **', '**')) or not m): break
    lines = [l for l in lines if not re.fullmatch(r'\([^()]*\)|\[[^\[\]]*\]|<[^<>]*>', l)]       # a line that is ONE bracketed note is a placeholder, not a question
    real = list(dict.fromkeys(l for l in lines if len(re.sub(r'<[^<>]*>', '', l).strip()) >= 20))
    if len(real) >= 3: add('PASS', 'VALUE: brief.md says three things the viewer can explain after watching')
    else: add(lvl, f'VALUE: brief.md needs three different lines under "After watching, the viewer can explain:", written as a numbered list (1. 2. 3.), each a real question of 20 letters or more ({len(real)} found): channel/VALUE.md section 1')
    f = v / 'claims.yaml'
    if not f.exists(): return
    import yaml
    try: doc = yaml.safe_load(f.read_text()) or {}
    except yaml.YAMLError: return
    claims = [c for c in (doc.get('claims') or []) if isinstance(c, dict)] if isinstance(doc, dict) else []
    if not claims: return
    kinds = {str(c.get('id')): c.get('kind') for c in claims}
    byid = {str(c.get('id')): c for c in claims}
    refs = lambda c: (calc_names(c.get('calc')) & set(kinds)) - {str(c.get('id'))}        # other rows only, never itself
    def grounded(cid, seen=()):                         # a sum of ours rests, in the end, on a sourced row of the ledger
        if kinds.get(cid) in ('primary', 'secondary'): return True
        return kinds.get(cid) == 'own' and cid not in seen and any(grounded(r, seen + (cid,)) for r in refs(byid[cid]))
    try: vtype = ((json.loads((v / 'metadata.json').read_text()) or {}).get('structure') or {}).get('type')
    except (OSError, ValueError, AttributeError): vtype = None
    explainer = vtype in ('M', 'E')                     # a worked example with made-up figures is an explainer's analysis (channel/VALUE.md section 2)
    pulled = 0; kept = (v / 'research').resolve()
    def manifest(sv):                                  # the manifest of a pull in research/data/ that still matches its file, else None
        f = (v / str(sv)).resolve()
        if not f.is_file() or f.parent != kept / 'data': return None
        try: man = json.loads((f.parent / (f.stem + '.manifest.json')).read_text())
        except (OSError, ValueError): return None
        return man if isinstance(man, dict) and man.get('file') == f.name and man.get('sha256') == hashlib.sha256(f.read_bytes()).hexdigest() else None
    def inside(sv):                                    # the kept copy: a real file in research/sources/, or a pull of ours in research/data/
        f = (v / str(sv)).resolve()
        if not f.is_file(): return False
        if (kept / 'sources') in f.parents: return True                              # a page or document saved by hand
        return manifest(sv) is not None                                              # nothing else in research/ is evidence (notes are not)
    used = lambda c: bool(c.get('says') or c.get('used_in'))
    # a result of our own research: a kept file that facts.py keep marked as the lab's or as a study for this video
    PRE = {'research_lab': 'lab_', 'video_study': 'study_'}
    def result_of_ours(sv):                             # the manifest facts.py keep wrote: whose research, its own name prefix, its own tool line
        man = manifest(sv) or {}
        ok = man.get('source_id') in PRE and pathlib.Path(str(sv)).name.startswith(PRE[man['source_id']]) and str(man.get('tool', '')).endswith('keep')
        return man if ok else None
    def study_stands(man):                              # a study for this video: research/study.md parts 1-3 still say what they said when the result was kept
        if man.get('source_id') != 'video_study': return True
        sm = v / 'research' / 'study.md'
        now = hashlib.sha256(sm.read_text().split('\n## 4.')[0].encode()).hexdigest() if sm.exists() else ''
        return bool(man.get('study_sha256')) and now == man['study_sha256']
    def studied(c):                                     # counts as our own analysis only when every one of these holds
        if not (c.get('kind') == 'own' and isinstance(c.get('study'), str) and len(c['study'].strip()) >= 10 and c.get('saved')): return False
        man = result_of_ours(c['saved'])
        return bool(man) and study_stands(man)
    for c in claims:
        if c.get('kind') == 'own' and 'study' in c and c.get('saved'):
            man = result_of_ours(c['saved'])
            if not man: add('FAIL', f"SOURCES: {c.get('id')} is called a research result but its saved file was not kept as one (python3 pipeline/facts/facts.py keep ... --as research_lab | video_study)")
            elif not study_stands(man):
                add('FAIL', f"SOURCES: {c.get('id')} rests on a study whose question or method (research/study.md, everything above the heading \"## 4.\") is missing or was changed after the result was kept: a new question is a new study")
    own = [c for c in claims if used(c) and ((c.get('calc') and c.get('kind') == 'own' and grounded(str(c.get('id')))) or (c.get('calc') and explainer and c.get('kind') == 'example' and refs(c)) or studied(c))]
    add('PASS' if own else lvl, f'VALUE: {len(own)} piece(s) of our own analysis in the ledger (kind: own: a sum worked out from sourced rows, or a kept result of our own research' + ('; or a worked example, kind: example, in an explainer)' if explainer else ')')
        + ('' if own else ': the video needs at least one (channel/VALUE.md, "Our own analysis"). "1 + 1", a sum built from itself, and (outside a markets explainer) a made-up example do not count'))
    for c in claims:
        cid, sv = c.get('id', '?'), c.get('saved')
        if sv:
            if inside(sv): pulled += 1
            else: add('FAIL', f'SOURCES: {cid} names a saved file that is not there or not a kept source (it must be a file under research/sources/, or a pull in research/data/ whose manifest still matches it, in this video\'s folder): {sv}')
        if c.get('kind') in ('primary', 'secondary') and not (sv and inside(sv)) and not (c.get('url') and c.get('quote')):
            add(lvl, f'SOURCES: {cid} cannot be checked again: give a saved copy, or the link (url) and the source\'s exact words (quote)')
    add('PASS' if pulled else lvl, f'VALUE: {pulled} row(s) rest on data or a page we pulled and kept (research/data/ with its manifest, or research/sources/)' + ('' if pulled else ': the video needs at least one exhibit from our own pull (data/SOURCES.md)'))


def check_fresh(v, add):
    """Upload day: a figure whose source has since been replaced (a new annual report, a new release) must be read again."""
    f = v / 'claims.yaml'
    if not f.exists(): add('FAIL', 'FRESH: no claims.yaml, so nothing says which facts could have changed'); return
    import yaml
    try: claims = [c for c in ((yaml.safe_load(f.read_text()) or {}).get('claims') or []) if isinstance(c, dict)]
    except (yaml.YAMLError, AttributeError): add('FAIL', 'FRESH: claims.yaml does not load'); return
    sys.path.insert(0, str(REPO / 'scripts')); import clock
    today = clock.today(); late = dated = 0
    due = [(str(c.get('stale_after')), str(c.get('id')), bool(c.get('sensitive')), str(c.get('rechecked') or '-')) for c in claims if c.get('stale_after')]
    # setup review 10 (F3): say the date this check ran against and every row it looked at, so "PASS" can be read (and a re-read after publishing is not forgotten)
    if due:
        add('WARN', f"FRESH: checked against today = {today.isoformat()} (Albert's date). Rows with a re-check date ({len(due)}; S = sensitive): " + '; '.join(f"{i}{'(S)' if sv else ''} due {d}, rechecked {rc}" for d, i, sv, rc in sorted(due)[:40])
            + ('' if len(due) <= 40 else f' ... and {len(due) - 40} more') + '. A matter still open after publishing is read again at 30, 60 and 90 days (status.md "Re-read after publishing" box).')
    for c in claims:
        sa = c.get('stale_after')
        if not sa: continue
        dated += 1
        try:
            d = datetime.date.fromisoformat(str(sa))
            again = datetime.date.fromisoformat(str(c['rechecked'])) if c.get('rechecked') else None
        except ValueError: late += 1; add('FAIL', f"FRESH: {c.get('id')} stale_after or rechecked is not a date (YYYY-MM-DD)"); continue
        if again and again > today: late += 1; add('FAIL', f"FRESH: {c.get('id')} rechecked is {again}, a day that has not come yet"); continue
        if d <= today and not (again and again >= d):       # from that date on, until the row says the source was read again
            late += 1; add('FAIL', f"FRESH: {c.get('id')} ({'; '.join(c.get('says') or [])[:60]}) has been due a re-check since {d}: read its source again, then write the day in the row's \"rechecked\" (and correct the row and the video if the figure changed: channel/POLICY.md, third read, B)")
    if not late: add('PASS', f'FRESH: no row is past its re-check date ({dated} row(s) carry one)')
    if not dated: add('WARN', 'FRESH: no row has a stale_after date. Any figure a coming report will replace (latest results, "so far this year") needs one')


def check_pictures_review(v, add):
    """Render and upload (post-mortem N11, 14 Dec 2026): the pictures gate closes only on a saved FRESH pictures review of the screens as they are now (Screen sha) that says
    "Pictures review: PASS". The showrunner's own look at the stills does not close it."""
    r = versions.review_status(v, 'pictures_review'); nm = r['file'].name if r['file'] else ''
    if r['state'] != 'none' and (r['state'] not in ('current', 'current-spoken') or r['verdict'] is not True):
        his, why = pictures_accepted(v, nm)
        if his: add('PASS', f'PICTURES-REVIEW: {nm} is not a current pass, but Albert accepted the pictures past the round limit, after the last picture change ({his})'); return
        if why: add('FAIL', f'PICTURES-REVIEW: {why}'); return
    how = 'python3 scripts/review.py launch pictures content/<folder> --attach <hook stills> --attach <chapter-break stills>'
    if r['state'] == 'none': add('FAIL', f'PICTURES-REVIEW: no pictures review in audits/ ({how}); a gate closes on a saved fresh report, never on the showrunner\'s own look')
    elif r['state'] not in ('current', 'current-spoken'): add('FAIL', f"PICTURES-REVIEW: {nm} is {r['state']}{': ' + r['note'] if r.get('note') else ''}: a pictures review of the screens as they are now is needed ({how})")
    elif r['verdict'] is not True: add('FAIL', f"PICTURES-REVIEW: {nm} is not a pass ({r['verdict_note']}): fix, then a new fresh review")
    else:
        saved, why = versions.tool_saved(v, 'pictures', r['file'])
        if saved: add('PASS', f"PICTURES-REVIEW: {nm} is a current pass")
        else: add('FAIL', f'PICTURES-REVIEW: {why}')


def pictures_accepted(v, nm):
    """(30 Dec 2026) review.py launch refuses another pictures round once Albert accepted the work (engine.round_check), so this check reads the same word: the one on the pictures
    rounds box (_accepted_after), and here it must also be no older than the last change under visuals/. -> (his quoted word or '', why it cannot count or '')."""
    if not _accepted_after(v, 'pictures_review', nm): return '', ''
    import his_word
    word = versions.round_check(v, 'pictures')['word']
    day = datetime.date.fromisoformat(word[0])
    if his_word.not_before(v, day, word[1], his_word.changed_at(v), his_word.rounds_rows(v, 'pictures')): return his_word.quote((day, word[1])), ''
    return '', (f'{nm} is not a current pass, and Albert\'s yes on the pictures rounds box ({word[0]}) is older than the last change under visuals/ (or that change cannot be dated). '
                'review.py refuses another round after his yes, so only a new word of his closes this: ask whether the pictures are fine as they are now, and record it on that box (scripts/approve.py ask / record)')


def check_sensitive_soon(v, add):
    """Voice and render stages (review 10 F2): a `sensitive: true` row whose re-check date is already past or within 7 days is a warning now, not only at upload."""
    f = v / 'claims.yaml'
    if not f.exists(): return
    import yaml
    sys.path.insert(0, str(REPO / 'scripts')); import clock
    try: claims = [c for c in ((yaml.safe_load(f.read_text()) or {}).get('claims') or []) if isinstance(c, dict)]
    except (yaml.YAMLError, AttributeError): return
    today = clock.today(); soon = []
    for c in claims:
        if c.get('sensitive') is True and c.get('stale_after'):
            try: d = datetime.date.fromisoformat(str(c['stale_after']))
            except ValueError: continue
            if (d - today).days <= 7 and not (c.get('rechecked') and str(c['rechecked']) >= str(d)): soon.append(f"{c.get('id')} due {d}")
    if soon: add('WARN', f"SENSITIVE-STALE: {len(soon)} sensitive row(s) are past their re-check date or due within 7 days of {today.isoformat()}: " + ', '.join(soon[:12]) + ('' if len(soon) <= 12 else ' ...') + ': read the source again before the next step costs money')


def check_names(v, spoken, add):
    f = REPO / 'pipeline/voice/known_names.txt'
    known = {l.strip().lower() for l in f.read_text().splitlines() if l.strip() and not l.startswith('#')} if f.exists() else set()
    if not known: add('WARN', 'NAMES: pipeline/voice/known_names.txt is empty'); return
    new = {}
    for _, _, text in spoken:
        for s in sentences(text):
            words = re.findall(r"[A-Za-z][A-Za-z'’.&-]*", s)
            for i, w in enumerate(words):
                core = w.strip(".'’").replace('’', "'")
                core = re.sub(r"'s$", '', core)
                if len(core) < 2 or not core[0].isupper() or core in COMMON: continue
                if i == 0 and core.lower() not in known and not core.isupper(): continue      # a plain word that only starts the sentence
                if core.lower() not in known: new.setdefault(core, s)
    if new:
        add('WARN', f'NAMES: {len(new)} name(s) the voice has not said before. Voice one test line for each and listen; then add it to pipeline/voice/known_names.txt, or add a respelling (pipeline/voice/prep_lines.py CB, say.py PRON):')
        for w, s in sorted(new.items())[:40]: add('WARN', f'   {w}: "{s[:90]}"')
    else: add('PASS', 'NAMES: every name in the script has been voiced before or is listed')


LINES_FILE = None      # 17 Dec 2026 review: set by `--lines FILE` (launch_job.py passes the file it is about to voice); None = voice/lines.json


def load_lines(v):
    f = pathlib.Path(LINES_FILE) if LINES_FILE else v / 'voice/lines.json'
    return json.load(open(f)) if f.exists() else None


def check_lines(v, spoken, add):
    lines = load_lines(v)
    if lines is None: add('WARN', 'LINES: no voice/lines.json yet (gate 5)'); return
    if LINES_FILE and lines and all(isinstance(r.get('idx'), list) and r['idx'] for r in lines) and not all('full_row' in r for r in lines):
        check_joined_lines(v, spoken, lines, add); return
    if LINES_FILE and lines and all('full_row' in r for r in lines): add('WARN', f'LINES: {pathlib.Path(LINES_FILE).name} is a retake subset ({len(lines)} passages, each with full_row): not compared with the whole script (the dates are still checked)'); return
    a = norm(' '.join(t for _, _, t in spoken)); b = norm(' '.join(r['text'] for r in lines))
    if a == b: add('PASS', f'LINES: voice/lines.json says what script.md says ({len(lines)} lines)')
    else:
        aw, bw = a.split(), b.split(); i = next((k for k, (x, y) in enumerate(zip(aw, bw)) if x != y), min(len(aw), len(bw)))
        add('FAIL', f'LINES: the script and voice/lines.json differ from word {i}: script "{" ".join(aw[max(0, i - 4):i + 6])}" / lines "{" ".join(bw[max(0, i - 4):i + 6])}". Run prep_lines.py again')


def check_joined_lines(v, spoken, rows, add):
    """LINES for a JOINED-passage file (19 Dec 2026: the SpaceX body file, voice/body_joined_lines.json, was refused because it was compared with the
    whole script from word 0, hook included). Each passage names the voice/lines.json rows it joins (`idx`). It passes when voice/lines.json says what
    script.md says, the passages cover one unbroken run of its rows in order (no row twice, none skipped), and each passage's text and spoken form
    are exactly its rows' text and spoken form, joined."""
    f = v / 'voice/lines.json'
    full = json.load(open(f)) if f.exists() else None
    name = pathlib.Path(LINES_FILE).name
    if full is None: add('FAIL', f'LINES: {name} joins rows of voice/lines.json, which does not exist'); return
    a = norm(' '.join(t for _, _, t in spoken)); b = norm(' '.join(r['text'] for r in full))
    if a != b: add('FAIL', f'LINES: {name} is joined from voice/lines.json, but voice/lines.json no longer says what script.md says: run prep_lines.py again, then rebuild the joined file'); return
    order = [i for r in rows for i in r['idx']]
    if any(not isinstance(i, int) or not 0 <= i < len(full) for i in order): add('FAIL', f'LINES: {name} names a row that voice/lines.json does not have (it has rows 0-{len(full) - 1})'); return
    if order != list(range(order[0], order[0] + len(order))): add('FAIL', f'LINES: {name} does not cover one unbroken run of voice/lines.json rows in order (a row skipped, repeated or out of order near row {next((x for x, y in zip(order, range(order[0], order[0] + len(order))) if x != y), order[-1])})'); return
    # the run must be a whole part of the video: the hook, the body or both (19 Dec 2026 review: a file missing the body's last passages passed)
    sys.path.insert(0, str(REPO / 'pipeline/voice')); from hookcount import hook_count
    try: hook_p = hook_count(v, rows=full)
    except Exception as e: add('FAIL', f'LINES: {name}: the hook cannot be found to check the joined file covers a whole part ({e})'); return
    first_body = next((i for i, r in enumerate(full) if r['p'] >= hook_p), len(full))
    whole = {(0, first_body - 1): 'the hook', (first_body, len(full) - 1): 'the body', (0, len(full) - 1): 'the whole script'}
    part = whole.get((order[0], order[-1]))
    if not part: add('FAIL', f'LINES: {name} joins rows {order[0]}-{order[-1]}, which is not a whole part of the video (hook rows 0-{first_body - 1}, body rows {first_body}-{len(full) - 1}): a passage is missing; for a retake of some passages, give each a full_row'); return
    bad = [k for k, r in enumerate(rows) if norm(r.get('text', '')) != norm(' '.join(full[i]['text'] for i in r['idx'])) or
           ('say' in r and norm(r['say']) != norm(' '.join(full[i].get('say', full[i]['text']) for i in r['idx'])))]
    if bad: add('FAIL', f'LINES: {len(bad)} passage(s) of {name} do not say exactly the rows they join, first passage {bad[0]} (rows {rows[bad[0]]["idx"]}): rebuild the joined file from voice/lines.json'); return
    add('PASS', f'LINES: {name} joins rows {order[0]}-{order[-1]} of voice/lines.json ({part}) into {len(rows)} passages, each saying exactly its rows; voice/lines.json says what script.md says')


_CARD = r'(?:(?:twenty|thirty)[- ](?:one|two|three|four|five|six|seven|eight|nine)|one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|thirteen|fourteen|fifteen|sixteen|seventeen|eighteen|nineteen|twenty|thirty)'
_MONTHS = 'January|February|March|April|May|June|July|August|September|October|November|December'
BARE_DATE = re.compile(r'(?<![\w-])((?i:' + _CARD + r')) (' + _MONTHS + r')\b')   # 17 Dec 2026 review: month names are Capitalised and case-sensitive ("one may", "nine march" are plain English); only the number word ignores case


def bare_dates(text):
    """Day numbers said as a bare cardinal right before a month ("twenty-two January", "five March") in one spoken line -> list of the phrases.
    A number that ends a bigger one ("two thousand and five March", "a hundred and one January") is not a day and is left out."""
    out = []
    for m in BARE_DATE.finditer(text):
        before = text[:m.start()].split()
        if before and before[-1].lower().strip(',') in ('thousand', 'hundred', 'and', 'million', 'billion'): continue
        out.append(m.group(0))
    return out


def check_dates(v, add):
    """DATES (flaw V14, PILOT_LESSONS 76; Albert, 17 Dec 2026): every date in voice/lines.json `say` reads "the Nth of Month" or "Month the Nth".
    A bare cardinal before the month ("twenty-two January") is rushed by the voice and heard as "twenty two", the month lost (NVIDIA full video v1:
    9 dates). A video on splitter v1 (voice/pronounce.json; the Buffett pilot, voiced before 14 Dec 2026) keeps its lines as voiced: a NOTE, no FAIL."""
    lines = load_lines(v)
    if lines is None: return
    pj = v / 'voice/pronounce.json'
    try: splitter = json.load(open(pj)).get('splitter', 'v2') if pj.exists() else 'v2'
    except ValueError: splitter = 'v2'
    if splitter == 'v1': add('PASS', 'DATES: splitter v1 (a video voiced before 14 Dec 2026): its dates stay as voiced (V14 applies from video 2 on)'); return
    bad = [(i, ph) for i, r in enumerate(lines) for ph in bare_dates(str(r.get('say', '')))]
    if not bad: add('PASS', f'DATES: every date in voice/lines.json is said "the Nth of Month" ({len(lines)} lines read)')
    else:
        add('FAIL', f'DATES: {len(bad)} date(s) said as a bare number before the month (V14), e.g. ' + '; '.join(f'line {i + 1} "{ph}"' for i, ph in bad[:4]) +
            ': run prep_lines.py again (spoken_dates gives "the twenty-second of January") and re-voice those lines')


def strings(x, key=None):
    if isinstance(x, str):
        if key in TEXT_KEYS or key is None: yield x
    elif isinstance(x, dict):
        for k, val in x.items(): yield from strings(val, k)
    elif isinstance(x, (list, tuple)):
        for val in x: yield from strings(val, key)


def scene_video(v):
    """True when the film is built from visuals/SCENES.yaml: spec.py beside it is then another film, and no check may pass on it."""
    return (v / 'visuals/SCENES.yaml').exists()


SCENE_EVENTS_UNMEASURED = 'event pictures in the right place (SCENE-EVENTS) not measured'
UNMEASURED = 'chart completeness (CHART-COMPLETE), text over text (CARD-OVERLAP), event pictures in the right place (SCENE-EVENTS), stamps over other boxes (OVERLAP) and drawn frames at the edge (BORDER)'


def check_scene_pictures(v, spoken, raw, add):
    """PICTURES, NUMBERS and QUOTES for a video built from visuals/SCENES.yaml: the same three questions check_pictures asks of spec.py."""
    here = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(here))
    try:
        import scene_plan
        scenes, pics = scene_plan.scenes(v), scene_plan.pictures(v)
    except Exception as e: add('FAIL', f'PICTURES: visuals/SCENES.yaml does not load: {type(e).__name__}: {str(e)[:120]}'); return
    have_p = {s.get('paragraph') for s, _, _, _ in pics}
    bare = sorted(set(range(len(spoken))) - have_p); extra = sorted(str(p) for p in have_p - set(range(len(spoken))))
    if bare or extra: add('FAIL', f'PICTURES: paragraphs with no scene picture: {bare[:10]}; scene paragraphs not in the script: {extra[:10]}')
    else: add('PASS', f'PICTURES: every one of the {len(spoken)} paragraphs has a scene with pictures')
    ledger = (v / 'claims.yaml').read_text() if (v / 'claims.yaml').exists() else ''
    def numbers(text):
        out = set()
        for m in re.finditer(r'\d[\d,]*(?:\.\d+)?', text):
            try: out.add(float(m.group(0).replace(',', '')))
            except ValueError: pass
        return out
    have = numbers(raw) | numbers(ledger); missing = {}
    words = [(s.get('paragraph'), t) for s in scenes for t in (str(s.get('headline') or ''), str(s.get('source_line') or ''))]
    words += [(s.get('paragraph'), t) for s, _, pic, panel in pics for t in scene_plan.shown_text(pic, panel)]
    words = [(f'in paragraph {p}', t, '') for p, t in words]
    try: page = scene_plan.page_texts(v)      # what is really drawn: split bars, payer captions, signs and any later drawing
    except Exception as e: add('FAIL', f'NUMBERS: the texts of the built page cannot be read: {type(e).__name__}: {str(e)[:100]}'); page = []
    words += [(f'at {k}', t, own) for k, t, own in page]
    for p, text, own in words:
        for m in NUM.finditer(text):
            core = re.sub(r'[^\d.]', '', m.group(0)).strip('.')
            if len(core.replace('.', '')) < 2 and '.' not in core: continue
            try: val = float(core)
            except ValueError: continue
            if val not in have and not (own and val in numbers(own)): missing.setdefault(core, (p, text))
    for core, (p, text) in sorted(missing.items()): add('FAIL', f'NUMBERS: {core} is drawn on screen {p} ("{text[:60]}") but is not in the script, its Sources or the ledger')
    if not missing: add('PASS', f'NUMBERS: every number the scene file and the built page put on screen is in the script, its Sources or the ledger ({len(words)} texts read, {len(page)} of them from the page and its graphics file)')
    held = qnorm(' / '.join(t for _, _, t in spoken)) + ' / '
    if ledger:
        import yaml
        try: held += qnorm(' / '.join(str(c.get('quote') or '') for c in (yaml.safe_load(ledger) or {}).get('claims') or []))
        except yaml.YAMLError: pass
    for s, _, pic, panel in pics:
        for text in scene_plan.shown_text(pic, panel):
            m = QUOTED.fullmatch(text.strip())
            if m and qnorm(m.group(1) or m.group(2)) not in held:
                add('FAIL', f'QUOTES: the picture text in paragraph {s.get("paragraph")} shows "{(m.group(1) or m.group(2))[:70]}" in quotation marks, but those words are not in the script or in a ledger row\'s quote')
    # DOCPAGE for this format: every line of a drawn document page is in a saved source, as the old document cards had to be
    docs = [(s, i, pic) for s, i, pic, _ in pics if pic.get('layout') == 'document']
    if docs:
        try:
            import docpage_quotes
            src = docpage_quotes.sources_text(v); bad = []; n = 0
            for s, i, pic in docs:
                for line in (pic.get('graphic') or {}).get('lines') or []:
                    n += 1
                    if not src or [x for x in docpage_quotes.segments(str(line.get('text'))) if x not in src]: bad.append(f'{s.get("scene")}.{i} "{str(line.get("text"))[:90]}"')
            for b in bad[:6]: add('FAIL', f'DOCPAGE: a document page shows a line that is not in any saved source: {b}'[:230])
            if len(bad) > 6: add('FAIL', f'DOCPAGE: and {len(bad) - 6} more such lines')
            if not bad: add('PASS', f'DOCPAGE: all {n} lines on the document pages are in a saved source')
        except Exception as e: add('FAIL', f'DOCPAGE: the document pages could not be checked ({type(e).__name__}: {str(e)[:80]})')


def check_scene_film(v, add):
    """SCENES and SCENE-PAGE (review of 28 Dec 2026): the scene file passes its own check (scene_check.py plan) and is the film that was built, so a
    stub or a stale file cannot earn a pass. A file that cannot be read is one FAIL line, never a traceback."""
    if not scene_video(v): return
    sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
    try:
        import scene_check, scene_plan
        scenes = scene_plan.scenes(v); found = scene_check.check_plan(scenes, v)
        for f in found[:6]: add('FAIL', f'SCENES: {f}'[:230])
        if len(found) > 6: add('FAIL', f'SCENES: and {len(found) - 6} more: python3 pipeline/qa/scene_check.py plan content/{v.name}/visuals/SCENES.yaml --video content/{v.name}')
        if not found: add('PASS', 'SCENES: the scene file passes scene_check.py plan')
        notes = []; faults, n = scene_plan.page_faults(v, notes)
        for f in faults[:6]: add('FAIL', f'SCENE-PAGE: {f}'[:230])
        if len(faults) > 6: add('FAIL', f'SCENE-PAGE: and {len(faults) - 6} more pictures differ between the built page and visuals/SCENES.yaml')
        if not faults: add('PASS', f'SCENE-PAGE: the built page shows the {n} pictures of the scene file with their words' + ''.join(f'; {x}' for x in notes))
    except Exception as e: add('FAIL', f'SCENES: visuals/SCENES.yaml cannot be checked: {type(e).__name__}: {str(e)[:150]}'.replace('\n', ' '))
    import scene_facts; scene_facts.check(v, add)      # 29 Dec 2026: figures and sums against the ledger, Facts:, the plan against the voice


def check_pictures(v, spoken, raw, add):
    if scene_video(v): return check_scene_pictures(v, spoken, raw, add)
    f = v / 'visuals/spec.py'
    if not f.exists(): add('WARN', 'PICTURES: no visuals/spec.py yet (gate 6)'); return
    # 19 Dec 2026 (parallel parts, scripts/spec_join.py): every check reads spec.py's TEXT (the Screen sha that makes reviews go stale, fact_diff,
    # the review pack), so a picture plan still split into visuals/parts/ files is screens no check reads: it must be joined before anything is filmed.
    left = sorted(x.name for x in (v / 'visuals/parts').glob('[0-9][0-9]_*.py')) if (v / 'visuals/parts').is_dir() else []
    if left or re.search(r'^def build_spec\b', f.read_text(), re.M):
        add('FAIL', f'PICTURES: the picture plan is still in parts ({", ".join(left[:4]) or "spec.py builds itself from visuals/parts/"}): join them first, python3 scripts/spec_join.py join content/{v.name}')
    try: spec = runpy.run_path(str(f))
    except Exception as e: add('FAIL', f'PICTURES: visuals/spec.py does not load: {type(e).__name__}: {str(e)[:100]}'); return
    S, hook = spec.get('SPEC', []), spec.get('HOOK_PARAGRAPHS', 0)
    body = spoken[hook:]
    lines = load_lines(v)                       # the lines file is the one source for how a paragraph splits into sentences
    per = {}
    for r in lines or []: per[r['p']] = per.get(r['p'], 0) + 1
    count = lambda p: per.get(p) or len(sentences(spoken[p][2]))
    if len(body) != len(S): add('FAIL', f'PICTURES: {len(body)} script paragraphs after the hook but {len(S)} picture-plan entries (one entry for each paragraph, in order)')
    else: add('PASS', f'PICTURES: one picture-plan entry for each of the {len(S)} paragraphs after the hook')
    over = [(i + hook, len(e.get('steps', [])), count(i + hook)) for i, e in enumerate(S[:len(body)]) if len(e.get('steps', [])) > count(i + hook)]
    for p, st, se in over: add('FAIL', f'PICTURES: paragraph {p} has {st} steps but {se} sentence(s): the extra steps are never shown ("{spoken[p][2][:70]}")')
    if not over and len(body) == len(S): add('PASS', 'PICTURES: no paragraph has more steps than sentences')
    # numbers drawn on screen must be in the script (spoken, notes or Sources) or the ledger
    ledger = (v / 'claims.yaml').read_text() if (v / 'claims.yaml').exists() else ''
    def numbers(text):
        out = set()
        for m in re.finditer(r'\d[\d,]*(?:\.\d+)?', text):
            try: out.add(float(m.group(0).replace(',', '')))
            except ValueError: pass
        return out
    have = numbers(raw) | numbers(ledger)       # compared as numbers, so $1.70 on screen matches 1.7 in the Sources
    missing = {}
    for i, e in enumerate(S):
        for text in strings(e.get('steps', [])):
            for m in NUM.finditer(text):
                core = re.sub(r'[^\d.]', '', m.group(0)).strip('.')
                if len(core.replace('.', '')) < 2 and '.' not in core: continue          # single digits: chapter numbers, list counts
                try: val = float(core)
                except ValueError: continue
                if val not in have: missing.setdefault(core, (i + hook, text))
    for core, (p, text) in sorted(missing.items()): add('FAIL', f'NUMBERS: {core} is drawn on screen in paragraph {p} ("{text[:60]}") but is not in the script, its Sources or the ledger')
    if not missing: add('PASS', 'NUMBERS: every number drawn on screen is in the script, its Sources or the ledger')
    # PILOT_LESSONS 106 (20 Dec 2026): a document-page card's highlighted text must be the source's own words (pipeline/qa/docpage_quotes.py)
    if (r17_video(v) or (v / 'visuals/panels.py').exists()) and (v / 'research/sources').is_dir():
        try:
            sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent)); import docpage_quotes
            for sev, msg in docpage_quotes.check(v): add(sev, msg)
        except Exception as e: add('WARN', f'DOCPAGE: could not run docpage_quotes.py ({type(e).__name__}: {str(e)[:80]})')
    # a quote card that shows words in quotation marks: the words must be spoken in the script or held in a ledger row's quote
    held = qnorm(' / '.join(t for _, _, t in spoken)) + ' / '
    if ledger:
        import yaml
        try: held += qnorm(' / '.join(str(c.get('quote') or '') for c in (yaml.safe_load(ledger) or {}).get('claims') or []))
        except yaml.YAMLError: pass
    for i, e in enumerate(S):
        for o in (o for st in e.get('steps', []) for o in st if isinstance(o, dict) and o.get('k') == 'quote'):
            m = QUOTED.fullmatch(str(o.get('q', '')).strip())
            if m and qnorm(m.group(1) or m.group(2)) not in held:
                add('FAIL', f'QUOTES: the quote card in paragraph {i + hook} shows "{(m.group(1) or m.group(2))[:70]}" in quotation marks, but those words are not in the script or in a ledger row\'s quote')


def check_note_screen(v, add):
    """NOTE-SCREEN (PILOT_LESSONS 83; 19 Dec 2026): the picture notes in script.md against the text the picture plan draws (pipeline/qa/note_screen.py).
    Run as a WARN, not a FAIL, until it has been measured on more videos: its FAIL lines show here as WARN, its WARN lines as a note."""
    import note_screen
    if scene_video(v): add('WARN', 'NOTE-SCREEN: not measured: it reads spec.py, and this film is built from visuals/SCENES.yaml'); return
    f = v / 'visuals/spec.py'
    if not f.exists(): return
    try:
        spoken, _, _ = read_script(v / 'script.md'); spec = runpy.run_path(str(f))
        res = note_screen.analyse(spoken, spec, spec.get('HOOK_PARAGRAPHS', 0))
    except Exception as e: add('WARN', f'NOTE-SCREEN: could not run: {type(e).__name__}: {str(e)[:100]}'); return
    bad = [r for r in res if r[0] == 'FAIL']
    for _, p, m in bad[:12]: add('WARN', f'NOTE-SCREEN: p{p}: {m}')
    if len(bad) > 12: add('WARN', f'NOTE-SCREEN: and {len(bad) - 12} more: python3 pipeline/qa/note_screen.py content/{v.name}')
    if not bad: add('PASS', 'NOTE-SCREEN: no picture note says "not drawn" for a figure that is drawn, and every figure drawn is in the note or the words')


def check_info(v, add):
    """INFO-CHECK (PILOT_LESSONS 89, R15; 19 Dec 2026): something to read on every screen, no blank document pages (pipeline/qa/info_check.py).
    DOCPAGE is a FAIL (0 hits on the NVIDIA benchmark). EMPTY and THIN are WARN: the NVIDIA benchmark itself shows 8 of them (a drawn scene for its first
    1-3 s, a few kin-only paragraphs), so a FAIL would refuse the bar; the pictures review reads the WARNs. PACE is a WARN too."""
    import info_check
    if scene_video(v):      # something to read on every screen: every picture of the scene file carries words
        sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent)); import scene_plan
        try: bare = [f'{s.get("scene")}.{i}' for s, i, pic, _ in scene_plan.pictures(v) if not str((pic.get('text') or {}).get('words') or '').strip()]
        except Exception as e: add('FAIL', f'INFO-CHECK: could not read visuals/SCENES.yaml: {type(e).__name__}: {str(e)[:100]}'); return
        add('FAIL' if bare else 'PASS', f'INFO-CHECK: {len(bare)} picture(s) with nothing to read: {", ".join(bare[:8])}' if bare else 'INFO-CHECK: every picture of the scene file has words to read')
        return
    f = v / 'visuals/spec.py'
    if not f.exists() or not (v / 'voice/sentences.json').exists(): return
    try:
        spec = runpy.run_path(str(f)); res, _ = info_check.analyse(v, spec)
    except Exception as e: add('WARN', f'INFO-CHECK: could not run: {type(e).__name__}: {str(e)[:100]}'); return
    docs = [r for r in res if r[1] == 'DOCPAGE']; soft = [r for r in res if r[1] in ('EMPTY', 'THIN')]
    for _, c, t, m in docs[:12]: add('FAIL', f'INFO-CHECK DOCPAGE {info_check.mmss(t)}: {m}')
    if len(docs) > 12: add('FAIL', f'INFO-CHECK: and {len(docs) - 12} more document pages: python3 pipeline/qa/info_check.py content/{v.name}')
    for _, c, t, m in soft[:8]: add('WARN', f'INFO-CHECK {c} {info_check.mmss(t)}: {m}')
    if len(soft) > 8: add('WARN', f'INFO-CHECK: and {len(soft) - 8} more screens with little or nothing to read: python3 pipeline/qa/info_check.py content/{v.name}')
    if not res: add('PASS', 'INFO-CHECK: something to read on every screen and no blank document page')


WORK_DIR = REPO / 'WORK'   # where pictures packs are written (a test points it elsewhere)
R17_FROM = '2026-12-17'   # (20 Dec 2026, Albert 04:52 ET: the rules apply from now onwards) R17 / PL102-110 checks run on every video whose folder date is on or after this day.
def r17_video(v):
    """True for a video the R17 picture rules govern: its folder starts with a date on or after R17_FROM (the Buffett pilot and NVIDIA, published before, are not re-judged)."""
    m = re.match(r'(\d{4}-\d{2}-\d{2})-', pathlib.Path(v).name)
    return bool(m) and m.group(1) >= R17_FROM


def r18_video(v):
    """True when R18 (documentary imagery: unique, real, moving, varied, fitting, fast; channel/RULES.md R18, 20 Dec 2026) is STRICT for this video: folder dated 2026-12-21 or later, a video in
    channel/imagery_targets.json scope.opt_in_videos (SpaceX after v3), or one that opts in (status.md 'R18: strict' or visuals/imagery.json). Otherwise the R18 lines are WARN only."""
    sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent)); import imagery_plan
    return imagery_plan.r18_video(v)


def advisory(v, label):
    """scene_plan.advisory: MOTION, FRAME and SHOTS only advise on a scene film (Albert, 29 Dec 2026)."""
    sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent)); import scene_plan
    return scene_plan.advisory(v, label)


def add_note(add, label, count, first=''):
    """the one advisory line of such a check (count None: not measured)."""
    import scene_plan
    add('WARN', f'NOTE {label}: {scene_plan.advisory_text(count, first)}'[:300])


R18_CHECKS = [('UNIQUE', 'unique_images'), ('ARCHIVE', 'archive_sources'), ('MOTION', 'motion_check'), ('LAYOUT', 'layout_variety'), ('TEXTFIT', 'text_fit'), ('CLIPS', 'clips_check'), ('SPEND', 'spend_check'), ('DISCLOSURE', 'ai_disclosure')]
def check_r18(v, add, stage='render'):
    """R18 (Albert, 20 Dec 2026): the seven imagery checks, one pipeline/qa file each (unique_images, archive_sources, motion_check, layout_variety, text_fit, clips_check, spend_check).
    Strict videos (r18_video): every finding is a FAIL. Other videos with a picture plan: one advisory WARN line. A video with no picture plan is skipped."""
    here = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(here))
    if not ((v / 'visuals/spec.py').exists() or (v / 'visuals/imagery_plan.json').exists() or (v / 'visuals/SCENES.yaml').exists()): return
    strict = r18_video(v); found = []
    for label, mod in R18_CHECKS:
        note = advisory(v, label)
        try:
            m = __import__(mod); kw = {'stage': stage} if mod in ('archive_sources', 'ai_disclosure') else {}
            if mod == 'motion_check':
                pk = newest_pack(v); pr = (pk.parent / (pk.name + '_work') / 'probe_5fps.mp4') if pk else None
                kw = {'probe': pr if pr and pr.exists() else None}
            fails, warns, info = m.run(v, **kw)
        except Exception as e:
            why = f'could not run {mod}.py ({type(e).__name__}: {str(e)[:80]})'
            if note: add_note(add, label, None, why)
            else: add('FAIL' if strict and scene_video(v) else 'WARN', f'{label}: {why}')
            continue
        if note:
            if any('could not read' in x for x in fails): add_note(add, label, None, next(x for x in fails if 'could not read' in x)[:150])
            elif fails: add_note(add, label, len(fails), fails[0][:150])
            elif not kw['probe']: add_note(add, label, None, 'no current pictures pack of this video, so only the plan was read')
            else: add('PASS', info[:200])
            continue
        if strict:
            for f in fails[:6]: add('FAIL', f[:230])
            if len(fails) > 6: add('FAIL', f'{label}: and {len(fails) - 6} more: python3 pipeline/qa/{mod}.py content/{v.name}')
            if not fails and mod == 'motion_check' and not kw['probe']: add('WARN', f'{info[:90]}: the film was NOT measured (no current pictures pack of this video); only the plan was read')      # cloudpics_review2:F6
            elif not fails: add('PASS', info[:200])
        else: found += fails
    if not strict and found: add('WARN', f'R18 (advisory: this video is not under the strict rule): {len(found)} finding(s) from the imagery checks, e.g. {found[0][:150]} (python3 scripts/precheck.py content/{v.name} --stage render)')


def r19_video(v):
    """True when R19 (visibly different pictures, about twice as many; channel/RULES.md R19, Albert 20 Dec 2026 21:42 ET) is STRICT for this video: folder dated 2026-12-21 or later, SpaceX v5 or later
    (visuals/imagery.json version; v4 is never strict), or an opt-in. Otherwise the R19 lines are WARN only (channel/imagery_targets.json "r19".scope)."""
    sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent)); import imagery_plan
    return imagery_plan.r19_video(v)


R19_CHECKS = [('NEARCOPY', 'near_copy'), ('SCENES', 'scene_similarity'), ('SHOTS', 'shot_kind')]
def check_r19(v, add, stage='render'):
    """R19 (Albert, 20 Dec 2026 21:42 ET): near-copies (pHash), same scene (DINOv2 embeddings, read from the cache; the model runs only from scene_similarity.py --embed) and shot-kind rotation. R19a (the count,
    8 a paragraph) is the COUNT part of unique_images and is reported by check_r18's UNIQUE line. Strict videos: every finding is a FAIL. Others with a picture plan: one advisory WARN line."""
    here = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(here))
    if not ((v / 'visuals/spec.py').exists() or (v / 'visuals/imagery_plan.json').exists() or (v / 'visuals/SCENES.yaml').exists()): return
    strict = r19_video(v); found = []
    for label, mod in R19_CHECKS:
        note = advisory(v, label)
        try: fails, warns, info = __import__(mod).run(v)
        except Exception as e:
            why = f'could not run {mod}.py ({type(e).__name__}: {str(e)[:80]})'
            if note: add_note(add, label, None, why)
            else: add('FAIL' if strict and scene_video(v) else 'WARN', f'{label}: {why}')
            continue
        if mod == 'shot_kind':
            import shot_kind
            found_n = len(fails); fails, his = shot_kind.accepted(v, fails)
            if his:
                add('WARN', f'NOTE {his}'[:300])
                if not fails and found_n: continue
        if note:
            import shot_kind
            must, rest = shot_kind.split(fails)      # P28 blocks, said first; only the rest advises
            for f in must[:6]: add('FAIL', f'{label}: {f}'[:230])
            if len(must) > 6: add('FAIL', f'{label}: and {len(must) - 6} more: python3 pipeline/qa/{mod}.py content/{v.name}')
            if rest: add_note(add, label, len(rest), rest[0][:150])
            elif must: pass
            elif info in shot_kind.NOT_JUDGED: add_note(add, label, None, (warns or [info])[0][:150])
            else: add('PASS', info[:200])
            continue
        if strict:
            for f in fails[:6]: add('FAIL', f[:230])
            if len(fails) > 6: add('FAIL', f'{label}: and {len(fails) - 6} more: python3 pipeline/qa/{mod}.py content/{v.name}')
            if not fails and mod == 'motion_check' and not kw['probe']: add('WARN', f'{info[:90]}: the film was NOT measured (no current pictures pack of this video); only the plan was read')      # cloudpics_review2:F6
            elif not fails: add('PASS', info[:200])
        else: found += fails
    if not strict and found: add('WARN', f'R19 (advisory: this video is not under the strict rule; SpaceX v4 and older videos): {len(found)} finding(s) from the picture-variety checks, e.g. {found[0][:150]} (python3 scripts/precheck.py content/{v.name} --stage render)')


def script_accepted(v):
    """(PILOT_LESSONS 97; 20 Dec 2026) -> (ok, why): gate 4 is closed for the CURRENT script: Albert's recorded yes (engine.gate_decision '4' accepted), or a current passing cold review and
    viewer test (check_cold_viewer's own judgement, which also honours his yes past the round limit). Pictures start only on such a script."""
    sys.path.insert(0, str(REPO / 'scripts')); import engine
    v = pathlib.Path(v).resolve()
    try:
        d = engine.gate_decision(v, '4')
        if d.get('accepted') and not d.get('blocked'): return True, f"Albert accepted the script ({d['word']['date']}, his recorded yes on the gate-4 rounds box)"
    except Exception: pass
    out = []; check_cold_viewer(v, lambda l, m: out.append((l, m)), 'render')
    bad = [m for l, m in out if l == 'FAIL']
    return (False, '; '.join(m[:160] for m in bad[:2])) if bad else (True, 'a current passing cold review and viewer test')


def check_script_accepted(v, add):
    """SCRIPT-ACCEPTED (PILOT_LESSONS 97): the pictures stage only runs on a script Albert accepted or one with a current passing cold review and viewer test. Videos from R17_FROM on."""
    if not r17_video(v): return
    ok, why = script_accepted(v)
    add('PASS' if ok else 'FAIL', f'SCRIPT-ACCEPTED: {why}' if ok else f'SCRIPT-ACCEPTED: gate 4 is not closed for the current script, so pictures should not have started ({why})')


R14_FROM = '2026-12-21'
R14_KINDS = (('revenue line', 'revenue lines'), ('future plan', 'future plans'), ('investment', 'investments'), ('partnership', 'partnerships'))


def check_r14(v, add):
    """R14 (Albert, 18 Dec 2026: "i also want the content to cover all the ways the businesses make money currently and future plans and options"): the outline's
    "Money, plans and deals" table has a filled row of each kind, with the item and where it is told or why it is left out ("none" with the reason is an answer)."""
    if v.name[:10] < R14_FROM or not re.match(r'\d{4}-\d\d-\d\d-', v.name): return
    o = v / 'outline.md'
    if not o.exists(): add('WARN', 'R14: no outline.md, so the "Money, plans and deals" table was not checked'); return
    m = re.search(r'(?ms)^## Money, plans and deals.*?$(.*?)(?=^## |\Z)', o.read_text())
    rows = [[c.strip() for c in l.strip().strip('|').split('|')] for l in (m.group(1) if m else '').splitlines() if l.startswith('|')]
    empty = [name for key, name in R14_KINDS if not any(len(r) >= 5 and r[0].lower().startswith(key) and r[1] and r[4] for r in rows)]
    if empty: add('FAIL', f'R14: outline.md "Money, plans and deals" has no filled row for: {", ".join(empty)} (the item, and where it is told or why it is left out)')
    else: add('PASS', 'R14: outline.md names the revenue lines, future plans, investments and partnerships, and where each is told')


def check_story(v, spoken, add):
    """STORY (R27; Albert, 29 Dec 2026): a company or person story dated from 29 Dec 2026 is told through its lead person's dated, spoken words (story_check.py)."""
    try:
        sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent)); import story_check
        from safety_check import ledger_rows
        story_check.check(v, spoken, ledger_rows(v), add)
    except Exception as e: add('FAIL', f'STORY: could not run ({type(e).__name__}: {str(e)[:100]})')


def check_fix_quotes(v, add):
    """FIX-QUOTES (PILOT_LESSONS 100): each sentence changed since the script the latest fact review read has a changes_log.md entry that quotes its source line, found in research/sources."""
    if not r17_video(v) or not (here := pathlib.Path(__file__).resolve().parent / 'fix_quotes.py').exists(): return
    try:
        sys.path.insert(0, str(here.parent)); import fix_quotes
        fails, notes, n = fix_quotes.check(v)
        for f in fails[:8]: add('FAIL', 'FIX-QUOTES: ' + f[:230])
        if len(fails) > 8: add('FAIL', f'FIX-QUOTES: and {len(fails) - 8} more: python3 pipeline/qa/fix_quotes.py content/{v.name}')
        if not fails: add('PASS', f'FIX-QUOTES: {n} changed sentence(s) since the reviewed script, each with a quoted source line found in research/sources' if n else 'FIX-QUOTES: ' + notes[0])
    except Exception as e: add('WARN', f'FIX-QUOTES: could not run ({type(e).__name__}: {str(e)[:80]})')


def newest_pack(v):
    """-> the newest pictures pack folder of THIS video (WORK/pictures_*/frame_fill.txt whose first line is 'video: <name>'), or None."""
    sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent)); import packs
    f = packs.newest(WORK_DIR, 'frame_fill.txt', v, lambda f: f.read_text().split('\n', 1)[0] == f'video: {v.name}')
    return f.parent if f else None


def check_media_listed(v, add):
    """MEDIA-LISTED (21 Dec 2026): every file the pages and drawing code load is in visuals/media_manifest.json (pipeline/qa/media_listed.py); videos without a manifest are not judged."""
    if not (v / 'visuals/media_manifest.json').exists(): return
    try:
        sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent)); import media_listed
        fails, info = media_listed.run(v)
    except Exception as e: return add('FAIL', f'MEDIA-LISTED: could not run ({type(e).__name__}: {str(e)[:140]})')
    for m in fails[:5]: add('FAIL', f'MEDIA-LISTED: {m}'[:230])
    if len(fails) > 5: add('FAIL', f'MEDIA-LISTED: and {len(fails) - 5} more: python3 pipeline/qa/media_listed.py content/{v.name}')
    if not fails: add('PASS', info)


def check_pace_overlap(v, add):
    """PACE and OVERLAP in the render gate (20 Dec 2026, Albert: the checks must block; PILOT_LESSONS 110, 98), for videos from R17_FROM only.
    PACE: the newest pictures pack of this video carries a 'PACE FAIL' / 'PACE PASS' header line in map.md (pictures_pack.py; the stricter count of pace_check.py): a FAIL blocks, and so does
    no pack or a pack with no PACE line. OVERLAP: pipeline/qa/overlay_overlap.py on visuals/spec.py: any FAIL blocks."""
    if not r17_video(v): return
    pack = newest_pack(v)
    if not pack: add('FAIL', 'PACE: no pictures pack of this video yet, so its pace was never measured (python3 pipeline/qa/pictures_pack.py content/<folder> WORK/pictures_<round>)')
    else:
        m = (pack / 'map.md'); line = next((l for l in m.read_text().splitlines()[:8] if re.match(r'PACE (FAIL|PASS|NOT RUN)', l)), None) if m.exists() else None
        if not line: add('FAIL', f'PACE: {pack.name}/map.md has no PACE line (the pack did not measure its pace)')
        elif line.startswith('PACE NOT RUN'): add('FAIL', f'PACE: not run in {pack.name} (heavy lock or disk floor): run pictures_pack.py again')
        elif line.startswith('PACE FAIL'): add('FAIL', f'PACE ({pack.name}): {line[:200]}')
        else: add('PASS', f'PACE ({pack.name}): {line[:160]}')
    here = pathlib.Path(__file__).resolve().parent
    if (here / 'overlay_overlap.py').exists() and (v / 'visuals/spec.py').exists() and not scene_video(v):
        try:
            sys.path.insert(0, str(here)); import overlay_overlap
            bad = [r for r in overlay_overlap.check(v) if r[0] == 'FAIL']
            for _, w, msg in bad[:6]: add('FAIL', f'OVERLAP {w}: {msg}'[:230])
            if len(bad) > 6: add('FAIL', f'OVERLAP: and {len(bad) - 6} more: python3 pipeline/qa/overlay_overlap.py content/{v.name}')
            if not bad: add('PASS', 'OVERLAP: no stamp overlaps another box, the source line, the Analyst or an edge')
        except Exception as e: add('WARN', f'OVERLAP: could not run overlay_overlap.py ({type(e).__name__}: {str(e)[:80]})')


def check_scene_events(v, add):
    """SCENE-EVENTS on a scene film (scene_events.run_scene, 30 Dec 2026). Not measurable until every picture says what it shows; only Albert's yes on a box naming
    SCENE-UNMEASURED, no older than the picture plan, drops that. A wrong picture it does measure is never dropped."""
    import scene_events
    try: missing, total, fails, info = scene_events.run_scene(v)
    except Exception as e: missing, total, fails, info = None, 0, [], f'{type(e).__name__}: {str(e)[:80]}'
    for f in fails[:6]: add('FAIL', f'SCENE-EVENTS: {f}'[:300])
    if len(fails) > 6: add('FAIL', f'SCENE-EVENTS: and {len(fails) - 6} more: python3 pipeline/qa/scene_events.py content/{v.name}')
    if missing == 0:
        if not fails: add('PASS', info)
        return
    import his_word
    word = his_word.box_yes(v, 'SCENE-UNMEASURED')
    what = f'{missing} of {total} pictures of visuals/SCENES.yaml have no "event" field' if missing else f'the scene file could not be judged ({info})'
    if word: add('WARN', f'NOTE SCENE-UNMEASURED: event pictures not measured ({what}); dropped for this film by {his_word.quote(word)}'); return
    add('FAIL', f'SCENE-UNMEASURED: {SCENE_EVENTS_UNMEASURED}: {what}. Write "event: none" or "event: {{name, words}}" on each (pipeline/qa/scene_events.py), '
                'or add the box "**Albert** drops SCENE-UNMEASURED for this film" and record his word on it')


def check_frame_variety(v, add):
    """FRAME / VARIETY (R17; PILOT_LESSONS 109 and 110; 20 Dec 2026), wired like DOCPAGE: only for a video built with the panel system (visuals/panels.py), so older videos are untouched.
    VARIETY (pipeline/qa/variety_check.py) reads visuals/spec.py: a FAIL blocks. FRAME reads the newest pictures pack of THIS video (WORK/pictures_*/frame_fill.txt, written by
    pictures_pack.py, first line 'video: <name>'): a FAIL blocks; no pack yet is a note, not a FAIL."""
    scene = scene_video(v)
    if not ((v / 'visuals/spec.py').exists() or scene) or not (r17_video(v) or (v / 'visuals/panels.py').exists()): return
    here = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(here))
    import scene_plan
    if (here / 'variety_check.py').exists():
        try:
            import variety_check
            fails, lines = variety_check.run(v)
            for l in lines:
                if l.startswith('FAIL'): add('FAIL', l.replace('FAIL ', '', 1)[:220])
            if not fails: add('PASS', 'VARIETY: no layout over twice in a row, none over a quarter of the video' if not (scene and scene_plan.filmed(v)) else 'VARIETY: scene video: no layout limit; movement gentle (R18c)')
        except Exception as e: add('FAIL' if scene else 'WARN', f'VARIETY: could not run variety_check.py ({type(e).__name__}: {str(e)[:80]})')
    if scene and scene_plan.filmed(v):      # the scene versions read the built page and the scene file (scene_drawn.py)
        try:
            import scene_drawn
            for label, fails, warns, info in scene_drawn.run(v):
                for f in fails[:6]: add('FAIL', f[:230])
                if len(fails) > 6: add('FAIL', f'{label}: and {len(fails) - 6} more: python3 pipeline/qa/scene_drawn.py content/{v.name}')
                if warns: add('WARN', f'{len(warns)} finding(s), first: {warns[0][:180]}')
                if not fails: add('PASS', info[:200])
        except Exception as e: add('FAIL', f'CHART-COMPLETE: scene_drawn.py could not run ({type(e).__name__}: {str(e)[:100]})')
        check_scene_events(v, add)
    elif scene:      # the checks below read spec.py and charts.py, which this film is not built from
        add('FAIL', f'SCENE-UNMEASURED: {UNMEASURED} read spec.py, not visuals/SCENES.yaml, so nothing was measured. To measure: film from the scene file (visuals/spec.py BUILDER that reads SCENES.yaml); only Albert may drop them')
    for mod, label, ok_msg in (('chart_complete', 'CHART-COMPLETE', 'every bar and label of every chart is fully drawn and on screen 0.3 s before the scene cuts'),
                               ('card_overlap', 'CARD-OVERLAP', 'no text line prints over another or runs past its card (charts and panels)')):      # PILOT_LESSONS 130 (pictures review r13)
        if (here / f'{mod}.py').exists() and (v / 'visuals/charts.py').exists() and not scene:
            try:
                m = __import__(mod)
                fails, lines = m.run(v, quiet=True)
                for l in lines:
                    if l.startswith('FAIL'): add('FAIL', l.replace('FAIL ', '', 1)[:230])
                if not fails: add('PASS', f'{label}: {ok_msg}')
            except Exception as e: add('WARN', f'{label}: could not run {mod}.py ({type(e).__name__}: {str(e)[:80]})')
    if (here / 'card_sources.py').exists() and (v / 'claims.yaml').exists():      # PILOT_LESSONS 105 and 102
        try:
            import card_sources
            fails, lines = card_sources.run(v, quiet=True)
            for l in lines:
                if l.startswith('FAIL'): add('FAIL', l.replace('FAIL ', '', 1)[:230])
            if not fails: add('PASS', 'CARD-SOURCES: every figure on a card or chart has a claims row and its source line names that row\'s document; no digit in a picture id')
        except Exception as e: add('FAIL' if scene else 'WARN', f'CARD-SOURCES: could not run card_sources.py ({type(e).__name__}: {str(e)[:80]})')
    if not scene and (here / 'scene_events.py').exists() and (r17_video(v) or (v / 'visuals/scenes.py').exists()):      # PILOT_LESSONS 111
        try:
            import scene_events
            fails, lines = scene_events.run(v, quiet=True)
            for l in lines:
                if l.startswith('FAIL'): add('FAIL', l.replace('FAIL ', '', 1)[:230])
            if not fails: add('PASS', 'SCENE-EVENTS: every event scene sits only where the spoken words name that event')
        except Exception as e: add('WARN', f'SCENE-EVENTS: could not run scene_events.py ({type(e).__name__}: {str(e)[:80]})')
    if (here / 'frame_fill.py').exists():
        pk = newest_pack(v); mine = pk / 'frame_fill.txt' if pk else None
        note = advisory(v, 'FRAME'); none = 'no pictures pack with a frame_fill.txt for this video yet (python3 pipeline/qa/pictures_pack.py content/<folder> WORK/pictures_<round>)'
        if not mine:
            if note: add_note(add, 'FRAME', None, none)
            else: add('FAIL' if r17_video(v) else 'WARN', f'FRAME: {none}')
            return
        rows = mine.read_text().splitlines()[1:]; bad = [r for r in rows if r.startswith('FAIL FRAME-FILL ')]
        if note:
            if bad: add_note(add, 'FRAME', len(bad), f'{bad[0].replace("FAIL FRAME-FILL ", "", 1)[:120]} ({mine.parent.name}/frame_fill.txt)')
            elif not any(r.startswith('FRAME-FILL: ') for r in rows): add_note(add, 'FRAME', None, f'{mine.parent.name}/frame_fill.txt holds no measurement')
            else: add('PASS', f'FRAME: no still over 45% bare or with a card over 40% empty ({mine.parent.name})')
            return
        for r in bad[:6]: add('FAIL', 'FRAME ' + r.replace('FAIL FRAME-FILL ', '', 1)[:200])
        if len(bad) > 6: add('FAIL', f'FRAME: and {len(bad) - 6} more stills over the limit: {mine.parent.name}/frame_fill.txt')
        if not bad: add('PASS', f'FRAME: no still over 45% bare or with a card over 40% empty ({mine.parent.name})')

def check_plan_holds(v, add):
    """HOLDS (PILOT_LESSONS 71, P20; 16 Dec 2026): a picture held into a chapter break, estimated from the plan and the voice timings
    before any filming (pipeline/qa/plan_holds.py): FAIL at 4.5 s+ into a break, WARN at 3.5 s+; WARN at 8 s+ anywhere else."""
    import plan_holds
    try: hs, note = plan_holds.from_folder(v)
    except Exception as e:
        if not scene_video(v): raise
        add('FAIL', f'HOLDS: visuals/SCENES.yaml cannot be read, so no hold was measured ({type(e).__name__})'); return
    if note: add('WARN', 'HOLDS: ' + note); return
    bad = [(l, m) for l, m in plan_holds.lines(hs) if l in ('FAIL', 'WARN')]
    for l, m in bad: add(l, m)
    if not bad: add('PASS', f'HOLDS: no picture in the plan holds 3.5 s+ into a chapter break or 8 s+ anywhere ({sum(h["level"] == "LOW" for h in hs)} LOW 5-8 s inside chapters: python3 pipeline/qa/plan_holds.py lists them)')


def answered_forms(v, forms, sha):
    """17 Dec 2026: a FORM? line of the close listen that a person re-heard is answered in audits/<date>_listen_close_answers.yaml (the one-line-per-value records form of
    ops/asks.yaml): `- t0: "7:23.2"`, `  heard: "<what the re-listen heard>"`, `  reason: "<why it is right>"` (10+ characters), optional `  sha: "<the 16 characters of the
    body timings stamp>"` (when present it must be the current one, so an answer never outlives a re-voice). -> (times answered, FORM? lines still open)."""
    files = sorted((v / 'audits').glob('*_listen_close_answers.yaml')) if (v / 'audits').is_dir() else []
    ok = set()
    if files:
        sys.path.insert(0, str(REPO / 'scripts')); import engine
        for a in engine.load_records(files[-1]):
            if a.get('t0') and len(a.get('heard', '').strip()) >= 3 and len(a.get('reason', '').strip()) >= 10 and a.get('sha', sha) == sha: ok.add(a['t0'].strip())
    done, left = [], []
    for l in forms:
        m = re.match(r'- (\d+:\d\d\.\d)', l)
        if m and m.group(1) in ok: done.append(m.group(1))
        else: left.append(l)
    return done, left


def check_listen_body(v, add):
    """LISTEN-BODY (17 Dec 2026; PILOT_LESSONS 79): the 16 Dec body listen-back was left in /tmp, so nobody could see that "CUDA" heard as
    "cootie" had been flagged. A render counts only with both reports saved in audits/ and stamped (by content) with the body timings it plays."""
    import listen_check
    bs = v / 'voice/body_sentences.json'
    if not bs.exists(): add('WARN', 'LISTEN-BODY: no voice/body_sentences.json yet'); return
    pj = v / 'voice/pronounce.json'
    try: splitter = json.load(open(pj)).get('splitter', 'v2') if pj.exists() else 'v2'
    except ValueError: splitter = 'v2'
    if splitter == 'v1': add('PASS', 'LISTEN-BODY: splitter v1 (a video voiced before 14 Dec 2026): its listen-back stays as filed (the rule applies from video 2 on)'); return
    want = listen_check.sha16(bs); rows = json.load(open(bs))
    need = [('full', '_listen_body.md', f'python3 pipeline/qa/listen_check.py content/{v.name}/voice/body.wav content/{v.name}/voice/body_sentences.json content/{v.name}/audits/<date>_listen_body.md')]
    if listen_check.close_targets(rows):
        need.append(('close', '_listen_close.md', f'python3 pipeline/qa/listen_check.py content/{v.name}/voice/body.wav content/{v.name}/voice/body_sentences.json content/{v.name}/audits/<date>_listen_close.md --close'))
    for mode, suffix, cmd in need:
        reps = sorted((v / 'audits').glob('*' + suffix)) if (v / 'audits').exists() else []
        st = [(f, listen_check.read_stamp(f.read_text())) for f in reps]
        cur = [f for f, x in st if x and x['sha'] == want and x['mode'] == mode]
        if not cur:
            why = 'none is saved in audits/' if not reps else f'{reps[-1].name} was run on other timings (or carries no stamp)'
            add('FAIL', f'LISTEN-BODY: the {mode} listen-back of this body is not saved ({why}); a report left in /tmp counts for nothing: {cmd}')
            continue
        f = cur[-1]
        forms = [l for l in f.read_text().splitlines() if l.startswith('- ') and 'FORM?' in l] if mode == 'close' else []
        done, forms = answered_forms(v, forms, want)
        if forms: add('WARN', f'LISTEN-BODY: {f.name}: {len(forms)} date / name sentence(s) not heard in their spoken form; re-pick or re-voice, or answer each by ear in audits/<date>_listen_close_answers.yaml (t0, heard, reason): ' + '; '.join(x[2:80] for x in forms[:4]))
        else: add('PASS', f'LISTEN-BODY: {f.name} is saved and stamped with the current body timings' + (f'; {len(done)} FORM? line(s) answered by ear in audits/ ({", ".join(done)})' if done else ''))


def check_scraps(v, add):
    """SCRAPS (V18; 29 Dec 2026, INBOX i617, i628, i629): a scrap of voice reached Albert in a film whose listen-back had passed. A render needs a saved scrap report that
    says PASS and is of the voice timings the film plays. FAIL for videos dated 2026-12-30 or later, WARN before."""
    voice = {n: v / 'voice' / f for n, f in (('film', 'sentences.json'), ('opening', 'hook_sentences.json'), ('body', 'body_sentences.json'))}
    have = {n: f for n, f in voice.items() if f.exists()}
    if not have: return
    lvl = 'FAIL' if v.name[:10] >= '2026-12-30' else 'WARN'
    def rows(n):
        try: return [(r.get('text'), r.get('dur'), r.get('p')) for r in json.loads(have[n].read_text())]
        except (KeyError, ValueError, AttributeError, TypeError): return []
    # the opening is where he heard them: a report of the body alone is not a report of the film (review F4), and neither is one of an older joined file
    film = rows('film'); parts = rows('opening') + rows('body')
    whole = bool(film) and film[0][2] in (0, None) and (not (rows('opening') and rows('body')) or [r[:2] for r in film] == [r[:2] for r in parts])
    need = ['film'] if whole else ['opening', 'body']
    reps = [(f.name, f.read_text(errors='ignore')) for f in sorted((v / 'audits').glob('*scrap_check*.md'))] if (v / 'audits').exists() else []
    good, bad, none = [], [], []
    for n in need:
        sha = hashlib.sha256(have[n].read_bytes()).hexdigest()[:16] if n in have else None
        cur = [(r, t) for r, t in reps if sha and f'Sentences sha: {sha}' in t]
        (none if not cur else good if re.search(r'^SCRAP CHECK: PASS', cur[-1][1], re.M) else bad).append(cur[-1][0] if cur else n)
    if not bad and not none: add('PASS', f'SCRAPS: {", ".join(good)}: the voice of the whole film as it is timed now, with no scrap or cut word (V18)'); return
    why = f'{", ".join(bad)} found scraps or cut words' if bad else f'no report of the {" and the ".join(none)} as it is timed now ({len(reps)} report(s) in audits/)'
    add(lvl, f'SCRAPS: {why}: python3 pipeline/voice/scrap_check.py NARRATION.wav content/{v.name}/voice/sentences.json --out content/{v.name}/audits/<date>_scrap_check.md (V18)')


def check_monotony(v, add):
    """MONOTONY (Albert, 22 Dec 2026 22:49 ET: "The tonality is too monotonous"): after the listen-back the body is measured again and its
    saved report checked. Not measured = FAIL; flat = WARN (a report, not a pass line). All judging: pipeline/qa/monotony_gate.py check_saved."""
    import monotony_gate
    add(*monotony_gate.check_saved(v))


def check_timings(v, add):
    lines, f = load_lines(v), v / 'voice/sentences.json'
    if lines is None or not f.exists(): add('WARN', 'TIMINGS: no voice/sentences.json yet (gate 8)'); return
    sen = json.load(open(f))
    if len(sen) != len(lines) or any(norm(a['text']) != norm(b['text']) for a, b in zip(sen, lines)):
        add('FAIL', f'TIMINGS: voice/sentences.json ({len(sen)}) no longer matches voice/lines.json ({len(lines)}): the voice is older than the lines')
    else: add('PASS', f'TIMINGS: voice/sentences.json matches the lines ({len(sen)} sentences)')

def check_hook_numbers(v, raw, add):
    """NUMBERS for the hook page (process audit row 6): every number the hook page draws (text between tags, slam('...') and
    src('...') words) is also in the script, its Sources or the ledger. The body's check reads spec.py only."""
    f = v / 'visuals/hook_page.py'
    if not f.exists(): return
    t = re.sub(r'<style>.*?</style>', '', f.read_text(), flags=re.S)
    shown = re.findall(r'<(?:div|span|b|i|p|svg|text|tspan|h\d|em|strong|small|li|td|th|a|label)\b[^<>]*>([^<>]*\d[^<>]*)<', re.sub(r'\$\{[^{}]*\}', '', t)) + re.findall(r"\b(?:slam|src)\(\s*(?:'([^']*)'|\"([^\"]*)\")", t)
    shown = [x if isinstance(x, str) else ' '.join(x) for x in shown]
    ledger = (v / 'claims.yaml').read_text() if (v / 'claims.yaml').exists() else ''
    nums = lambda text: {float(m.group(0).replace(',', '')) for m in re.finditer(r'\d[\d,]*(?:\.\d+)?', text) if m.group(0).replace(',', '').replace('.', '').isdigit()}
    have = nums(raw) | nums(ledger); missing = {}
    for text in shown:
        for m in NUM.finditer(text):
            core = re.sub(r'[^\d.]', '', m.group(0)).strip('.')
            if len(core.replace('.', '')) < 2 and '.' not in core: continue
            try: val = float(core)
            except ValueError: continue
            if val not in have: missing.setdefault(core, text.strip())
    for core, text in sorted(missing.items()): add('FAIL', f'NUMBERS: {core} is drawn on screen in the hook page ("{text[:60]}") but is not in the script, its Sources or the ledger')
    if not missing: add('PASS', f'NUMBERS: every number the hook page draws is in the script, its Sources or the ledger ({len(shown)} text(s) read)')


def check_reviewed(v, add, stage):
    """REVIEWED-VERSION and LEDGER-CHANGED (process audit rows 4, 5): the newest fact review must say which script and which ledger it read
    ("Script sha:", "Claims sha:", stamped by the showrunner at LAUNCH: pipeline/qa/versions.py stamp), both must be the files now, and its
    verdict must be "Fact integrity: PASS". The ledger rows edited since the ledger the reviewer was given ("Claims blob:", or for an old
    review its "Revision:") are listed for the fact-checker to open again."""
    lvl = 'FAIL' if stage in ('voice', 'render', 'upload') else 'WARN'
    s = versions.review_status(v)
    how = 'python3 pipeline/qa/versions.py stamp content/<folder> BEFORE launching the reviewer; put its six lines ("Script sha:", "Claims sha:", "Revision:", "Claims blob:", "Spoken sha:", "Screen sha:") in the brief; the reviewer echoes them at the top of the saved review. Better: python3 scripts/review.py launch fact content/<folder> --draft N does it all and saves the tool outputs too'
    nm = s['file'].name if s['file'] else ''
    if s['state'] == 'none': add(lvl, f'REVIEWED-VERSION: no fact review in audits/ ({how})')
    elif s['state'] == 'unstamped': add(lvl, f'REVIEWED-VERSION: {nm} has no "Script sha:" line, so nobody can tell which script it read ({how})')
    elif s['state'] == 'stale': add(lvl, f"REVIEWED-VERSION: {nm} read script {s['stamp']}, but the script now is {s['now']}: the latest draft has no fact review (a fresh fact-checker, then a new review file)")
    elif s['state'] == 'noclaims': add(lvl, f'REVIEWED-VERSION: {nm} has no "Claims sha:" line, so nobody can tell which ledger it read ({how})')
    elif s['state'] == 'stalescreen': add('FAIL' if stage in ('render', 'upload') else 'WARN', f"SCREEN-CHANGED: {nm}: {s['note']}. A fresh fact review of the screen text is needed: python3 scripts/review.py launch fact content/<folder> --draft N")
    elif s['state'] == 'unchained': add(lvl, f"REVIEWED-VERSION: {nm}: {s['note']}")
    elif s['state'] == 'staleclaims': add(lvl, f"REVIEWED-VERSION: {nm} read claims.yaml {s['claims_stamp']}, but the ledger now is {s['claims_now']}: rows were edited after the review (the fact-checker opens them again, then a new review file)")
    elif s['verdict'] is None: add(lvl, f"REVIEWED-VERSION: {nm} carries no verdict: it must say \"Fact integrity: PASS\" or \"Fact integrity: FAIL\" ({s['verdict_note']})")
    elif s['verdict'] is False: add(lvl, f"REVIEWED-VERSION: {nm} read the current script and ledger but its verdict is not a pass ({s['verdict_note']}): fix, then a new review")
    else:
        saved, why = versions.tool_saved(v, 'fact', s['file'])
        if saved: add('PASS', f"REVIEWED-VERSION: {nm} read the script ({s['now']}) and ledger ({s['claims_now']}) as they are now and says PASS")
        else: add(lvl, f'REVIEWED-VERSION: {why}')
    if s['file'] is not None and s['state'] == 'current' and s.get('note'): add('WARN', f"SCREEN-NOTE: {nm}: {s['note']}")
    if s['file'] is not None and (s['blob'] or s['revision']):
        ids, note = versions.ledger_changed(v, s['revision'], s['blob'])
        base = f"the ledger the reviewer was given (blob {s['blob']})" if s['blob'] else f"revision {s['revision']} (an old review with no \"Claims blob:\" line: the commit at stamp time may already hold edits made before the review began)"
        if note: add('WARN', f"LEDGER-CHANGED: could not compare with {base}: {note}")
        elif ids: add('WARN', f"LEDGER-CHANGED: {len(ids)} claims row(s) have a different says/quote (or are new) since {base}: the fact-checker re-opens {', '.join(ids)}")
        else: add('PASS' if s['blob'] else 'WARN', f"LEDGER-CHANGED: no claims row changed its says/quote since {base}" + ('' if s['blob'] else '; compared with the old baseline (no Claims blob line), so edits before the stamp are not seen'))
        notes = [] if note else [i for i in versions.ledger_changed(v, s['revision'], s['blob'], ('fact', 'note'))[0] if i not in ids]      # INBOX i150
        if notes: add('WARN', f"LEDGER-NOTES: {len(notes)} more row(s) have a different fact/note since then: the fact-checker reads those fields again: {', '.join(notes)}")
    elif s['file'] is not None: add('WARN', f'LEDGER-CHANGED: {nm} has no "Claims blob:" or "Revision:" line, so changed ledger rows cannot be listed')


def _accepted_after(v, key, nm):
    """True when Albert's recorded yes on the rounds box decided THIS review kind (round_check 'decided': a kind at its limit when he said it; the cold review and the viewer
    test share one box), the kind is at or past the limit, and the yes is not older than the review file: a later day, or the same day with a time in the ledger row's source
    that is not before the file's commit. A script edited after his yes is not judged here (the fact review guards the new text)."""
    info = versions.round_check(v, versions.KEY_KIND[key])
    word = info.get('word')
    if not (info.get('ok') and info.get('accepted') and info.get('decided') and info['rounds'] >= info['limit'] and nm[:10] and word): return False
    if word[0] != nm[:10]: return word[0] > nm[:10]
    import his_word
    return his_word.not_before(v, datetime.date.fromisoformat(word[0]), word[1], his_word.changed_at(v, [f'audits/{nm}']), his_word.rounds_rows(v, versions.KEY_KIND[key]))


def check_cold_viewer(v, add, stage):
    """From the voice stage on (setup review, 14 Dec 2026; review 02 finding 7) the script also needs a CURRENT PASSING cold review (85+, fact integrity PASS;
    stays current while the spoken text is the one reviewed) and viewer test, not only the fact review: voice money is not spent on a script nobody scored."""
    for key, what, how in (('scorecard', 'cold review', 'python3 scripts/review.py launch cold content/<folder> --draft N'), ('value_review', 'viewer test', 'python3 scripts/review.py launch viewer content/<folder> --draft N')):
        r = versions.review_status(v, key); nm = r['file'].name if r['file'] else ''
        if r['state'] == 'none': add('FAIL', f'{key.upper()}: no {what} in audits/ ({how})')
        elif r['state'] not in ('current', 'current-spoken', 'current-accepted') and _accepted_after(v, key, nm):
            # 19 Dec 2026 (SpaceX 3y): Albert was asked "accept the script with these fixes in, or one more round?" and said "Accept". His yes on the
            # rounds box, dated on or after this review, accepts the fixed draft without another scored round. The fact review is NOT waived (check_reviewed).
            add('PASS', f"{key.upper()}: {nm} read an earlier draft, but Albert accepted the fixed draft past the round limit (his recorded word, on or after this review)")
        elif r['state'] not in ('current', 'current-spoken', 'current-accepted'): add('FAIL', f"{key.upper()}: {nm} is {r['state']} (it read script {r['stamp'] or 'unstamped'}; the script now is {r['now']}){': ' + r['note'] if r.get('note') else ''}: a {what} of the current version is needed ({how})")
        elif r['verdict'] is not True:
            # 19 Dec 2026 (SpaceX, viewer round 8): past the round limit, Albert's recorded yes on the rounds box accepts the work as it stands
            # (versions.round_check 'accepted', the same answer engine.gate_decision gives); before this, the voice guard refused what he accepted.
            if _accepted_after(v, key, nm):
                info = versions.round_check(v, versions.KEY_KIND[key])
                add('PASS', f"{key.upper()}: {nm} is not a pass ({r['verdict_note']}), but Albert accepted the work as it stands after {info['rounds']} rounds (his recorded word on the rounds box)")
            else: add('FAIL', f"{key.upper()}: {nm} is not a pass ({r['verdict_note']}): fix, then a new {what}")
        else:
            saved, why = versions.tool_saved(v, versions.KEY_KIND[key], r['file'])
            if saved: add('PASS', f"{key.upper()}: {nm} is a current pass ({r['verdict_note']})")
            else: add('FAIL', f'{key.upper()}: {why}')


PLACEHOLDER_REASON = set('not no later pending undecided tbd tba todo to do yet now decided confirmed sure unsure unknown none'.split())


def _reason_ok(text):
    """A [~] box needs a stated reason: n/a / not applicable, or the text after the LAST reason word (because, reason, waived, skipped, exception,
    accepted) that is more than negation / placeholder words ("not", "later", "pending", "undecided", "tbd", "todo": 15 Dec 2026, review #9; N16)."""
    if re.search(r'\b(tbd|todo|to do)\b', text, re.I): return False
    if re.search(r'n/a|not applicable', text, re.I): return True
    kw = [*re.finditer(r'\b(because|reason|waived|skipped|exception|accepted)\b', text, re.I)]
    if not kw: return False
    tail = re.findall(r"[\w']+", text[kw[-1].end():].lower())
    if tail and all(w in PLACEHOLDER_REASON for w in tail): return False                  # "waived: not yet", "because pending"
    if kw[-1].group(1).lower() == 'reason': return bool(re.search(r'\breason\b[:\s-]+(?:\w+\W+){2,}\w+', text, re.I))     # the bare word "reason" is a blank to fill in (N16)
    return True


def check_gate4(v, add):
    """Nothing is spent on voice before gate 4 closes (process audit row 8): section 4 of status.md (up to the next ## heading of any kind)
    must have boxes, and each is [x], or [~] with a stated reason (_reason_ok), or carries Albert's own word in the ONE written form
    `**Albert (D Mon YYYY):** "his words"` (engine.albert_word; the same test scripts/engine.py uses for a ticked approval: a pending note
    such as `Waiting for Albert to say "approved"` or `Albert's "yes" pending` is not it, nor is an "(asked <date>)" note). A [~] box that says
    Albert accepted / decided something needs the form too. A missing section 4, a missing status.md or a section with no boxes FAILs."""
    sys.path.insert(0, str(REPO / 'scripts'))
    import engine
    f = v / 'status.md'
    if not f.exists(): add('FAIL', 'GATE-4: no status.md, so the script cold review cannot be seen to be closed'); return
    sec, found, open_ = None, False, []
    for line in f.read_text().splitlines():
        if line.startswith('## '):                       # any heading ends the section (as engine.parse_status does)
            h = re.match(r'## (\d+)\.', line); sec = int(h.group(1)) if h else None; found = found or sec == 4; continue
        b = re.match(r'\s*- \[( |x|X|~)\] (.*)', line)
        if not (b and sec == 4): continue
        text = engine.ASKED.sub('', b.group(2)); mark = b.group(1)
        text = re.sub(r'\(any (exception|departure) written here\)', '', text, flags=re.I)     # the template's own wording is not a reason (F1)
        if mark in 'xX': continue
        if engine.albert_word(text, v.name): continue      # only a word that is in memory/APPROVALS.md counts (typed words do not)
        if mark == '~' and not re.search(r"\bAlbert\b[^.;]{0,40}\b(accepted|agreed|approved|decided|said|waived|confirmed|yes|ok)\b", text, re.I) and _reason_ok(text): continue
        open_.append(b.group(2)[:70])
    round_fail = check_rounds(v, add, ('cold', 'viewer', 'opening'))
    if not found: add('FAIL', 'GATE-4: status.md has no "## 4." section (the script cold review), so gate 4 cannot be seen to be closed')
    elif open_ == [] and not _boxes4(f): add('FAIL', 'GATE-4: section 4 of status.md has no boxes')
    elif open_: add('FAIL', f'GATE-4: {len(open_)} box(es) of status.md section 4 (script cold review) are not ticked, not [~] with a real reason, and carry no word of Albert in the one form {engine.ALBERT_FORM} (a pending note, an "(asked <date>)" note or his words in another form do not count): ' + ' | '.join(open_))
    elif not round_fail: add('PASS', 'GATE-4: every box of status.md section 4 is ticked, waived with a reason, or carries Albert\'s word in the form ' + engine.ALBERT_FORM)


ROUND_LABEL = {'cold': 'GATE-4', 'viewer': 'ROUNDS-VIEWER', 'pictures': 'ROUNDS-PICTURES', 'opening': 'ROUNDS-OPENING'}


def check_rounds(v, add, kinds):
    """"At most 3 rounds, then Albert decides" for every scored gate (setup review round 2, R2/R3/R25): ONE function (pipeline/qa/versions.py round_check) that
    scripts/review.py also uses. Rounds = the larger of the gate_log rows (rejected saves included) and the saved audit files, so renaming or deleting a file cannot
    lower the count; the limit comes only from engine.round_limit(); one recorded yes-word of Albert's on the gate's rounds box, dated on or after the latest scored
    round, allows exactly one more round. An agent-written [~] reason cannot waive it. -> True when a gate is over its limit."""
    failed = False
    for kind in kinds:
        info = versions.round_check(v, kind); lab = ROUND_LABEL[kind]
        if info['rounds'] <= info['limit']: continue
        if info['ok']: add('PASS', f"{lab}: {info['rounds']} scored {kind} rounds, past the limit of {info['limit']}: " + ("Albert accepted the work as it stands" if info.get('accepted') else "a no of his allowed them") + f" ({info['word'][0]}: \"{info['word'][1][:50]}\" on the rounds box)")
        else:
            failed = True
            add('FAIL', f"{lab}: ALBERT'S DECISION IS MISSING. {info['rounds']} scored {kind} rounds are counted (gate_log rows, launched ones included, and saved audit files, the larger) and the rule is \"at most {info['limit']} rounds, then Albert decides\". No recorded word of his on the rounds box of status.md section {info['box'][0]} (\"{info['box'][1]}\") accepts the work as it stands or allows round {info['need']}. A word typed by hand, a word dated before the latest round and a [~] reason written by an agent count for nothing. Ask him: python3 scripts/approve.py ask content/{v.name} --box \"at most {info['limit']} rounds, then Albert decides\" --question \"<one question>\"; then record his answer: python3 scripts/approve.py record content/{v.name} --box \"at most {info['limit']} rounds, then Albert decides\" --words \"<his words>\" --source \"<where and when>\"")
    return failed


REFUSE_ALWAYS = ('LISTEN-BODY',)                       # a render of a body nobody listened to: no override
REFUSE_UNLESS_ALBERT = ('ROUNDS-', 'PICTURES-REVIEW', 'PREVIEW-SENT')   # a decision of his, or a pictures review, that is missing: filming goes on only for his own review, said in words


_MONTHS = 'Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec'
PREVIEW_LINE = re.compile(r'preview[^\n]{0,60}\bsent to Albert', re.I)
PREVIEW_DATE = re.compile(rf'\b\d{{1,2}} (?:{_MONTHS}) 20\d\d\b|\b20\d\d-\d\d-\d\d\b')


def preview_sent(v):
    """PREVIEW-SENT (20 Dec 2026, Albert's speed-up plan, PILOT_LESSONS 116; videos from R17_FROM): -> (ok, why). A FULL render needs a DATED line in the video's status.md recording that the
    preview (scripts/preview.py: contact sheet of every scene still plus one 2-minute 720p sample) was sent to Albert: any line with a date and 'preview ... sent to Albert'. Not asked of other videos."""
    v = pathlib.Path(v)
    if not r17_video(v): return True, 'not a video from ' + R17_FROM
    f = v / 'status.md'
    if not f.exists(): return False, 'no status.md to hold the dated line'
    for line in f.read_text().splitlines():
        if PREVIEW_LINE.search(line) and PREVIEW_DATE.search(line) and 'not sent' not in line.lower(): return True, 'status.md: ' + line.strip()[:140]
    return False, ('no dated line in status.md saying the preview was sent to Albert. Make it: python3 scripts/preview.py content/' + v.name
                   + ', send him the contact sheet and the sample, then write the dated line it prints into status.md section 6')


def render_gate(folder, for_review='', draft=False):
    """The check render_video.py runs before it films the body (17 Dec 2026, audit of video 2: the 40-minute render was filmed with LISTEN-BODY, ROUNDS-PICTURES and
    PICTURES-REVIEW all failing, and v2 went to Albert that way). -> (refused, text lines, dated line for the showrunner or '').
    LISTEN-BODY FAIL: refused always. ROUNDS-* / PICTURES-REVIEW FAIL: refused unless `for_review` (a reason of 15+ characters) is given, which also makes the dated line
    the showrunner writes into status.md section 6 (the video is then marked as sent for Albert's review with those checks open)."""
    import subprocess
    p = subprocess.run([sys.executable, str(pathlib.Path(__file__).resolve()), str(folder), '--stage', 'render', '--json'], capture_output=True, text=True, timeout=900)
    try: rows = json.loads(p.stdout)['lines']
    except (ValueError, KeyError): return True, [f'RENDER GATE: contract_check.py --stage render did not give its result ({(p.stdout + p.stderr)[-300:]}): not filming'], ''
    fails = [m for l, m in rows if l == 'FAIL']
    if not draft:       # a draft (720p, draft720 work folder, never delivered) needs no preview; a FULL render does
        ok, why = preview_sent(pathlib.Path(folder).resolve())
        if not ok: fails.append(f'PREVIEW-SENT: {why}')
    hard = [m for m in fails if m.startswith(REFUSE_ALWAYS)]
    soft = [m for m in fails if m.startswith(REFUSE_UNLESS_ALBERT)]
    out = [f'FAIL  {m[:300]}' for m in fails]
    flat = [m for m in fails if m.startswith('MONOTONY')]
    if flat: return True, out + [f'RENDER GATE: refused: {len(flat)} MONOTONY FAIL (above): measure the body and save the report in audits/ first.'], ''
    if hard: return True, out + [f'RENDER GATE: refused: {len(hard)} LISTEN-BODY FAIL (above). Save the body listen-back in audits/ first (listen_check.py, then --close); there is no override.'], ''
    why = (for_review or '').strip()
    if soft and len(why) < 15: return True, out + [f'RENDER GATE: refused: {len(soft)} decision / review FAIL (above). Get his word or the fresh review first; or film for HIS review only with --for-albert-review "<reason, 15+ characters>".'], ''
    if soft:
        sys.path.insert(0, str(REPO / 'scripts')); import clock
        line = f'(Dated line, {clock.day_text()} ET, showrunner: filmed for Albert\'s own review with open checks, not as a finished cut) {why}. Open when filmed: ' + '; '.join(m.split(':')[0] for m in soft) + '. Write this line into section 6 of status.md.'
        return False, out + ['RENDER GATE: filming allowed for his review only (--for-albert-review).', 'SHOWRUNNER: ' + line], line
    return False, out + ['RENDER GATE: contract_check --stage render has no LISTEN-BODY, ROUNDS or PICTURES-REVIEW FAIL.'], ''


def engine_form():
    sys.path.insert(0, str(REPO / 'scripts')); import engine
    return engine.ALBERT_FORM


def _box_texts4(f):
    sec, out = None, []
    for line in f.read_text().splitlines():
        if line.startswith('## '): h = re.match(r'## (\d+)\.', line); sec = int(h.group(1)) if h else None; continue
        b = re.match(r'\s*- \[( |x|X|~)\] (.*)', line)
        if b and sec == 4: out.append(b.group(2))
    return out


def _boxes4(f):
    sec, n = None, 0
    for line in f.read_text().splitlines():
        if line.startswith('## '): h = re.match(r'## (\d+)\.', line); sec = int(h.group(1)) if h else None; continue
        n += bool(sec == 4 and re.match(r'\s*- \[( |x|X|~)\] ', line))
    return n


def check_borders(v, add):
    """BORDER (19 Dec 2026, PILOT_LESSONS 29): no drawn frame (cream margin, ink line) shows at the screen's edge at a paragraph's start zoom (border_check.py)."""
    if scene_video(v): return      # said once in SCENE-UNMEASURED (check_frame_variety)
    if not (v / 'visuals/spec.py').exists() or not (v / 'visuals/backgrounds').is_dir(): return
    pj = v / 'voice/pronounce.json'
    try: splitter = json.load(open(pj)).get('splitter', 'v2') if pj.exists() else 'v2'
    except ValueError: splitter = 'v2'
    if splitter == 'v1': add('PASS', 'BORDER: splitter v1 (a video made before 14 Dec 2026, the approved pilot): not checked, the rule applies from video 2 on'); return
    try:
        sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent)); import border_check
        fails, notes, n = border_check.run(v)
    except Exception as e:
        add('WARN', f'BORDER: border_check.py could not run ({type(e).__name__}: {str(e)[:120]})'); return
    if not fails: add('PASS', f'BORDER: no drawn frame shows at the edge at any paragraph start zoom ({n} picture/camera combinations)'); return
    for f in fails[:12]:
        where = f"paragraph {f['para']} cover {f['bg']}" if f.get('cover') else f"paragraph {f['para']} {f['bg']} at zoom {f['zlow']}, hidden from z0 {f['need']}"
        add('FAIL', f"BORDER: {where}: {f['kind']} at the {f['edge']} edge")
    if len(fails) > 12: add('FAIL', f'BORDER: and {len(fails) - 12} more: python3 pipeline/qa/border_check.py content/{v.name}')


TEXT_EVIDENCE = [('QUOTE-GROUND', 'quote_ground'), ('XBRL-MATCH', 'xbrl_match'), ('EVIDENCE', 'evidence_check')]
def check_text_evidence(v, add):
    """Anti-hallucination text checks (PILOT_LESSONS 217-219, 21 Dec 2026): quotes word for word in their saved source, filing numbers equal to the saved XBRL,
    an evidence file with a matching sha behind every claim row. Strict videos: FAIL lines. Older videos: one WARN line a check. A check that cannot run is never a pass."""
    if not (v / 'claims.yaml').exists(): return
    sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
    for label, mod in TEXT_EVIDENCE:
        try: m = __import__(mod); res = m.check(v); strict = m.strict(v) if mod == 'quote_ground' else __import__('quote_ground').strict(v)
        except Exception as e:
            import quote_ground
            add('FAIL' if quote_ground.strict(v) else 'WARN', f'{label}: could not run {mod}.py ({type(e).__name__}: {str(e)[:80]})'); continue
        cmd = f'python3 pipeline/qa/{mod}.py content/{v.name}'
        fails = [t for s, t in res if s == 'FAIL']; warns = [t for s, t in res if s == 'WARN']
        for t in fails[:6]: add('FAIL', t[:230])
        if len(fails) > 6: add('FAIL', f'{label}: and {len(fails) - 6} more: {cmd}')
        warns.sort(key=lambda t: 'is not written in its own quote' in t)      # words first, numbers to read by eye after
        if warns: add('WARN', f'{label}{"" if strict else " (advisory for this video)"}: {len(warns)} finding(s), first: {warns[0].split(": ", 1)[-1][:120]} ({cmd})')
        for s, t in res:
            if s == 'PASS' and not warns: add('PASS', t[:230])


PICTURE_CHECKS = [('OCR-PICTURES', 'ocr_check'), ('PICTURE-NOTE', 'note_match'), ('LEGIBILITY', 'legibility')]
def check_picture_content(v, add):
    """MASTER_PLAN phase 3 (22 Dec 2026): no unasked lettering in an AI picture (ocr_check.py), each picture fits its note (note_match.py), on-screen words are
    big and slow enough for a phone (legibility.py, WARN only for now). Only videos whose AI pictures have notes (visuals/image_notes.yaml). Reads the caches and the pack's
    measurement; nothing is run here. OCR and note match FAIL for videos dated 2026-12-23 or later, else WARN. A check that cannot run is never a pass."""
    if not (v / 'visuals/image_notes.yaml').exists(): return
    sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
    import pic_common
    for label, mod in PICTURE_CHECKS:
        try: res = __import__(mod).check(v)
        except Exception as e: add(pic_common.bad(v, mod), f'{label}: could not run {mod}.py ({type(e).__name__}: {str(e)[:80]})'); continue
        fails = [t for s, t in res if s == 'FAIL']; warns = [t for s, t in res if s == 'WARN']
        for t in fails[:6]: add('FAIL', t[:330])
        if len(fails) > 6: add('FAIL', f'{label}: and {len(fails) - 6} more: python3 pipeline/qa/{mod}.py content/{pic_common.name_of(v)}')
        if warns: add('WARN', f'{label}: {len(warns)} finding(s), first: {warns[0].split(": ", 1)[-1][:200]} (python3 pipeline/qa/{mod}.py content/{pic_common.name_of(v)})')
        for s, t in res:
            if s == 'PASS': add('PASS', t[:230])


def main(folder, stage='render', as_json=False):
    v = pathlib.Path(folder).resolve(); out = []
    add = lambda lvl, msg: out.append((lvl, msg)) if (lvl, msg) not in out else None
    spoken, _, raw = read_script(v / 'script.md')
    if not spoken: add('FAIL', 'script.md has no spoken paragraphs ("[visual note] spoken words" lines)')
    else:
        check_claims(v, spoken, add, stage); check_text_evidence(v, add); check_claim_words(v, spoken, add); check_counterparty(v, add, stage); check_sources_rows(v, spoken, raw, add); check_first_claims(v, spoken, add, stage); check_value(v, add, stage); check_story(v, spoken, add); check_names(v, spoken, add); check_fix_quotes(v, add); check_r14(v, add)
        check_reviewed(v, add, stage)
        if stage in ('voice', 'render', 'upload'): check_lines(v, spoken, add); check_dates(v, add); check_gate4(v, add); check_cold_viewer(v, add, stage); check_sensitive_soon(v, add); check_hook_numbers(v, raw, add)
        if stage in ('render', 'upload'): check_pictures(v, spoken, raw, add); check_scene_film(v, add); check_note_screen(v, add); check_info(v, add); check_script_accepted(v, add); check_frame_variety(v, add); check_r18(v, add, stage); check_r19(v, add, stage); check_pace_overlap(v, add); check_media_listed(v, add); check_timings(v, add); check_listen_body(v, add); check_monotony(v, add); check_scraps(v, add); check_plan_holds(v, add); check_borders(v, add); check_picture_content(v, add); check_pictures_review(v, add); check_rounds(v, add, ('pictures',))
        if stage == 'upload': check_fresh(v, add)
    if stage == 'upload':        # on upload day a missing part is not "not yet": it is missing
        out = [('FAIL', m) if l == 'WARN' and m.startswith(('LINES: no ', 'PICTURES: no ', 'TIMINGS: no ')) else (l, m) for l, m in out]
    fails = sum(l == 'FAIL' for l, _ in out); warns = sum(l == 'WARN' and not m.startswith('   ') for l, m in out)
    if as_json: print(json.dumps(dict(folder=v.name, stage=stage, fails=fails, warns=warns, lines=out), indent=2))
    else:
        for lvl, msg in out: print(f'{lvl:4}  {msg}')
        print(f'\n{fails} FAIL, {warns} WARN  (stage: {stage})')
    return fails


def with_says(folder, says, new_rows, stage, as_json):
    """29 Dec 2026 (INBOX i079): the checks on a scratch copy whose ledger holds the scriptwriter's proposed says, so nobody edits claims.yaml to find out. -> the FAIL count."""
    import shutil, tempfile, yaml
    v = pathlib.Path(folder).resolve()
    with tempfile.TemporaryDirectory() as d:
        c = pathlib.Path(d) / v.name; c.mkdir()
        for f in v.iterdir():
            if f.name == 'research' and f.is_dir(): shutil.copytree(f, c / f.name)      # copied: quote_ground takes no saved file outside the video folder (about 3 MB)
            elif f.name != 'claims.yaml': (c / f.name).symlink_to(f)      # read only: contract_check writes nothing
        doc = yaml.safe_load((v / 'claims.yaml').read_text()) if (v / 'claims.yaml').exists() else {'scope': 'all'}
        rows = doc['claims'] = (doc.get('claims') or []) + [dict(r) for r in new_rows]; have = {str(r.get('id')) for r in rows}
        if set(says) - have: sys.exit(f'contract_check: --says names rows the ledger does not have: {", ".join(sorted(set(says) - have))}')
        for r in rows: r.update({'says': says[str(r.get('id'))], 'used_in': ['script' if says[str(r.get('id'))] else 'outline']} if str(r.get('id')) in says else {})
        (c / 'claims.yaml').write_text(yaml.safe_dump(doc, sort_keys=False, allow_unicode=True))
        print(f'(proposed says for {len(says)} row(s); claims.yaml is unchanged)', file=sys.stderr)
        return main(c, stage, as_json)


if __name__ == '__main__':
    import argparse
    ap = argparse.ArgumentParser(description='Contract checks between stages (see the top of this file).', epilog=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('folder'); ap.add_argument('--stage', choices=['script', 'voice', 'render', 'upload'], default='render'); ap.add_argument('--json', action='store_true'); ap.add_argument('--lines', default='', help='check THIS lines file instead of voice/lines.json (the file about to be voiced)')
    ap.add_argument('--says', default='', help='try a PROPOSED says file (says: {c01: [words], ...}, optional new_rows: [...]) on a scratch copy; claims.yaml is not touched')
    o = ap.parse_args()
    if o.lines:
        if not pathlib.Path(o.lines).is_file(): sys.exit(f'contract_check: --lines {o.lines} is not a file')
        LINES_FILE = o.lines
    if o.says:
        import yaml
        try: d = yaml.safe_load(pathlib.Path(o.says).read_text()); got = d['says'] if isinstance(d, dict) and 'says' in d else d; assert isinstance(got, dict) and all(isinstance(x, list) for x in got.values())
        except (OSError, yaml.YAMLError, AssertionError, UnicodeDecodeError) as e: sys.exit(f'contract_check: --says {o.says} is not a list of "cNN: [words]" ({type(e).__name__})')
        sys.exit(1 if with_says(o.folder, got, d.get('new_rows') or [], o.stage, o.json) else 0)
    if not (pathlib.Path(o.folder) / 'script.md').exists(): sys.exit(f'contract_check: no script.md in {o.folder}')
    sys.exit(1 if main(o.folder, o.stage, o.json) else 0)
