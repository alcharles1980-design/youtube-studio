"""The hook (script paragraphs 0 to 5): the same scene page as the body.
usage: python hook_page.py VIDEO_DIR WORK_DIR  ->  WORK_DIR/hook.html (render_video.py films it). The screen words are in visuals/SCENES.yaml."""
import pathlib, subprocess, sys

# The stretches of the hook that show a figure, in seconds of the film (pipeline/qa/opening_check.py, flaw P27: each stays 2.5 s or longer).
# Empty until the voice exists: then `python3 visuals/v5/holds.py WORK/<dir>` fills it from the built page (opening_check FAILs while it is empty).
NUMBER_HOLDS = [
    (2.1, 5.18, '$17 billion of sales'),
    (5.28, 7.83, 'July to September 2026'),
    (9.93, 12.48, 'Against 2023 to 2025'),
    (12.48, 15.18, 'More than 2023, 2024 and 2025 together'),
    (17.28, 20.36, 'About $900bn'),
    (29.405, 32.225, 'January to September 2026'),
    (32.325, 36.055, 'Most did not serve paying customers'),
    (38.755, 42.235, 'Sold shares of his own three times'),
    (47.525, 50.355, 'Supposed case: a trillion dollars a year of computers'),
    (52.455, 55.935, 'Supposed: sales of only $800 billion'),
]

if __name__ == '__main__':
    video, work = pathlib.Path(sys.argv[1]).resolve(), pathlib.Path(sys.argv[2]).resolve()
    subprocess.run([sys.executable, str(video / 'visuals/v5/build_scenes.py'), str(video), str(work), '--hook'], check=True)
