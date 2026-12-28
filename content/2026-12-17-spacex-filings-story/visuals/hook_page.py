"""The hook of SpaceX v5 (script paragraphs 0-3): new pictures, the v5 page, no depth and no white card. v1-v4's drawn hook is in git history.
usage: python hook_page.py VIDEO_DIR WORK_DIR  ->  WORK_DIR/hook.html (render_video.py films it). The screen words and numbers are in visuals/spec.py (P[0] to P[3])."""
import pathlib, subprocess, sys
video, work = pathlib.Path(sys.argv[1]).resolve(), pathlib.Path(sys.argv[2]).resolve()
subprocess.run([sys.executable, str(video / 'visuals/v5/build.py'), str(video), str(work), '--hook'], check=True)
