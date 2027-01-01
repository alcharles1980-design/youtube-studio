"""The hook (script paragraphs 0 to 3): the scene page, SpaceX v7 style.
usage: python hook_page.py VIDEO_DIR WORK_DIR  ->  WORK_DIR/hook.html (render_video.py films it). The screen words are in visuals/SCENES.yaml."""
import pathlib, subprocess, sys

# The stretches of the hook that show a figure, in seconds of the film (pipeline/qa/opening_check.py, flaw P27: each stays 2.5 s or longer).
# Filled from the built page by `python3 visuals/v5/holds.py WORK/<dir>`.
NUMBER_HOLDS = [
    (4.62, 9.63, 'More than year-earlier sales'),
    (9.63, 12.18, 'About half'),
    (12.28, 14.925, 'No name'),
    (20.87, 23.418, 'Biggest customer cuts its forecast'),
    (23.418, 26.998, 'Credo blamed economy too'),
    (31.318, 34.635, 'How safe is Credo?'),
    (34.635, 37.805, 'What could bring light back?'),
]

if __name__ == '__main__':
    video, work = pathlib.Path(sys.argv[1]).resolve(), pathlib.Path(sys.argv[2]).resolve()
    subprocess.run([sys.executable, str(video / 'visuals/v5/build_scenes.py'), str(video), str(work), '--hook'], check=True)
