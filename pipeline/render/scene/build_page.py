"""build_page.py VIDEO_DIR WORK_DIR: from the scene plan and the voice to the film pages, WORK_DIR/hook.html and WORK_DIR/page.html (what render_video.py films).
It runs the video's own visuals/hook_page.py and the engine's build.py, the same two steps a render runs."""
import pathlib, subprocess, sys

def main(argv):
    if len(argv) != 2: sys.exit('usage: python3 pipeline/render/scene/build_page.py content/<folder> WORK/<name>')
    video, work = (pathlib.Path(a).resolve() for a in argv)
    engine = pathlib.Path(__file__).resolve().parents[1] / 'engine'
    for script in (video / 'visuals/hook_page.py', engine / 'build.py'):
        if not script.is_file(): sys.exit(f'BUILD PAGE: {script} is missing (a new video: pipeline/render/scene/new_video.py)')
        code = subprocess.call([sys.executable, str(script), str(video), str(work)])
        if code: sys.exit(code)

if __name__ == '__main__': main(sys.argv[1:])
