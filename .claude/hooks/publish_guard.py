#!/usr/bin/env python3
"""PreToolUse guard for this channel (13 Dec 2026): publishing is Albert's alone (channel/ENGINE.md section 5,
"Anything public or permanent"). Reads the hook's JSON on stdin. Exit 2 blocks the call and shows the reason to the agent.

Blocks: connector tools that upload, publish, post, change or remove something on a public account (any server: the
        name is read as words, so `video_upload`, `insert_video` and `delete_video` are all caught); write calls to
        the YouTube API from the shell; YouTube upload tools.
Asks:   code that would upload to or change things on YouTube (building an upload tool needs Albert's yes: ROADMAP).
Allows: everything else, including reads, drafts, generated pictures and this repo's own tools.

It is a second line, not the rule: a browser, a script it cannot read (one that builds the call from strings), a file written first
and run later, or a tool with an odd name gets past any pattern, and Claude Code's hooks did not fire at all in the cloud session
of 14 Dec 2026. The real barrier is that NO YouTube upload credential exists in this workspace (integrations/SECRETS.md).
The rule is ENGINE.md section 5. A separate file from pre-tool-use.sh so a template update cannot overwrite it; no jq
needed. Tested by tests/check_repo.py."""
import datetime, json, os, pathlib, re, subprocess, sys

WHY = "Publishing is Albert's alone (channel/ENGINE.md section 5): prepare the files and UPLOAD.md, then ask him."
WRITE = {'upload', 'insert', 'update', 'delete', 'remove', 'create', 'publish', 'post', 'reply', 'set', 'pin', 'schedule', 'tweet', 'send'}
OBJECT = {'video', 'videos', 'comment', 'comments', 'thumbnail', 'thumbnails', 'playlist', 'playlists', 'playlistitem', 'playlistitems',
          'reel', 'reels', 'short', 'shorts', 'post', 'posts', 'channel', 'caption', 'captions', 'community', 'broadcast', 'livestream',
          'tweet', 'tweets', 'story', 'stories', 'thread'}
READ = {'get', 'list', 'search', 'read', 'fetch', 'find', 'check', 'describe', 'watch', 'generate', 'score', 'draft', 'drafts', 'analytics',
        'insights', 'stats', 'history', 'preview', 'status', 'lookup', 'export', 'download', 'transcript'}
PHRASE = re.compile(r'post_(comment|video|reply|short|reel)|reply_to_comment', re.I)
PUBLIC_SERVER = re.compile(r'youtube|(^|[_-])yt([_-]|$)|tiktok|instagram|facebook|twitter|threads|bluesky|social', re.I)
# Connectors that are not publishing platforms: their "create", "reply" and "delete" act on Albert's own documents and data.
INTERNAL = re.compile(r'^(claude|memory$|supabase$|cf_|netlify$|microsoft|widgets$|visualize$)', re.I)
YT_API = re.compile(r'googleapis\.com/(upload/)?youtube/v3|youtube\.googleapis\.com', re.I)
HARD_WRITE = re.compile(r"""(-X\s*["']?(POST|PUT|PATCH|DELETE)|--request[ =]["']?(POST|PUT|PATCH|DELETE)|\s(-F|--form(-string)?|-T|--upload-file|--json)(\s|=)|uploadType=|--post-(file|data)|--method[ =]["']?(POST|PUT|PATCH|DELETE)|requests?\.(post|put|patch|delete)\(|\.(insert|update|delete)\()""", re.I)
DATA_FLAG = re.compile(r'\s(-d|--data(-[a-z]+)?)(\s|=|@|["\'{])')
GET_FLAG = re.compile(r'\s(-G|--get)(\s|$)')
UPLOAD_CODE = re.compile(r'(videos\(\)\.(insert|update|delete)|commentThreads\(\)\.insert|comments\(\)\.(insert|delete|update)|thumbnails\(\)\.set|playlistItems\(\)\.(insert|delete)|googleapis\.com/upload/youtube|uploadType=(resumable|multipart|media))')


def mask(text):
    """Key-shaped strings never reach the tracked ledger: same patterns as the git pre-commit (.githooks/secret-patterns.txt); without that file, any long token run."""
    try:
        pats = [l for l in (pathlib.Path(__file__).resolve().parents[2] / '.githooks/secret-patterns.txt').read_text().splitlines() if l.strip()]
        return re.sub('|'.join(pats), '[masked]', text)
    except Exception:
        return re.sub(r'[A-Za-z0-9_+/=.-]{32,}', '[masked]', text)


