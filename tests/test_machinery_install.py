"""scripts/install.sh --update must not overwrite what this repo changed (team-design finding 6). A fake template folder, a throw-away repo.
Run: python3 tests/test_machinery_install.py"""
import hashlib, os, pathlib, shutil, subprocess, sys, tempfile

ROOT = pathlib.Path(__file__).resolve().parent.parent
fails = []
def check(name, cond, detail=''):
    if not cond: fails.append(f'{name}: {detail}')
    print(('ok   ' if cond else 'FAIL ') + name)

# The fake template: the parts of this repo install.sh copies, plus the folder and VERSION it looks for.
KEEP = ['.claude', '.githooks', '.github', 'playbooks', 'templates', 'continuity', 'tests', 'scripts', 'integrations', 'projects', 'learning', 'data',
        'sessions', 'memory', 'ops', 'GEMINI.md', '.gitattributes', 'requirements-agent-team.txt', '.gitleaks.toml', '.gitignore', '.env.example',
        '.mcp.json.example', 'AGENTS.md', 'VERSION']
def make_template(td):
    t = td / 'template'; t.mkdir()
    for k in KEEP:
        src = ROOT / k
        if src.is_dir(): shutil.copytree(src, t / k, ignore=shutil.ignore_patterns('__pycache__', 'ledger', 'logs', 'retros', 'archive', 'active'))
        elif src.exists(): shutil.copy(src, t / k)
    (t / 'projects' / 'agent-team-template').mkdir(parents=True, exist_ok=True)
    ag = t / 'AGENTS.md'; ag.write_text(ag.read_text().replace('# AGENTS.md: youtube-studio (Capital Unwrapped), the entry point for ANY agent or LLM', '# AGENTS.md: the universal entry point for ANY agent or LLM', 1))   # the template's own heading: a whole-file copy
    return t

def sh(args, cwd=None):
    return subprocess.run(['bash', *args], capture_output=True, text=True, cwd=cwd, timeout=300, env={**os.environ, 'GIT_CONFIG_GLOBAL': '/dev/null'})

def tree_sum(d):
    """One checksum of every file in a folder (names and bytes), .git included except its volatile index/logs."""
    h = hashlib.sha256()
    for p in sorted(pathlib.Path(d).rglob('*')):
        if p.is_file() and p.name not in ('index', 'ORIG_HEAD') and 'logs' not in p.parts: h.update(str(p.relative_to(d)).encode()); h.update(p.read_bytes())
    return h.hexdigest()

