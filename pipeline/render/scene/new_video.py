"""new_video.py: the empty, valid start of a scene film in a video folder: the settings file and the stubs. No code is copied: the stubs call pipeline/render/scene/.
usage: python3 pipeline/render/scene/new_video.py content/<folder> --hook-paragraphs N --prefix ab --hook-title "..."
Then: write visuals/parts/*.yaml, join_scenes.py, voice, build_page.py. A file that is still content/_template's own copy (what
`engine.py start` puts in the folder) is replaced; any other existing file stops the run with nothing written."""
import argparse, json, pathlib, re, sys

SETTINGS = '''# What differs from video to video in this scene film (pipeline/render/scene/scene_settings.py names every key).
picture_prefix: {prefix}
hook_title: {title}
words_per_second: 2.7
end:
  tail_s: 8
  line: Most pictures in this video are illustrations made with AI.
colours:
  text: {{figure: yellow, sum: yellow, date: orange, name: lime, label: cyan, key phrase: cyan}}
  takeaway: {{number: yellow, other: cyan}}
  series: [cyan, yellow, lime, orange]
  payers: [cyan, violet, lime, orange, yellow, pink]
'''
SPEC = '''"""What is on screen, for the checks: visuals/SCENES.yaml, read by the shared pipeline/render/scene/scene_spec.py. Only the two constants below are this video's."""
import pathlib, sys

BUILDER = 'visuals/v5/build_scenes.py'
HOOK_PARAGRAPHS = {hook}

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3] / 'pipeline/render/scene'))
from scene_spec import load
P, SPEC, HOOK = load(pathlib.Path(__file__).resolve().parent, HOOK_PARAGRAPHS)
'''
HOOK_PAGE = '''"""The hook page. usage: python hook_page.py VIDEO_DIR WORK_DIR  ->  WORK_DIR/hook.html (render_video.py films it). The screen words are in visuals/SCENES.yaml."""
import pathlib, subprocess, sys

# The stretches of the hook that show a figure, in seconds of the film (pipeline/qa/opening_check.py, flaw P27: each stays 2.5 s or longer).
# Empty until the voice exists: then `python3 pipeline/render/scene/holds.py <video> <work>` fills it from the built page.
NUMBER_HOLDS = []

if __name__ == '__main__':
    video, work = pathlib.Path(sys.argv[1]).resolve(), pathlib.Path(sys.argv[2]).resolve()
    sys.exit(subprocess.call([sys.executable, str(video / 'visuals/v5/build_scenes.py'), str(video), str(work), '--hook']))
'''
SHIM = '''"""The builder is shared: pipeline/render/scene/build_scenes.py (it reads visuals/SCENES.yaml and visuals/scene.yaml). Nothing to edit here."""
import pathlib, runpy

runpy.run_path(str(pathlib.Path(__file__).resolve().parents[4] / 'pipeline/render/scene/build_scenes.py'), run_name='__main__')
'''
GRAPHICS = '''# Panels and placements the builder adds on top of visuals/SCENES.yaml, keyed '<scene>.<picture index>' or by picture name (views, ops, split,
# layout, points, screens, payer_pictures). Add a row only after looking at a still.
views: {}
'''

def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    p.add_argument('video'); p.add_argument('--hook-paragraphs', type=int, required=True, help='script paragraphs that are the hook')
    p.add_argument('--prefix', required=True, help='first part of picture names, small letters'); p.add_argument('--hook-title', required=True, help='YouTube chapter title at 0:00')
    a = p.parse_args(argv)
    video = pathlib.Path(a.video).resolve()
    if not video.is_dir(): sys.exit(f'NEW VIDEO: {video} is not a folder (python3 scripts/engine.py start makes the video folder)')
    if a.hook_paragraphs < 1: sys.exit('NEW VIDEO: --hook-paragraphs must be 1 or more')
    if not re.fullmatch(r'[a-z][a-z0-9]*', a.prefix): sys.exit('NEW VIDEO: --prefix is small letters and digits, e.g. ab')
    files = {'visuals/scene.yaml': SETTINGS.format(prefix=a.prefix, title=json.dumps(a.hook_title)), 'visuals/spec.py': SPEC.format(hook=a.hook_paragraphs),
             'visuals/hook_page.py': HOOK_PAGE, 'visuals/v5/build_scenes.py': SHIM, 'visuals/v5/graphics.yaml': GRAPHICS}
    template = pathlib.Path(__file__).resolve().parents[3] / 'content/_template'
    untouched = lambda n: (template / n).is_file() and (video / n).read_bytes() == (template / n).read_bytes()      # engine.py start copied it; nobody wrote it
    there = [n for n in files if (video / n).exists() and not untouched(n)]
    if there: sys.exit(f'NEW VIDEO: nothing written, these are already there: {", ".join(there)}')
    (video / 'visuals/parts').mkdir(parents=True, exist_ok=True)
    for name, text in files.items():
        (video / name).parent.mkdir(parents=True, exist_ok=True); (video / name).write_text(text); print('made', name)

if __name__ == '__main__': main()
