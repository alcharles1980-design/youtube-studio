"""Scan a script for AI-sounding writing. usage: python ai_tells.py script.md  (spoken text only: the "[picture note] words" lines after the first ## heading)"""
import re, sys, statistics as st
PHRASES = [r"\bdelve", r"dive (into|deep)", r"game[- ]changer", r"in today'?s video", r"it'?s important to note", r"that said",
 r"\bultimately\b", r"let'?s (move on|take a look|dive|break)", r"here'?s (the thing|what most people miss|the kicker|the catch)",
 r"what most people miss", r"the real (trick|secret|engine|story)", r"\bpicture (this|a)\b", r"\bimagine\b", r"fast forward",
 r"in plain words", r"buckle up", r"\bunlock", r"\bnavigat", r"landscape", r"\btapestry", r"\btestament", r"\bcrucial\b",
 r"\bnot (just|only) .{0,40}\bbut\b", r"both can be true", r"not quite\.", r"so what (was|is)", r"\bthe answer\?", r"and that'?s (the|why)",
 r"\bin (their|his) words\b", r"one more thing", r"cuts both ways", r"when it hurt", r"keep that in mind", r"the big one",
 r"spoiler", r"you'?ve probably", r"\bwait\b", r"\bseamless", r"\bjourney\b", r"at the end of the day", r"\bin a nutshell"]
if len(sys.argv) < 2 or sys.argv[1] in ("-h", "--help"): sys.exit(__doc__)
txt = open(sys.argv[1]).read().split("\n## Changes")[0].split("\n## Sources")[0]
# Rhythm numbers count ONLY spoken text (setup review, 14 Dec 2026): from the first "## " section on, the lines of the form "[picture note] spoken
# words". The header note and anything before the first section is not spoken. A file with no such lines at all (a bare paragraph) is read whole.
_m = re.search(r"^## ", txt, re.M)
_body = txt[_m.start():] if _m else txt
_said = [l for l in _body.splitlines() if l.startswith("[")]
lines = [re.sub(r"\[[^\]]*\]", "", l).strip() for l in (_said or [x for x in txt.splitlines() if x.strip() and not x.startswith("#")]) if l.strip()]
spoken = " ".join(lines)
sents = [s for s in re.split(r"(?<=[.?!])\s+", spoken) if s]
L = [len(s.split()) for s in sents]
print(f"sentences {len(sents)}, words {sum(L)}, mean {st.mean(L):.1f}, sd {st.pstdev(L):.1f}, short(<=5) {sum(l<=5 for l in L)}, long(>=25) {sum(l>=25 for l in L)}")
print("questions:", sum(s.endswith('?') for s in sents))
print("\nPHRASE HITS")
for p in PHRASES:
    for m in re.finditer(p, spoken, re.I):
        a = spoken[max(0, m.start()-50):m.end()+50]
        print(f"  [{p}] ...{a}...")
# rule-of-three lists: "X, Y, and Z" / "X. Y. Z." triplets
print("\nTRIPLETS")
for m in re.finditer(r"\b[\w' ]{2,30}, [\w' ]{2,30},? and [\w' ]{2,30}[.,]", spoken):
    print("  ", m.group(0))
# runs of 3+ similar-length sentences
print("\nSAME-LENGTH RUNS (3+ sentences within ±2 words)")
for i in range(len(L)-2):
    if max(L[i:i+3]) - min(L[i:i+3]) <= 2 and min(L[i:i+3]) > 6:
        print("  ", " | ".join(sents[i:i+3])[:220])
# "Not X. Y." / fragment pattern
print("\nNOT-X-BUT-Y / FRAGMENT FLOURISHES")
for m in re.finditer(r"(Not [^.]{3,60}\. [A-Z][^.]{3,80}\.)", spoken): print("  ", m.group(1))

