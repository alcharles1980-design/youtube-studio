"""The secret scan (setup review, 14-15 Dec 2026). Run: python3 tests/test_machinery_secrets.py   (prints the table of the key shapes)
Fake keys are built at run time by joining strings and are never left in a file here.
1 the real pre-commit hook blocks each of the key shapes in the table (sbp_, sk_live_, glpat- and npm_ added 15 Dec 2026; the colon, JSON, spaced and quoted-Bearer forms added by G20) (and a renamed-and-edited file, which used to skip every check) and lets the
  false-alarm cases through; 2 a bad pattern, an empty list and a missing list FAIL CLOSED in every reader (shell, Python, ledger mask,
  package_skill.sh); 3 .gitleaks.toml is the shared list, generated; 4 the Python reader and the shell reader agree on every shape."""
import importlib.util, os, pathlib, re, shutil, subprocess, sys, tempfile, tomllib
sys.dont_write_bytecode = True

ROOT = pathlib.Path(__file__).resolve().parent.parent
fails = []
def check(name, cond, detail=''):
    if not cond: fails.append(f'{name}: {detail}')
    print(('ok   ' if cond else 'FAIL ') + name)

J = ''.join
A40 = J(['A', 'b', 'C', 'd', 'E', 'f', 'G', 'h', 'I', 'j'] * 4); A32 = A40[:32]; A35 = A40[:35]; HEX32 = '0123456789abcdef' * 2
SHAPES = [   # (name, content built at run time)
    ('Google API key AIza+35', J(['AI', 'za']) + A35),
    ('Google OAuth ya29.', J(['ya', '29.']) + A40),
    ('Anthropic sk-ant-', J(['sk', '-ant-']) + A40),
    ('OpenAI sk- 48 chars', J(['sk', '-']) + A40 + A40[:8]),
    ('OpenAI sk-proj- (with - and _)', J(['sk', '-proj-']) + A40[:20] + '-' + A40[:10] + '_' + A40[:8]),
    ('xAI xai-', J(['xa', 'i-']) + A40),
    ('Hugging Face hf_', J(['hf', '_']) + A40),
    ('GitHub ghp_', J(['gh', 'p_']) + A40),
    ('GitHub github_pat_', J(['github', '_pat_']) + A40),
    ('GitHub gho_', J(['gh', 'o_']) + A40),
    ('Cloudflare CLOUDFLARE_API_TOKEN=<40> (unquoted)', 'CLOUDFLARE_API_' + 'TOKEN=' + A40),
    ('Supabase service JWT eyJ..x.x', J(['ey', 'J']) + A40 + '.' + A40),
    ('Supabase sb_secret_', J(['sb', '_secret_']) + A40),
    ('AWS AKIA+16', J(['AK', 'IA']) + 'ABCDEFGH12345678'),
    ('Slack xoxb-', J(['xo', 'xb-']) + '1234567890-abcdef'),
    ('Groq gsk_', J(['gs', 'k_']) + A40),
    ('Telegram bot token digits:35', '1234567890:' + A35),
    ('Alpaca key id PK+18', 'PK' + 'ABCDEFGH1234567890'),
    ('Alpaca secret APCA_API_SECRET_KEY=<40> (unquoted)', 'APCA_API_' + 'SECRET_KEY=' + A40),
    ('Polygon POLYGON_API_KEY=<32> (unquoted)', 'POLYGON_API_' + 'KEY=' + A32),
    ('generic api_key = "<32>" (quoted)', 'api_' + 'key = "' + A32 + '"'),
    ('private key header', '-----BEGIN ' + 'RSA PRIVATE KEY-----'),
    ('key in a URL query ?key=<32>', 'https://example.org/v1/x?' + 'key=' + A32),
    ('Kie.ai KIE_API_KEY=<32 hex> (unquoted)', 'KIE_API_' + 'KEY=' + HEX32),
    ('Supabase access token sbp_<40>', J(['sb', 'p_']) + A40),
    ('Stripe live key sk_live_<24>', J(['sk', '_live_']) + A40[:24]),
    ('GitLab token glpat-<20+>', J(['gl', 'pat-']) + A40[:24]),
    ('npm token npm_<36>', J(['np', 'm_']) + A40[:36]),
    ('AIza key inside tests/ (no longer excused)', J(['AI', 'za']) + A35),
    # the three shapes the old handoff scan refused (15 Dec 2026, integration join 4)
    ('Authorization: Bearer <20+ key characters>', 'Authorization: ' + 'Bearer ' + A40[:24]),
    ('Authorization header in a quoted curl line', 'curl -H "Authorization: ' + 'Bearer ' + A40[:30] + '" https://example.org'),
    ('token=<24+> in a URL', 'https://example.org/hook?' + 'token=' + A40[:30]),
    ('token=<24+> in an assignment (lower case)', 'to' + 'ken=' + A40[:30]),
    ('SOME_KEY=<24+> unquoted (mixed characters)', 'MY_SERVICE_' + 'KEY=' + A40[:20] + '_' + A40[:8]),
    ('lower-case some_key=<24+> unquoted', 'some_service_' + 'key=' + A40[:30]),
    # the four shapes the shipping review found passing (G20, 15 Dec 2026)
    ('YAML colon form SOME_API_KEY: <24+>', 'SOME_SERVICE_API_' + 'KEY: ' + A40[:30]),
    ('JSON "apiKey": "<24+>"', '{"api' + 'Key": "' + A40[:30] + '"}'),
    ('JSON "token": "<24+>"', '{"to' + 'ken": "' + A40[:30] + '"}'),
    ('JSON "secret": "<24+>"', '{"sec' + 'ret": "' + A40[:30] + '"}'),
    ('spaced upper-case assignment SOME_TOKEN = <24+>', 'SOME_SERVICE_' + 'TOKEN = ' + A40[:30]),
    ('a quoted "Bearer <20+>"', 'headers = {"x": "Bear' + 'er ' + A40[:24] + '"}'),
]
FALSE_ALARMS = [   # must NOT be blocked
    ('sha256 hex (64) in text', 'sha256 ' + 'ab12cd34' * 8),
    ('a git commit id', 'commit ' + '5aeb541' + 'f0e1d2c3b4a5968778695a4b3c2d1e0f99887766'[:33]),
    ('a placeholder assignment', 'KIE_API_KEY=<value from app_config>'),
    ('a variable reference', 'TOKEN=$HOME_TOKEN_FROM_ENV_FILE'),
    ('a short value', 'API_KEY=abc123'),
    ('a path-like value', 'KEY=/home/claude/.config/kie/kie.env'),
    ('a clock time', 'at 12:34 and 23:59 on the 15th'),
    ('a base64 picture header', 'data:image/png;base64,' + 'iVBORw0KGgo' * 3),
    ('words naming the rule', 'Never paste a key or a token; keys live in app_config.'),
    ('the phrase "Bearer token" in prose', 'Send it as a Bearer token in the Authorization header.'),
    ('Authorization header with a variable', 'curl -H "Authorization: Bearer $THE_KEY_FROM_THE_ENV_FILE"'),
    ('token= with a long path', 'token=/home/claude/.config/service/the-token-file.env'),
    ('token= with a variable', 'token=$' + 'THE_TOKEN_FROM_THE_ENVIRONMENT_FILE'),
    ('a sha256 after the word key', 'the key sha256 is ' + 'ab12cd34' * 8),
    ('YAML key line whose value is a path', 'SOME_API_KEY: /home/claude/.config/service/the-key-file-name.env'),
    ('YAML key line whose value is a sentence', 'SOME_API_KEY: the key lives in the private key store and is never pasted'),
    ('YAML key line with a placeholder', 'SOME_API_KEY: <the key from the private key store>'),
    ('JSON apiKey placeholder <your key>', '{"apiKey": "<your key>"}'),
    ('JSON token placeholder xxxx', '{"token": "xxxx"}'),
    ('JSON secret placeholder', '{"secret": "<value from app_config>"}'),
    ('spaced assignment with a variable', 'SOME_TOKEN = $THE_TOKEN_FROM_THE_ENVIRONMENT_FILE'),
    ('"Bearer $VAR" in quotes', 'curl -H "Bearer $THE_KEY_FROM_THE_ENV_FILE_HERE"'),
]

