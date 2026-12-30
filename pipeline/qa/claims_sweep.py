#!/usr/bin/env python3
"""CLAIMS SWEEP: the work list the writer answers BEFORE the first review (30 Dec 2026; the Anthropic video took 11 fact and 7 cold rounds for faults of
few kinds, research/process/2026-12-30_anthropic_review_findings.md). Spoken sentence by spoken sentence, each flag with the text of its own ledger rows.

  python3 pipeline/qa/claims_sweep.py content/<folder> [--all]      --all prints every sentence with its rows, flagged or not

  PERIOD  the row's source names the months or year of its figure; the sentence says the figure with no time at all
  LABEL   one group word ("suppliers", "outside buyers", "subscribers") that no row of the sentence has in its quote
  COMPARE "first", "never", "largest", "blunter" ... that no row of the sentence has in its quote
  ABSENT  something is said not to be given, known or said: read every row of the same event
  CUT     a quotation stops before the end of the source's sentence
  CARDFIG a money figure on a card of the script that no row's quote, fact or dollar value holds, unit for unit, rounded as the card rounds (never "says")

Dropped as mostly noise when measured (research/process/2026-12-30_anthropic_review_findings.md): "only", "biggest", "founders", and "all/every/whole" beside
"about". claim_words.py's own lines are not repeated here (contract_check prints them).
The rules were tuned on the drafts they were measured on, so those figures flatter it.
Every flag is a WARN, a line to read and never a verdict: nothing here is sure enough to FAIL, and it closes no gate (exit 0). Exit 2, NOT READ: no script,
no spoken sentence (a spoken paragraph is "[picture note] words"), no ledger rows, or no row whose "says" is in the script. It cannot judge
meaning, order, fairness, story or ear: the reviews still do. The flags print only the script and the ledger, never an earlier review's findings."""
import pathlib, re, sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import yaml
import card_sweep, contract_check as cc
from safety_check import read_script, sentences

FIGURE = re.compile(r'\d|\b(?:half|quarter|third|fifth|tenth)\b', re.I)
MONTHS = 'January|February|March|April|May|June|July|August|September|October|November|December'
# the source's words that tie a figure to a stretch of time
PERIOD = re.compile(rf'\b(?:for|in|during) the (?:(?:first )?(?:three|six|nine|twelve) months|(?:fiscal )?(?:year|quarter))\b[^,.;]{{0,40}}|\b(?:three|six|nine) months ended [^,.;]{{0,30}}', re.I)
# a "quarter" is a time only as "that quarter": "a quarter of sales" is a share
WHEN = re.compile(rf'\b(?:19|20)\d\d\b|(?-i:\b(?:{MONTHS}|{MONTHS.upper()})\b)|\b(?:(?:this|that|the|next|last|same|latest|each|every) quarter|months?|years?|week|day|today|now|so far|then|at the time|latest)\b', re.I)
GROUP = r'(?:suppliers|partners|subscribers|customers|buyers|investors|shareholders|backers|critics|analysts|authors|rivals|lenders|contractors)'
# a group word that claims who these people are: counted, or marked as whose or which
# words a source may use for the same group
SAME = dict(investors=r'invest\w*|stockholders?|shareholders?', shareholders=r'shareholders?|stockholders?')
LABEL = re.compile(rf"\b(?:(?:two|three|four|five|six|seven|eight|nine|ten|outside|biggest|own|its|their|(?!(?:it|that|there|here|what|he|she|let|who)'s)[\w.&-]+'s)\s+(?:(?:of\s+)?[\w'’-]+\s+){{0,3}}?)({GROUP})(?:\s+and\s+({GROUP}))?\b", re.I)
# not "its first rocket" (a plain ordinal), nor a sentence's own "First" (a list)
COMPARE = re.compile(r"(?<!its )(?<!^)\b((?-i:first)(?! (?:three|six|nine|twelve|half|quarter|bills?|part|of all))|largest|most (?:ever|of any)|best|worst|never|record|more than ever|"
                     r"(?:blunt|sharp|harsh|soft|strong|weak|loud|bold|clear|warm|cool)er|no longer)\b", re.I)
