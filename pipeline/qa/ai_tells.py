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
