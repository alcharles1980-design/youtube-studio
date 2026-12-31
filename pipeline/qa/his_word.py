"""THE ONE RULE for every check that lets Albert's yes stand in for a result (30-31 Dec 2026). His yes counts only when it is
  1. for the same video,
  2. on the exact box that names that check (written there, and backed by a memory/APPROVALS.md row recorded for that box, with no later "no" or "not yet"),
  3. said after the thing it accepts was saved (git commit time; uncommitted is "now"; a history that cannot be read accepts nothing;
     on the same day only a ledger row whose source gives the time, "30 Dec 2026 20:43 ET", can show it),
  4. and it expires at any later change to what it accepted (the same comparison, made again on every run).
Every such reader calls yes_for(). The one exception is his own (18 Dec 2026): a SCRIPT edited after he accepted it stays accepted while a current
passing fact review covers the new text (contract_check._accepted_after, versions.review_status 'current-accepted')."""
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


def yes_for(video, box_text, paths):
    """-> (date, words) of his newest yes on the box with this text that accepts `paths` of this video as they are now, else None (the rule at the top)."""
    v = pathlib.Path(video).resolve(); found = []
    if not box_text: return None
    rows = [r for r in approve.in_force(engine.ledger_rows()) if r['video'] == v.name and r['yn'] == 'yes' and engine.row_names_box(r, box_text)]
    since = changed_at(v, paths)
    for d, words in engine.albert_words(box_text):
        mine = [r for r in rows if r['date'] == engine.day_text(d) and engine._norm(r['words']) == engine._norm(words)]
        if mine and not_before(v, d, words, since, mine): found.append((d, words))
    return max(found, key=lambda x: x[0]) if found else None


def drawn_from(video, paths):
    """`paths`, plus voice/sentences.json for a film without visuals/SCENES.yaml: its picture code (visuals/spec.py, scenes.py) places pictures by those lines."""
    return tuple(paths) if (pathlib.Path(video) / 'visuals/SCENES.yaml').is_file() else (*paths, 'voice/sentences.json')


def plan_paths(video):
    """The picture plan of this film. Without SCENES.yaml the plan is written in code, so spec.py and scenes.py are part of it."""
    return PLAN if (pathlib.Path(video) / 'visuals/SCENES.yaml').is_file() else drawn_from(video, (*PLAN, 'visuals/spec.py', 'visuals/scenes.py'))


def box_yes(video, check):
    """-> (date, words) of his yes on the check's own box (BOXES[check]) of status.md for the picture plan as it is now, else None."""
    v = pathlib.Path(video).resolve(); f = v / 'status.md'
    if not f.is_file(): return None
    found = []
    for line in f.read_text().splitlines():
        b = re.match(r'\s*- \[( |x|X|~)\] (.*)', line)
        if b and re.sub(r'[`*]', '', b.group(2)).startswith(BOXES[check]):
            word = yes_for(v, b.group(2), plan_paths(v))
            if word: found.append(word)
    return max(found, key=lambda x: x[0]) if found else None


def quote(word): return f'Albert ({engine.day_text(word[0])}): "{word[1][:60]}"'
