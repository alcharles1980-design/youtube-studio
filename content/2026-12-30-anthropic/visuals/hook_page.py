"""The hook (script paragraphs 0 to 5): the same scene page as the body.
usage: python hook_page.py VIDEO_DIR WORK_DIR  ->  WORK_DIR/hook.html (render_video.py films it). The screen words are in visuals/SCENES.yaml."""
import pathlib, subprocess, sys

# The stretches of the hook that show a figure, in seconds of the film (pipeline/qa/opening_check.py, flaw P27: each stays 2.5 s or longer).
# Empty until the voice exists: then `python3 visuals/v5/holds.py WORK/<dir>` fills it from the built page (opening_check FAILs while it is empty).
NUMBER_HOLDS = [
    (2.515, 5.695, '$17 billion of sales'),
    (10.215, 14.845, 'More than 2023, 2024 and 2025 together'),
    (16.845, 20.025, 'About $900bn'),
    (24.328, 26.848, 'Who ends up with it?'),
    (32.321, 36.481, 'Most did not serve paying customers'),
    (38.481, 42.061, 'Sold shares of his own three times'),
    (47.275, 50.125, 'Supposed case: a trillion dollars a year of computers'),
    (52.125, 55.705, 'Supposed: sales of only $800 billion'),
]

if __name__ == '__main__':
    video, work = pathlib.Path(sys.argv[1]).resolve(), pathlib.Path(sys.argv[2]).resolve()
    subprocess.run([sys.executable, str(video / 'visuals/v5/build_scenes.py'), str(video), str(work), '--hook'], check=True)