def scratch():
    t = pathlib.Path(tempfile.mkdtemp()); (t / '.githooks').mkdir()
    for n in ('pre-commit', 'secret_patterns.sh', 'secret_patterns.py', 'secret-patterns.txt'): shutil.copy(ROOT / '.githooks' / n, t / '.githooks' / n)
    g = lambda *a: subprocess.run(['git', '-C', str(t), '-c', 'user.name=t', '-c', 'user.email=t@t', *a], capture_output=True, text=True)
    g('init', '-q', '-b', 'main'); (t / 'base.txt').write_text('base\n'); (t / '.gitignore').write_text('__pycache__/\n'); g('add', '-A'); g('commit', '-qm', 'base', '--no-verify')      # the hook's py_compile leaves a .pyc holding the fake key; binaries are scanned too
    return t, g

def hook(t, g, rel, content):
    p = t / rel; p.parent.mkdir(parents=True, exist_ok=True); p.write_text(content + '\n')
    g('add', '-A')
    r = subprocess.run(['bash', str(t / '.githooks/pre-commit')], cwd=t, capture_output=True, text=True, env={**os.environ, 'GIT_CONFIG_GLOBAL': '/dev/null'})
    g('reset', '-q'); p.unlink()
    return r.returncode, r.stdout + r.stderr

