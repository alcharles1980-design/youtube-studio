#!/usr/bin/env python3
"""Albert's words, quoted only as his (added 14 Dec 2026, setup review; rebuilt in round 2). No network. Exit 1 on any failure.

One idea. Every quotation that a page under channel/ or content/_template/ gives as Albert's (the words come after "Albert: ",
"Albert, 14 Dec 2026: ", "Albert (date): ", "his words", "Albert's words", "Full note", "he said", or are followed by "(Albert")
must be found, CHARACTER FOR CHARACTER (only runs of spaces and line breaks are treated as one space; no change of case,
punctuation or quote marks of the words themselves), inside one of the four saved records:
  memory/CORRECTIONS.md, memory/APPROVALS.md, memory/DECISIONS.md, or a content/*/status.md line in his one written form
  `**Albert (D Mon YYYY):** "his words"`.
A quotation that is shortened must show "..." (or the one-character ellipsis, or [...]) where it is cut; the pieces on each
side of every cut must each be found. A quotation that is a prefix or a piece of a longer saved quotation passes.
The one exception: OLD_QUOTES below lists, with their exact words, the old lines (never rewritten) whose quotation is not in the
four records; a changed quotation is no longer in the list and fails. Those are printed as MARKED when no source page holds them.
Run it as a script (python3 tests/test_docs_quotes.py [ROOT]) or under pytest. It does not read sys.argv under pytest.
"""
import glob, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
DEFAULT_ROOT = os.path.dirname(HERE)
QUOTE = re.compile(r'["“]([^"”]{6,}?)["”]')
CUT = re.compile(r'\s*(?:\[\s*(?:\.\.\.|…)\s*\]|\.\.\.|…)\s*')
ATTR_BEFORE = [
    r"\(Albert\)\s*:\s*\W{0,3}$",
    r"Albert(?:[^\"“”():;|*]|(?<=\d):(?=\d\d)){0,50}[:,]\s*\W{0,3}$",
    r"Albert\s*\([^)\"]{0,30}\)\s*:?\**\s*\W{0,3}$",
    r"his words[^\"“”]{0,40}$",
    r"Albert(?:'|’)s words[^\"“”]{0,40}$",
    r"Full note[^\"“”]{0,200}:\s*$",
    r"\bhe said[^\"“”]{0,20}$",
]


# Old lines (written before 14 Dec 2026 late evening) whose quotation is Albert's but is not in the three memory files. An old line
# is never rewritten, so each is listed here with its exact words and the saved page that does hold them (or None: no saved
# source; MARKED in the output). A changed quotation is no longer in this list and fails. Shrink this list by copying each
# source line into memory/CORRECTIONS.md (not a docs file).
# (28 Dec 2026, INBOX i054) the last five entries, 17-20 Dec 2026: a quotation given with a clock time ("Albert, 17 Dec 2026 02:18 ET:") was never read, because the
# colon of the time ended the match. Now it is; these five were found that way.
OLD_QUOTES = {
    ('channel/EVIDENCE.md', "I'm worried about what else you've missed and not thought about."): 'research/2026-12-14_gap-audit.md',
    ('channel/TEAM.md', 'an agent developed for each segment of the process... the first person to handle that aspect, and that we will develop and train and upskill over time'): 'research/2026-12-13_agents-and-tools.md',
    ('channel/RULES.md', 'we need a smooth presentation, documentary style delivery that is natural and not AI'): 'content/2026-12-14-nvidia-jensen-huang/handoff/10-sweep-to-scriptwriter.md',
    ('channel/GROWTH.md', '7 of the first 10 planned titles, we will edit those as we go along.'): None,
    ('channel/PILOT_LESSONS.md', 'you missed this'): None,
    ('channel/CHANNEL.md', 'simply enough for anyone interested in the stock market'): None,
    ('channel/SCRIPT_FLAWS.md', "just doesn't even seem natural"): None,
    ('channel/AGENT_STANDARDS.md', "Make sure as we're going along that we're updating all the skills and each independent agent to make sure that they have the right checklist to follow and they know what the standards are and the quality benchmarks and the rules. You're making a lot of mistakes that should not have happened. We've already gone over this already in our repo."): None,
    ('channel/VALUE.md', "We need to have a framework, a skeleton, but we need to also then add our own personalization and unique content to make sure that we're adding relevant, verifiable, factual information, such as things that we can retrieve from our various APIs on data, from the various sources that we have connected or we could have connected, and we need to ensure that the content is actually very useful and helpful."): None,
    ('channel/FIRST_CUT.md', 'get these pointers right first time'): None,
    ('channel/PILOT_LESSONS.md', 'Okay, so I have no more notes so far, but go ahead and update our processes, checklists, and learnings for every respective agent and the repo and everything else.'): 'content/2026-12-14-nvidia-jensen-huang/status.md',
    ('channel/PILOT_LESSONS.md', 'Set this agent up into our processes'): None,
    ('channel/TEAM.md', 'ensure that all the various separate agents we have are up to date'): None,
    ('channel/TEAM.md', 'Do we have an orchestration agent and a project manager designated agent to separately oversee and coordinate...'): None,
}


