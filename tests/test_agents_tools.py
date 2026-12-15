"""Least privilege for the agents (setup review 04 finding F2, 14 Dec 2026).
Every agent file has a tools line; no content agent holds a connector tool that uploads, publishes, updates, generates paid media, runs SQL,
deploys or deletes; reviewers hold no Edit tool; the scout (which reads untrusted YouTube text) holds no connector tool outside the read lists.
Run: python3 tests/test_agents_tools.py   (exit 1 on a failure). Fails on the old tree: scout.md had no tools line."""
import pathlib, re, sys
ROOT = pathlib.Path(__file__).resolve().parent.parent
CONTENT = ['showrunner', 'scout', 'source-researcher', 'story-editor', 'scriptwriter', 'fact-checker', 'cold-reviewer', 'art-director',
           'voice-producer', 'render-engineer', 'qc-inspector', 'packager', 'compliance-officer', 'analyst', 'coach']
REVIEWERS = {'cold-reviewer', 'fact-checker', 'compliance-officer', 'qc-inspector', 'reviewer', 'security-reviewer', 'verifier'}
FORBIDDEN = ('upload', 'publish', 'update_video', 'generate', 'execute_sql', 'apply_migration', 'deploy', 'delete')
SCOUT_MCP_OK = {'mcp__Nexlev__faceless_outliers_videos', 'mcp__Nexlev__search_niche_finder_channels', 'mcp__Nexlev__youtube_channel_outliers',
                'mcp__Nexlev__get_video_transcript', 'mcp__Nexlev__get_video_rpm', 'mcp__Nexlev__youtube_search',
                'mcp__Nexlev__get_niche_finder_categories', 'mcp__vidIQ__vidiq_balance', 'mcp__vidIQ__vidiq_video_transcript'}
fails = []
def tools_of(text):
    head = text.split('---')[1]
    m = re.search(r'^tools:\s*(.*)$', head, re.M)
    return None if not m else [t.strip() for t in m.group(1).split(',') if t.strip()]
files = sorted((ROOT / '.claude/agents').glob('*.md'))
for f in files:
    n = f.stem; tools = tools_of(f.read_text())
    if not tools: fails.append(f'{n}: no tools line (it would inherit every connector tool)'); continue
    if n in CONTENT:
        for t in tools:
            if any(w in t.lower() for w in FORBIDDEN): fails.append(f'{n}: tool {t} contains a write, paid or SQL word')
    if n in REVIEWERS and ({'Edit', 'MultiEdit', 'NotebookEdit'} & set(tools)): fails.append(f'{n}: a reviewer must not hold Edit')
    if n == 'scout':
        extra = [t for t in tools if t.startswith('mcp__') and t not in SCOUT_MCP_OK]
        if extra: fails.append(f'scout: connector tools outside the read list: {extra}')
if len(files) < 28: fails.append(f'expected 28 agent files, found {len(files)}')
if fails: print('\n'.join(fails)); print(f'FAIL: {len(fails)}'); sys.exit(1)
print(f'ok: {len(files)} agent files, tools lines present, no write or paid tool for content agents')