t, g = scratch()
table = []
for name, content in SHAPES:
    rel = 'tests/zz_fake_test.py' if 'inside tests/' in name else 'notes.md'
    rc, out = hook(t, g, rel, f'value: {content}')
    table.append((name, 'blocked' if rc else 'NOT BLOCKED'))
    check(f'blocked: {name}', rc != 0 and 'secret' in out, out[-200:])
for name, content in FALSE_ALARMS:
    rc, out = hook(t, g, 'notes.md', content)
    check(f'no false alarm: {name}', rc == 0, out[-200:])
rc, out = hook(t, g, 'integrations/SECRETS.md', (ROOT / 'integrations/SECRETS.md').read_text()[:6000])      # the real files that name key shapes
check('no false alarm: the real integrations/SECRETS.md', rc == 0, out[-200:])
# the real list, staged as a new file (writing other bytes into the hook's own list makes it unusable, and the commit is then refused)
t2, g2 = scratch(); g2('rm', '-q', '--cached', '.githooks/secret-patterns.txt'); g2('commit', '-qm', 'without', '--no-verify'); g2('add', '.githooks/secret-patterns.txt')
r = subprocess.run(['bash', str(t2 / '.githooks/pre-commit')], cwd=t2, capture_output=True, text=True, env={**os.environ, 'GIT_CONFIG_GLOBAL': '/dev/null'})
check('no false alarm: the real .githooks/secret-patterns.txt', r.returncode == 0, r.stdout[-200:] + r.stderr[-200:]); shutil.rmtree(t2)
# a renamed file that is also edited to add a key: the old hook exited 0 at "nothing staged" (the diff filter dropped renames)
(t / 'old.md').write_text('line one\nline two\nline three\nline four\n'); g('add', '-A'); g('commit', '-qm', 'old', '--no-verify')
g('mv', 'old.md', 'new.md'); (t / 'new.md').write_text('line one\nline two\nline three\nline four\nvalue: ' + J(['AI', 'za']) + A35 + '\n'); g('add', '-A')
r = subprocess.run(['bash', str(t / '.githooks/pre-commit')], cwd=t, capture_output=True, text=True)
check('a commit that only renames and edits a file is still scanned', r.returncode != 0 and 'secret' in r.stdout, r.stdout[-200:])
g('reset', '-q', '--hard')