with tempfile.TemporaryDirectory() as t:
    td = pathlib.Path(t); tpl = make_template(td)
    dst = td / 'repo'; dst.mkdir(); subprocess.run(['git', 'init', '-q', str(dst)], check=True)
    r = sh([str(tpl / 'scripts/install.sh'), str(dst), '--project', 'youtube-studio'])
    check('first install works and writes a manifest', r.returncode == 0 and (dst / '.agent-team-manifest').exists(), r.stdout[-300:] + r.stderr[-300:])
    settings, claude = dst / '.claude/settings.json', dst / '.claude/CLAUDE.md'
    # a local change to settings.json; the template then changes settings.json AND CLAUDE.md (CLAUDE.md untouched locally)
    settings.write_text(settings.read_text() + '\n')
    with open(tpl / '.claude/settings.json', 'a') as h: h.write('\n\n')
    with open(tpl / '.claude/CLAUDE.md', 'a') as h: h.write('\n- a new template rule\n')
    before = {p: p.read_bytes() for p in (settings, claude)}
    r = sh([str(tpl / 'scripts/install.sh'), str(dst), '--update'])
    check('update refuses (exit 3) and names the locally changed file', r.returncode == 3 and '.claude/settings.json' in r.stderr, f'{r.returncode} {r.stderr[-400:]}')
    check('the refusal lists only the changed file, not the untouched one', '.claude/CLAUDE.md' not in r.stderr, r.stderr[-400:])
    check('a refused update changes nothing (not even the untouched file)', all(p.read_bytes() == b for p, b in before.items()))
    r = sh([str(tpl / 'scripts/install.sh'), str(dst), '--update', '--dry-run'])
    check('--dry-run prints the list and changes nothing', r.returncode == 3 and '.claude/settings.json' in r.stderr and claude.read_bytes() == before[claude])
    r = sh([str(tpl / 'scripts/install.sh'), str(dst), '--update', '--overwrite', '.claude/settings.json'])
    check('--overwrite FILE lets that file through, and the rest updates', r.returncode == 0 and settings.read_bytes() == (tpl / '.claude/settings.json').read_bytes() and b'a new template rule' in claude.read_bytes(), r.stderr[-300:])
    r = sh([str(tpl / 'scripts/install.sh'), str(dst), '--update'])
    check('after that, a plain update passes (nothing is locally changed)', r.returncode == 0, r.stderr[-300:])
    # --overwrite-all and a folder prefix
    (dst / '.claude/hooks/lib.sh').write_text('# local\n'); (dst / '.githooks/pre-commit').write_text('# local\n')
    r = sh([str(tpl / 'scripts/install.sh'), str(dst), '--update', '--overwrite', '.claude/hooks'])
    check('a folder name covers the files under it, but not other changed files', r.returncode == 3 and '.githooks/pre-commit' in r.stderr and '.claude/hooks/lib.sh' not in r.stderr, r.stderr[-300:])
    r = sh([str(tpl / 'scripts/install.sh'), str(dst), '--update', '--overwrite-all'])
    check('--overwrite-all overwrites', r.returncode == 0 and (dst / '.githooks/pre-commit').read_bytes() == (tpl / '.githooks/pre-commit').read_bytes(), r.stderr[-300:])
    # no manifest: any file that differs is refused (it cannot be known whether it was changed here)
    (dst / '.agent-team-manifest').unlink(); (dst / 'playbooks').exists() and None
    f = next((dst / '.claude/agents').glob('*.md')); f.write_text('local\n')
    r = sh([str(tpl / 'scripts/install.sh'), str(dst), '--update'])
    check('with no manifest, a differing file is refused', r.returncode == 3 and f'.claude/agents/{f.name}' in r.stderr, r.stderr[-300:])


    # R12 (15 Dec 2026 review)
    before = tree_sum(dst)
    r = sh([str(tpl / 'scripts/install.sh'), str(dst), '--dry-run'])
    check('--dry-run ALONE changes nothing (checksum of the whole repo before and after) and says why it did nothing', r.returncode != 0 and tree_sum(dst) == before and 'only with --update' in r.stdout, r.stdout + r.stderr)
    r = sh([str(tpl / 'scripts/install.sh'), str(dst), '--update', '--dry-run'])
    check('--update --dry-run changes nothing (checksum)', tree_sum(dst) == before, r.stderr[-200:])
    # a template change to AGENTS.md is reported, not skipped
    (dst / '.agent-team-manifest').exists() or sh([str(tpl / 'scripts/install.sh'), str(dst), '--update'])
    sh([str(tpl / 'scripts/install.sh'), str(dst), '--update', '--overwrite-all'])
    (dst / 'AGENTS.md').write_text((dst / 'AGENTS.md').read_text() + '\nlocal rule added on purpose\n')
    with open(tpl / 'AGENTS.md', 'a') as h: h.write('\n- a new template rule in AGENTS.md\n')
    r = sh([str(tpl / 'scripts/install.sh'), str(dst), '--update'])
    check('AGENTS.md changed here AND in the template: refused and REPORTED by name', r.returncode == 3 and 'AGENTS.md' in r.stderr, f'{r.returncode} {r.stderr[-300:]}')
    check('...and the local AGENTS.md is untouched', 'local rule added on purpose' in (dst / 'AGENTS.md').read_text())
    r = sh([str(tpl / 'scripts/install.sh'), str(dst), '--update', '--dry-run'])
    check('...also in the dry run', r.returncode == 3 and 'AGENTS.md' in r.stderr, r.stderr[-300:])
    r = sh([str(tpl / 'scripts/install.sh'), str(dst), '--update', '--overwrite', 'AGENTS.md'])
    check('--overwrite AGENTS.md takes the template, prints a loud line, and records it in the manifest', r.returncode == 0 and 'a new template rule' in (dst / 'AGENTS.md').read_text() and '!!!' in r.stderr and 'AGENTS.md' in (dst / '.agent-team-manifest').read_text(), r.stderr[-300:])
    # a second plain install on a repo that already has it still sets core.hooksPath (it used to stop at a grep with no match)
    subprocess.run(['git', '-C', str(dst), 'config', '--unset', 'core.hooksPath'])
    r = sh([str(tpl / 'scripts/install.sh'), str(dst), '--project', 'youtube-studio'])
    hp = subprocess.run(['git', '-C', str(dst), 'config', 'core.hooksPath'], capture_output=True, text=True).stdout.strip()
    check('a second plain install exits 0 and sets core.hooksPath .githooks', r.returncode == 0 and hp == '.githooks', f'{r.returncode} {hp!r} {r.stderr[-300:]}')

    # a repo with its OWN AGENTS.md: only the marked block is refreshed, and it says so
    (dst / 'AGENTS.md').write_text('# AGENTS.md: the repo\'s own\n\nown rules\n')
    r = sh([str(tpl / 'scripts/install.sh'), str(dst), '--update'])
    check("a repo's own AGENTS.md: the block is added and the message says so; its own text stays", r.returncode == 0 and 'marked agent-team block' in r.stdout and 'own rules' in (dst / 'AGENTS.md').read_text(), r.stdout[-300:] + r.stderr[-200:])

print('\n'.join(fails) if fails else 'install tests: all passed')
sys.exit(1 if fails else 0)