# R10: headline fragments (short "sentences" with no verb) and announcer cues
VERBS = re.compile(r"\b(is|are|was|were|be|been|being|am|has|have|had|do|does|did|can|could|will|would|should|may|might|must|"
  r"\w+'s|\w+n't|\w+'re|\w+'ll|\w+'ve|[a-z]{3,}ed|[a-z]{3,}ing|let|make|makes|made|take|takes|took|pay|pays|paid|say|says|said|get|gets|got|"
  r"go|goes|went|come|comes|came|run|runs|ran|buy|buys|bought|sell|sells|sold|find|finds|found|hold|holds|held|know|knew|think|thought|"
  r"start|starts|keep|keeps|kept|put|puts|need|needs|matter|matters|cost|costs|grow|grows|grew|fall|falls|fell|win|wins|won|lose|loses|lost|"
  r"call|calls|use|uses|work|works|owe|owes|tell|tells|told|see|sees|saw|give|gives|gave|want|wants|apply|applies|forgot|forget|arrive|arrives|"
  r"look|looks|seem|seems|mean|means|show|shows|turn|turns|leave|leaves|left|happen|happens|became|become|becomes)\b", re.I)
CUES = [r"^now the \w+ part\.$", r"^(first|second|third|fourth|fifth|finally), \w+\.$", r"^the \w+ of that \w+\?$", r"^why \w+\?$",
        r"^(two|three|four) things to \w+( now)?\.$"]
print("\nR10 FRAGMENTS (no verb, or announcer cue) - rewrite as natural speech unless it really is a sentence")
for s_ in sents:
    w = s_.split(); low = s_.lower().strip()
    if len(w) <= 7 and (not VERBS.search(s_) or any(re.match(c, low) for c in CUES)):
        print("  ", s_)

# F-list checks (channel/SCRIPT_FLAWS.md, 12 Dec 2026): filler, colon labels, repeated openers, nearby repeats
print("\nFILLER / LABELS (F2, F3)")
for p in [r"\bput simply\b", r"\bin other words\b", r"\bsimply put\b", r"\bat the end of the day\b", r"\bhere'?s the thing\b",
          r"\bhere'?s where it gets\b", r"\blet'?s (break|unpack)\b", r"\b(really|actually|exactly|effectively|simply|fairly|of course)\b", r"^(our view|the answer|the result|the catch|the twist|bottom line):"]:
    for s_ in sents:
        if re.search(p, s_, re.I): print(f"  [{p}] {s_[:160]}")
print("\nSAME OPENER TWICE RUNNING (F4)")
for a, b in zip(sents, sents[1:]):
    wa, wb = a.split()[0].strip(',').lower(), b.split()[0].strip(',').lower()
    if wa == wb and wa in {'and', 'so', 'but', 'then', 'now', 'this', 'that', 'it', 'they', 'he'}:
        print(f"  {a[:70]} | {b[:70]}")
print("\nUNUSUAL WORD REPEATED WITHIN 3 SENTENCES (F5; topic words used 5+ times are ignored; check by ear)")
from collections import Counter
FREQ = Counter(re.findall(r"[a-z']{5,}", spoken.lower()))
STOP = {'dollars', 'billion', 'million', 'percent', 'which', 'their', 'there', 'about', 'would',
        'could', 'every', 'other', 'years', 'where', 'after', 'before', 'first'}
for i in range(len(sents) - 2):
    w = [re.findall(r"[a-z']{5,}", s_.lower()) for s_ in sents[i:i+3]]
    rep = {x for x in (set(w[0]) & (set(w[1]) | set(w[2]))) - STOP if FREQ[x] < 5}
    if rep: print(f"  {sorted(rep)}: {sents[i][:60]}...")

# ---- Scorecard metrics (13 Dec 2026; ideas from a read-only review of six MIT writing-skill repos, our own code and lists;
#      see research/2026-12-13_writing-repos-review.md). Thresholds are editorial warnings, not proof of anything.
paras = [re.sub(r"\[[^\]]*\]", "", l).strip() for l in txt.splitlines() if l.strip().startswith('[')]
W = sum(L) or 1
per1k = lambda n: n * 1000 / W
cv = st.pstdev(L) / st.mean(L) if L else 0
print("\nRHYTHM (F14)")
print(f"  sentence-length variation (CV) {cv:.2f}  [flag < 0.35; human prose ~0.5-0.9]")
run = best = 1
for a, b in zip(L, L[1:]):
    run = run + 1 if abs(a - b) <= 3 else 1; best = max(best, run)
