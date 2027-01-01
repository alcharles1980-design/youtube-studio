"""The hook (script paragraphs 0 to 5): the same scene page as the body.
usage: python hook_page.py VIDEO_DIR WORK_DIR  ->  WORK_DIR/hook.html (render_video.py films it). The screen words are in visuals/SCENES.yaml."""
import pathlib, subprocess, sys

# The stretches of the hook that show a figure, in seconds of the film (pipeline/qa/opening_check.py, flaw P27: each stays 2.5 s or longer).
# Empty until the voice exists: then `python3 visuals/v5/holds.py WORK/<dir>` fills it from the built page (opening_check FAILs while it is empty).
NUMBER_HOLDS = [
    (2.397, 4.977, '$17 billion of Claude sales'),
    (17.601, 21.501, 'Costs a bit above sales'),
    (21.621, 24.161, 'Loss on running the business: $567 million'),
    (38.046, 40.586, 'About 1.1 billion shares x $83'),
    (40.706, 43.246, "Private sale $26bn; founders' shares about $2bn"),
    (43.366, 46.826, "Founders' shares included"),
    (48.946, 51.486, 'Sold 3,378,378 of his own shares'),
    (51.606, 54.146, 'About $280m, before fee and tax'),
    (56.666, 59.846, 'Committed spend, over many years'),
    (66.986, 69.526, 'Supposed: a trillion dollars of computers a year'),
    (69.646, 73.106, 'Supposed: sales of only $800 billion'),
]

if __name__ == '__main__':
    video, work = pathlib.Path(sys.argv[1]).resolve(), pathlib.Path(sys.argv[2]).resolve()
    subprocess.run([sys.executable, str(video / 'visuals/v5/build_scenes.py'), str(video), str(work), '--hook'], check=True)
