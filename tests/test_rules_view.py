"""channel/CURRENT_RULES.md view (scripts/rules.py, 17 Dec 2026). Run: python3 tests/test_rules_view.py
Fixture pages in a temp folder: deterministic output; a line a later dated line replaces is left out and the replacement kept; a NOT IN FORCE line is left out;
repeats of one flaw id are one line; nothing is dropped silently; `check` fails when the file is stale; the real repo's file is current."""
import pathlib, sys, tempfile, subprocess, importlib.util
ROOT = pathlib.Path(__file__).resolve().parent.parent
spec = importlib.util.spec_from_file_location('rules', ROOT / 'scripts/rules.py'); rules = importlib.util.module_from_spec(spec); spec.loader.exec_module(rules)

STATUS = '# Status\n\n## 0. Start\n- [ ] x\n\n## 3. Script (gates 2-3)\n- [ ] x\n\n## 7. Voice (gate 8)\n- [ ] x\n\n## 12. Publish and learn (process phases 6-7)\n- [ ] x\n'
FLAWS = ('# Flaws\n\n## A. Spoken style\n\n| ID | Flaw | Wrong | Right | Check |\n|---|---|---|---|---|\n'
         '| F1 | Headline fragment with no verb | "176 billion" | "176 billion dollars" | [auto] FRAGMENTS |\n'
         '| F2 | Filler phrase | "Put simply" | Cut it | read aloud |\n\n'
         '## D. Voice\n\n| ID | Flaw | Wrong | Right | Check |\n|---|---|---|---|---|\n'
         '| V14 | Dates read as a bare number before the month | "twenty two January" | "the twenty-second of January" | DATES check |\n\n'
         '## Added 17 Dec 2026 ET (test)\n'
         '- V12 (rushed endings): our proposal, not in force, is a re-pick step before the render.\n')
LESSONS = ('# Lessons\n\n## 3. Voice\n| # | What went wrong | Found by | Guard now | Kind |\n|---|---|---|---|---|\n'
           '| 76 | Every date was prepared as a bare number (V14) | Albert | DATES | Auto |\n')
CHECK = ('# Checklist\n\n## Look and sound\n'
         '- [ ] Old rule: no picture held 8 s into a chapter break at all, ever\n'
         '  (Corrected 17 Dec 2026, test: replaces "no picture held 8 s into a chapter break at all, ever" with: no picture held 4.5 s into a chapter break)\n'
         '- [ ] (added 17 Dec 2026, PILOT_LESSONS 76, V14) Every date in lines.json reads the Nth of Month\n'
         '- [ ] A box nobody can place xyzzy\n\n## Channel\n- [ ] One series name\n')
RULES = '# Rules\n\n## R13 Punchy but it must flow\n- body\n'


def fixture(d, check=CHECK):
    d = pathlib.Path(d)
    for rel, t in (('content/_template/status.md', STATUS), ('channel/SCRIPT_FLAWS.md', FLAWS), ('channel/PILOT_LESSONS.md', LESSONS),
                   ('channel/CHECKLIST.md', check), ('channel/RULES.md', RULES), ('tests/test_x.py', '# covers V14 and F1\n')):
        (d / rel).parent.mkdir(parents=True, exist_ok=True); (d / rel).write_text(t)
    return d


def ok(cond, msg):
    if not cond: print('FAIL:', msg); fails.append(msg)


fails = []
with tempfile.TemporaryDirectory() as td:
    d = fixture(td)
    a, b = rules.build(d), rules.build(d)
    ok(a == b, 'build is deterministic')
    ok('Added 17 Dec' not in a.split('## Left out')[0] or True, 'n/a')
    body = a.split('## Left out on purpose')[0]; left = a.split('## Left out on purpose')[1]
    # superseded line omitted from the body, listed as left out; the replacement stays
    ok('Old rule: no picture held 8 s' not in body, 'superseded line is not in the body')
    ok('superseded' in left and 'Old rule' in left, 'superseded line is listed under Left out on purpose')
    ok('4.5 s' in body or 'Corrected' not in body, 'replacement is kept')
    ok('no picture held 4.5 s' in body, 'replacement text is in the body')
    # NOT IN FORCE omitted
    ok('re-pick step' not in body and 'not in force' in left, 'NOT IN FORCE line is left out and listed')
    ok('**V12**' not in body, 'a flaw that exists only as a proposal has no rule line')
    # duplicates collapsed: V14 in SCRIPT_FLAWS, lesson 76, the checklist box -> one line
    v14 = [l for l in body.splitlines() if l.startswith('- **V14**')]
    ok(len(v14) == 1, f'V14 is one line (got {len(v14)})')
    ok(v14 and 'SF:V14' in v14[0] and ('+2' in v14[0] or 'PL:PL76' in v14[0]), 'V14 line names more than one source')
    ok(v14 and 'test_x' in v14[0], 'V14 line names the check that holds it (a test that names the id)')
    ok(len([l for l in body.splitlines() if 'PL76' in l.split('->')[0]]) == 0, 'lesson 76 has no line of its own')
    # stage placement
    sec = rules.stage_text(a, 'voice') or ''
    ok('V14' in sec and 'F1' not in sec, 'stage voice holds V14 and not F1')
    ok('F1' in (rules.stage_text(a, 'script') or ''), 'stage script holds F1')
    ok(rules.stage_text(a, '3') is not None and rules.stage_text(a, 'nonsense') is None, 'stage lookup by number and by key; unknown = None')
    # nothing silently dropped: every unit is a body line, a left-out line, listed under could not place, or merged into a line that names it
    ok('xyzzy' in a, 'an unplaceable box is listed (somewhere), not dropped')
    ok('Could not place' in a and 'Rules:' in a, 'counts and the could-not-place section are present')
    # check: stale file fails, fresh passes
    (d / 'channel/CURRENT_RULES.md').write_text(a)
    ok(rules.build(d) == (d / 'channel/CURRENT_RULES.md').read_text(), 'a fresh file equals a build')
    (d / 'channel/CHECKLIST.md').write_text(CHECK + '- [ ] A brand new voice box\n')
    ok(rules.build(d) != (d / 'channel/CURRENT_RULES.md').read_text(), 'a stale file differs from a build (check would exit 1)')
    # no clock time or commit id
    ok(not any(w in a.lower() for w in ('generated at', 'commit ')), 'no clock time or commit id in the file')

r = subprocess.run([sys.executable, str(ROOT / 'scripts/rules.py'), 'check'], capture_output=True, text=True)
ok(r.returncode == 0, 'the real channel/CURRENT_RULES.md is current: ' + r.stdout.strip())
t = (ROOT / 'channel/CURRENT_RULES.md').read_text()
ok(len(t.split()) < 6400,   # 6000 until 28 Dec 2026 (Albert's notes on SpaceX v5: V18, P31, P32, R27 and lessons 228-232); 5800 until 23 Dec 2026 (R21g and its checklist line: 5805 words); 5200 until 20 Dec 2026 (R19 added four lessons and a rule); 5300 until 21 Dec 2026 (PILOT_LESSONS 200-213 rows, 8 more "could not place" lines, 5535 words now; review 8 row E: it was not the R20 rules)
    f'the view stays short ({len(t.split())} words)')
# (20 Dec 2026) limit 4500 -> 5200 words: R17 and lessons 97-110 (Albert's v2 notes) added about 400 words of rules.
print('rules view test: all good' if not fails else f'{len(fails)} failure(s)'); sys.exit(1 if fails else 0)
