"""Least privilege for the agents (setup review 04 finding F2; second round after review F, 14 Dec 2026).
Every agent file: front matter that a strict YAML parser reads (name = file name, description, tools, model); a tools line (an agent with none
inherits every tool, upload and publish tools included); built-in tools only from an ALLOW-list (exact case); a tool that starts with mcp__ only
on the scout and only from the pinned list of its read-only research tools; reviewers hold no Edit; no WebFetch on the agents that fetch with curl.
Run: python3 tests/test_agents_tools.py   (exit 1 on a failure).
Fails on the tree before round 2: builder.md and researcher.md did not parse (an unquoted ': ' in the description); WebFetch was on four cards."""
import pathlib, sys
import yaml
ROOT = pathlib.Path(__file__).resolve().parent.parent
BUILTIN_OK = {'Read', 'Grep', 'Glob', 'Bash', 'Write', 'Edit', 'WebSearch', 'WebFetch'}
SCOUT_MCP_OK = {'mcp__Nexlev__faceless_outliers_videos', 'mcp__Nexlev__search_niche_finder_channels', 'mcp__Nexlev__youtube_channel_outliers',
                'mcp__Nexlev__get_video_transcript', 'mcp__Nexlev__get_video_rpm', 'mcp__Nexlev__youtube_search',
                'mcp__Nexlev__get_niche_finder_categories', 'mcp__vidIQ__vidiq_balance', 'mcp__vidIQ__vidiq_video_transcript'}
REVIEWERS = {'cold-reviewer', 'fact-checker', 'compliance-officer', 'qc-inspector', 'reviewer', 'security-reviewer', 'verifier'}
NO_WEBFETCH = {'scout', 'researcher', 'source-researcher', 'integrator', 'fact-checker'}   # WebFetch stalls a sub-agent here (memory/MEMORY.md, 14 Dec 2026): they curl
CURL_CARDS = {'scout', 'researcher', 'source-researcher', 'integrator'}
def front(text):
    """The block between the first two --- lines; nothing may come before the first one. Returns (dict or None, error)."""
    if not text.startswith('---\n'): return None, 'does not start with ---'
    end = text.find('\n---', 4)
    if end < 0: return None, 'no closing ---'
    try: d = yaml.safe_load(text[4:end])
    except yaml.YAMLError as e: return None, 'front matter is not valid YAML: ' + str(e).replace('\n', ' ')[:140]
    return (d, None) if isinstance(d, dict) else (None, 'front matter is not a mapping')
def check_text(n, text):
    out = []
    d, err = front(text)
    if err: return [f'{n}: {err}']
    if d.get('name') != n: out.append(f'{n}: name is {d.get("name")!r}, not the file name')
    if not (isinstance(d.get('description'), str) and d['description'].strip()): out.append(f'{n}: no description')
    if not (isinstance(d.get('model'), str) and d['model'].strip()): out.append(f'{n}: no model')
    tools = d.get('tools')
    if isinstance(tools, str): tools = [t.strip() for t in tools.split(',') if t.strip()]
    if not tools or not isinstance(tools, list): out.append(f'{n}: no tools line (it would inherit every connector tool)'); return out
    for t in tools:
        if t.startswith('mcp__'):
            if n != 'scout': out.append(f'{n}: connector tool {t} (only the scout may hold connector tools)')
            elif t not in SCOUT_MCP_OK: out.append(f'scout: connector tool {t} is not in the pinned read-only list')
        elif t not in BUILTIN_OK: out.append(f'{n}: unknown built-in tool {t!r} (allowed: {sorted(BUILTIN_OK)}; exact case)')
    if n in REVIEWERS and ({'Edit', 'MultiEdit', 'NotebookEdit'} & set(tools)): out.append(f'{n}: a reviewer must not hold Edit')
    if n in NO_WEBFETCH and 'WebFetch' in tools: out.append(f'{n}: WebFetch stalls a sub-agent in the cloud workspace; fetch with curl')
    if n in CURL_CARDS and 'curl' not in text.split('\n---', 1)[-1]: out.append(f'{n}: the card has no curl line to replace WebFetch')
    return out
def selftest():
    """The checker itself must catch each of these mutations of a real card (so a weakened checker fails here)."""
    card = lambda n: (ROOT / '.claude/agents' / f'{n}.md').read_text()
    cases = [('packager', lambda s: s.replace('tools: ', 'tools: mcp__vidIQ__vidiq_video_upload, ', 1)),
             ('analyst', lambda s: s.replace('tools: ', 'tools: mcp__claude-artifacts__reply_comment, ', 1)),
             ('researcher', lambda s: s.replace('tools: ', 'tools: mcp__Supabase__execute_sql, ', 1)),
             ('scriptwriter', lambda s: '\n'.join(l for l in s.split('\n') if not l.startswith('tools:'))),
             ('scriptwriter', lambda s: s.replace('tools: Read', 'tools: read', 1)),
             ('scout', lambda s: s.replace('tools: ', 'tools: mcp__Nexlev__edit_thumbnail, ', 1)),
             ('verifier', lambda s: s.replace('description: ', 'description: X: y ', 1)),
             ('researcher', lambda s: s.replace('WebSearch', 'WebSearch, WebFetch', 1))]
    return [f'selftest: a mutation of {n} was not caught' for n, f in cases if not check_text(n, f(card(n)))]
def main():
    fails = selftest()
    files = sorted((ROOT / '.claude/agents').glob('*.md'))
    for f in files: fails += check_text(f.stem, f.read_text())
    if len(files) < 28: fails.append(f'expected 28 agent files, found {len(files)}')
    if fails: print('\n'.join(fails)); print(f'FAIL: {len(fails)}'); sys.exit(1)
    print(f'ok: {len(files)} agent files parse, tools lines allow-listed, connector tools only the scout\'s read list')
if __name__ == '__main__': main()
