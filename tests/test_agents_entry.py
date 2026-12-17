"""The entry page (AGENTS.md): the reading order starts with state.py show, honest about its length, names the no-hooks rule; every file in
the reading order exists; AGENTS.md + .claude/CLAUDE.md stay under their own 200-line budget; GEMINI.md and README.md agree with it.
Run: python3 tests/test_agents_entry.py. Fails on the old tree (no state.py step, "about 5 minutes", no hooks paragraph)."""
import pathlib, re, sys
ROOT = pathlib.Path(__file__).resolve().parent.parent
EXEMPT = {'STATE.md', 'CLAUDE.md', 'learning/QUEUE.md'}   # permanent: a per-project page, an optional root file, a generated queue. Every command of the reading order must exist.
fails = []
a = (ROOT / 'AGENTS.md').read_text()
sec = a.split('## Read in this order', 1)[1].split('No file access?', 1)[0]
if 'about 5 minutes' in sec: fails.append('reading order still promises "about 5 minutes"')
if not re.search(r'about 22,000 words', sec): fails.append('reading order does not say how long it really is (about 22,000 words, measured 17 Dec 2026; was 15,000)')      # structure review 17 Dec 2026
first = re.search(r'^0\. (.*)$', sec, re.M)
if not first or 'scripts/state.py show' not in first.group(1): fails.append('reading order step 0 is not `python3 scripts/state.py show`')
if re.search(r'schedule your own wake-?up', a, re.I):      # G9: channel/ENGINE.md sections 7 and 9 (every scheduled job listed first; no unattended run on yet) win
    fails.append('AGENTS.md tells a session to schedule its own wake-up: that weakens channel/ENGINE.md sections 7 and 9 (it is only a proposal in continuity/PROTOCOL.md)')
if 'hooks do not run' not in a: fails.append('no paragraph saying the Claude Code hooks do not run in a cloud chat')
for tok in re.findall(r'`([^`\n]+)`', sec):
    tok = re.sub(r'^(?:python3?|bash)\s+', '', tok).split(' ')[0]
    if '<' in tok or tok.startswith('~') or not re.search(r'[/.]', tok) or tok in EXEMPT or tok.startswith('learning/agents/'): continue
    if not re.match(r'^[\w./-]+$', tok): continue
    if not (ROOT / tok).exists(): fails.append(f'reading order names `{tok}`, which does not exist')
n = lambda p: len((ROOT / p).read_text().splitlines())
total = n('AGENTS.md') + n('.claude/CLAUDE.md')
if total >= 200: fails.append(f'AGENTS.md + .claude/CLAUDE.md = {total} lines (budget: under 200)')
g = (ROOT / 'GEMINI.md').read_text(); r = (ROOT / 'README.md').read_text()
for name, txt in (('GEMINI.md', g), ('README.md', r)):
    if 'state.py show' not in txt: fails.append(f'{name} does not name step 0 (state.py show)')
    if 'hooks do not run' not in txt and 'No Claude Code hooks run' not in txt: fails.append(f'{name} does not say the hooks do not run in a cloud chat')
if 'AGENTS.md' not in g: fails.append('GEMINI.md does not point at AGENTS.md')
if fails: print('\n'.join(fails)); print(f'FAIL: {len(fails)}'); sys.exit(1)
print(f'ok: entry page consistent; AGENTS.md + .claude/CLAUDE.md = {total} lines')
