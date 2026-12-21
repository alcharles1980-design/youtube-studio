"""A review launch commits its own row (rounds are counted when launched). That commit must work on a machine where git has NO
name or email set (15 Dec 2026: GitHub's runner has none; `review.py launch` was refused there and two tests failed only on GitHub).
The tool commits under the repo's standard name for tool commits, so it does not depend on the machine's git settings.
Run: python3 tests/test_review_no_identity.py"""
import os, pathlib, sys, tempfile
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from review_fixture import Scratch, git, sh

fails = []
T = Scratch(); S = T.S
home = tempfile.mkdtemp()                                   # an empty home: no ~/.gitconfig
env = {k: v for k, v in os.environ.items() if not k.startswith('GIT_')}
env.update(HOME=home, XDG_CONFIG_HOME=home, GIT_CONFIG_NOSYSTEM='1', GIT_CONFIG_GLOBAL=os.devnull)
env['YS_TEST_NO_PRECHECK'] = '1'   # 20 Dec 2026: launch needs a precheck stamp; this test is about git identity, not the precheck (test_speedup_precheck covers that)
who = sh(['git', 'config', 'user.name'], S, env=env)
if who.stdout.strip(): fails.append('setup: this scratch repo still sees a git name: ' + who.stdout.strip())
r = sh([sys.executable, 'scripts/review.py', 'launch', 'fact', 'content/x', '--draft', '1'], S, env=env)
if r.returncode != 0: fails.append('launch was refused on a machine with no git name or email: ' + (r.stderr or r.stdout)[-300:])
rows = T.rows()
if not any(x.get('verdict') == 'LAUNCHED' for x in rows): fails.append('no LAUNCHED row in the gate log after the launch')
log = git(S, 'log', '-1', '--format=%s').stdout.strip()
if not log.startswith('review launch:'): fails.append('the launch row was not committed (last commit: ' + log + ')')
if git(S, 'status', '--short', '--', 'evals/gate_log.csv').stdout.strip(): fails.append('evals/gate_log.csv is left uncommitted')
print('\n'.join(fails) if fails else 'review launch with no git identity: the launch row is committed')
sys.exit(1 if fails else 0)
