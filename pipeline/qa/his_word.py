"""Albert's yes on a box, read by the check that box runs (30 Dec 2026, SpaceX v7: he had accepted the points in recorded words and contract_check still failed them).

One way only for his word to count: the one written form on the check's OWN box of status.md (BOXES: the box's text starts with that label, so a check's name typed
in a note or on another box counts for nothing), backed by a memory/APPROVALS.md row recorded for that box, still standing (no later "no" or "not yet"),
and not older than the last change of what it accepts (git commit time; an uncommitted change is "now"; a history that cannot be read accepts nothing).
On the same day it counts only when a matching ledger row's source gives the time ("30 Dec 2026 20:43 ET") and that time is not before the change."""
import datetime, pathlib, re, subprocess, sys

REPO = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / 'scripts'))
import clock, engine, approve

# the picture plan: what is shown, in what order, with what drawn on it. Builder code under visuals/ is not the plan (merging main changes it without moving a picture);
# the pictures gate, which judges the screens themselves, asks about all of visuals/ (changed_at's default).
PLAN = tuple(f'visuals/{n}' for n in ('SCENES.yaml', 'v5/graphics.yaml', 'shots.json', 'imagery_plan.json', 'media_manifest.json'))
# the one box of status.md that answers each check: the box's text (without ** and backticks) STARTS with this label
BOXES = {'shot_kind': 'art-director PILOT_LESSONS 182 -> every picture labelled; framing and kind rotate (shot_kind)',
         'SCENE-UNMEASURED': 'Albert drops SCENE-UNMEASURED for this film'}


def changed_at(video, paths=('visuals',)):
    """-> when `paths` of this video last changed (aware datetime, ET), or None when git cannot say."""
    git = lambda *a: subprocess.run(['git', '-C', str(video), *a, '--', *map(str, paths)], capture_output=True, text=True, timeout=60)
    try:
        dirty, log = git('status', '--porcelain'), git('log', '-1', '--format=%cI')
        if dirty.returncode or log.returncode: return None
        if dirty.stdout.strip(): return clock.now()
        return datetime.datetime.fromisoformat(log.stdout.strip()).astimezone(clock.TZ) if log.stdout.strip() else None
    except (OSError, ValueError, subprocess.SubprocessError): return None


def rounds_rows(video, kind):
    """-> the ledger rows recorded for the rounds box of this kind's section: a time is never taken from another box's row."""
    v = pathlib.Path(video); text = engine.decision_text(v, engine.ROUNDS_BOX[kind][0])
    if not text: return []
    head = re.sub(r'[`*]', '', approve.FORM.sub('', text))[:40]
    return [r for r in engine.ledger_rows() if r['video'] == v.name and r['box'].startswith(head)]


def not_before(video, day, words, since, rows):
    """True when his yes (`day`, `words`) is not older than `since`. rows: the ledger rows of the box it was said on. Same day: a readable, not-future time or nothing."""
    if since is None or day < since.date(): return False
    if day > since.date(): return True
    text = engine.day_text(day); now = clock.now()
    for r in rows:
        if r['video'] == pathlib.Path(video).name and r['date'] == text and r['yn'] == 'yes' and engine._norm(r['words']) == engine._norm(words):
            for h, m in re.findall(re.escape(text) + r',? (\d{1,2}):(\d{2}) ET', r['source']):
                if int(h) < 24 and int(m) < 60 and (since.hour, since.minute) <= (int(h), int(m)) and (day < now.date() or (int(h), int(m)) <= (now.hour, now.minute)): return True
    return False


def box_yes(video, check, paths=PLAN):
    """-> (date, words) of his newest standing yes on the check's own box (BOXES[check]) of status.md, dated on or after the last change of `paths`; else None."""
    v = pathlib.Path(video).resolve(); f = v / 'status.md'
    if not f.is_file(): return None
    since = changed_at(v, paths); label = BOXES[check]
    rows = approve.in_force(engine.ledger_rows()); found = []
    for line in f.read_text().splitlines():
        b = re.match(r'\s*- \[( |x|X|~)\] (.*)', line)
        if not b or not re.sub(r'[`*]', '', b.group(2)).startswith(label): continue
        for d, words in engine.albert_words(b.group(2)):
            # the row is the one recorded for THIS box: approve.py cuts its label at 90 characters
            mine = [r for r in rows if r['video'] == v.name and r['date'] == engine.day_text(d) and r['yn'] == 'yes' and engine._norm(r['words']) == engine._norm(words)
                    and len(r['box']) >= min(89, len(label)) and r['box'][:len(label)] == label[:len(r['box'])]]
            if mine and not_before(v, d, words, since, mine): found.append((d, words))
    return max(found, key=lambda x: x[0]) if found else None


def quote(word): return f'Albert ({engine.day_text(word[0])}): "{word[1][:60]}"'