ABSENT = re.compile(card_sweep.ABSENT.pattern + r"|\b(?:doesn't|does not|didn't|did not|don't) (?:say|name|give|deal|publish|disclose|mention)\w*|\b(?:isn't|aren't|is not|are not) (?:given|published|known|named)\b", re.I)
MONEY = re.compile(r'\$\s?(\d[\d,]*(?:\.\d+)?)(?:\s?(trillion|billion|million|thousand|tn|bn|[bm])\b)?', re.I)
WORDS = re.compile(r'(?<![\w.,$])(\d[\d,]*(?:\.\d+)?)(?:\s?(trillion|billion|million|thousand))?\s+dollars?\b', re.I)      # "26.0 billion dollars"
SCALE = dict(card_sweep.SCALE, b=1e9, thousand=1e3)
SHOW = 3      # rows printed under one sentence


def flat(t):
    return re.sub(r'\s+', ' ', str(t or '')).replace('’', "'").replace('“', '"').replace('”', '"')


def words(t):
    """the text as whole words between spaces; a full stop counts only inside a number."""
    return f" {' '.join(re.sub(r'[.](?![0-9])', ' ', cc.norm(str(t))).split())} "


def rows_for(sentence, rows):
    """the rows whose "says" are in the sentence, or hold it."""
    s = words(sentence)
    out = []
    for c in rows:
        for say in c.get('says') or []:
            n = words(say)
            if n.strip() and (n in s or (len(s) > 12 and s in n)): out.append(c); break      # a "says" may span two sentences
    return out


def cut_quote(sentence, mine):
    """-> the words of the source's sentence that the quotation leaves off, when six or more that turn it (to, but, because, unless ...)."""
    for m in cc.QUOTED.finditer(sentence):
        q = cc.qnorm(m.group(1) or m.group(2))
        if len(q.split()) < 3: continue
        for c in mine:
            for s in sentences(flat(c.get('quote'))):
                n = f' {cc.qnorm(s)} '; at = n.find(f' {q} ')
                rest = n[at + len(q) + 2:].strip() if at >= 0 else ''
                if len(rest.split()) >= 6 and re.match(r'(to|but|because|unless|if|although|except|only)\b', rest) and rest not in cc.qnorm(sentence): return rest      # "A," he said, "B": B is spoken
    return ''


def look(sentence, mine):
    """one spoken sentence and its rows -> [(kind, what to read)]."""
    out = []; s = flat(sentence)
    quotes = flat(' '.join(str(c.get('quote') or '') for c in mine))
    bare = cc.QUOTED.sub(' ', s)      # a speaker's own "first" or "all" is his, not our claim
    if FIGURE.search(bare) and not WHEN.search(s):
        for c in mine:
            m = PERIOD.search(flat(c.get('quote')))
            if m: out.append(('PERIOD', f'{c.get("id")} says "{m.group(0).strip()}", the sentence gives no time')); break
    held = flat(' '.join(f'{c.get("quote")} {c.get("source")}' for c in mine))
    for m in LABEL.finditer(bare if mine else ''):
        for word in filter(None, m.groups()):
            if not re.search(rf'\b(?:{SAME.get(word.lower(), word[:-1] + "(?:s|ship)?")})\b', held, re.I): out.append(('LABEL', f'"{word}" is in no quote of its rows'))
    for m in COMPARE.finditer(bare):
        if not re.search(rf'\b{re.escape(m.group(1))}\b', quotes, re.I): out.append(('COMPARE', f'"{m.group(1)}": no quote of its rows says it'))
    if ABSENT.search(bare): out.append(('ABSENT', f'"{ABSENT.search(bare).group(0)}": does any row of the same event give it?'))
    rest = cut_quote(s, mine)
    if rest: out.append(('CUT', f'the source goes on: "{rest[:140]}"'))
    return list(dict.fromkeys(out))


def money(text):
    """-> [(value, decimals, unit's size, the form as written)] of every figure that is money: "$17B", "26.0 billion dollars"."""
    out = []
    for m in [*MONEY.finditer(text), *WORDS.finditer(text)]:
        num = m.group(1).replace(',', ''); scale = SCALE[(m.group(2) or '').lower() or None]
        out.append((float(num) * scale, len(num.partition('.')[2]), scale, m.group(0).strip()))
    return out


