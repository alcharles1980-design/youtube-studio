"""The builder is shared: pipeline/render/scene/build_scenes.py (it reads visuals/SCENES.yaml and visuals/scene.yaml). Nothing to edit here."""
import pathlib, runpy

runpy.run_path(str(pathlib.Path(__file__).resolve().parents[4] / 'pipeline/render/scene/build_scenes.py'), run_name='__main__')
