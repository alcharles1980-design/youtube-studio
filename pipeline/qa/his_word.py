"""Albert's yes on a box, read by the check that box runs (30 Dec 2026, SpaceX v7: he had accepted the points in recorded words and contract_check still failed them).

One way only for his word to count: the one written form on the status.md box that NAMES the check, backed by a memory/APPROVALS.md row recorded for that box
(engine.albert_word's ledger test; a typed line, an agent's note or a word copied from another box counts for nothing), still standing (no later "no" or "not yet"),
and not older than the last change of what it accepts (git commit time; an uncommitted change is "now"; a history that cannot be read accepts nothing).
On the same day the time counts too, when the ledger row's source gives it ("30 Dec 2026 20:43 ET")."""
import datetime, pathlib, re, subprocess, sys

REPO = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / 'scripts'))
import clock, engine, approve

# the picture plan: what is shown, in what order, with what drawn on it. Builder code under visuals/ is not the plan (merging main changes it without moving a picture);
# the pictures gate, which judges the screens themselves, asks about all of visuals/ (changed_at's default).
PLAN = tuple(f'visuals/{n}' for n in ('SCENES.yaml', 'v5/graphics.yaml', 'shots.json', 'imagery_plan.json', 'media_manifest.json'))
LABEL_END = re.compile(r' Albert \(| +\(asked| +\(his topic message| +\[rounds when recorded')


def changed_at(video, paths=('visuals',)):
    """-> when `paths` of this video last changed (aware datetime, ET), or None when git cannot say."""
    git = lambda *a: subprocess.run(['git', '-C', str(video), *a, '--', *map(str, paths)], capture_output=True, text=True, timeout=60)
    try:
        dirty, log = git('status', '--porcelain'), git('log', '-1', '--format=%cI')
        if dirty.returncode or log.returncode: return None
        if dirty.stdout.strip(): return clock.now()
        return datetime.datetime.fromisoformat(log.stdout.strip()).astimezone(clock.TZ) if log.stdout.strip() else None
    except (OSError, ValueError, subprocess.SubprocessError): return None


def not_before(video, day, words, since, rows=None):
    """True when his yes (`day`, `words`) is not older than `since`."""
    if since is None or day < since.date(): return False
    if day > since.date(): return True
    text = engine.day_text(day)
    for r in (rows if rows is not None else engine.ledger_rows()):
        if r['video'] == pathlib.Path(video).name and r['date'] == text and r['yn'] == 'yes' and engine._norm(r['words']) == engine._norm(words):
            m = re.search(re.escape(text) + r',? (\d{1,2}):(\d{2}) ET', r['source'])
            if m and (int(m.group(1)), int(m.group(2))) < (since.hour, since.minute): return False
    return True


def box_yes(video, name, paths=PLAN):
    """-> (date, words) of his newest standing yes on a box of status.md whose text holds `name`, dated on or after the last change of `paths`; else None."""
    v = pathlib.Path(video).resolve(); f = v / 'status.md'
    if not f.is_file(): return None
    since = changed_at(v, paths)
    rows = approve.in_force(engine.ledger_rows()); found = []
    for line in f.read_text().splitlines():
        b = re.match(r'\s*- \[( |x|X|~)\] (.*)', line)
        if not b or name not in b.group(2): continue
        text = b.group(2); plain = re.sub(r'[`*]', '', text)
        for d, words in engine.albert_words(text):
            mine = [r for r in rows if r['video'] == v.name and r['date'] == engine.day_text(d) and r['yn'] == 'yes' and engine._norm(r['words']) == engine._norm(words)
                    and plain.startswith(LABEL_END.split(r['box'])[0].strip())]      # recorded for THIS box
            if mine and not_before(v, d, words, since, mine): found.append((d, words))
    return max(found, key=lambda x: x[0]) if found else None


def quote(word): return f'Albert ({engine.day_text(word[0])}): "{word[1][:60]}"'