# 2 fail closed: a broken pattern, an empty list, a missing list -> the pre-commit blocks a clean commit, every reader reports failure
fake = J(['AI', 'za']) + A35
for label, content in (('a pattern grep cannot read', 'AIza[0-9\n'), ('an empty list', ''), ('a missing list', None)):
    t2, g2 = scratch(); pf = t2 / '.githooks/secret-patterns.txt'
    if content is None: pf.unlink()
    else: pf.write_text(content)
    rc, out = hook(t2, g2, 'notes.md', f'value: {fake}')
    check(f'fail closed (pre-commit, a real-shaped key): {label}', rc != 0 and 'cannot' in out, out[-300:])
    rc, out = hook(t2, g2, 'notes.md', 'plain words only')
    check(f'fail closed (pre-commit, even a clean commit is refused): {label}', rc != 0, out[-300:])
    sh = f'. {t2}/.githooks/secret_patterns.sh; echo x | secret_scan; echo "scan=$?"; echo "k {fake}" | secret_mask'
    o = subprocess.run(['bash', '-c', sh], capture_output=True, text=True)
    check(f'fail closed (shell secret_scan returns 2, secret_mask hides long runs): {label}', 'scan=2' in o.stdout and fake not in o.stdout, o.stdout + o.stderr)
    spec = importlib.util.spec_from_file_location('sp2', t2 / '.githooks/secret_patterns.py'); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    try: m.find('x'); raised = False
    except m.SecretListError: raised = True
    check(f'fail closed (Python find raises, mask hides long runs): {label}', raised and fake not in m.mask('k ' + fake))
    skill = t2 / '.claude/skills/x'; skill.mkdir(parents=True); (skill / 'SKILL.md').write_text('hello\n')
    (t2 / 'scripts').mkdir(); shutil.copy(ROOT / 'scripts/package_skill.sh', t2 / 'scripts/package_skill.sh')
    o = subprocess.run(['bash', str(t2 / 'scripts/package_skill.sh'), 'x'], capture_output=True, text=True)
    check(f'fail closed (package_skill.sh refuses to package): {label}', o.returncode != 0 and not (t2 / 'dist/x.skill').exists(), o.stdout + o.stderr)
    shutil.rmtree(t2)

# lib.sh with the shared reader MISSING: one plain line, scan blocks (2), mask hides long runs - never a raw "No such file" the caller ignores
t4 = pathlib.Path(tempfile.mkdtemp()); (t4 / '.claude/hooks').mkdir(parents=True); shutil.copy(ROOT / '.claude/hooks/lib.sh', t4 / '.claude/hooks/lib.sh')
o = subprocess.run(['bash', '-c', f'source {t4}/.claude/hooks/lib.sh; echo x | secret_scan; echo "scan=$?"; echo "k {fake}" | mask_secrets'], capture_output=True, text=True, env={**os.environ, 'CLAUDE_PROJECT_DIR': str(t4)})
check('lib.sh with no shared reader: ONE plain line on stderr, no raw shell error', o.stderr.count('\n') == 1 and 'is missing' in o.stderr and 'No such file' not in o.stderr, o.stderr)
check('lib.sh with no shared reader fails CLOSED: secret_scan returns 2 and the mask hides the key', 'scan=2' in o.stdout and fake not in o.stdout, o.stdout)
shutil.rmtree(t4)

