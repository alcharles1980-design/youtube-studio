"""The hook page. usage: python hook_page.py VIDEO_DIR WORK_DIR  ->  WORK_DIR/hook.html (render_video.py films it). The screen words are in visuals/SCENES.yaml."""
import pathlib, subprocess, sys

# The stretches of the hook that show a figure, in seconds of the film (pipeline/qa/opening_check.py, flaw P27: each stays 2.5 s or longer).
# Empty until the voice exists: then `python3 pipeline/render/scene/holds.py <video> <work>` fills it from the built page.
NUMBER_HOLDS = [
    (7.705, 12.928, 'About a quarter: our sum'),
    (15.478, 19.798, 'Nvidia annual report, 25 February 2026'),
    (22.922, 25.442, '$2 billion, to a competitor'),
]

if __name__ == '__main__':
    video, work = pathlib.Path(sys.argv[1]).resolve(), pathlib.Path(sys.argv[2]).resolve()
    sys.exit(subprocess.call([sys.executable, str(video / 'visuals/v5/hook_build.py'), str(video), str(work), '--hook']))