print(f"  longest flat run (neighbours within 3 words): {best}  [flag >= 5]")
print(f"  spoken sentences over 25 words: {sum(l > 25 for l in L)}  [ear rule: one breath; keep few]")
firsts = [s.split()[0].lower().strip('",') for s in sents if s.split()]
print(f"  distinct first words: {len(set(firsts)) / max(1, len(firsts)):.2f}  [flag < 0.6 when > 15 sentences]")
long_p = [(len(p.split()), p) for p in paras if len(p.split()) > 120]      # 28 Dec 2026: a paragraph of 169 words stopped the reviewer (INBOX i581)
print(f"  spoken paragraphs over 120 words: {len(long_p)}  [flag: split it, or give the listener a rest]")
for n_, p_ in long_p: print(f"    {n_} words: {p_[:80]}")
# 29 Dec 2026 (INBOX i082, i193, i202; PILOT_LESSONS 93): two lists to read by ear, per section, never a verdict
print("\nPERIOD SWITCH (the period changes between figures of one section: is each one named? PL93)")
PERIOD = [("a quarter", r"\b(quarter|three months)\b(?!\s+of\s+the\s+way)"), ("nine months", r"\b(nine months|first three quarters)\b"), ("a year", r"\b(full year|whole year|all of 20\d\d|in the year to)\b")]
sections = [[x for l in sec_.splitlines() if l.startswith("[") for x in re.split(r"(?<=[.?!])\s+", re.sub(r"\[[^\]]*\]", "", l).strip()) if x] for sec_ in re.split(r"(?m)^## ", _body)]
for ss in sections:
    was = None
    for x in ss:
        now = "nine months" if re.search(PERIOD[1][1], x, re.I) else next((n for n, r in PERIOD if re.search(r, x, re.I)), None)
        if now and was and now != was[0]: print(f"  {was[0]} -> {now}: {was[1][:70]} | {x[:90]}")
        if now: was = (now, x)
print("\nSAME FIGURE AGAIN WITHIN 6 SENTENCES (F29's wider form: say it once, or say why it returns)")
for ss in sections:
    seen = {}
    for n, x in enumerate(ss):
        for f in dict.fromkeys(re.findall(r"\$?\d[\d,]*(?:\.\d+)? (?:billion|million|trillion|thousand|percent|dollars)\b", x)):
            if f in seen and 0 < n - seen[f][0] <= 6: print(f"  {f}: {seen[f][1][:70]} | {x[:70]}")
            seen[f] = (n, x)
print("\nSELF-ANSWERED SHORT QUESTIONS (F15; allow 1 per video)")
qa = []   # a question answered by the narrator in the same paragraph (13 Dec: the 5-word limit missed long answers)
for p_ in paras:
    ss = [x for x in re.split(r"(?<=[.?!])\s+", p_) if x]
    qa += [(a, b) for a, b in zip(ss, ss[1:]) if a.endswith('?') and len(a.split()) <= 14 and not b.endswith('?')]
for a, b in qa: print(f"  {a} | {b[:70]}")
print("\nFAKE SUSPENSE / SENSATIONAL (F16; at most once, at the biggest reveal)")
FAKE = [r"here'?s (the thing|the kicker|the catch|where it gets)", r"\bthe (result|impact|answer|twist|catch)\?", r"you won'?t believe",
        r"\bshocking\b", r"\bmind-?blowing\b", r"little did (he|she|they|anyone)", r"everything changed", r"what happened next",
        r"let that sink in", r"make no mistake", r"the uncomfortable truth", r"\bthe truth is\b", r"\bbut here'?s\b", r"\bplot twist\b"]
for p in FAKE:
    for s_ in sents:
        if re.search(p, s_, re.I): print(f"  [{p}] {s_[:140]}")