# the Claude hooks' ledger mask (lib.sh) and publish_guard's mask both use the shared readers
o = subprocess.run(['bash', '-c', f'source {ROOT}/.claude/hooks/lib.sh; echo "x {fake} y" | mask_secrets'], capture_output=True, text=True, env={**os.environ, 'CLAUDE_PROJECT_DIR': str(ROOT)})
check('ledger mask (lib.sh) hides a key', fake not in o.stdout and '[masked]' in o.stdout, o.stdout + o.stderr)
spec = importlib.util.spec_from_file_location('pg', ROOT / '.claude/hooks/publish_guard.py'); pg = importlib.util.module_from_spec(spec); spec.loader.exec_module(pg)
check('publish_guard mask hides a key', fake not in pg.mask('x ' + fake) and '[masked]' in pg.mask('x ' + fake))
spec = importlib.util.spec_from_file_location('spx', ROOT / '.githooks/secret_patterns.py'); sp = importlib.util.module_from_spec(spec); spec.loader.exec_module(sp)
check('the Python reader finds every one of the shapes (it agrees with the shell reader)', all(sp.find(c) for n, c in SHAPES), [n for n, c in SHAPES if not sp.find(c)])
check('the Python reader has no false alarm on the false-alarm cases', not [n for n, c in FALSE_ALARMS if sp.find(c)], [n for n, c in FALSE_ALARMS if sp.find(c)])
# ops/asks.yaml is also guarded by its own commit rule (a message saying why), so the pre-commit hook cannot stand in for it: read it with both readers
o = subprocess.run(['bash', '-c', f'. {ROOT}/.githooks/secret_patterns.sh; secret_scan < {ROOT}/ops/asks.yaml; echo "scan=$?"'], capture_output=True, text=True)
check('no false alarm: the real ops/asks.yaml (shell reader)', 'scan=1' in o.stdout, o.stdout + o.stderr)
check('no false alarm: the real ops/asks.yaml (Python reader)', not sp.find((ROOT / 'ops/asks.yaml').read_text()))
tracked = subprocess.run(['git', '-C', str(ROOT), 'ls-files', '-z'], capture_output=True, text=True).stdout.split('\0')
hits = []
for f in tracked:
    fp = ROOT / f
    if not f or not fp.is_file() or fp.stat().st_size > 2_000_000: continue
    try: txt = fp.read_text()
    except (UnicodeDecodeError, OSError): continue
    for n, line in enumerate(txt.splitlines(), 1):
        if sp.find(line): hits.append(f'{f}:{n}')
check('the scan over every tracked file finds nothing (G20; files named in the review: integrations/SECRETS.md, ops/asks.yaml)', not hits, hits[:10])
check('the list has no comment or blank lines (one pattern per line: every reader takes every line)', all(l.strip() and not l.startswith('#') for l in (ROOT / '.githooks/secret-patterns.txt').read_text().splitlines()))

# 3 .gitleaks.toml is generated from the list: it must agree, and the checker must notice a disagreement
toml = tomllib.loads((ROOT / '.gitleaks.toml').read_text())
check('.gitleaks.toml carries every pattern of the shared list, in order', [r['regex'] for r in toml['rules']] == sp.patterns(), 'run python3 .githooks/gen_gitleaks.py')
chk = subprocess.run([sys.executable, str(ROOT / '.githooks/gen_gitleaks.py'), '--check'], capture_output=True, text=True)
check('gen_gitleaks.py --check passes on this repo', chk.returncode == 0, chk.stdout)
t3 = pathlib.Path(tempfile.mkdtemp()); shutil.copytree(ROOT / '.githooks', t3 / '.githooks'); shutil.copy(ROOT / '.gitleaks.toml', t3 / '.gitleaks.toml')
with open(t3 / '.githooks/secret-patterns.txt', 'a') as h: h.write('zz-new-shape-[0-9]{9}\n')
chk = subprocess.run([sys.executable, str(t3 / '.githooks/gen_gitleaks.py'), '--check'], capture_output=True, text=True)
check('a pattern added to the list but not to .gitleaks.toml FAILS the check', chk.returncode == 1 and 'does not match' in chk.stdout, chk.stdout)
shutil.rmtree(t3)

print('\nShape table (blocked by the pre-commit hook):'); [print(f'  {n}: {v}') for n, v in table]
print('\n'.join(fails) if fails else 'secrets: all passed'); sys.exit(1 if fails else 0)
