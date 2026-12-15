"""One place that says how many script paragraphs are the hook of a video (review 05 finding 1, 14 Dec 2026).
The count is read from the video's OWN files, never defaulted: visuals/spec.py HOOK_PARAGRAPHS and the rows of voice/lines.json
whose section is 'Hook'. If both exist they must agree; if neither exists, or an override disagrees, it stops with one line.
usage: python3 pipeline/voice/hookcount.py content/<video>      (prints the count)"""
import json, pathlib, re, sys


class HookCountError(SystemExit):
    pass


def from_rows(rows):
    """Number of hook paragraphs according to lines.json / sentences.json rows (sec == 'Hook'), or None when no row says Hook."""
    ps = sorted({r['p'] for r in rows if r.get('sec') == 'Hook'})
    if not ps: return None
    if ps != list(range(len(ps))): raise HookCountError(f'HOOK COUNT: the Hook rows are paragraphs {ps}, not 0..{len(ps) - 1}: fix the script sections')
    return len(ps)


def from_spec(spec_path):
    p = pathlib.Path(spec_path)
    if not p.exists(): return None
    m = re.search(r'^HOOK_PARAGRAPHS\s*=\s*(\d+)', p.read_text(), re.M)
    return int(m.group(1)) if m else None


def hook_count(video=None, rows=None, spec_path=None, override=None):
    """The hook paragraph count for a video folder (or explicit rows / spec path). Fails loudly when sources disagree or none exist."""
    if video is not None:
        video = pathlib.Path(video)
        spec_path = spec_path or video / 'visuals/spec.py'
        if rows is None and (video / 'voice/lines.json').exists(): rows = json.load(open(video / 'voice/lines.json'))
    found = {}
    if rows is not None and from_rows(rows) is not None: found['lines.json Hook rows'] = from_rows(rows)
    if spec_path and from_spec(spec_path) is not None: found['spec.py HOOK_PARAGRAPHS'] = from_spec(spec_path)
    if override is not None: found['argument'] = int(override)
    if not found:
        raise HookCountError('HOOK COUNT: the video says nowhere how many paragraphs are the hook (no HOOK_PARAGRAPHS in visuals/spec.py, no section "Hook" in voice/lines.json): add HOOK_PARAGRAPHS to spec.py')
    if len(set(found.values())) > 1:
        raise HookCountError('HOOK COUNT: the sources disagree: ' + ', '.join(f'{k} = {v}' for k, v in found.items()) + ': make them equal (spec.py HOOK_PARAGRAPHS, the Hook section of script.md, then run prep_lines.py again)')
    return next(iter(found.values()))


if __name__ == '__main__':
    if len(sys.argv) != 2: sys.exit(__doc__)
    print(hook_count(sys.argv[1]))
