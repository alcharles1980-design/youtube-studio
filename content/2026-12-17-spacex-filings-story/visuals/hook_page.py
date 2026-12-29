"""The hook of SpaceX v5 (script paragraphs 0-3): the same scene page as the body. v1-v4's drawn hook is in git history.
usage: python hook_page.py VIDEO_DIR WORK_DIR  ->  WORK_DIR/hook.html (render_video.py films it). The screen words are in visuals/SCENES.yaml."""
import pathlib, subprocess, sys
video, work = pathlib.Path(sys.argv[1]).resolve(), pathlib.Path(sys.argv[2]).resolve()
subprocess.run([sys.executable, str(video / 'visuals/v5/build_scenes.py'), str(video), str(work), '--hook'], check=True)

# The stretches of the opening that show a figure, in seconds of the film (pipeline/qa/opening_check.py, flaw P27: each stays 2.5 s or longer).
NUMBER_HOLDS = [(0.2, 5.39, 'headline: SpaceX spent $19.6bn on building', {'same_figure': 'the headline stays while the photo behind it changes once'}), (9.6, 12.2, 'two bars: $19.6bn built against $14.6bn of sales'), (12.9, 15.6, '$19.6bn split: from the business, from somewhere else?')]