print("\nMIC-DROP ENDINGS (F17; flag if >= 60% of paragraphs end on a sentence of 4 words or fewer)")
multi = [p for p in paras if len(re.split(r"(?<=[.?!])\s+", p)) > 1]
drops = [p for p in multi if len(re.split(r"(?<=[.?!])\s+", p)[-1].split()) <= 4]
print(f"  {len(drops)} of {len(multi)} multi-sentence paragraphs ({100 * len(drops) / max(1, len(multi)):.0f}%)")
print("\nPARTICIPIAL TAILS (F18; ', highlighting/underscoring...'; a few is fine, a habit is a tell)")
STOP_ING = {'including', 'during', 'according', 'something', 'nothing', 'everything', 'anything', 'morning', 'evening', 'building', 'king', 'thing', 'spring', 'bring', 'ring', 'string', 'willing', 'being'}
tails = [m.group(0) for m in re.finditer(r",\s+(?:\w+ly\s+)?(\w+ing)\b", spoken) if m.group(1).lower() not in STOP_ING]
print(f"  {len(tails)} ({per1k(len(tails)):.1f} per 1k words): {', '.join(tails[:8])}")
print("\nFALSE AGENCY / COPULA AVOIDANCE / CONTAINER NOUNS (F19)")
for p in [r"\bthe (market|markets|industry|data|chart|numbers|technology|process|decision|economy) (tells|told|rewards|demands|drives|decides|decided|wants|speaks|says)\b",
          r"\b(serves|stands) as\b", r"\bboasts\b", r"\bmarks a\b", r"\b(a|an|the) (sense|blend|web|sea|tapestry|fabric|flicker) of\b"]:
    for s_ in sents:
        if re.search(p, s_, re.I): print(f"  [{p[:40]}] {s_[:140]}")
print("\nVAGUE ATTRIBUTION / QUANTITY (F20; name the source, give the number)")
for p in [r"\b(experts|analysts|critics|economists|many people|some people) (say|said|believe|argue)", r"\bstudies (show|suggest|found)",
          r"\bresearch (shows|suggests)\b", r"\b(a number of|several|various|countless|numerous)\b"]:
    for s_ in sents:
        if re.search(p, s_, re.I): print(f"  [{p[:40]}] {s_[:140]}")
print("\nFORMULA CLOSERS / OUTLOOK CLICHES (F21)")
for p in [r"\blooking ahead\b", r"\bpoised to\b", r"\bthe future (looks|is) bright\b", r"\bonly time will tell\b", r"\bdespite (its|these|the) .{0,40}faces\b",
          r"\bin conclusion\b", r"\bat its core\b", r"\bin many ways\b", r"\bno [a-z]+\. no [a-z]+\. just\b", r"\bnot [a-z]+, not [a-z]+, (but|just)\b"]:
    for s_ in sents:
        if re.search(p, s_, re.I): print(f"  [{p[:40]}] {s_[:140]}")
print("\nREPEATED 4-WORD PHRASES (F22; said twice, check it's deliberate)")
toks = re.findall(r"[a-z']+", spoken.lower())
FUNC = {'the', 'a', 'an', 'of', 'to', 'and', 'in', 'on', 'at', 'it', 'that', 'is', 'was', 'for', 'by', 'with', 'as', 'he', 'his', 'they', 'their', 'its', 'be', 'had', 'have', 'from', 'this', 'what', 'you'}
from collections import Counter
grams = Counter(tuple(toks[i:i + 4]) for i in range(len(toks) - 3))
reps = [g for g, n in grams.items() if n >= 2 and sum(w not in FUNC for w in g) >= 2]
print('  ' + ('; '.join(' '.join(g) for g in reps[:15]) if reps else 'none'))
AIW = ['delve', 'leverage', 'leveraging', 'seamless', 'robust', 'tapestry', 'testament', 'multifaceted', 'pivotal', 'realm', 'intricate',
       'meticulous', 'underscore', 'underscores', 'showcase', 'navigate', 'landscape', 'paradigm', 'holistic', 'synergy', 'unwavering',
       'vibrant', 'crucial', 'notably', 'moreover', 'furthermore', 'additionally', 'embark', 'foster', 'garner', 'bolster', 'elevate',
       'nuanced', 'profound', 'transformative', 'unprecedented', 'groundbreaking', 'invaluable', 'commendable', 'enduring', 'beacon']
