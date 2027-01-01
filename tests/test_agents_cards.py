"""Card contents that must stay true (second round after review F, 14 Dec 2026). Structure only: this test never judges how an agent writes or decides.
 - the showrunner card and /engine say ONE thing about Albert's boxes (never ticked or written by hand; ask with approve.py ask, his answer with
   approve.py record and his exact words; a refusal is not a yes) and its must-do list names a command or says "No command";
 - must-do 7 reports what can run, does NOT schedule a wake-up (G9) and no by-hand fallback to a route that does not exist remains;
 - the 15 content cards each carry the lesson-card line (a line with learning/agents/<name>.md ... if it exists; the reviewers' is on their 'Report file' line);
 - the four cards that curl instead of WebFetch say so; the integrator has no 'not used here' line (/new-integration uses it);
 - two behaviour changes that slipped in outside the coach stay out (reviewer gate-4 routing; the scout's paid-vidIQ sentence): they are coach items.
Run: python3 tests/test_agents_cards.py (exit 1 on a failure)."""
import pathlib, re, sys
ROOT = pathlib.Path(__file__).resolve().parent.parent
CONTENT = ['showrunner', 'scout', 'source-researcher', 'story-editor', 'scriptwriter', 'fact-checker', 'cold-reviewer', 'art-director',
           'voice-producer', 'render-engineer', 'qc-inspector', 'packager', 'compliance-officer', 'analyst', 'coach', 'project-manager', 'chief-of-staff']
def card(n): return (ROOT / '.claude/agents' / f'{n}.md').read_text()
def check_showrunner(t, engine):
    f = []
    if 'approve.py ask' not in t: f.append('showrunner: no `approve.py ask` (one question at a time)')
    if 'approve.py record' not in t or '--words' not in t: f.append('showrunner: no `approve.py record ... --words`')
    if re.search(r'never tick it\.', t): f.append('showrunner: still says "never tick it." with no mention of approve.py record (contradicts the must-do list)')
    if not re.search(r'refusal or .not yet. is not recorded as a yes', t): f.append('showrunner: does not say a refusal or "not yet" is not a yes')
    for bad in ('by-hand route', 'being added', 'until they exist'):
        if bad in t or bad in engine: f.append(f'a card or /engine still says "{bad}" (no such by-hand route; the commands exist)')
    if 'approve.py ask' not in engine or 'approve.py record' not in engine: f.append('/engine does not name approve.py ask and record')
    if re.search(r'add "\(asked <date>\)" to his\s+box, and move', engine): f.append('/engine: ASK step still says to hand-write "(asked <date>)"')
    for name, text in (('showrunner', t), ('/engine', engine)):      # structure review 17 Dec 2026: the project manager's check sits between `state.py show` and `engine.py check`
        a, b, c = (text.find(x) for x in ('scripts/state.py show', 'scripts/pm.py check', 'scripts/engine.py check'))
        if not (0 <= a < b < c): f.append(f'{name}: the start must read state.py show, then pm.py check, then engine.py check, in that order (found at {a}, {b}, {c})')
    items = dict(re.findall(r'^(\d)\. (.*)$', t.split('## The orchestrator', 1)[-1], re.M))
    for i in '12345':
        if '`' not in items.get(i, '') or 'scripts/' not in items.get(i, ''): f.append(f'showrunner must-do item {i} names no command')
    for i in '68':
        if not items.get(i, '').startswith('No command'): f.append(f'showrunner must-do item {i} must say plainly "No command" and what to do instead')
    w = items.get('7', '')
    if 'CAN RUN WITHOUT ALBERT' not in w or 'do not schedule' not in w.lower() or 'sections 7 and 9' not in w: f.append('showrunner must-do item 7 must report what can run, say it does NOT schedule its own wake-up, and point to ENGINE.md sections 7 and 9 (G9)')
    if re.search(r'schedule your own (next )?wake-?up with', t) or re.search(r'schedule your own (next )?wake-?up with', engine): f.append('a card or the /engine command tells a session to schedule its own wake-up (G9)')
    if 'each tied to its command' in t: f.append('showrunner: header still says "each tied to its command" for all eight items')
    return f
# 30 Dec 2026 (P117): an agent ran the pictures check here while the cloud does it, and the film waited for the lock. A card or page that names the
# pack or the listen-back program names the cloud command BEFORE it, and says the main chat runs it.
PAGES = ('channel/PRODUCTION_PROCESS.md', 'channel/ENGINE.md', 'channel/FIRST_CUT.md', 'pipeline/voice/README.md', 'pipeline/qa/README.md',
         '.claude/skills/capital-unwrapped-brand/SKILL.md')
def check_cloud_first(name, t):
    f = []
    for tool, mode in (('pictures_pack.py', 'pictures'), ('listen_check.py', 'listen')):
        at = t.find(tool)
        if at < 0: continue
        cloud = t.find(f'cloud_checks.py {mode} content/')
        if not 0 <= cloud < at: f.append(f'{name}: names {tool} before (or without) `cloud_checks.py {mode} content/<folder>`')
        elif 'main chat runs' not in t[:max(at, cloud + 400)]: f.append(f'{name}: names the cloud {mode} command without saying the main chat runs it')
    return f
def main():
    assert check_cloud_first('x', 'run `pictures_pack.py`') and check_cloud_first('x', 'pictures_pack.py then cloud_checks.py pictures content/f, the main chat runs it')
    assert check_cloud_first('x', 'cloud_checks.py listen content/f; listen_check.py') and not check_cloud_first('x', 'the main chat runs cloud_checks.py listen content/f; listen_check.py')
    f = []
    for p in sorted((ROOT / '.claude/agents').glob('*.md')): f += check_cloud_first(p.stem, p.read_text())
    for n in PAGES: f += check_cloud_first(n, (ROOT / n).read_text())
    f += check_showrunner(card('showrunner'), (ROOT / '.claude/commands/engine.md').read_text())
    for n in CONTENT:
        if not any(f'learning/agents/{n}.md' in l and 'if it exists' in l for l in card(n).splitlines()): f.append(f'{n}: no lesson-card line (learning/agents/{n}.md ... if it exists)')
    for n in ('scout', 'researcher', 'source-researcher', 'integrator'):
        if 'curl' not in card(n) or 'data/sources.yaml' not in card(n): f.append(f'{n}: no curl line (SEC User-Agent from data/sources.yaml)')
    if 'Not used in youtube-studio' in card('integrator'): f.append('integrator: "not used here" line, but /new-integration uses it')
    if 'not this card' in card('reviewer'): f.append('reviewer: line 10 routes gate 4 elsewhere (a behaviour change: coach item, not a card edit)')
    if 'paid vidIQ' in card('scout'): f.append('scout: paid-vidIQ sentence conflicts with yt-video-research/SKILL.md line 20 (coach item)')
    if f: print('\n'.join(f)); print(f'FAIL: {len(f)}'); sys.exit(1)
    print('ok: showrunner and /engine agree on Albert\'s boxes; 15 lesson-card lines; curl cards; no stray behaviour edits')
if __name__ == '__main__': main()
