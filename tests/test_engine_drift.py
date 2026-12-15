"""engine.py check must WARN when a live video's status.md lacks a box the template has, and when audits/ holds files more than a day
newer than status.md (process audit rows 8, 9; 14 Dec 2026). Run: python3 tests/test_engine_drift.py
Fails on the old engine.py (no status_drift)."""
import importlib.util, os, pathlib, shutil, sys, tempfile, time
ROOT = pathlib.Path(__file__).resolve().parent.parent
spec = importlib.util.spec_from_file_location('engine', ROOT / 'scripts/engine.py'); eng = importlib.util.module_from_spec(spec); spec.loader.exec_module(eng)
fails = []
with tempfile.TemporaryDirectory() as d:
    d = pathlib.Path(d); (d / '_template').mkdir(); shutil.copy(ROOT / 'content/_template/status.md', d / '_template/status.md')
    eng.CONTENT = d
    v = d / '2026-01-01-case'; (v / 'audits').mkdir(parents=True)
    tpl = (d / '_template/status.md').read_text()
    # a copy of the template with one box reworded to a different first 40 letters and one removed, folder names filled in
    lines = [l for l in tpl.splitlines() if 'Pinned comment written' not in l]
    lines = [l.replace('<folder>', '2026-01-01-case').replace('<slug>', 'case') for l in lines]
    (v / 'status.md').write_text('\n'.join(lines) + '\n')
    _, boxes = eng.parse_status(v / 'status.md')
    missing, newer = eng.status_drift(v, boxes)
    if len(missing) != 1 or 'Pinned comment' not in missing[0]: fails.append(f'expected exactly the removed box to be missing, got {missing}')
    if newer: fails.append(f'no audit file is newer yet, got {newer}')
    a = v / 'audits' / 'fact_review.md'; a.write_text('x'); t = time.time() + 3 * 86400; os.utime(a, (t, t))
    if eng.status_drift(v, boxes)[1] != ['fact_review.md']: fails.append('an audit file 3 days newer than status.md was not reported')
    b = v / 'audits' / 'small.md'; b.write_text('x'); t2 = (v / 'status.md').stat().st_mtime + 3600; os.utime(b, (t2, t2))
    if 'small.md' in eng.status_drift(v, boxes)[1]: fails.append('a file less than a day newer was reported')
    st = eng.video_state(v)
    snap = dict(settings=dict(eng.DEFAULTS), wip=1, ready_to_upload=[], videos=[dict(st, spent=0)], formula=dict(of=0, eli5=0))
    msgs = [m for lvl, m, _ in eng.brakes(snap)[0] if lvl == 'WARN']
    if not any('lacks 1 box' in m for m in msgs) or not any('newer than status.md' in m for m in msgs): fails.append(f'brakes() did not warn: {msgs}')
    # A. section 4 ticked -> the next box is section 4b (the opening), named for the render-engineer; file order decides
    w = d / '2026-01-02-open'; (w / 'audits').mkdir(parents=True)
    out, sec = [], None
    for l in lines:
        h = eng.re.match(r'## (\d+)([a-z]?)\.', l)
        if h: sec = int(h.group(1)) + (0.5 if h.group(2) else 0)
        out.append(l.replace('- [ ]', '- [x]') if sec is not None and sec <= 4 else l)
    (w / 'status.md').write_text('\n'.join(out).replace('<stage>', 'script cold review (gate 4)').replace('<who / what>', 'Claude') + '\n')
    st4 = eng.video_state(w)
    if not str(st4.get('stage', '')).startswith('4b.') or 'render-engineer' not in str(st4.get('agent')) or 'pening' not in st4.get('stage', ''): fails.append(f"section 4 ticked: next should be 4b / render-engineer / opening, got {st4.get('stage')} / {st4.get('agent')}")
    if any(b['sec'] == 4 and b['state'] == 'open' for b in eng.parse_status(w / 'status.md')[1]): fails.append('test setup: section 4 still has an open box')
    # 12. sections already passed are not reported as missing; a missing box in a later section is
    ln = [x for x in (w / 'status.md').read_text().splitlines() if 'Pinned comment written' not in x and 'Branch `video/' not in x]
    (w / 'status.md').write_text('\n'.join(ln) + '\n'); _, bx = eng.parse_status(w / 'status.md'); miss, _ = eng.status_drift(w, bx)
    if any('Branch' in m for m in miss): fails.append('a box of a section already passed (section 0) was reported as missing')
    if not any('Pinned comment' in m for m in miss): fails.append('a missing box in a later section (10) was not reported')
    # a recorded exception silences it
    (w / 'status.md').write_text((w / 'status.md').read_text() + '\n**Template drift accepted:** this video predates the opening section, agreed 14 Dec 2026\n')
    if eng.status_drift(w, bx)[0]: fails.append('an accepted template drift was still reported')
    # N12: the pilot's exemption stops at section 10: a missing package box is reported, a missing section 5-9 box is not
    pl = d / '2026-12-12-buffett-real-engine'; pl.mkdir(); pt = [l for l in lines if 'Pinned comment written' not in l and 'Branch `video/' not in l]
    (pl / 'status.md').write_text('\n'.join(l.replace('2026-01-01-case', pl.name) for l in pt) + '\n')
    f4 = w / 'f4.md'; f4.write_text('## 6. Pictures\n- [ ] Hook voiced (**Albert (14 Dec 2026):** "use the calmer take")\n')
    if any(b['albert'] for b in eng.parse_status(f4)[1]): fails.append('F4: his recorded word inside an agent box made it his box')
    _, pb = eng.parse_status(pl / 'status.md'); pm, _ = eng.status_drift(pl, pb)
    if not any('Pinned comment' in x for x in pm): fails.append('N12: the pilot exemption hid a missing box of section 10')
    if any('Branch' in x for x in pm): fails.append('N12: the pilot exemption no longer covers early sections')
    # D. the Now line names a stage that is not the computed one -> WARN; one that is -> quiet
    if not eng.now_mismatch('**Now:** research of rivals.', dict(title='Script cold review (see pipeline/qa/rivals notes) (gate 4)')): fails.append('N10: a word from a path or a parenthesis in the box title hid a Now line of another stage')
    if not eng.now_mismatch('**Now:** research gate (gate 1). **Waiting on:** Claude.', dict(title='Script cold review (gate 4)')): fails.append('a Now line of another stage was not reported')
    if eng.now_mismatch('**Now:** script cold review (gate 4). **Waiting on:** a fresh agent.', dict(title='Script cold review (gate 4)')): fails.append('a Now line naming the right stage was reported')
    if eng.now_mismatch('**Now:** <stage>. **Waiting on:** <who / what>.', dict(title='Start')): fails.append('an unfilled Now placeholder was reported')
    # the pilot's recorded exception
    pil = d / '2026-12-12-buffett-real-engine'; pil.mkdir(exist_ok=True); (pil / 'status.md').write_text('# x\n')
    if not eng.drift_accepted(pil): fails.append('the pilot has no recorded drift exception')
    # E. (15 Dec 2026, review #1/#2) a ticked Albert box needs his word in the ONE form; the same albert_word() that contract_check's gate 4 uses
    ok = ['**Albert (14 Dec 2026):** "yes"', '**Albert (9 Dec 2026):** \u201cy\u201d', 'x **Albert (13 Dec 2026):** "go ahead, but quietly"']
    no = ['Waiting for Albert to say "approved" (asked 14 Dec 2026)', 'Albert\'s "yes" pending, 14 Dec 2026', 'Ask Albert for his "yes" on 15 Dec 2026',
          'Do not proceed until Albert writes "approved" on 15 Dec 2026', 'Albert to confirm', 'Albert said yes (2026-12-14)', '**Albert (14 Dec):** "yes"',
          '**Albert (14 Dec 2026):** ""', '**Albert (31 Feb 2026):** "yes"', '**Albert (14 Dec 2026):** yes']
    for t in ok:
        if not eng.albert_word(t): fails.append(f'E: a real approval was not read: {t}')
    for t in no:
        if eng.albert_word(t): fails.append(f'E: a pending or free-form note was read as his word: {t}')
    ev = d / '2026-01-03-albert'; ev.mkdir()
    (ev / 'status.md').write_text('# x\n\n**Now:** start. **Waiting on:** Claude.\n\n## 0. Start\n- [x] **Albert said yes** to the topic (2026-12-14, "yes")\n- [x] **Albert said yes** to the title **Albert (14 Dec 2026):** "Title A"\n- [ ] more\n')
    pr = eng.video_state(ev)['problems']
    if len(pr) != 1 or 'to the topic' not in pr[0]: fails.append(f'E: the engine did not flag exactly the free-form ticked approval: {pr}')
print('\n'.join(fails) if fails else 'engine drift test: all good'); sys.exit(1 if fails else 0)