def ledger(event, detail):
    """Same file and columns as the ledger in .claude/hooks/lib.sh."""
    try:
        root = pathlib.Path(os.environ.get('CLAUDE_PROJECT_DIR') or pathlib.Path(__file__).resolve().parents[2])
        branch = subprocess.run(['git', '-C', str(root), 'branch', '--show-current'], capture_output=True, text=True, timeout=10).stdout.strip() or 'default'
        f = root / 'sessions/ledger' / (re.sub(r'[/ ]', '-', branch) + '.csv')
        f.parent.mkdir(parents=True, exist_ok=True)
        if not f.exists(): f.write_text('utc,branch,event,detail\n')
        clean = mask(detail).replace('"', "'").replace('\n', ' ')[:200]
        with open(f, 'a') as h: h.write(f"{datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')},{f.stem},{event},\"{clean}\"\n")
    except Exception:
        pass                                   # the ledger is a record, never a reason to fail


def block(reason):
    ledger('blocked', 'publish-guard: ' + reason)
    print(f'BLOCKED by publish_guard.py: {reason} {WHY}', file=sys.stderr); sys.exit(2)


def ask(reason):
    ledger('ask', 'publish-guard: ' + reason)
    print(json.dumps({'hookSpecificOutput': {'hookEventName': 'PreToolUse', 'permissionDecision': 'ask', 'permissionDecisionReason': reason}})); sys.exit(0)


def judge_connector(name):
    parts = name.split('__')
    server, tool = (parts[1], '__'.join(parts[2:])) if len(parts) >= 3 else ('', name)
    if INTERNAL.search(server): return
    words = set(re.split(r'[_\-]+', re.sub(r'(?<=[a-z0-9])(?=[A-Z])', '_', tool).lower()))     # uploadVideo -> upload, video
    if PHRASE.search(re.sub(r'(?<=[a-z0-9])(?=[A-Z])', '_', tool)): block(f'{name} would post on a public account.')
    if words & READ: return
    if words & WRITE and words & OBJECT: block(f'{name} would publish, change or remove something on a public account.')
    if words & WRITE and PUBLIC_SERVER.search(server): block(f'{name} is a write tool on a publishing account.')


def judge_shell(cmd):
    if UPLOAD_CODE.search(cmd): block('code typed into the shell that would upload to or change things on YouTube.')
    if YT_API.search(cmd):
        if HARD_WRITE.search(cmd): block('a write call to the YouTube API.')
        for part in re.split(r'&&|\|\||[;|\n]', cmd):                                    # -d only counts beside the YouTube address
            if YT_API.search(part) and DATA_FLAG.search(' ' + part) and not GET_FLAG.search(' ' + part):   # curl -G ... -d q=x is a read
                block('a write call to the YouTube API.')
    for part in re.split(r'&&|\|\||[;|\n]', cmd):
        words = part.split()
        while words and (re.fullmatch(r'[A-Za-z_][A-Za-z0-9_]*=\S*', words[0]) or words[0] in ('sudo', 'nohup', 'time', 'env', 'exec')): words = words[1:]
        if not words: continue
        tool = words[0].rsplit('/', 1)[-1]
        if tool in ('youtube-upload', 'youtubeuploader') or (tool.startswith('python') and re.search(r'-m\s+youtube_upload\b', part)):
            block('a YouTube upload tool.')


def judge_file(path, body):
    p = path.replace('\\', '/')
    if p.endswith('.md') or '.claude/hooks/' in '/' + p or p.startswith('tests/') or '/tests/' in p: return      # pages may name the API; the guard and its tests must
    if UPLOAD_CODE.search(body):
        ask("This code would upload to or change things on YouTube. Building it needs Albert's yes (projects/youtube-studio/ROADMAP.md, upload tool).")


def main():
    try: d = json.load(sys.stdin)
    except Exception: sys.exit(0)              # not a hook call we can read: nothing to judge
    tool, ti = d.get('tool_name') or '', d.get('tool_input') or {}
    if not isinstance(ti, dict): ti = {}
    if tool.startswith('mcp__'): judge_connector(tool)
    elif tool == 'Bash': judge_shell(str(ti.get('command') or ''))
    else:
        body = '\n'.join(str(x) for x in [ti.get('content'), ti.get('new_string'), ti.get('new_source')] + [e.get('new_string') for e in (ti.get('edits') or []) if isinstance(e, dict)] if x)
        judge_file(str(ti.get('file_path') or ti.get('notebook_path') or ''), body)
    sys.exit(0)


if __name__ == '__main__':
    main()