hits = [w for w in toks if w in AIW]
print(f"\nAI-WORD DENSITY (F23): {per1k(len(hits)):.1f} per 1k words  [flag > 3; human prose usually < 3]: {', '.join(sorted(set(hits)))}")

# --- 13 Dec 2026, from scorecard round 1 on the pilot ---------------------------------------------
print("\nCHANNEL-CONTEXT PHRASES (F25; true only once the channel has history: 'as always' in video 1 is false)")
for p in [r"\bas always\b", r"\bas (we|I) (said|saw|mentioned|covered) (before|last time|earlier in the series)\b",
          r"\b(in|from) (our|the) (last|previous) video\b", r"\bwelcome back\b", r"\bregular viewers\b"]:
    for s_ in sents:
        if re.search(p, s_, re.I): print(f"  [{p[:40]}] {s_[:140]}")
print("\nMONTH WITHOUT A YEAR (N10; 'since January', 'late February' go stale: add the year)")
MON = r"(January|February|March|April|May|June|July|August|September|October|November|December)"
for s_ in sents:
    for m in re.finditer(MON, s_):
        tail = s_[m.end():m.end() + 12]
        if not re.match(r"\s*(\d{1,2}(st|nd|rd|th)?,?\s*)?(of\s+)?\d{4}", tail) and not re.search(r"\d{4}\s*$", s_[:m.start()][-12:]):
            print(f"  {s_[:140]}")
            break
print("\nTIME RUNS BACKWARDS (M14; 'Then/Later/After that/Next ... in YEAR' earlier than a year already reached in this section)")
for sec in re.split(r"\n## ", spoken_md if 'spoken_md' in globals() else txt):
    seen = 0
    for s_ in re.split(r"(?<=[.?!])\s+", re.sub(r"\[.*?\]", "", sec)):
        ys = [int(y) for y in re.findall(r"\b(1[89]\d\d|20\d\d)\b", s_)]
        if ys and re.match(r"\s*(Then|Later|After that|Next|Soon after|By then)\b", s_) and min(ys) < seen:
            print(f"  (section already reached {seen}) {s_.strip()[:140]}")
        retro = re.search(r"\b(letter|wrote|writes|later|looking back|reckoned|recalled|called it|said)\b", s_, re.I)
        if ys and not retro and not re.search(r"\b(from|between|since)\s+(1[89]\d\d|20\d\d)\b", s_):
            seen = max(seen, max(ys))
