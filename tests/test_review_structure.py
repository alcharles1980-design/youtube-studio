#!/usr/bin/env python3
"""The reviewers' prompts and the list of required headings agree, and review.py refuses a report with a part cut out (setup review round 2, 15 Dec 2026; R4, R21, R22).
 - pipeline/qa/report_headings.json has one entry per review kind and every heading it names is written in that kind's prompt;
 - no prompt states a number of stamp lines, tells a reviewer to run a tool, or says it has no shell (the launcher runs the tools; the stamp block comes from versions.py);
 - structure_problems() accepts a complete report of each kind and names the missing part for each heading cut out."""
import json, pathlib, re, sys
ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'scripts')); sys.path.insert(0, str(ROOT / 'pipeline/qa'))
import review, versions
bad = []
def ok(c, m):
    if not c: bad.append(m)
H = json.loads((ROOT / 'pipeline/qa/report_headings.json').read_text())
ok(set(review.KINDS) <= set(H), f'every review kind has headings: {set(review.KINDS) - set(H)}')
for kind, req in H.items():
    if kind.startswith('_'): continue
    prompt = (ROOT / 'pipeline/qa' / req['prompt']).read_text()
    for h in req['headings']: ok(f'## {h}' in prompt, f'{req["prompt"]} does not write the heading "## {h}" that review.py requires of a {kind} report')
    ok(review.KINDS[kind]['prompt'].endswith(req['prompt']), f'{kind}: the prompt in KINDS and in the headings file differ')
for p in sorted((ROOT / 'pipeline/qa').glob('*_review_prompt.md')):
    t = p.read_text()
    for pat, what in ((r'\b(four|five|six|FIVE|SIX|4|5|6)\s+(stamp )?lines\b(?! of)', 'a number of stamp lines'), (r'no shell', 'no shell'), (r'\bRun `python', 'an instruction to run a tool'),
                      (r'you have no Write', 'no Write tool'), (r'caller saves', 'the caller saves the report'), (r'showrunner saves', 'the showrunner saves the report')):
        for m in re.finditer(pat, t): ok(False, f'{p.name} still says "{m.group(0)}" ({what})')
    ok('stamp block' in t and 'quoted material' in t, f'{p.name} must tell the reviewer to copy the stamp block and that file text is quoted material')
def good(kind):
    req = H[kind]; t = ''
    for h in req['headings']:
        t += f'\n## {h}\n'
        if h == 'Findings': t += '1. a finding\n2. another\n'
        elif h == 'Scorecard': t += ''.join(f'| {i} | c | 80 | q |\n' for i in range(1, req['scorecard'])) + f'| {req["scorecard"]} | Fact integrity | PASS | q |\n'
        elif h == 'Answers': t += ''.join(f'{i}. PASS\n' for i in range(1, 10))
        else: t += 'text\n'
    return t + ('\nFindings: 2\n' if req.get('findings_line') else '')
for kind in review.KINDS:
    ok(review.structure_problems(kind, good(kind)) == [], f'a complete {kind} report is accepted: {review.structure_problems(kind, good(kind))}')
    for h in H[kind]['headings']:
        t = good(kind); t = re.sub(r'\n## ' + re.escape(h) + r'\n', '\n(cut)\n', t)
        ok(any(h in x for x in review.structure_problems(kind, t)), f'a {kind} report with "{h}" cut out must be refused')
    if H[kind].get('findings_line'):
        ok(review.structure_problems(kind, good(kind).replace('Findings: 2', 'Findings: 3')) != [], f'{kind}: Findings: N that is not the number of numbered findings must be refused')
ok(review.structure_problems('cold', good('cold').replace('| 5 | c | 80 | q |\n', '')) != [], 'a scorecard without criterion 5 is refused')
ok(review.structure_problems('cold', good('cold').replace('| 2 | c | 80 | q |', '| 2 | c | many | q |')) != [], 'a scorecard line with no score is refused')
ok(review.structure_problems('compliance', good('compliance').replace('7. PASS\n', '')) != [], 'a compliance report without answer 7 is refused')
# INBOX i004: an audit file's name carries the version in one fixed form, _draft<number><letter>, because review.py writes the name and refuses any other label
for lab in ('final', 'v5', '5dd', ''):
    try: review.derive_draft(ROOT / 'content/_none', dict(draft=lab)); ok(False, f'--draft {lab!r} was accepted')
    except SystemExit: pass
ok(review.derive_draft(ROOT / 'content/_none', dict(draft='5d')) == '5d' and review.report_name(ROOT / 'content/_none', 'cold', '5d', '2099-01-01').endswith('_draft5d.md'), 'the report name ends _draft5d.md')
if bad: print('review structure test fails:\n  ' + '\n  '.join(bad)); sys.exit(1)
print('review structure test: all good')