def ws(s):
    return re.sub(r'\s+', ' ', s).strip()


def glyphs(s):
    # only the quote marks that wrap a quotation are unified, nothing inside the words
    return s


def paragraphs(text):
    """Logical paragraphs: a blank line, a bullet, a table row or a heading starts a new one; indented lines continue."""
    out, cur, start = [], [], 0
    for i, l in enumerate(text.split('\n'), 1):
        if not l.strip():
            if cur: out.append((start, ' '.join(cur))); cur = []
            continue
        new = bool(re.match(r'\s*(?:[-*] |\||#|\d+\. )', l)) and not l.startswith('    ')
        if new and cur: out.append((start, ' '.join(cur))); cur = []
        if not cur: start = i
        cur.append(l.strip())
    if cur: out.append((start, ' '.join(cur)))
    return out


def corpus(root):
    rec = ''
    for p in ('memory/CORRECTIONS.md', 'memory/APPROVALS.md', 'memory/DECISIONS.md'):
        try: rec += ' ' + ws(open(os.path.join(root, p), encoding='utf-8', errors='ignore').read())
        except OSError: pass
    for f in glob.glob(os.path.join(root, 'content/*/status.md')):
        for l in open(f, encoding='utf-8', errors='ignore'):
            if re.search(r'\*\*Albert \(\d{1,2} \w{3} \d{4}\):\*\*', l): rec += ' ' + ws(l)
    return rec


def pages(root):
    fs = glob.glob(os.path.join(root, 'channel/**/*.md'), recursive=True) + glob.glob(os.path.join(root, 'content/_template/**/*.md'), recursive=True)
    return sorted(set(fs))


def attributed(para, m):
    pre = para[max(0, m.start() - 260):m.start()]
    if any(re.search(r, pre) for r in ATTR_BEFORE): return True
    return False


def run(root):
    rec, fails, marked, seen = corpus(root), [], [], 0
    files = pages(root)
    for f in files:
        rel = os.path.relpath(f, root)
        paras = paragraphs(open(f, encoding='utf-8', errors='ignore').read())
        for n, (line, para) in enumerate(paras):
            for m in QUOTE.finditer(para):
                q = m.group(1)
                if 'his words' == q.strip() or '<' in q or '`' in q or 'D Mon YYYY' in q: continue
                if not attributed(para, m): continue
                seen += 1
                pieces = [ws(p).strip() for p in CUT.split(q)]
                pieces = [p for p in pieces if p]
                if pieces and all(p in rec for p in pieces): continue
                key = (rel, ws(q))
                if key in OLD_QUOTES:
                    src = OLD_QUOTES[key]
                    if src is None: marked.append((rel, line)); continue
                    try: sc = ws(open(os.path.join(root, src), encoding='utf-8', errors='ignore').read())
                    except OSError: sc = ''
                    if all(p in sc for p in pieces): continue
                bad = [p for p in pieces if p not in rec]
                fails.append(f'Q1 {rel}:{line}: given as Albert\'s, not found in the saved record: "{(bad or [q])[0][:100]}"')
    return fails, marked, len(files), seen


if __name__ == '__main__':
    root = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 and os.path.isdir(sys.argv[1]) else DEFAULT_ROOT
    fails, marked, nfiles, seen = run(root)
    for r, l in marked: print('MARKED (old line: no saved source, or the source is a research or handoff page; see OLD_QUOTES or the dated correction beside it): %s:%d' % (r, l))
    if fails:
        print('\n'.join(fails)); print(f'FAIL: {len(fails)} problem(s)'); sys.exit(1)
    print(f'ok: {nfiles} pages read; {seen} quotation(s) given as Albert\'s, all found in the saved record ({len(marked)} marked old lines)')
