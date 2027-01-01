"""The hook (script paragraphs 0 to 5): the same scene page as the body.
usage: python hook_page.py VIDEO_DIR WORK_DIR  ->  WORK_DIR/hook.html (render_video.py films it). The screen words are in visuals/SCENES.yaml."""
import pathlib, subprocess, sys

# The stretches of the hook that show a figure, in seconds of the film (pipeline/qa/opening_check.py, flaw P27: each stays 2.5 s or longer).
# Empty until the voice exists: then `python3 visuals/v5/holds.py WORK/<dir>` fills it from the built page (opening_check FAILs while it is empty).
NUMBER_HOLDS = [
    (2.12, 4.8, '$17 billion of Claude sales'),
    (10.77, 13.31, 'Costs a bit above sales'),
    (13.43, 15.97, 'Loss on running the business: $567 million'),
    (28.931, 31.471, 'About 1.1 billion shares x $83'),
    (31.591, 34.131, "Private sale $26bn; founders' shares about $2bn"),
    (34.251, 37.711, "Founders' shares included"),
    (39.831, 42.371, 'Sold 3,378,378 of his own shares'),
    (42.491, 45.031, 'About $280m, before fee and tax'),
    (47.551, 50.731, 'Committed spend, over many years'),
    (57.871, 60.411, 'Supposed: a trillion dollars of computers a year'),
    (60.531, 63.991, 'Supposed: sales of only $800 billion'),
]

if __name__ == '__main__':
    video, work = pathlib.Path(sys.argv[1]).resolve(), pathlib.Path(sys.argv[2]).resolve()
    subprocess.run([sys.executable, str(video / 'visuals/v5/build_scenes.py'), str(video), str(work), '--hook'], check=True)
