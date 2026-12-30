"""visuals/scene.yaml: the little that differs from video to video in a scene film. Every key is required: a missing one is said by name, never guessed."""
import pathlib, sys
try: import yaml
except ImportError:      # the pinned render venv has no PyYAML; the same Python's user packages do
    import site; sys.path.append(site.getusersitepackages()); import yaml

FILE = 'visuals/scene.yaml'
TEXT_TYPES = ('figure', 'sum', 'date', 'name', 'label', 'key phrase')
REQUIRED = {
    'picture_prefix': 'the first part of a new picture name, e.g. ab -> ab_p03_01',
    'hook_title': 'the title of the YouTube chapter at 0:00',
    'words_per_second': 'the speed used to estimate times before the voice exists',
    'end.tail_s': 'seconds the last picture holds after the last word, 0 to 20',
    'end.line': 'the one quiet line in that tail ("" for none)',
    'colours.text': 'colour of the words over a picture, by their type: ' + ', '.join(TEXT_TYPES),
    'colours.takeaway.number': 'colour of the line under a graphic when it is a figure, sum or date',
    'colours.takeaway.other': 'colour of that line otherwise',
    'colours.series': 'colours of the bars of a small chart, in order (a list)',
    'colours.payers': 'colours of the cards of a who-paid graphic, in order (a list)',
}

def load(video):
    """-> the settings of VIDEO_DIR; exits with a plain message when the file or a key is missing."""
    f = pathlib.Path(video) / FILE
    if not f.is_file(): sys.exit(f'SCENE SETTINGS: {f} is missing. A new video gets one with: python3 pipeline/render/scene/new_video.py content/<folder> --hook-paragraphs N --prefix ab --hook-title "..."')
    d = yaml.safe_load(f.read_text()) or {}
    def has(key):
        x = d
        for k in key.split('.'):
            if not isinstance(x, dict) or x.get(k) is None: return False
            x = x[k]
        return True
    missing = [k for k in REQUIRED if not has(k)]
    if not missing: missing = [f'colours.text.{t}' for t in TEXT_TYPES if t not in d['colours']['text']] + [f'colours.{k}' for k in ('series', 'payers') if not d['colours'][k]]
    if missing: sys.exit(f'SCENE SETTINGS: {f} has no ' + '; '.join(f'"{k}" ({REQUIRED.get(k, REQUIRED.get(k.rsplit(".", 1)[0], "needed"))})' for k in missing))
    return d
