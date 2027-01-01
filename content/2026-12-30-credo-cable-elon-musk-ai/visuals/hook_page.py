"""The hook (script paragraphs 0 to 3): the scene page, SpaceX v7 style.
usage: python hook_page.py VIDEO_DIR WORK_DIR  ->  WORK_DIR/hook.html (render_video.py films it). The screen words are in visuals/SCENES.yaml."""
import pathlib, subprocess, sys

# The stretches of the hook that show a figure, in seconds of the film (pipeline/qa/opening_check.py, flaw P27: each stays 2.5 s or longer).
# Filled from the built page by `python3 visuals/v5/holds.py WORK/<dir>`.
NUMBER_HOLDS = [
    (4.84, 8.947, 'More than all sales a year earlier'),
    (9.047, 11.647, 'About half'),
    (11.747, 14.392, 'The report gives no name'),
    (20.13, 22.68, 'Largest customer cuts its forecast'),
    (22.78, 26.26, 'A weak economy also hurt'),
    (30.72, 33.37, 'How safe is Credo?'),
]

if __name__ == '__main__':
    video, work = pathlib.Path(sys.argv[1]).resolve(), pathlib.Path(sys.argv[2]).resolve()
    subprocess.run([sys.executable, str(video / 'visuals/v5/build_scenes.py'), str(video), str(work), '--hook'], check=True)