def card_figures(note, rows):
    """the money figures of a picture note's cards (its CAPITALS) that no row proves -> [(figure, the card)]. Proof is money in a quote or a fact,
    or a value in dollars; "says" is our own words."""
    out = []
    held = [abs(float(c['value'])) for c in rows if isinstance(c.get('value'), (int, float)) and re.search(r'usd|dollar', str(c.get('unit')), re.I)]
    held += [x[0] for c in rows for k in ('quote', 'fact') for x in money(flat(c.get(k)))]
    for card in re.split(r'[;\[\]]', note):
        for val, places, scale, figure in money(card):
            before = card[:card.find(figure)]
            after = card[card.find(figure) + len(figure):]
            if val == 1 and (re.search(r'\b(EACH|EVERY|PER)\s*$', before) or re.match(r'\s*IN\s+\d', after)): continue      # "of each $1", "1 dollar in 4": a unit
            if sum(ch.isupper() for ch in before) <= sum(ch.islower() for ch in before): continue      # an instruction, not a card
            half = 0.5 * 10 ** -places * scale      # "$17B" holds 16.956; never looser than 3%
            if any(abs(val - x) <= max(card_sweep.SAME * val, min(half, 0.03 * val)) for x in held): continue
            out.append((figure, card.strip()[:100]))
    return out


def ledger(video):
    """-> the ledger's rows. ValueError when there is nothing to hold a sentence against."""
    try: d = yaml.safe_load((video / 'claims.yaml').read_text())
    except (OSError, ValueError, yaml.YAMLError) as e: raise ValueError(f'claims.yaml cannot be read ({type(e).__name__})')
    rows = d.get('claims') if isinstance(d, dict) else None
    rows = [c for c in rows if isinstance(c, dict)] if isinstance(rows, list) else []
    if not rows: raise ValueError('claims.yaml holds no rows under "claims:"')
    return rows


def unread(script):
    """the lines of the spoken sections that are not "[picture note] words", so nobody swept them."""
    n, inside = 0, False
    for line in script.splitlines():
        if line.startswith('## '): inside = not line[3:].strip().lower().startswith(('sources', 'changes', 'notes'))
        elif inside and line.strip() and not line.startswith(('#', '<!--', '---')) and not re.match(r'\[.*?\]\s*.+', line): n += 1
    return n


def sweep(video):
    """-> ([(paragraph number, section, sentence, flags, rows)], [card lines], what was read). ValueError when it cannot read the script or the ledger."""
    v = pathlib.Path(video)
    if not (v / 'script.md').is_file(): raise ValueError(f'no script.md in {v}')
    spoken, _, raw = read_script(v / 'script.md')
    if not spoken: raise ValueError('no spoken sentence in script.md (a spoken paragraph is "[picture note] words"; a table script is not read)')
    rows = ledger(v)
    lines = []; cards = []
    for n, (sec, note, par) in enumerate(spoken, 1):
        for s in sentences(par):
            mine = rows_for(s, rows)
            lines.append((n, sec, s, look(s, mine), mine))
        cards += [f'CARDFIG: p{n} "{fig}" on "{card}": no row holds it' for fig, card in card_figures(note, rows)]
    if not any(l[4] for l in lines): raise ValueError(f'no row\'s "says" is in any of the {len(lines)} spoken sentences: the ledger is not this script\'s')
    what = f'read {len(lines)} spoken sentence(s) and {len(rows)} ledger row(s), {sum(bool(l[4]) for l in lines)} sentence(s) with a row'
    if unread(raw): what += f'; NOT read: {unread(raw)} line(s) with no [picture note]'
    return lines, list(dict.fromkeys(cards)), what


def report(video, everything=False):
    lines, other, what = sweep(video)
    out = []; n = 0
    for par, sec, s, flags, mine in lines:
        if not flags and not everything: continue
        n += bool(flags)
        out.append(f'\np{par} [{sec}] {s}')
        out += [f'   WARN {k}: {t}' for k, t in flags]
        first = [c for c in mine if any(str(c.get('id')) in t for _, t in flags)]
        for c in (first + [c for c in mine if c not in first])[:SHOW]:
            out.append(f'   row {c.get("id")}: {flat(c.get("quote") or c.get("fact"))[:220]}')
        if not mine: out.append('   row: none')
    out += [''] + [f'WARN {l}' for l in other]
    out.append(f'CLAIMS-SWEEP: {n} of {len(lines)} spoken sentences and {len(other)} other line(s) to read. Answer each in the handoff: fixed, or why the row holds it.')
    out.append(f'CLAIMS-SWEEP: {what}.')
    return '\n'.join(out)


if __name__ == '__main__':
    a = [x for x in sys.argv[1:] if x != '--all']
    if len(a) != 1: print(__doc__); sys.exit(2)
    try: print(report(a[0], '--all' in sys.argv))
    except ValueError as e: print(f'CLAIMS-SWEEP: NOT READ: {e}'); sys.exit(2)
