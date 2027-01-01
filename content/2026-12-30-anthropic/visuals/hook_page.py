"""The hook (script paragraphs 0 to 5): the same scene page as the body.
usage: python hook_page.py VIDEO_DIR WORK_DIR  ->  WORK_DIR/hook.html (render_video.py films it). The screen words are in visuals/SCENES.yaml."""
import pathlib, subprocess, sys

# The stretches of the hook that show a figure, in seconds of the film (pipeline/qa/opening_check.py, flaw P27: each stays 2.5 s or longer).
# Empty until the voice exists: then `python3 visuals/v5/holds.py WORK/<dir>` fills it from the built page (opening_check FAILs while it is empty).
NUMBER_HOLDS = [
    (2.12, 5.263, '$17 billion of sales'),
    (9.653, 13.113, 'Costs a bit above sales'),
    (13.233, 15.773, 'Day-to-day loss: $567 million'),
    (28.931, 31.471, 'About 1.1 billion shares x $83'),
    (31.591, 34.131, "Private sale $26bn; founders' shares about $2bn"),
    (34.251, 37.711, "Founders' shares included"),
    (39.831, 42.371, 'Sold 3,378,378 of his own shares'),
    (42.491, 45.031, 'About $280m, before fee and tax'),
    (47.632, 50.812, 'Committed spend, over many years'),
    (57.685, 60.225, 'Supposed: a trillion dollars of computers a year'),
    (60.345, 63.805, 'Supposed: sales of only $800 billion'),
]

if __name__ == '__main__':
    video, work = pathlib.Path(sys.argv[1]).resolve(), pathlib.Path(sys.argv[2]).resolve()
    subprocess.run([sys.executable, str(video / 'visuals/v5/build_scenes.py'), str(video), str(work), '--hook'], check=True)