# --- 14 Dec 2026, process audit row 3 (Albert on opening v1: "repeats the 2 dates") ---------------------------------
# F29: one fact said twice in one sentence. Looks only for two date expressions that name the SAME period and sit side by
# side in an appositive ("fiscal 2026, the year to January 2026"; "in 2025, the year to January 2026"; "5 March 2000, or
# March 5, 2000"). Two different periods in one sentence ("from 2016 to the year to January 2026") are left alone.
_M = r"(?:January|February|March|April|May|June|July|August|September|October|November|December)"
_MN = {m: i for i, m in enumerate("January February March April May June July August September October November December".split(), 1)}
_DEXPR = [
    ('fiscal', rf"\bfiscal(?: year)? (\d{{4}})\b"),
    ('yearto', rf"\b(?:the )?(?:year|twelve months|12 months) (?:to|ended|ending) (?:the )?(?:\d{{1,2}} )?({_M})(?: \d{{1,2}},?)? (\d{{4}})\b"),
    # setup review, 14 Dec 2026 (paraphrases the first F29 check missed): "which ended in January 2026", "the year that closed on 25 January 2026"
    ('endmo', rf"\b(?:ended|ending|closed|closing|finished|ends)\s+(?:on |in )?(?:the )?(?:\d{{1,2}} )?({_M})(?: \d{{1,2}},?)? (\d{{4}})\b"),
    ('full', rf"\b(?:(\d{{1,2}}) ({_M})|({_M}) (\d{{1,2}})),? (\d{{4}})\b"),
    ('year', r"\b(?:in |during )?((?:19|20)\d\d)\b"),
]
# what may sit between the two expressions of one period: a comma, "or", "that is", "which was", "which", "that", a bracket, a dash
_GAP = re.compile(r"^\s*(?:[,:(\u2013\u2014-]\s*)?(?:(?:or|and|that is|which (?:is|was|ran|ended)|which|that|known as|meaning|i\.e\.)\s*,?\s*)?(?:the\s+(?:year|period|twelve months)\s+(?:that|which)\s+)?(?:the\s+)?$", re.I)
# the same gap across a full stop: the first sentence ends on its date, the next begins with a connector ("In fiscal 2026. That is, the twelve months to January 2026")
_GAP2 = re.compile(r"^[\s.,;:!?]*(?:(?:in other words|that is|that is to say|meaning|or|so|which is|i\.e\.)\s*,?\s*)?(?:in |during |for |the )?(?:the\s+)?$", re.I)
def _dates(s_):
    out = []
    for kind, pat in _DEXPR:
        for m in re.finditer(pat, s_, re.I):
            if kind == 'fiscal': key = ('fy', int(m.group(1)))
            elif kind in ('yearto', 'endmo'): key = ('end', _MN[m.group(1).title()], int(m.group(2)))
            elif kind == 'full':
                d, mo = (m.group(1), m.group(2)) if m.group(1) else (m.group(4), m.group(3))
                key = ('day', int(d), _MN[mo.title()], int(m.group(5)))
            else: key = ('yr', int(m.group(1)))
            out.append((m.start(), m.end(), kind, key))
    # an expression inside another one (a plain year or a full date inside "the year to 25 January 2026") is not a separate date; of two identical spans keep one
    keep = []
    for i, x in enumerate(out):
        nested = any(j != i and o[0] <= x[0] and x[1] <= o[1] and ((o[0], o[1]) != (x[0], x[1]) or j < i) for j, o in enumerate(out))
        if not nested: keep.append(x)
    return sorted(keep)
def _same_period(a, b):
    ka, kb = a[3], b[3]; kinds = {a[2], b[2]}
    if 'endmo' in kinds:      # "ended in January 2026" names the end of SOME period: only a fiscal year's own number makes it the same fact (not a plain year, not a quarter)
        o = a if a[2] != 'endmo' else b; e = b if a[2] != 'endmo' else a
        return o[2] == 'fiscal' and o[3][1] == e[3][2]
    if 'yearto' in kinds and kinds & {'fiscal', 'year'} and kinds != {'yearto'}:
        yt = ka if a[2] == 'yearto' else kb; other = kb if a[2] == 'yearto' else ka; okind = b[2] if a[2] == 'yearto' else a[2]
        # a fiscal year is the SAME period only when its number is the year the period ends in (fiscal 2026 = the year to January 2026);
        # a plain year is that end year or the year before it ("in 2025, the year to January 2026"), never the year after ("; in 2027")
        return (okind == 'fiscal' and other[1] == yt[2]) or (okind == 'year' and other[1] in (yt[2], yt[2] - 1))
    if kinds == {'yearto'} or kinds == {'full'}: return ka == kb
    return False
def same_fact_twice(s_):
    hits = []
    ds = _dates(s_)
    for a, b in zip(ds, ds[1:]):
        if _GAP.match(s_[a[1]:b[0]]) and _same_period(a, b): hits.append((a, b))
    return hits
def same_fact_across(s1, s2):
    """The first sentence ends on a date expression and the next one opens with its second form ("The year to January 2026. Fiscal 2026 was huge.")."""
    da, db = _dates(s1), _dates(s2)
    if not da or not db: return None
    a, b = da[-1], db[0]
    if _GAP2.match(s1[a[1]:] + ' ' + s2[:b[0]]) and _same_period(a, b): return a, b
    return None
print("\nSAME FACT TWICE (F29; must be empty: two date expressions for one period side by side; say it once, put the other form on screen)")
for s_ in sents:
    for a, b in same_fact_twice(s_): print(f"  [F29] {s_[a[0]:b[1]]!r} in: {s_[:140]}")
