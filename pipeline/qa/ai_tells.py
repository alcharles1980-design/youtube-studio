"""Scan a script for AI-sounding writing. usage: python ai_tells.py script.md"""
import re, sys, statistics as st
PHRASES = [r"\bdelve", r"dive (into|deep)", r"game[- ]changer", r"in today'?s video", r"it'?s important to note", r"that said",
 r"\bultimately\b", r"let'?s (move on|take a look|dive|break)", r"here'?s (the thing|what most people miss|the kicker|the catch)",
 r"what most people miss", r"the real (trick|secret|engine|story)", r"\bpicture (this|a)\b", r"\bimagine\b", r"fast forward",
 r"in plain words", r"buckle up", r"\bunlock", r"\bnavigat", r"landscape", r"\btapestry", r"\btestament", r"\bcrucial\b",
 r"\bnot (just|only) .{0,40}\bbut\b", r"both can be true", r"not quite\.", r"so what (was|is)", r"\bthe answer\?", r"and that'?s (the|why)",
 r"\bin (their|his) words\b", r"one more thing", r"cuts both ways", r"when it hurt", r"keep that in mind", r"the big one",
 r"spoiler", r"you'?ve probably", r"\bwait\b", r"\bseamless", r"\bjourney\b", r"at the end of the day", r"\bin a nutshell"]
txt = open(sys.argv[1]).read().split("\n## Changes")[0].split("\n## Sources")[0]
lines = [re.sub(r"\[[^\]]*\]", "", l).strip() for l in txt.splitlines() if l.strip() and not l.startswith("#")]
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
STOP = {'buffett', 'berkshire', 'dollars', 'billion', 'million', 'percent', 'which', 'their', 'there', 'about', 'would',
        'could', 'every', 'other', 'years', 'where', 'after', 'before', 'first'}
for i in range(len(sents) - 2):
    w = [re.findall(r"[a-z']{5,}", s_.lower()) for s_ in sents[i:i+3]]
    rep = {x for x in (set(w[0]) & (set(w[1]) | set(w[2]))) - STOP if FREQ[x] < 5}
    if rep: print(f"  {sorted(rep)}: {sents[i][:60]}...")