for s1, s2 in zip(sents, sents[1:]):
    h = same_fact_across(s1, s2)
    if h: print(f"  [F29] {(s1[h[0][0]:] + ' ' + s2[:h[1][1]])!r} across two sentences: {s1[:70]} | {s2[:70]}")
# R16 (Albert, 19 Dec 2026): a money figure is followed by a plain sentence on what it means. No script can judge the meaning, so this lists the paragraphs that END on one.
_MONEY = re.compile(r"\$\s?\d|\b\d[\d,.]*\s*(?:(?:hundred|thousand|million|billion|trillion)\s+)?dollars?\b", re.I)
print("\nMONEY FIGURE IN THE LAST SENTENCE OF ITS PARAGRAPH (R16; a list to read: does that sentence say what the figure means?)")
for l in lines:
    last = [x for x in re.split(r"(?<=[.?!])\s+", l) if x][-1:]
    if last and _MONEY.search(last[0]): print("   … " + last[0][:160])
print("\nKNOWN-WRONG WORDING BROUGHT BACK (pipeline/qa/known_wrong.tsv; must be empty)")
import os
_kw = os.path.join(os.path.dirname(os.path.abspath(__file__)), "known_wrong.tsv")
for row in open(_kw):
    if row.startswith("#") or not row.strip(): continue
    pat, fid, why = (row.rstrip("\n").split("\t") + ["", ""])[:3]
    for s_ in sents:
        if re.search(pat, s_, re.I): print(f"  [{fid}] {why}: {s_[:120]}")
# the words the viewer READS (i164, 19 Dec 2026): the same list over the scene file and the picture plan's own text, printed in this list so every reader of it sees them
import ast, html, pathlib
_vis = pathlib.Path(sys.argv[1]).resolve().parent / "visuals"
# Every text of the scene file and of its graphics file counts as drawn, a key nobody has thought of too, except these (checked against the v5 film builder: a "note" IS drawn):
_NOT_DRAWN = set("""paragraph scene spoken t0 dur link_to_next file from_words seconds type arrives_on at_about_s place arrow_to_xy layout number_style real_subjects
    mode kind on ons view state claim claims colour colours col lat lon box rot bg key mask value max share w h x y size""".split())
def _drawn(x):
    if isinstance(x, dict): return [t for k, v in x.items() if k not in _NOT_DRAWN for t in _drawn(v)]
    if isinstance(x, list):
        # a document or a card may run one sentence over several lines: they are read joined as well
        run = [str(v["text"]) for v in x if isinstance(v, dict) and isinstance(v.get("text"), (str, int, float))]
        return [t for v in x for t in _drawn(v)] + ([" ".join(run)] if len(run) > 1 else [])
    return [] if x is None or isinstance(x, bool) else [" ".join(html.unescape(re.sub(r"</?[a-zA-Z][^>]*>", " ", str(x))).split())]
def _screen_words(f):
    if f.suffix == ".py":
        try: tree = ast.parse(f.read_text())
        except SyntaxError: return []
        return [n.value for n in ast.walk(tree) if isinstance(n, ast.Constant) and isinstance(n.value, str)]
    import yaml
    try: d = yaml.safe_load(f.read_text()) or {}
    except yaml.YAMLError as e: print(f"  [UNREAD] {f.name} cannot be read ({type(e).__name__}): its screen words were not checked"); return []
    if f.name == "graphics.yaml" and isinstance(d, dict): d = {k: v for k, v in d.items() if k not in ("points", "layout", "views")}      # where things stand, no words
    return _drawn(d)
for f in ([_vis / "SCENES.yaml", _vis / "v5/graphics.yaml"] if (_vis / "SCENES.yaml").exists() else [_vis / n for n in ("spec.py", "hook_page.py", "panels.py", "charts.py")]):
    for t in (_screen_words(f) if f.exists() else []):
        for row in open(_kw):
            if row.startswith("#") or not row.strip(): continue
            pat, fid, why = (row.rstrip("\n").split("\t") + ["", ""])[:3]
            if re.search(pat, t, re.I): print(f"  [{fid}] on screen, {f.name}: {why}: {t[:120]}")
